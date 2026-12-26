# 🖐️ Finger Tracker

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.11-5C3EE8?logo=opencv&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10.21-0097A7)
![Windows](https://img.shields.io/badge/Tested%20on-Windows%2011-0078D4)

**Control your webcam picture with your bare hands.** The program counts your fingers, reacts to hand signs with pictures, GIFs and music, lets you draw in the air, and lets you open a "magic window" that filters the live video.

<!-- PHOTOS LATER: put your screenshot or demo GIF in the docs folder, then replace the line below with:
<p align="center"><img src="docs/demo.gif" width="800" alt="Demo of the program"></p>
-->
<p align="center"><img src="docs/screen.svg" width="800" alt="Layout of the program window: drawing bar on top, filters menu on the right, finger count on the left, legend at the bottom left and the GIF at the bottom right"></p>

## 📚 Contents

1. [What it can do](#-what-it-can-do)
2. [Project at a glance](#-project-at-a-glance)
3. [Set it up, step by step](#-set-it-up-step-by-step)
4. [How to use it](#-how-to-use-it)
5. [How the code works](#-how-the-code-works)
6. [Something went wrong?](#-something-went-wrong)
7. [Make your own peace sign cutout](#%EF%B8%8F-make-your-own-peace-sign-cutout-optional)
8. [Credits](#-credits)

---

## ✨ What it can do

| | Feature | In short |
|:-:|---|---|
| 🔢 | **Finger counter** | Counts the raised fingers on up to two hands |
| ☮️ | **Peace sign** | Puts a peace symbol on your palm that follows your hand |
| 🕷️ | **Spider-Man sign** | Plays a Spider-Man GIF in the corner, then fades it out |
| 🤘 | **Rock sign** | Plays a song if you hold the sign for 5 seconds |
| 🎨 | **Draw mode** | Your index finger becomes a marker, with 3 colors, an eraser and a brush size you can change |
| 🪟 | **Filters mode** | Draw a circle, rectangle or triangle and it becomes a window with a live filter |
| 🎬 | **Recording** | Saves everything to `output.mp4`, including the song |

---

## 📊 Project at a glance

| | |
|---|---|
| 📅 **Time spent** | About 10 days, roughly 25 hours of work (17 to 26 December 2026) |
| 💻 **Tested on** | Windows 11 with a normal webcam |
| ⚡ **Speed** | Around 16 pictures per second at 1280x720 |

### 🧰 Tech stack

| Tool | What it does here |
|---|---|
| [Python 3.12](https://www.python.org/) | The programming language |
| [MediaPipe](https://pypi.org/project/mediapipe/) | Finds your hands and gives 21 points on each one |
| [OpenCV](https://opencv.org/) | Reads the webcam, draws on the picture, applies filters, saves the video |
| [NumPy](https://numpy.org/) | Fast math on pictures, which are just big tables of numbers |
| [pygame](https://pypi.org/project/pygame/) | Plays the song in the background |
| [FFmpeg](https://ffmpeg.org/) (through imageio-ffmpeg) | Adds the song to the recorded video |
| [rembg](https://github.com/danielgatis/rembg) | Used once, to cut the peace sign out of its background |

---

## 🚀 Set it up, step by step

> [!NOTE]
> Never used Python or Visual Studio Code before? That's fine. Follow the 8 steps in order. After each step, the ✅ line tells you what you should see.
>
> You need a **webcam**, an **internet connection** and about **1.5 GB** of free space.

### Step 1: Install Python 3.12

1. Open the [Python 3.12.10 download page](https://www.python.org/downloads/release/python-31210/).
2. Scroll down to **Files** and download **Windows installer (64-bit)**.
3. Run it and click **Install Now**.

> [!IMPORTANT]
> It has to be **3.12**, even if a newer version exists. The version of MediaPipe used here can't be installed on Python 3.13 or newer. If you already have another version, keep it: they can live side by side.

### Step 2: Install Visual Studio Code and its Python extension

1. Install [Visual Studio Code](https://code.visualstudio.com/download), if you don't have it yet, and open it.
2. Press <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>X</kbd> to open **Extensions**.
3. Search for **Python** and install the one made by **Microsoft**.

✅ *The extension's button changes from "Install" to a gear icon.*

### Step 3: Download this project

1. At the top of this GitHub page, click the green **Code** button, then **Download ZIP**.
2. Right-click the downloaded file and choose **Extract All**.
3. Put the folder somewhere simple, such as `C:\Projects\FingerTracker`.

> [!TIP]
> Use a folder path with only plain English letters. Letters such as `ș`, `é` or `ü` can stop the program from finding its files.

### Step 4: Open the folder in Visual Studio Code

1. Click **File → Open Folder...**
2. Choose the folder that **directly contains** `finger_tracker.py`. After unzipping, there is often a folder inside a folder, so open the inner one.
3. If VS Code asks whether you trust the authors, click **Yes**. It can't run the code otherwise.

✅ *You see `finger_tracker.py`, `requirements.txt` and the `assets` folder in the list on the left.*

### Step 5: Create the virtual environment

A **virtual environment** (`.venv`) is a private box of libraries just for this project, so it can't break your other projects.

1. Click **Terminal → New Terminal**.
2. Type this command and press <kbd>Enter</kbd>:

```powershell
py -3.12 -m venv .venv
```

✅ *After a few seconds, a new `.venv` folder appears on the left.* If VS Code offers to use the new environment, click **Yes**.

### Step 6: Install the libraries

Run this in the same terminal:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

It reads the list in `requirements.txt` and downloads everything. This can take several minutes.

✅ *Near the end you see "Successfully installed", followed by a long list.* A notice about a new pip version is harmless.

<details>
<summary>📦 <b>Which libraries does this install?</b></summary>
<br>

| Name in `requirements.txt` | Name in the code |
|---|---|
| `mediapipe` | `import mediapipe as mp` |
| `opencv-contrib-python` | `import cv2` |
| `numpy` | `import numpy as np` |
| `pygame` | `import pygame` |
| `imageio-ffmpeg` | `import imageio_ffmpeg` |

`math`, `subprocess`, `time` and `pathlib` are also imported, but they come with Python.

</details>

### Step 7: Choose the interpreter

The **interpreter** is the Python that runs your code. VS Code has to use the one inside `.venv`, because that is where the libraries are.

1. Press <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>P</kbd>.
2. Type **Python: Select Interpreter** and press <kbd>Enter</kbd>.
3. Choose the entry that shows **3.12** and **.venv**.

✅ *Open `finger_tracker.py`. The bar at the bottom of the window shows Python 3.12 and `.venv`.*

### Step 8: Run it! 🎉

1. Close other programs that use the webcam, such as Zoom, Teams or a browser call.
2. Open `finger_tracker.py` and press <kbd>F5</kbd>.

✅ *After a few seconds, a window opens with your webcam picture. Show it your hand!*

When you're done, press <kbd>Q</kbd> and wait for **"Processing complete"** in the terminal. Your recording is then in `output.mp4`. Each run replaces the previous recording, so copy it somewhere else if you want to keep it.

<details>
<summary>🍎🐧 <b>On Mac or Linux?</b> (not tested)</summary>
<br>

The steps are the same, except for these two commands:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

On a Mac, also allow Visual Studio Code to use the camera when the system asks.

</details>

---

## 🎮 How to use it

Green fingers are **up**, grey fingers are **down**.

<p align="center"><img src="docs/gestures.svg" width="900" alt="Hand gestures for each mode. The same gestures are listed in the tables below."></p>

**The one gesture to remember:** raise your index and middle finger and point at a button to press it. For **Filters**, stay on the button for half a second.

While Draw or Filters mode is on, the finger counter and the hand signs are asleep, so nothing starts by accident.

<details>
<summary>📋 <b>All gestures as text</b></summary>
<br>

| Mode | Gesture | Result |
|---|---|---|
| Normal | Index + middle | Peace symbol |
| Normal | Thumb + index + pinky | Spider-Man GIF |
| Normal | Index + pinky for 5 seconds | Rock song |
| Draw | Index | Draws |
| Draw | Open hand | Lifts the marker |
| Draw | Thumb + index | Shows a new brush size; raise the pinky to save it |
| Draw | Fist | Clears the drawing |
| Filters | Index | Draws the shape of the window |
| Filters | Open hand | Finishes the shape |
| Filters | Fist, then drag | Moves the window |
| Filters | Thumb + index | Resizes and rotates the window |
| Filters | Both index fingers | Stretches, turns and moves the window |

</details>

### ⌨️ Keyboard

| Key | What it does |
|:-:|---|
| <kbd>F</kbd> | Fullscreen on or off |
| <kbd>L</kbd> | Shows or hides the gesture legend |
| <kbd>C</kbd> | Clears the drawing and removes the filter window |
| <kbd>Q</kbd> or <kbd>Esc</kbd> | Quits and saves the video |

---

## 🧠 How the code works

Everything is in one file, `finger_tracker.py`. It loads the files it needs, then repeats the same steps for every webcam picture (a **frame**), about 16 times per second:

```mermaid
flowchart TD
    A["📷 Read one picture from the webcam"] --> B["🖐️ MediaPipe finds 21 points on each hand"]
    B --> C["☝️ Which fingers are up?"]
    C --> D{"Which mode is on?"}
    D -->|Normal| E["🔢 Count fingers and check the signs"]
    D -->|Draw| F["🎨 Draw, erase or change the brush"]
    D -->|Filters| G["🪟 Make or move the filter window"]
    E --> H["🖥️ Show the picture and save it to the video"]
    F --> H
    G --> H
    H --> A
```

Open the parts you're curious about:

<details>
<summary>☝️ <b>1. How does it know which fingers are up?</b></summary>
<br>

MediaPipe gives 21 numbered points per hand. For each finger, the code compares the **tip** with a **joint** lower on the same finger:

```python
for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
    finger_count.append(1 if landmarks[tip].y < landmarks[pip].y else 0)
```

In a picture, `y` is 0 at the top and grows downward. So a **smaller** `y` means the tip is higher, and the finger is up. The thumb moves sideways, so it's checked with `x` instead.

The result is a list of five numbers: thumb, index, middle, ring, pinky. For example, the rock sign is `[0, 1, 0, 0, 1]`.

</details>

<details>
<summary>☮️ <b>2. How does the peace symbol stay on the hand?</b></summary>
<br>

The code measures the palm, from the wrist to the base of the middle finger. The symbol is made 3 times that size and placed on the middle of the palm. A bigger palm means your hand is closer, so the symbol grows with it.

`cv2.warpAffine` does the resizing and moving, and `cv2.blendLinear` mixes the symbol with the video, using its transparent background.

</details>

<details>
<summary>🕷️ <b>3. Why doesn't the GIF freeze the video?</b></summary>
<br>

A GIF is a list of pictures. If the code played all of them in a row, the webcam would have to wait. Instead, it looks at the clock and draws just **one** GIF picture per webcam frame:

```python
elapsed = time.monotonic() - gif_start
```

In the last second, the GIF is mixed with the video more and more weakly, which makes it fade away.

</details>

<details>
<summary>🤘 <b>4. How does the song start, and how does it get into the video?</b></summary>
<br>

A timer starts when you show the rock sign and goes back to zero when you let go. At 5 seconds, `pygame` plays the song in the background.

OpenCV can only save pictures, not sound. So the code writes down when the song started, and after you quit, FFmpeg adds the song to the video at exactly that moment.

</details>

<details>
<summary>🎨 <b>5. How does drawing work?</b></summary>
<br>

Imagine a sheet of clear plastic in front of the camera. The video behind it keeps changing, but the drawing on the plastic stays. That sheet is `imgCanvas`, a black picture where black means "see-through".

In every frame, a short line is drawn from where your finger was to where it is now:

```python
cv2.line(imgCanvas, pen_before or pen, pen, drawcolor, thickness)
```

Many short lines look like one smooth line. The eraser simply paints black.

</details>

<details>
<summary>🪟 <b>6. How does the filter window work?</b></summary>
<br>

**Which shape did you draw?** The code puts your outline in the smallest box it fits in, and checks how much of the box is filled:

<p align="center"><img src="docs/shapes.svg" width="560" alt="A rectangle fills 100% of its box, a circle 79% and a triangle 50%"></p>

**The filter.** The whole picture is filtered, but only the part inside the shape is copied back:

```python
frame = cv2.copyTo(FILTERS[lens_filter](frame), mask, frame)
```

**Moving it.** Think of two pins holding a photo on a table. Move the pins and the photo moves, spread them and it grows, turn them and it turns. The two pins are your two fingertips, and the code repeats their movement on the window.

</details>

<details>
<summary>😴 <b>7. How do the other features fall asleep?</b></summary>
<br>

With one word: `continue`. It means "skip the rest for this hand". In Draw and Filters mode, the code reaches `continue` before it gets to the finger counter and the signs, so they never run.

</details>

<details>
<summary>🎬 <b>8. Why does the recording play at normal speed?</b></summary>
<br>

The video file shows 30 pictures per second, but the program makes only about 16. So the code repeats each picture until the video is as long as the real time:

```python
while saved_frames < (time.monotonic() - video_start) * fps:
```

</details>

### 📁 What's in the folder

```text
FingerTracker/
├── finger_tracker.py        The program
├── requirements.txt         List of libraries to install
├── make_cutout.py           One-time tool that made the peace symbol
├── assets/
│   ├── peace.jpg                 Original peace picture
│   ├── peace_cutout.png          The same, without its background
│   ├── spiderman.gif             GIF for the Spider-Man sign
│   └── Metallica-D4C-short.mp3   Song for the rock sign
├── docs/                    Pictures for this page
├── models/                  Hand model from an early version, not used now
└── .vscode/                 Settings that make F5 work
```

### 🔧 Easy things to change

These are all near the top of `finger_tracker.py`:

| Setting | What it changes |
|---|---|
| `SWAP_HANDS` | Set it to `True` if Left and Right are the wrong way round |
| `GIF_SIZE`, `GIF_LOOPS`, `GIF_FADE` | Size of the GIF, how often it repeats, how slowly it fades |
| `ROCK_HOLD` | How many seconds to hold the rock sign |
| `BUTTONS` | The drawing colors, written as (blue, green, red) |
| `thickness` | Brush size at the start |

---

## 🛟 Something went wrong?

| What you see | What to do |
|---|---|
| `py` is not recognized | Close VS Code completely and open it again. If that doesn't help, do [step 1](#step-1-install-python-312) again. |
| `No suitable Python runtime found` | Python 3.12 is missing. Do [step 1](#step-1-install-python-312) again. |
| `No matching distribution found for mediapipe` | The `.venv` was made with another Python version. Delete the `.venv` folder, then repeat steps 5 to 7. |
| `ModuleNotFoundError: No module named 'cv2'` (or another library) | VS Code is using the wrong Python. Repeat [step 7](#step-7-choose-the-interpreter), then step 6 if it still fails. |
| `Could not open requirements file` | You opened the wrong folder. See [step 4](#step-4-open-the-folder-in-visual-studio-code). |
| The window closes right away or never opens | Another program is using the webcam. Close it and try again. Also check **Windows Settings → Privacy & security → Camera**. |
| Errors about a file that does exist | The folder path probably has special letters in it. Move the project to a simple path, such as `C:\Projects`, delete `.venv`, and repeat steps 4 to 7. |
| Left and Right are swapped | Set `SWAP_HANDS = True` near the top of `finger_tracker.py`. |
| Gestures aren't recognized well | Use more light, show your whole hand with the fingers pointing up, and stay about an arm's length from the camera. |

---

## ✂️ Make your own peace sign cutout (optional)

You **don't** need this to run the program, because the finished picture is already in `assets`. It's only for using a different picture.

`rembg` gets its own environment, so it can't change the library versions that the main program needs:

```powershell
py -3.12 -m venv .venv-cutout
```

```powershell
.venv-cutout\Scripts\python.exe -m pip install "rembg[cpu]" opencv-python
```

Replace `assets/peace.jpg` with your picture, keeping the same name, then run:

```powershell
.venv-cutout\Scripts\python.exe make_cutout.py
```

The first run also downloads the model that removes backgrounds, so it takes longer.

---

## 🙏 Credits

- Drawing mode was inspired by the [virtual paint tutorial on Educative](https://www.educative.io/answers/create-a-virtual-paint-app-using-mediapipe).
- Hand tracking by [MediaPipe](https://pypi.org/project/mediapipe/).

**About the media files:** this is a non-commercial student project. The song belongs to Metallica and its other rights holders, Spider-Man belongs to Marvel, and the peace sign picture belongs to its creator. They are here only to show how the program works. If you own one of these files and want it removed, please open an issue.
