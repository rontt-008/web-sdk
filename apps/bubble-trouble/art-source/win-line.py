"""A line win's line (WinLineStroke): the user's cyan line in gentle waves (2026-12-26: "add this as the win line make it little thicker").

  win-line-source.png (this folder: as it came, 2171 x 724, real alpha)  ->  what this prints, for WIN_LINE.stroke (constants.ts)

It is one line as thick everywhere, cyan with a navy edge, round at its ends: so the game draws it itself from what is measured here, as sharp
on every screen and as thick as it should be. The waves: where the line's middle is at each of its crests and hollows; it goes from one to the
next as a cosine does (how far that is from the picture is printed too).

(The lines before it: win-line-plain-source.png, the user's straight cyan one, and win-line-waves-source.png, their row of five big waves.)

Run from apps/bubble-trouble:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/win-line.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from enlarge import load  # noqa: E402

source = np.asarray(load(os.path.join(HERE, "win-line-source.png")), float)
alpha = source[..., 3]
across = np.nonzero(alpha.max(0) > 0.5)[0]
left, right = across[0], across[-1] + 1
down = np.arange(source.shape[0]) + 0.5
thick = alpha[:, left:right].sum(0)
middle = (alpha[:, left:right] * down[:, None]).sum(0) / thick
body = slice(40, right - left - 40)
smooth = np.convolve(np.pad(middle, 20, mode="edge"), np.ones(41) / 41, "valid")

# the colours: the middle's, and the darkest of what isn't see-through at all
solid = source[(alpha > 0.97)][:, :3]
light = np.median(source[np.round(smooth[body]).astype(int), np.arange(left, right)[body], :3], 0)
dark = np.median(solid[np.argsort(solid.sum(1))[:len(solid) // 8]], 0)
share = np.clip((source[..., 1] - dark[1]) / (light[1] - dark[1]), 0, 1) * alpha
inside = share[:, left:right].sum(0)
slope = np.sqrt(1 + np.gradient(smooth) ** 2)
print("length: %d, thick: %.1f, of that cyan: %.2f" % (right - left, np.median((thick / slope)[body]), np.median((inside / thick)[body])))
print("cyan: 0x%02x%02x%02x, navy: 0x%02x%02x%02x" % tuple(int(round(c * 255)) for c in (*light, *dark)))

turns = [0]
for i in range(60, len(smooth) - 60):
    around = smooth[i - 60:i + 61]
    if smooth[i] in (around.min(), around.max()) and i - turns[-1] > 60:
        turns.append(i)
turns.append(len(smooth) - 1)
base = smooth[0]
wave = [(int(i), round(float(smooth[i] - base), 1)) for i in turns]
print("wave: [%s]" % ", ".join("[%d, %s]" % (x, ("%.1f" % y).rstrip("0").rstrip(".").replace("-0", "0") if abs(y) < 0.05 else "%.1f" % y) for x, y in wave))
drawn = np.zeros(len(smooth))
for (x0, y0), (x1, y1) in zip(wave, wave[1:]):
    t = (np.arange(x0, x1 + 1) - x0) / (x1 - x0)
    drawn[x0:x1 + 1] = y0 + (y1 - y0) * (1 - np.cos(np.pi * t)) / 2
print("at most %.1f px from the picture's, %.1f on average" % (np.abs(drawn - (smooth - base)).max(), np.abs(drawn - (smooth - base)).mean()))
