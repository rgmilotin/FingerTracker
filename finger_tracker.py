"""Live finger tracker for both hands.

Run (or debug) this file: it opens the webcam in a window, tracks up to two
hands, draws the hand skeleton, and shows which fingers are up on each hand.
Show a peace sign (index + middle up) and a peace symbol is overlaid on the
image (see the PEACE_* settings). Press one of the EXIT_KEYS (or close the
window) to stop.

Uses the MediaPipe Tasks API (mediapipe >= 0.10.30 / 1.x no longer ships the
old ``mp.solutions`` API).
"""

import argparse
import math
import time
import urllib.request
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python import vision

# ---------------------------------------------------------------------------
# Settings you can change at any time
# ---------------------------------------------------------------------------

# Keys that close the window. Use names from KEY_CODES below or any single
# character, e.g. ["esc"], ["backspace"], ["q", "esc"].
# You can also override this from the command line: --exit-key esc --exit-key q
EXIT_KEYS = ["esc", "backspace"]

CAMERA_INDEX = 0          # 0 = default webcam; try 1, 2 ... for others
MIRROR = True             # flip the image so it behaves like a mirror
# Swap the "Left"/"Right" labels. Turn this on if the labels come out reversed
# compared to your real hands (e.g. your camera already mirrors the image).
SWAP_LEFT_RIGHT = True
MAX_HANDS = 2
MIN_DETECTION_CONFIDENCE = 0.7
MIN_TRACKING_CONFIDENCE = 0.5
WINDOW_NAME = "Finger Tracker"

MODEL_PATH = Path(__file__).with_name("models") / "hand_landmarker.task"
MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/latest/hand_landmarker.task"
)

# Peace-sign effect: when a hand shows index + middle up (ring + pinky down),
# the peace symbol is blended onto the camera image.
# The PNG is made once from FunctionsTest/peace.jpg by FunctionsTest/make_cutout.py
# (rembg, Python 3.12); here it is only loaded, so no rembg is needed at runtime.
PEACE_ENABLED = True
PEACE_IMAGE_PATH = Path(__file__).with_name("FunctionsTest") / "peace_cutout.png"
PEACE_FOLLOW_HAND = True   # True: on the hand; False: big, centred on the screen
PEACE_SCALE = 3.0          # symbol size relative to the palm length (follow-hand mode)
PEACE_HOLD_FRAMES = 5      # keep showing it this many frames after the sign is lost

KEY_CODES = {
    "esc": 27,
    "escape": 27,
    "backspace": 8,
    "enter": 13,
    "return": 13,
    "space": 32,
    "tab": 9,
}

FINGER_NAMES = ["Thumb", "Index", "Middle", "Ring", "Pinky"]
FINGER_SHORT = ["T", "I", "M", "R", "P"]

# Landmark indices (see MediaPipe hand landmark diagram)
WRIST = 0
THUMB_IP, THUMB_TIP = 3, 4
MIDDLE_MCP = 9
PINKY_MCP = 17
FINGER_TIP_PIP = [(8, 6), (12, 10), (16, 14), (20, 18)]  # index..pinky

# Colours (BGR)
COLOR_UP = (0, 200, 0)
COLOR_DOWN = (60, 60, 200)
COLOR_TEXT = (255, 255, 255)
COLOR_BONE = (255, 255, 255)
HAND_COLORS = {"Left": (255, 120, 0), "Right": (255, 0, 255)}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def key_name_to_code(name: str) -> int:
    name = name.strip().lower()
    if name in KEY_CODES:
        return KEY_CODES[name]
    if len(name) == 1:
        return ord(name)
    raise ValueError(
        f"Unknown key '{name}'. Use one character or one of: {', '.join(sorted(KEY_CODES))}"
    )


def ensure_model() -> Path:
    if MODEL_PATH.exists():
        return MODEL_PATH
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading hand landmark model to {MODEL_PATH} ...")
    urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    print("Model downloaded.")
    return MODEL_PATH


def open_camera(index: int) -> cv2.VideoCapture:
    # DirectShow opens much faster on Windows; fall back to the default backend.
    cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap = cv2.VideoCapture(index)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open camera {index}")
    return cap


def to_pixels(landmarks, width: int, height: int):
    return [(lm.x * width, lm.y * height) for lm in landmarks]


def finger_states(points) -> list[bool]:
    """Return [thumb, index, middle, ring, pinky] -> True if the finger is up.

    Uses distances instead of raw x/y comparisons, so it keeps working when the
    hand is rotated or upside down, and for both left and right hands.
    """
    wrist = points[WRIST]

    # Thumb: extended if its tip is farther from the pinky base than its IP joint.
    thumb_up = math.dist(points[THUMB_TIP], points[PINKY_MCP]) > math.dist(
        points[THUMB_IP], points[PINKY_MCP]
    )

    # Other fingers: extended if the tip is farther from the wrist than the PIP joint.
    others = [
        math.dist(points[tip], wrist) > math.dist(points[pip], wrist)
        for tip, pip in FINGER_TIP_PIP
    ]
    return [thumb_up, *others]


def is_peace_sign(states) -> bool:
    """Index and middle up, ring and pinky down. The thumb is ignored."""
    _, index, middle, ring, pinky = states
    return index and middle and not ring and not pinky


def load_overlay(path: Path):
    """Load a BGRA PNG (transparent background). Returns None if it is missing."""
    image = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if image is None or image.ndim != 3 or image.shape[2] != 4:
        print(f"Peace overlay disabled: {path} not found or has no alpha channel.\n"
              "Create it once with:  FunctionsTest\\.venv\\Scripts\\python.exe "
              "FunctionsTest\\make_cutout.py")
        return None
    return image


def overlay_rgba(frame, rgba, cx: float, cy: float, size: float) -> None:
    """Alpha-blend `rgba` onto `frame`, centred at (cx, cy), `size` px tall.

    Same maths as Image.py: out = alpha * fg + (1 - alpha) * bg. Parts that
    fall outside the frame are clipped.
    """
    h0, w0 = rgba.shape[:2]
    h = max(int(size), 1)
    w = max(int(size * w0 / h0), 1)
    fg = cv2.resize(rgba, (w, h), interpolation=cv2.INTER_AREA if h < h0 else cv2.INTER_LINEAR)

    x1, y1 = int(cx - w / 2), int(cy - h / 2)
    fx1, fy1 = max(x1, 0), max(y1, 0)
    fx2, fy2 = min(x1 + w, frame.shape[1]), min(y1 + h, frame.shape[0])
    if fx1 >= fx2 or fy1 >= fy2:
        return

    crop = fg[fy1 - y1:fy2 - y1, fx1 - x1:fx2 - x1]
    alpha = crop[:, :, 3].astype(np.float32) / 255.0
    color = np.ascontiguousarray(crop[:, :, :3])
    roi = np.ascontiguousarray(frame[fy1:fy2, fx1:fx2])
    # blendLinear does the per-pixel weighted sum in C++ (~15x faster than numpy).
    frame[fy1:fy2, fx1:fx2] = cv2.blendLinear(color, roi, alpha, 1.0 - alpha)


def draw_hand(frame, points, color) -> None:
    pts = [(int(x), int(y)) for x, y in points]
    for conn in vision.HandLandmarksConnections.HAND_CONNECTIONS:
        cv2.line(frame, pts[conn.start], pts[conn.end], COLOR_BONE, 2)
    for i, p in enumerate(pts):
        radius = 6 if i in (4, 8, 12, 16, 20) else 4
        cv2.circle(frame, p, radius, color, cv2.FILLED)


def draw_finger_map(frame, x: int, y: int, label: str, states, color) -> None:
    """Draw a small 'T I M R P' panel showing which fingers are up."""
    cv2.putText(frame, f"{label}: {sum(states)}", (x, y),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
    box, gap = 34, 6
    for i, (short, up) in enumerate(zip(FINGER_SHORT, states)):
        bx = x + i * (box + gap)
        by = y + 10
        cv2.rectangle(frame, (bx, by), (bx + box, by + box),
                      COLOR_UP if up else COLOR_DOWN, cv2.FILLED)
        cv2.putText(frame, short, (bx + 9, by + 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, COLOR_TEXT, 2)


def draw_text_with_bg(frame, text, org, scale, color, thickness=2) -> None:
    (w, h), base = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, thickness)
    x, y = org
    cv2.rectangle(frame, (x - 5, y - h - 5), (x + w + 5, y + base + 5), (0, 0, 0), cv2.FILLED)
    cv2.putText(frame, text, org, cv2.FONT_HERSHEY_SIMPLEX, scale, color, thickness)


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------

def parse_args():
    parser = argparse.ArgumentParser(description="Live finger tracker for both hands")
    parser.add_argument("--exit-key", action="append",
                        help="Key that closes the window (repeatable). Overrides EXIT_KEYS.")
    parser.add_argument("--camera", type=int, default=CAMERA_INDEX, help="Camera index")
    parser.add_argument("--record", metavar="FILE",
                        help="Also save the annotated video, e.g. --record output.mp4")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    exit_key_names = args.exit_key or EXIT_KEYS
    exit_codes = {key_name_to_code(k) for k in exit_key_names}
    exit_hint = " / ".join(k.upper() for k in exit_key_names)

    options = vision.HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=str(ensure_model())),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=MAX_HANDS,
        min_hand_detection_confidence=MIN_DETECTION_CONFIDENCE,
        min_tracking_confidence=MIN_TRACKING_CONFIDENCE,
    )

    cap = open_camera(args.camera)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30

    writer = None
    if args.record:
        writer = cv2.VideoWriter(args.record, cv2.VideoWriter_fourcc(*"mp4v"),
                                 fps, (width, height))

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, width, height)
    print(f"Camera running ({width}x{height}). Press {exit_hint} in the window to quit.")

    peace_img = load_overlay(PEACE_IMAGE_PATH) if PEACE_ENABLED else None
    peace_spots = []      # (cx, cy, size) of each symbol from the last frame it was seen
    peace_missing = 0     # frames since the peace sign was last seen

    start = time.monotonic()
    last_ts = -1
    last_total = None
    prev_time = start

    try:
        with vision.HandLandmarker.create_from_options(options) as landmarker:
            while True:
                ok, frame = cap.read()
                if not ok:
                    print("Camera frame could not be read, stopping.")
                    break
                if MIRROR:
                    frame = cv2.flip(frame, 1)

                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

                # VIDEO mode needs strictly increasing timestamps (ms).
                ts = int((time.monotonic() - start) * 1000)
                ts = max(ts, last_ts + 1)
                last_ts = ts
                result = landmarker.detect_for_video(mp_image, ts)

                total = 0
                hands_info = []
                hands = []
                for landmarks, handedness in zip(result.hand_landmarks, result.handedness):
                    label = handedness[0].category_name  # "Left" / "Right"
                    # MediaPipe assumes a mirrored image; SWAP_LEFT_RIGHT flips it back.
                    if (not MIRROR) != SWAP_LEFT_RIGHT:
                        label = "Left" if label == "Right" else "Right"
                    color = HAND_COLORS.get(label, (0, 255, 255))

                    points = to_pixels(landmarks, width, height)
                    states = finger_states(points)
                    hands.append((label, color, points, states))

                # Peace sign overlay: drawn first so the skeleton and text stay on top.
                if peace_img is not None:
                    spots = []
                    for _, _, points, states in hands:
                        if not is_peace_sign(states):
                            continue
                        if PEACE_FOLLOW_HAND:
                            (wx, wy), (mx, my) = points[WRIST], points[MIDDLE_MCP]
                            palm = math.dist((wx, wy), (mx, my))
                            spots.append(((wx + mx) / 2, (wy + my) / 2, palm * PEACE_SCALE))
                        else:
                            spots = [(width / 2, height / 2, height * 0.9)]
                            break
                    if spots:
                        peace_spots, peace_missing = spots, 0
                    else:
                        peace_missing += 1
                    if peace_missing <= PEACE_HOLD_FRAMES:
                        for cx, cy, size in peace_spots:
                            overlay_rgba(frame, peace_img, cx, cy, size)

                for label, color, points, states in hands:
                    count = sum(states)
                    total += count
                    hands_info.append((label, states, color))

                    draw_hand(frame, points, color)
                    wx, wy = int(points[WRIST][0]), int(points[WRIST][1])
                    draw_text_with_bg(frame, f"{label} {count}", (wx - 40, wy + 40), 0.9, color)

                # Finger map panels: each one goes on the side of the screen where
                # that hand shows up.
                for label, states, color in hands_info:
                    on_left_side = (label == "Left") != SWAP_LEFT_RIGHT
                    x = 10 if on_left_side else width - 210
                    draw_finger_map(frame, x, 90, label, states, color)

                now = time.monotonic()
                live_fps = 1.0 / max(now - prev_time, 1e-6)
                prev_time = now

                draw_text_with_bg(frame, f"Fingers: {total}", (10, 45), 1.2, (0, 255, 0), 3)
                draw_text_with_bg(frame, f"FPS: {live_fps:.0f}", (width - 130, 30), 0.7, COLOR_TEXT)
                draw_text_with_bg(frame, f"Press {exit_hint} to quit", (10, height - 15), 0.6, COLOR_TEXT, 1)

                if total != last_total:
                    detail = ", ".join(
                        f"{label}: " + " ".join(n for n, up in zip(FINGER_NAMES, s) if up)
                        for label, s, _ in hands_info
                    )
                    print(f"Total fingers: {total}" + (f"  ({detail})" if detail else ""))
                    last_total = total

                if writer is not None:
                    writer.write(frame)
                cv2.imshow(WINDOW_NAME, frame)

                key = cv2.waitKey(1) & 0xFF
                if key in exit_codes:
                    break
                # Also stop if the window was closed with the X button.
                if cv2.getWindowProperty(WINDOW_NAME, cv2.WND_PROP_VISIBLE) < 1:
                    break
    finally:
        cap.release()
        if writer is not None:
            writer.release()
            print(f"Video saved to {args.record}")
        cv2.destroyAllWindows()
        print("Finger tracker closed.")


if __name__ == "__main__":
    main()
