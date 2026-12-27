# Finger Tracker

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.11-5C3EE8?logo=opencv&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10.21-0097A7)
![Windows](https://img.shields.io/badge/Tested%20on-Windows%2011-0078D4)

Finger Tracker is a desktop application that is controlled by hand gestures in front of an ordinary webcam. It counts raised fingers, reacts to hand signs with an image, an animation or a song, and offers two interactive modes: drawing in the air, and a movable window that applies a filter to the live video.

<p align="center"><img src="docs/main_window.jpg" width="800" alt="The application window with two hands in view, the finger count, the filter menu and the gesture legend"></p>
<p align="center"><em>The application in Normal mode, counting the raised fingers of both hands</em></p>

## Contents

1. [Features](#features)
2. [Project overview](#project-overview)
3. [Installation](#installation)
4. [Usage](#usage)
5. [Implementation](#implementation)
6. [Troubleshooting](#troubleshooting)
7. [Creating a different peace symbol (optional)](#creating-a-different-peace-symbol-optional)
8. [Credits](#credits)

---

## Features

| Feature | Description |
|---|---|
| **Finger counter** | Counts the raised fingers on up to two hands |
| **Peace sign** | Places a peace symbol on the palm, which follows the hand |
| **Spider-Man sign** | Plays a short animation in the corner of the window |
| **Rock sign** | Plays a song when the sign is held for five seconds |
| **Draw mode** | Turns the index finger into a marker with three colours, an eraser and an adjustable brush size |
| **Filters mode** | Turns a drawn circle, rectangle or triangle into a window with a live filter |
| **Recording** | Saves the session to `output.mp4`, including the song |

<table>
  <tr>
    <td width="50%"><img src="docs/peace_sign.jpg" alt="A peace symbol placed on the palm of a raised hand"></td>
    <td width="50%"><img src="docs/spiderman_sign.jpg" alt="The Spider-Man sign with the animation in the lower right corner"></td>
  </tr>
  <tr>
    <td align="center"><em>Peace sign: the symbol follows the palm</em></td>
    <td align="center"><em>Spider-Man sign: animation in the corner</em></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/draw_mode.jpg" alt="Draw mode with strokes in blue, pink and yellow"></td>
    <td width="50%"><img src="docs/filters_mode.jpg" alt="Filters mode with a rotated rectangular window that shows the negative filter"></td>
  </tr>
  <tr>
    <td align="center"><em>Draw mode: drawing with the index finger</em></td>
    <td align="center"><em>Filters mode: a window with the negative filter</em></td>
  </tr>
</table>

---

## Project overview

| | |
|---|---|
| **Time spent** | About 10 days, approximately 25 hours of work |
| **Tested on** | Windows 11 with an ordinary webcam |
| **Speed** | About 16 frames per second at 1280 × 720 pixels |

### Technologies

| Technology | Role in the project |
|---|---|
| [Python 3.12](https://www.python.org/) | Programming language of the application |
| [MediaPipe](https://pypi.org/project/mediapipe/) | Detects the hands and returns 21 landmarks for each hand |
| [OpenCV](https://opencv.org/) | Reads the camera, processes and draws images, saves the video |
| [NumPy](https://numpy.org/) | Fast calculations on images, which are stored as arrays of numbers |
| [pygame](https://pypi.org/project/pygame/) | Plays the song in the background |
| [FFmpeg](https://ffmpeg.org/) (through imageio-ffmpeg) | Adds the song to the recorded video |
| [rembg](https://github.com/danielgatis/rembg) | Used once, to remove the background of the peace symbol |

---

## Installation

> [!NOTE]
> These instructions assume no previous experience with Python or Visual Studio Code. Follow the eight steps in order. The *Expected result* lines describe what should be visible after a step.
>
> A **webcam**, an **internet connection** and about **1.5 GB** of free disk space are required.

### Step 1: Install Python 3.12

1. Open the [Python 3.12.10 download page](https://www.python.org/downloads/release/python-31210/).
2. Scroll down to **Files** and download **Windows installer (64-bit)**.
3. Run the installer and click **Install Now**.

> [!IMPORTANT]
> Version **3.12** is required, even if a newer version exists. The version of MediaPipe used here cannot be installed on Python 3.13 or newer. Other Python versions can remain installed alongside it.

### Step 2: Install Visual Studio Code and its Python extension

1. Install [Visual Studio Code](https://code.visualstudio.com/download), if necessary, and open it.
2. Press <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>X</kbd> to open **Extensions**.
3. Search for **Python** and install the extension published by **Microsoft**.

*Expected result: the button of the extension changes from "Install" to a gear icon.*

### Step 3: Download the project

1. At the top of this GitHub page, click the green **Code** button, then **Download ZIP**.
2. Right-click the downloaded file and choose **Extract All**.
3. Place the folder in a simple location, such as `C:\Projects\FingerTracker`.

> [!TIP]
> Use a folder path that contains only plain English letters. Letters such as `ș`, `é` or `ü` can prevent the program from finding its files.

### Step 4: Open the folder in Visual Studio Code

1. Click **File → Open Folder...**
2. Choose the folder that **directly contains** `finger_tracker.py`. Extracting the archive often creates a folder inside a folder; in that case, open the inner one.
3. If Visual Studio Code asks whether you trust the authors, click **Yes**. The code cannot be run otherwise.

*Expected result: `finger_tracker.py`, `requirements.txt` and the `assets` folder appear in the list on the left.*

### Step 5: Create the virtual environment

A **virtual environment** (`.venv`) is a separate set of libraries for this project, so that it does not affect other projects.

1. Click **Terminal → New Terminal**.
2. Type this command and press <kbd>Enter</kbd>:

```powershell
py -3.12 -m venv .venv
```

*Expected result: after a few seconds, a new `.venv` folder appears on the left.* If Visual Studio Code offers to use the new environment, click **Yes**.

### Step 6: Install the libraries

Run this command in the same terminal:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

It downloads all libraries listed in `requirements.txt`, which can take several minutes.

*Expected result: near the end, the terminal shows "Successfully installed", followed by a long list.* A notice about a new version of pip can be ignored.

<details>
<summary><b>Installed libraries</b></summary>
<br>

| Name in `requirements.txt` | Name in the code |
|---|---|
| `mediapipe` | `import mediapipe as mp` |
| `opencv-contrib-python` | `import cv2` |
| `numpy` | `import numpy as np` |
| `pygame` | `import pygame` |
| `imageio-ffmpeg` | `import imageio_ffmpeg` |

The modules `math`, `subprocess`, `time` and `pathlib` are also imported, but they are part of Python.

</details>

### Step 7: Select the interpreter

The **interpreter** is the Python installation that runs the code. Visual Studio Code must use the one inside `.venv`, because it contains the libraries.

1. Press <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>P</kbd>.
2. Type **Python: Select Interpreter** and press <kbd>Enter</kbd>.
3. Choose the entry that shows **3.12** and **.venv**.

*Expected result: when `finger_tracker.py` is open, the bar at the bottom of the window shows Python 3.12 and `.venv`.*

### Step 8: Run the program

1. Close other programs that use the webcam, such as Zoom, Teams or a video call in the browser.
2. Open `finger_tracker.py` and press <kbd>F5</kbd>.

*Expected result: after a few seconds, a window opens and shows the image of the webcam.*

To finish, press <kbd>Q</kbd> and wait for the message **"Processing complete"** in the terminal. The recording is then available in `output.mp4`. Each run replaces the previous recording, so copy the file elsewhere to keep it.

<details>
<summary><b>macOS and Linux (not tested)</b></summary>
<br>

The steps are the same, except for these two commands:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

On macOS, Visual Studio Code must also be allowed to use the camera when the system asks.

</details>

---

## Usage

### User interface

The bar at the top contains three colours, an eraser and the *Draw* button. The menu on the right contains the *Filters* button and four filters. The legend in the lower left corner explains the gestures of the active mode.

<p align="center"><img src="docs/user_interface.png" width="640" alt="Layout of the window: drawing bar at the top, filter menu on the right, active mode or finger count on the left, legend at the bottom left and animation at the bottom right"></p>

### Gestures

Raised fingers are shown in green.

<p align="center"><img src="docs/gestures.png" width="800" alt="Hand gestures for each mode. The same gestures are listed in the table below."></p>

Buttons are operated in the same way in every mode: raise the index and middle fingers and point at the button. The *Filters* button must be pointed at for half a second.

While Draw or Filters mode is active, the finger counter and the hand signs are disabled, so that no function starts by accident.

| Mode | Gesture | Result |
|---|---|---|
| Normal | Index and middle fingers | Shows the peace symbol |
| Normal | Thumb, index and little fingers | Plays the Spider-Man animation |
| Normal | Index and little fingers, held for 5 seconds | Plays the song |
| Draw | Index finger | Draws |
| Draw | Open hand | Lifts the marker |
| Draw | Thumb and index finger | Shows a new brush size; raising the little finger saves it |
| Draw | Fist | Clears the drawing |
| Filters | Index finger | Draws the shape of the window |
| Filters | Open hand | Finishes the shape |
| Filters | Fist, then drag | Moves the window |
| Filters | Thumb and index finger | Resizes and rotates the window |
| Filters | Both index fingers | Stretches, rotates and moves the window |

### Keyboard

| Key | Function |
|:-:|---|
| <kbd>F</kbd> | Turns full screen on or off |
| <kbd>L</kbd> | Shows or hides the gesture legend |
| <kbd>C</kbd> | Clears the drawing and removes the filter window |
| <kbd>Q</kbd> or <kbd>Esc</kbd> | Closes the program and saves the video |

---

## Implementation

The program consists of one file, `finger_tracker.py`. It first loads the image, the animation and the song. It then repeats the same sequence of steps for every image of the camera, called a **frame**:

<p align="center"><img src="docs/processing_loop.png" width="760" alt="Processing loop: read a frame, detect hands, evaluate the fingers, run the active mode (Normal, Draw or Filters), then show and record the frame"></p>

If one step takes too long, the video appears frozen. For this reason, no function is allowed to wait, and longer effects are spread over many passes of the loop.

### Detecting raised fingers

MediaPipe returns 21 numbered landmarks for each hand:

<p align="center"><img src="docs/landmarks.png" width="620" alt="The 21 hand landmarks. A finger is raised if its tip is higher than a joint lower on the same finger. The thumb is compared sideways."></p>

For the four long fingers, the position of the fingertip is compared with that of a joint lower on the same finger:

```python
for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
    finger_count.append(1 if landmarks[tip].y < landmarks[pip].y else 0)
```

The `y` coordinate grows from top to bottom, so a smaller value means a higher position. The thumb moves sideways and is therefore compared by its `x` coordinate.

The result is a list of five values in the order thumb, index, middle, ring and little finger. The rock sign, for example, is `[0, 1, 0, 0, 1]`.

### Peace sign

The distance between the wrist and the base of the middle finger is used as a measure of the size of the palm. The symbol is scaled to three times this distance, so it grows when the hand approaches the camera.

The function `cv2.warpAffine` scales and moves the symbol, and `cv2.blendLinear` mixes it with the camera image according to its transparency.

### Spider-Man sign

Playing all images of the animation one after another would stop the live video. Instead, the elapsed time determines which single image of the animation is drawn in the current frame:

```python
elapsed = time.monotonic() - gif_start
```

During the last second, the animation is blended with the video at decreasing strength, so that it fades out.

### Rock sign

A timer starts when the sign appears and is reset when the sign disappears. After five seconds, `pygame` plays the song in the background, so the video is not affected.

### Draw mode

Every camera frame replaces the previous one, so the strokes are stored in a separate image, `imgCanvas`. It works like a transparent sheet in front of the video, in which black areas are transparent. In each frame, a short line connects the previous position of the fingertip with the current one:

```python
cv2.line(imgCanvas, pen_before or pen, pen, drawcolor, thickness)
```

Because black is transparent, the eraser simply draws in black.

### Filters mode

**Recognising the shape.** The program calculates the smallest rectangle that encloses the drawn outline. The share of this rectangle that the shape fills identifies it:

<p align="center"><img src="docs/shapes.png" width="560" alt="An ideal rectangle fills 100 % of its enclosing rectangle, a circle 78.5 % and a triangle 50 %"></p>

**Applying the filter.** The filter is calculated for the whole frame, but only the pixels inside the shape are copied into the visible image:

```python
frame = cv2.copyTo(FILTERS[lens_filter](frame), mask, frame)
```

**Moving, resizing and rotating.** All gestures use the same calculation, which is based on two grip points. The change of these points between two frames is applied to the window:

<p align="center"><img src="docs/grip_points.png" width="560" alt="The window repeats the movement, enlargement and rotation of the two grip points between two frames"></p>

### Separation of the modes

The same hand shape can have different meanings, so the modes must exclude each other. In Draw and Filters mode, the instruction `continue` ends the processing of the current hand before the finger counter and the hand signs are reached.

### Recording with sound

The video file contains 30 frames per second, while the program processes about 16. Each frame is therefore repeated until the length of the video matches the elapsed time:

```python
while saved_frames < (time.monotonic() - video_start) * fps:
```

OpenCV cannot save sound. The program stores the time at which the song started, and FFmpeg adds the song at this position after the program is closed.

### Project structure

```text
FingerTracker/
├── finger_tracker.py        Main program
├── requirements.txt         List of required libraries
├── make_cutout.py           Tool that prepared the peace symbol
├── assets/
│   ├── peace.jpg                 Original peace image
│   ├── peace_cutout.png          Peace symbol without background
│   ├── spiderman.gif             Animation for the Spider-Man sign
│   └── Metallica-D4C-short.mp3   Song for the rock sign
├── docs/                    Images for this page
├── models/                  Hand model of an early version, no longer used
└── .vscode/                 Settings for running the program with F5
```

### Configuration

The following settings are near the top of `finger_tracker.py`:

| Setting | Meaning |
|---|---|
| `SWAP_HANDS` | Set to `True` if the labels Left and Right are reversed |
| `GIF_SIZE`, `GIF_LOOPS`, `GIF_FADE` | Size, number of repetitions and fade-out time of the animation |
| `ROCK_HOLD` | Number of seconds for which the rock sign must be held |
| `BUTTONS` | Drawing colours, written as (blue, green, red) |
| `thickness` | Initial brush size |

---

## Troubleshooting

| Problem | Solution |
|---|---|
| `py` is not recognized | Close Visual Studio Code completely and open it again. If the problem remains, repeat [step 1](#step-1-install-python-312). |
| `No suitable Python runtime found` | Python 3.12 is missing. Repeat [step 1](#step-1-install-python-312). |
| `No matching distribution found for mediapipe` | The virtual environment was created with another Python version. Delete the `.venv` folder, then repeat steps 5 to 7. |
| `ModuleNotFoundError: No module named 'cv2'` (or another library) | Visual Studio Code is using the wrong interpreter. Repeat [step 7](#step-7-select-the-interpreter), then step 6 if the problem remains. |
| `Could not open requirements file` | The wrong folder is open. See [step 4](#step-4-open-the-folder-in-visual-studio-code). |
| The window closes immediately or does not open | Another program may be using the webcam. Close it and try again. Also check **Windows Settings → Privacy & security → Camera**. |
| Errors about a file that exists | The folder path probably contains special letters. Move the project to a simple path, such as `C:\Projects`, delete `.venv`, and repeat steps 4 to 7. |
| Left and Right are reversed | Set `SWAP_HANDS = True` near the top of `finger_tracker.py`. |
| Gestures are not recognised reliably | Improve the lighting, keep the whole hand visible with the fingers pointing upwards, and stay about an arm's length from the camera. |

---

## Creating a different peace symbol (optional)

This step is **not required** to run the program, because the finished image is included in `assets`. It is only needed to use a different image.

The library `rembg` is installed in its own environment, so that it does not change the library versions required by the main program:

```powershell
py -3.12 -m venv .venv-cutout
```

```powershell
.venv-cutout\Scripts\python.exe -m pip install "rembg[cpu]" opencv-python
```

Replace `assets/peace.jpg` with the new image, keeping the same file name, then run:

```powershell
.venv-cutout\Scripts\python.exe make_cutout.py
```

The first run takes longer, because it also downloads the model that removes the background.

---

## Credits

- Draw mode was inspired by the [virtual paint tutorial on Educative](https://www.educative.io/answers/create-a-virtual-paint-app-using-mediapipe).
- Hand detection is provided by [MediaPipe](https://pypi.org/project/mediapipe/).

**Media files:** this is a non-commercial student project. The song belongs to Metallica and its other rights holders, Spider-Man belongs to Marvel, and the peace image belongs to its creator. The files are included only to demonstrate the program. Rights holders who would like a file to be removed are asked to open an issue.
