"""The start screen's info cards (LoadingScreen, InfoCard): the user's tall frame of roots round a night swamp
(2026-12-23: "at the start have these cards advertise the slot features").

  info-card-source.png (this folder: the chat copy, 1024 x 1536, clear outside)  ->  static/assets/info-card.webp,
  WIDTH px wide (its size on a 1440p screen, side by side; more than a phone needs)

The chat copy is a hair see-through all over (its solid parts 252 or 253 of 255) and has faint specks round the frame:
its alpha is stretched so solid is solid and the specks are gone, and it is cropped to what is left.

Run from apps/swamp-fever (a few seconds), then copy what it prints to INFO_CARD_ART (InfoCard.svelte):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/info-card.py
The panel: from the middle out along many rows and columns to the frame's dark outline, the median of each side (moss or a
root poking in here and there doesn't count).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from enlarge import load, resize, save  # noqa: E402

WIDTH = 640
CLEAR, SOLID = 40 / 255, 248 / 255   # alpha at or under and at or over these is 0 and 1
MARGIN = 2

pixels = load(os.path.join(HERE, "info-card-source.png"))
alpha = pixels[..., 3:4]
colour = np.where(alpha > 0, pixels[..., :3] / np.maximum(alpha, 1e-6), 0)
alpha = np.clip((alpha - CLEAR) / (SOLID - CLEAR), 0, 1)

# (a speck strong enough to be left: anything not joined to the card, told by its rows and columns being nearly empty)
rows = np.nonzero((alpha[..., 0] > 0.5).sum(1) > 12)[0]
cols = np.nonzero((alpha[..., 0] > 0.5).sum(0) > 12)[0]
y0, y1 = max(0, rows[0] - MARGIN), min(alpha.shape[0], rows[-1] + 1 + MARGIN)
x0, x1 = max(0, cols[0] - MARGIN), min(alpha.shape[1], cols[-1] + 1 + MARGIN)
pixels = np.concatenate([np.clip(colour, 0, 1) * alpha, alpha], axis=2)[y0:y1, x0:x1]
height, width, _ = pixels.shape

# the frame is where red is the strongest colour, or it is next to black; the panel is teal
colour = pixels[..., :3]
frame = (colour[..., 0] > colour[..., 2] + 0.04) | (colour.max(2) < 0.075)


def first(line, start, step):
    while 0 <= start < len(line) and not line[start]:
        start += step
    return start


across = range(int(height * 0.25), int(height * 0.7), 4)
down = range(int(width * 0.4), int(width * 0.65), 4)
left = np.median([first(frame[y], width // 2, -1) for y in across]) + 1
right = np.median([first(frame[y], width // 2, 1) for y in across])
top = np.median([first(frame[:, x], height // 2, -1) for x in down]) + 1
bottom = np.median([first(frame[:, x], height // 2, 1) for x in down])

save(resize(pixels, WIDTH, round(height * WIDTH / width)), os.path.join(os.path.dirname(HERE), "static", "assets", "info-card.webp"))
print("aspect: %.4f, panel: { x: %.4f, y: %.4f, width: %.4f, height: %.4f }" % (
    height / width, left / width, top / height, (right - left) / width, (bottom - top) / height))
