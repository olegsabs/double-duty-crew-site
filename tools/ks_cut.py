"""Cut the renders of ks_kitchen.py into the slices of the pull-out shelves page.

    python ks_cut.py FOLDER    (FOLDER holds 0.png, 1.png, 2.png, b.png, 3.png, 4.png, 5.png)"""
import os
import sys

import numpy as np
from PIL import Image

PX, HIGH = 14, 1484
SLICES = {"n": (0, 15), "s": (15, 39), "r": (39, 69), "w": (69, 105), "p": (105, 129)}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "static", "ks")


def save(im, name):
    im.save(os.path.join(OUT, name + ".webp"), quality=80, method=6)


def load(state):
    return np.asarray(Image.open(os.path.join(sys.argv[1], state + ".png")).convert("RGB")).astype(np.float32)


# The window is on the left, so the right side is darker. The bare wall above the cabinets shows by how much:
# every column is brought to the same light, or a slice moved to another place would show its edges.
wall = load("0")[8:96].mean(axis=0)
wide = np.arange(wall.shape[0])
light = np.empty_like(wall)
for a, b in ((0, 105 * PX), (105 * PX, 129 * PX)):  # the wall over the pantry stands further out, so it is measured apart
    for c in range(3):
        light[a:b, c] = np.polyval(np.polyfit(wide[a:b], wall[a:b, c], 2), wide[a:b])
gain = light[:105 * PX].mean(axis=0) / light

for state in "012b345":
    px = load(state)
    px = px * (gain[105 * PX:] if state in "345" else gain)
    im = Image.fromarray(px.clip(0, 255).astype(np.uint8))
    if state in "345":
        save(im, "p" + state)
        continue
    for kind, (a, b) in SLICES.items():
        if kind != "r" or state == "0":
            save(im.crop((a * PX, 0, b * PX, HIGH)), kind + state)
