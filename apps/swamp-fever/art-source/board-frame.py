"""The board: the user's wooden frame round a dark teal panel (board-frame-source.png, 1792 x 1792; the user, 2026-12-22:
"heres the board"), split in two so the symbols go between them (BoardFrame):

  static/assets/board-wood.webp   the wood and its moss with the panel cut out, drawn over the symbols, so falling ones
                                  slip under it
  static/assets/board-panel.webp  the teal panel, drawn behind them, running on UNDER px under the wood so no gap shows;
                                  half the size (it is soft)

The 5 x 5 cells (the user, 2026-12-22: "rework the game so the board is 5x5 and fits the symbols perfect") are as big as
fit the opening where the waving wood leaves it narrowest: the symbols (ART of a cell) stay clear of the wood, only the
margins round them go under it. Prints BOARD_FRAME for src/game/constants.ts, in
the picture's px; the game draws the picture so much bigger that a cell comes out at SYMBOL_SIZE, 256.

Run with Blender's Python (numpy + OpenImageIO), from apps/swamp-fever:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/board-frame.py
"""
import os

import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "static", "assets")
CELLS = 5
ART = 0.926          # what the letters fill of a cell: 247 px of their 256, drawn at constants' SYMBOL_PICTURE
UNDER = 20           # px the panel runs on under the wood
OUTLINE = np.array([10.0, 11, 8])      # the wood's dark outline, which the panel's edge blends into


def read(path):
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    inp = oiio.ImageInput.open(path, config)
    a = np.asarray(inp.read_image(oiio.UINT8))
    inp.close()
    return a


def write(name, a, quality):
    a = np.ascontiguousarray(np.round(np.clip(a, 0, 255)), np.uint8)
    spec = oiio.ImageSpec(a.shape[1], a.shape[0], 4, oiio.UINT8)
    spec.attribute("compression", "webp:%d" % quality)
    spec.attribute("oiio:UnassociatedAlpha", 1)
    path = os.path.join(OUT, name)
    out = oiio.ImageOutput.create(path)
    assert out.open(path, spec) and out.write_image(a) and out.close(), oiio.geterror()
    print("WROTE", name, a.shape[1], "x", a.shape[0], os.path.getsize(path) // 1024, "kB")


def grow(m, steps=1):
    for _ in range(steps):
        n = m.copy()
        n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]
        m = n
    return m


def reach(ok, start):
    """The part of `ok` that hangs together with `start` (a point): sweeps along the rows and columns until nothing grows."""
    seen = np.zeros_like(ok)
    seen[start] = True
    while True:
        before = seen.sum()
        for m, o in ((seen, ok), (seen.T, ok.T)):          # each run of ok px that holds a seen one is seen
            runs = np.cumsum(np.diff(o, axis=1, prepend=False) & o, axis=1) + np.arange(o.shape[0])[:, None] * o.shape[1]
            hit = np.zeros(o.size + o.shape[1] + 1, bool)
            hit[runs[m]] = True
            m |= hit[runs] & o
        if seen.sum() == before:
            return seen


px = read(os.path.join(HERE, "board-frame-source.png")).astype(np.float64)
H, W = px.shape[:2]
rgb, alpha = px[..., :3], px[..., 3]
alpha[alpha < 24] = 0                                      # faint specks round it
alpha[alpha > 244] = 255                                   # (its wood is 99% solid)

# the panel: its teal, out from its middle; and how much of it is in each px of its soft edge with the outline
teal = np.median(rgb[H // 2 - 200:H // 2 + 200, W // 2 - 200:W // 2 + 200], (0, 1))
core = reach(np.abs(rgb - teal).max(-1) < 16, (H // 2, W // 2))
edge = grow(core, 4) & ~core
much = np.clip(((rgb - OUTLINE) @ (teal - OUTLINE)) / ((teal - OUTLINE) @ (teal - OUTLINE)), 0, 1)
much[rgb[..., 0] > 30] = 0                                 # (wood or moss, not the outline)
much = np.where(core, 1, np.where(edge, much, 0))

wood = px.copy()
wood[..., 3] = alpha * (1 - much)
wood[..., :3] = np.where(edge[..., None] & (much > 0)[..., None], OUTLINE, rgb)
write("board-wood.webp", wood, 92)

# the panel, its colour running on under the wood
soft, weight = np.where(core[..., None], rgb, 0), core.astype(np.float64)


def blur(a, axis, k=41):
    total = np.cumsum(np.pad(a, [(k // 2 + 1, k // 2) if i == axis else (0, 0) for i in range(a.ndim)]), axis)
    n = a.shape[axis]
    return (np.take(total, np.arange(k, n + k), axis) - np.take(total, np.arange(n), axis)) / k


for _ in range(3):                                         # (a wide blur of the teal alone)
    soft, weight = (blur(blur(a, 0), 1) for a in (soft, weight))
panel = np.dstack([np.where(core[..., None], rgb, soft / np.maximum(weight, 1e-6)[..., None]), grow(core, UNDER) * 255.0])
panel = panel.reshape(H // 2, 2, W // 2, 2, 4)
write("board-panel.webp", panel.mean((1, 3)), 90)

# the opening where it is narrowest (its rounded corners aside), and the cells in it
ys, xs = np.nonzero(alpha > 128)
solid = [int(xs.min()), int(ys.min()), int(np.ptp(xs)) + 1, int(np.ptp(ys)) + 1]
mid = slice(300, 1500)
left, right = np.argmax(core[mid], 1).max(), W - np.argmax(core[mid, ::-1], 1).max()
top, bottom = np.argmax(core[:, mid], 0).max(), H - np.argmax(core[::-1, mid], 0).max()
cell = int(min(right - left, bottom - top) / (CELLS - 1 + ART))
grid = [round((left + right - CELLS * cell) / 2), round((top + bottom - CELLS * cell) / 2)]
print("opening %d..%d x %d..%d" % (left, right, top, bottom))
print("BOARD_FRAME = { picture: { width: %d, height: %d }, box: { x: %d, y: %d, width: %d, height: %d }, grid: { x: %d, y: %d, cell: %d } }"
      % (W, H, *solid, *grid, cell))
