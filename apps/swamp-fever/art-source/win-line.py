"""A line win's line (WinLineStroke): the user's (2026-12-23: "use this as the line for the game"), white with gold edges and
a soft gold light round it, straight, with round ends.

  win-line-source.png (this folder: as it came, 2172 x 724, real alpha)  ->  static/assets/win-line.webp

The game bends it through a win's symbols and stretches it as long as that is: its ends stay as they are, only what is
between them, the same all along, stretches. So of that MIDDLE px are kept (the middle one of each row's colours along
it), between its two ends, END px each from where their light starts.

Run from apps/swamp-fever (a second), then copy what it prints to WIN_LINE.picture (constants.ts):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/win-line.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from enlarge import load, save  # noqa: E402

LEFT, RIGHT = 26, 2146      # in the source's px: where its light starts and ends, and the rows it is in, its middle theirs
TOP, BOTTOM = 319, 404
END, MIDDLE = 84, 8

pixels = load(os.path.join(HERE, "win-line-source.png"))
outside = pixels[..., 3].copy()
outside[TOP:BOTTOM, LEFT:RIGHT] = 0
assert outside.max() < 0.01, "it reaches further"
line = pixels[TOP:BOTTOM, LEFT:RIGHT]
between = np.median(line[:, END:-END], axis=1)[:, None].repeat(MIDDLE, axis=1)
save(np.concatenate([line[:, :END], between, line[:, -END:]], axis=1),
     os.path.join(os.path.dirname(HERE), "static", "assets", "win-line.webp"))

start = np.nonzero(line[line.shape[0] // 2, :, 3] > 0.5)[0][0]
print("width: %d, height: %d, end: %d, light: %d (before the line itself starts)" % (
    2 * END + MIDDLE, BOTTOM - TOP, END, start))
