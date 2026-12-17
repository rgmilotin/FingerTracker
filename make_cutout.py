"""One-time step: cut the peace sign out of peace.jpg with rembg.

rembg needs onnxruntime, which has no build for Python 3.15 yet, so run this
with the Python 3.12 venv in this folder:

    FunctionsTest\\.venv\\Scripts\\python.exe FunctionsTest\\make_cutout.py

It writes peace_cutout.png (BGRA, transparent background, cropped to the
symbol). finger_tracker.py only loads that PNG, so it runs on Python 3.15
without rembg. Re-run this only if you change peace.jpg.
"""

import os

import cv2
import numpy as np
from rembg import remove

base_dir = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(base_dir, "peace.jpg")
dst = os.path.join(base_dir, "peace_cutout.png")

image = cv2.imread(src)
if image is None:
    raise SystemExit(f"Could not read {src}")

print("Running rembg (downloads u2net.onnx on the first run)...")
cutout = np.array(remove(image))  # BGRA, alpha = rembg mask (copy: writable)

# Keep the original colours, take only the alpha from rembg (same as Image.py).
cutout[:, :, :3] = image

# Crop to the visible symbol so it can be scaled to the hand cleanly.
ys, xs = np.nonzero(cutout[:, :, 3] > 10)
if len(xs):
    cutout = cutout[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

cv2.imwrite(dst, cutout)
print(f"Saved {dst} ({cutout.shape[1]}x{cutout.shape[0]})")
