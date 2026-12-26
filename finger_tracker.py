import math
import subprocess
import time
from pathlib import Path

import cv2
import imageio_ffmpeg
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
GIF_SIZE = 300           # width and height on the screen, in pixels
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
SONG = str(Path(__file__).parent / "Metallica-D4C-short.mp3")
pygame.mixer.music.load(SONG)
song_starts = []         # when the song started, in seconds from the start of the video

# Drawing mode: press a button by pointing at it with index + middle.
BAR = 60                 # height of the button bar, in pixels
BUTTONS = [("Blue", (255, 0, 0)), ("Pink", (95, 0, 189)), ("Yellow", (0, 255, 255)),
           ("Eraser", (0, 0, 0)), ("Draw", (0, 200, 0))]
drawing = False
draw_pressed = 0         # last time a finger was on the Draw button
drawcolor = (255, 0, 0)
thickness = 15
pen = None               # where the line continues from, None = pen is up

# Filters mode: draw a shape and it becomes a "lens" that filters the live video.
SEPIA = np.float32([[0.13, 0.53, 0.27], [0.17, 0.69, 0.35], [0.19, 0.77, 0.39]])
FILTERS = {"B&W": lambda f: cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR),
           "Sepia": lambda f: cv2.transform(f, SEPIA),
           "Negative": cv2.bitwise_not,
           "Thermal": lambda f: cv2.applyColorMap(f, cv2.COLORMAP_JET)}
MENU = ["Filters", *FILTERS]  # the buttons on the right, each as tall as the bar
MENU_WIDTH = 180
filtering = False
filters_start = 0        # time the finger reached the Filters button, inf = already pressed
lens = None              # corner points of the lens, None = no lens
lens_filter = "B&W"
path = []                # the shape while it is being drawn
path_time = 0            # last time a point was added to it
grip = None              # the 2 points that hold the lens, None = not held

# Gesture legend in the bottom left corner: one list for each mode.
SIGNS_LEGEND = ["Gesture Legend (L = hide)",
                "Peace Sign (Index + Middle) - Peace Image",
                "Spider-Man Sign (Thumb + Index + Pinky) - Spider-Man GIF",
                "Rock Sign (Index + Pinky for 5 seconds) - D4C by Metallica",
                "Draw Mode - Index + Middle over the Draw button",
                "Filters Mode - Index + Middle on Filters for half a second"]
DRAW_LEGEND = ["Gesture Legend (L = hide)",
               "Draw - Index up",
               "Lift the marker - All 5 fingers up",
               "Choose color or eraser - Index + Middle over it",
               "Change thickness - Thumb + Index (+ Pinky to save it)",
               "Clear the drawing - Fist or C key",
               "Exit Draw Mode - Index + Middle over the Draw button"]
FILTER_LEGEND = ["Gesture Legend (L = hide)",
                 "Draw a circle, rectangle or triangle - Index up",
                 "Finish the shape - Open your hand",
                 "Choose filter - Index + Middle over it",
                 "Move - Close your fist and drag",
                 "Resize and rotate - Thumb + Index",
                 "Stretch - Point with both Index fingers",
                 "Remove - C key",
                 "Exit Filters Mode - Index + Middle on Filters"]
show_legend = True

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False, max_num_hands=2, min_detection_confidence=0.7, min_tracking_confidence=0.5
)

video = cv2.VideoCapture(0)
video.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
video.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

fps = int(video.get(cv2.CAP_PROP_FPS))
width = int(video.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(video.get(cv2.CAP_PROP_FRAME_HEIGHT))
imgCanvas = np.zeros((height, width, 3), np.uint8)  # the drawing, black = empty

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
print("Press F for fullscreen, C to clear the drawing and the lens, L for the legend, Q or ESC to quit.")

frame_count = 0
saved_frames = 0
video_start = time.monotonic()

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
    pen_before, pen = pen, None
    grip_before, grip = grip, None
    on_filters = False
    tips = []  # index fingers that are pointing in Filters mode

    # Filter the whole frame, but copy only the part inside the lens. Green border = held.
    if lens is not None:
        mask = cv2.fillPoly(np.zeros((height, width), np.uint8), [np.int32(lens)], 255)
        frame = cv2.copyTo(FILTERS[lens_filter](frame), mask, frame)
        cv2.polylines(frame, [np.int32(lens)], True, (0, 200, 0) if grip_before else (255, 255, 255), 3)

    # Put the drawing on the video (black is skipped), then the button bar on top.
    frame = cv2.copyTo(imgCanvas, cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY), frame)
    frame[:BAR] = 50
    for i, (name, color) in enumerate(BUTTONS):
        x = i * width // len(BUTTONS)
        if name == "Draw" and not drawing:
            color = (60, 60, 200)
        cv2.rectangle(frame, (x + 20, 12), (x + 56, 48), color, cv2.FILLED)
        if drawing and color == drawcolor:
            cv2.rectangle(frame, (x + 20, 12), (x + 56, 48), (255, 255, 255), 3)
        cv2.putText(frame, name, (x + 70, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)

    # Filters menu on the right: green = on, red = off.
    x = width - MENU_WIDTH
    frame[BAR:BAR + BAR * len(MENU), x:] = 50
    for i, name in enumerate(MENU):
        y = BAR + i * BAR
        color = (0, 200, 0) if filtering and name in ("Filters", lens_filter) else (60, 60, 200)
        cv2.rectangle(frame, (x + 12, y + 12), (x + 48, y + 48), color, cv2.FILLED)
        cv2.putText(frame, name, (x + 58, y + 38), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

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

            # Index + middle up inside the bar = press the button under the index finger.
            x1, y1 = int(landmarks[8].x * width), int(landmarks[8].y * height)
            if finger_count[1:] == [1, 1, 0, 0] and y1 < BAR and 0 <= x1 < width:
                name, color = BUTTONS[x1 * len(BUTTONS) // width]
                if name == "Draw":
                    # Switch once per press: the finger must leave for 1 second first.
                    if time.monotonic() - draw_pressed > 1:
                        drawing = not drawing
                        filtering = False
                    draw_pressed = time.monotonic()
                elif drawing:
                    drawcolor = color
                continue

            # The same for the Filters menu.
            if finger_count[1:] == [1, 1, 0, 0] and x1 > width - MENU_WIDTH and BAR <= y1 < BAR + BAR * len(MENU):
                name = MENU[y1 // BAR - 1]
                if name == "Filters":
                    on_filters = True
                elif filtering:
                    lens_filter = name
                continue

            # While filtering, "continue" skips everything below, also the drawing.
            if filtering:
                if finger_count == [0, 1, 0, 0, 0]:  # index = draw a shape (both hands = stretch)
                    tips.append((x1, y1))
                elif finger_count[:4] == [1, 1, 0, 0]:  # thumb + index = resize and rotate
                    grip = [(x1, y1), (landmarks[4].x * width, landmarks[4].y * height)]
                elif finger_count == [0, 0, 0, 0, 0]:  # fist = move (a far 2nd point: no turning)
                    x2, y2 = landmarks[9].x * width, landmarks[9].y * height
                    grip = [(x2, y2), (x2 + 1000, y2)]
                continue

            # While drawing, "continue" skips all the counting and signs below.
            if drawing:
                if finger_count == [0, 1, 0, 0, 0]:  # index = draw
                    pen = (x1, y1)
                    cv2.line(imgCanvas, pen_before or pen, pen, drawcolor, thickness)
                    cv2.circle(frame, pen, thickness // 2, drawcolor, cv2.FILLED)
                elif finger_count[:4] == [1, 1, 0, 0]:  # thumb + index = brush size, pinky saves it
                    x2, y2 = int(landmarks[4].x * width), int(landmarks[4].y * height)
                    size = max(int(math.dist((x1, y1), (x2, y2)) / 3), 1)
                    if finger_count[4]:
                        thickness = size
                    cv2.circle(frame, ((x1 + x2) // 2, (y1 + y2) // 2), size // 2, drawcolor,
                               cv2.FILLED if finger_count[4] else 2)
                elif finger_count == [0, 0, 0, 0, 0]:  # fist = clear
                    imgCanvas[:] = 0
                continue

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
                frame, f"{label} {count}", (wx - 105, wy + 60),
                cv2.FONT_HERSHEY_COMPLEX, 2.2, (255, 0, 255), 4
            )

            # T I M R P panel: green = finger up, red = down. One row per hand.
            y = BAR + 95 + row * 67
            for i, letter in enumerate("TIMRP"):
                x = 15 + i * 60
                box_color = (0, 200, 0) if finger_count[i] else (60, 60, 200)
                cv2.rectangle(frame, (x, y), (x + 51, y + 51), box_color, cv2.FILLED)
                cv2.putText(frame, letter, (x + 14, y + 37), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)
            cv2.putText(frame, label, (322, y + 37), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 255), 3)

    # Filters button: works after half a second, so passing over it does nothing.
    if not on_filters:
        filters_start = time.monotonic()
    elif time.monotonic() - filters_start >= 0.5:
        filtering = not filtering
        drawing = False
        filters_start = math.inf

    if len(tips) == 2:
        grip = tips
        path = []
    elif tips:
        path.append(tips[0])
        path_time = time.monotonic()
        cv2.polylines(frame, [np.int32(path)], False, (255, 255, 255), 5)
    # Finger away for half a second = shape finished. How much of its box does it fill?
    # Rectangle = 100%, circle = 79%, triangle = 50%.
    elif path and time.monotonic() - path_time > 0.5:
        outline = cv2.convexHull(np.float32(path))
        box = cv2.minAreaRect(outline)
        area = cv2.contourArea(outline)
        if area > 10000:  # ignore tiny shapes made by accident
            filled = area / (box[1][0] * box[1][1])
            if filled > 0.85:
                lens = cv2.boxPoints(box)
            elif filled > 0.65:
                radius = int(math.sqrt(area / math.pi))
                lens = cv2.ellipse2Poly(np.int32(box[0]), (radius, radius), 0, 0, 360, 5)
            else:
                lens = cv2.minEnclosingTriangle(outline)[1]
            lens = np.float32(lens).reshape(-1, 1, 2)
        path = []

    # Move, turn and resize the lens just like the 2 grip points did since the last frame.
    # A point that jumps over 200 pixels is another finger or a mistake, so it is ignored.
    if lens is not None and not path and grip and grip_before:
        if max(math.dist(grip[0], grip_before[0]), math.dist(grip[1], grip_before[1])) < 200:
            new, old = np.subtract(*grip), np.subtract(*grip_before)
            turn = math.degrees(math.atan2(*new) - math.atan2(*old))
            resize = math.hypot(*new) / max(math.hypot(*old), 1)
            move = cv2.getRotationMatrix2D(lens.mean(axis=(0, 1)).tolist(), turn, resize)
            move[:, 2] += np.mean(grip, axis=0) - np.mean(grip_before, axis=0)
            lens = cv2.transform(lens, move)

    # The sign only starts the GIF. Holding it does not restart the GIF.
    if spider_sign and not spider_before and gif_start is None:
        gif_start = time.monotonic()
    spider_before = spider_sign

    # play() runs in the background. The song plays once until the sign is released.
    if not rock_sign:
        rock_start = time.monotonic()
    elif time.monotonic() - rock_start >= ROCK_HOLD and not pygame.mixer.music.get_busy():
        pygame.mixer.music.play()
        song_starts.append(time.monotonic() - video_start)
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
        frame, "Filters" if filtering else "Drawing" if drawing else f"Fingers: {total_fingers}", (15, BAR + 70),
        cv2.FONT_HERSHEY_SIMPLEX, 1.8, (0, 255, 0), 4
    )

    if show_legend:
        legend = FILTER_LEGEND if filtering else DRAW_LEGEND if drawing else SIGNS_LEGEND
        top = height - 30 * len(legend) - 15
        frame[top:, :630] //= 3  # darken the corner so the text is readable
        for i, line in enumerate(legend):
            cv2.putText(frame, line, (15, top + 30 + i * 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

    # Normal speed: repeat the frame until the video is as long as the real time.
    while saved_frames < (time.monotonic() - video_start) * fps:
        output.write(frame)
        saved_frames += 1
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
    if key == ord("c"):
        imgCanvas[:] = 0
        lens = None
    if key == ord("l"):
        show_legend = not show_legend
    # Quit with Q, ESC (27) or the window's X button.
    if key in (ord("q"), 27) or cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
        break

hands.close()
video.release()
output.release()
pygame.mixer.quit()
cv2.destroyAllWindows()

# OpenCV saves only the picture, so FFmpeg adds the song at each moment it was played.
if song_starts:
    songs = "".join(f"[1:a]adelay={int(start * 1000)}:all=1[s{i}];" for i, start in enumerate(song_starts))
    names = "".join(f"[s{i}]" for i in range(len(song_starts)))
    subprocess.run([
        imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", "output.mp4", "-i", SONG,
        "-filter_complex", f"{songs}{names}amix={len(song_starts)}:normalize=0[song]",
        "-map", "0:v", "-map", "[song]", "-c:v", "copy", "-t", str(saved_frames / fps), "output_sound.mp4",
    ], check=True)
    Path("output_sound.mp4").replace("output.mp4")

print("Processing complete. Output video saved as 'output.mp4'.")

