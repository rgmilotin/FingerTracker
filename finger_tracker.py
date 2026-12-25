import math
import time
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
import pygame

SWAP_HANDS = False  # set to True if Left and Right come out reversed
WINDOW = "Finger Counting"

# Peace symbol with a transparent background, already cut out with rembg.
PEACE_PATH = Path(__file__).parent / "FingerTracker" / "FunctionsTest" / "peace_cutout.png"
peace = cv2.imread(str(PEACE_PATH), cv2.IMREAD_UNCHANGED)

# Spider-Man GIF: all its frames are loaded once, before the camera starts.
GIF_PATH = Path(__file__).parent / "FingerTracker" / "FunctionsTest" / "spiderman2.gif"
GIF_SIZE = 200           # width and height on the screen, in pixels
GIF_FRAME_TIME = 0.067   # seconds per GIF frame (smaller = faster)
GIF_LOOPS = 2            # how many times it plays per sign
GIF_FADE = 1.0           # seconds it takes to fade away at the end
gif = cv2.VideoCapture(str(GIF_PATH))
gif_frames = []
while True:
    ret, gif_frame = gif.read()
    if not ret:
        break
    gif_frames.append(cv2.resize(gif_frame, (GIF_SIZE, GIF_SIZE)))
gif.release()
gif_start = None         # time the GIF started, None = not playing
spider_before = False    # was the sign already shown in the previous frame?

# Rock song: starts after holding the rock sign for ROCK_HOLD seconds.
ROCK_HOLD = 5
rock_start = math.inf    # time the sign went up, inf = already played
pygame.mixer.init()
pygame.mixer.music.load(str(Path(__file__).parent / "Metallica-D4C-short.mp3"))

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False, max_num_hands=2, min_detection_confidence=0.7, min_tracking_confidence=0.5
)

video = cv2.VideoCapture(0)

fps = int(video.get(cv2.CAP_PROP_FPS))
width = int(video.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(video.get(cv2.CAP_PROP_FRAME_HEIGHT))

output = cv2.VideoWriter(
    "output.mp4",
    cv2.VideoWriter_fourcc(*"mp4v"),
    fps,
    (width, height),
)

# WINDOW_NORMAL lets the picture scale with the window (the default type does not).
cv2.namedWindow(WINDOW, cv2.WINDOW_NORMAL)
cv2.resizeWindow(WINDOW, width, height)
fullscreen = False
print("Press F for fullscreen, Q or ESC to quit.")

frame_count = 0

while True:
    ret, frame = video.read()
    if not ret:
        break

    frame_count += 1
    frame = cv2.flip(frame, 1)  # mirror image; MediaPipe expects this for Left/Right
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(frame_rgb)

    total_fingers = 0
    spider_sign = False
    rock_sign = False

    if results.multi_hand_landmarks:
        for row, (hand_landmarks, handedness) in enumerate(zip(results.multi_hand_landmarks, results.multi_handedness)):
            label = handedness.classification[0].label  # "Left" or "Right"
            if SWAP_HANDS:
                label = "Right" if label == "Left" else "Left"

            finger_count = []
            landmarks = hand_landmarks.landmark

            if landmarks[1].x < landmarks[17].x:
                finger_count.append(1 if landmarks[4].x < landmarks[3].x else 0)
            else:
                finger_count.append(1 if landmarks[4].x > landmarks[3].x else 0)

            for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
                finger_count.append(1 if landmarks[tip].y < landmarks[pip].y else 0)

            count = sum(finger_count)
            total_fingers += count

            wrist = landmarks[0]
            wx, wy = int(wrist.x * width), int(wrist.y * height)

            # Peace sign (index + middle up, ring + pinky down, thumb ignored):
            # scale the symbol to 3x the palm, move it onto the palm and blend it in.
            if finger_count[1:] == [1, 1, 0, 0]:
                mx, my = landmarks[9].x * width, landmarks[9].y * height  # middle finger base
                size = 3 * math.dist((wx, wy), (mx, my)) / peace.shape[0]
                move = np.float32([[size, 0, (wx + mx - size * peace.shape[1]) / 2],
                                   [0, size, (wy + my - size * peace.shape[0]) / 2]])
                symbol = cv2.warpAffine(peace, move, (width, height))
                alpha = symbol[:, :, 3].astype("float32") / 255
                frame = cv2.blendLinear(symbol[:, :, :3], frame, alpha, 1 - alpha)

            # Spider-Man sign (thumb + index + pinky up, middle + ring down).
            if finger_count == [1, 1, 0, 0, 1]:
                spider_sign = True

            # Rock sign (index + pinky up, thumb + middle + ring down).
            if finger_count == [0, 1, 0, 0, 1]:
                rock_sign = True

            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            cv2.putText(
                frame, f"{label} {count}", (wx - 70, wy + 40),
                cv2.FONT_HERSHEY_COMPLEX, 1.5, (255, 0, 255), 3
            )

            # T I M R P panel: green = finger up, red = down. One row per hand.
            y = 70 + row * 45
            for i, letter in enumerate("TIMRP"):
                x = 10 + i * 40
                box_color = (0, 200, 0) if finger_count[i] else (60, 60, 200)
                cv2.rectangle(frame, (x, y), (x + 34, y + 34), box_color, cv2.FILLED)
                cv2.putText(frame, letter, (x + 9, y + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, label, (215, y + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 255), 2)

    # The sign only starts the GIF. Holding it does not restart the GIF.
    if spider_sign and not spider_before and gif_start is None:
        gif_start = time.monotonic()
    spider_before = spider_sign

    # play() runs in the background. The song plays once until the sign is released.
    if not rock_sign:
        rock_start = time.monotonic()
    elif time.monotonic() - rock_start >= ROCK_HOLD and not pygame.mixer.music.get_busy():
        pygame.mixer.music.play()
        rock_start = math.inf

    # Draw ONE GIF frame per camera frame, so the live video never stops.
    if gif_start is not None:
        elapsed = time.monotonic() - gif_start
        last = GIF_LOOPS * len(gif_frames) - 1
        time_left = (last + 1) * GIF_FRAME_TIME + GIF_FADE - elapsed
        if time_left > 0:
            gif_frame = gif_frames[min(int(elapsed / GIF_FRAME_TIME), last) % len(gif_frames)]
            visible = min(time_left / GIF_FADE, 1)  # 1 while playing, then down to 0
            x, y = width - GIF_SIZE - 20, height - GIF_SIZE - 20  # bottom right
            area = frame[y:y + GIF_SIZE, x:x + GIF_SIZE]
            area[:] = cv2.addWeighted(gif_frame, visible, area, 1 - visible, 0)
        else:
            gif_start = None

    cv2.putText(
        frame, f"Fingers: {total_fingers}", (10, 50),
        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3
    )

    output.write(frame)
    print(f"Frame {frame_count}: Total Fingers Detected: {total_fingers}")

    # Scale the picture to the window, with black bars so it is never stretched.
    window_w, window_h = cv2.getWindowImageRect(WINDOW)[2:]
    scale = min(window_w / width, window_h / height)
    if scale > 0:
        view = cv2.resize(frame, (max(int(width * scale), 1), max(int(height * scale), 1)))
        bar_x, bar_y = window_w - view.shape[1], window_h - view.shape[0]
        view = cv2.copyMakeBorder(view, bar_y // 2, bar_y - bar_y // 2,
                                  bar_x // 2, bar_x - bar_x // 2, cv2.BORDER_CONSTANT)
        cv2.imshow(WINDOW, view)

    key = cv2.waitKey(1) & 0xFF
    if key == ord("f"):
        fullscreen = not fullscreen
        cv2.setWindowProperty(WINDOW, cv2.WND_PROP_FULLSCREEN,
                              cv2.WINDOW_FULLSCREEN if fullscreen else cv2.WINDOW_NORMAL)
    # Quit with Q, ESC (27) or the window's X button.
    if key in (ord("q"), 27) or cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
        break

hands.close()
video.release()
output.release()
pygame.mixer.quit()
cv2.destroyAllWindows()
print("Processing complete. Output video saved as 'output.mp4'.")

