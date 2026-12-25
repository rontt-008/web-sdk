"""The board: the user's driftwood frame round a deep blue panel (board-frame-source.png, 1502 x 1330; the user, 2026-12-25: "the
game is 5x4 board", then this picture of it: "replace board with this it has little less detail, should be same size"), split
in two so the symbols go between them (BoardFrame):

  static/assets/board-wood.webp   the wood, its bolts, corals and barnacles with the panel cut out, drawn over the symbols,
                                  so falling ones slip under it
  static/assets/board-panel.webp  the blue panel, drawn behind them, running on UNDER px under the wood so no gap shows; half
                                  the size (it is soft)

The picture is used as drawn: its opening has the shape of 5 x 4 square cells. What was left of its background, faint coloured specks
round the wood and brown between the pink coral's branches, is cleaned away.

Prints BOARD_FRAME, BOARD_HIDDEN and COUNTER_TAB's beam for src/game/constants.ts, in the picture's px; the game draws the picture
so much bigger that a cell comes out at SYMBOL_SIZE, 256.

Run with Blender's Python (numpy + OpenImageIO), from apps/bubble-trouble:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/board-frame.py
"""
import os

import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "static", "assets")
REELS, ROWS = 5, 4
ART = 0.94           # what the symbols fill of a cell: they stay clear of the wood, only their margins go under it
UNDER = 20           # px the panel runs on under the wood
CORNER = 290         # px from each corner that its bolt, corals and barnacles take up: the wood's own edges are measured past that
CORAL = 50           # px from the picture's left that the pink coral's branches stand free of the wood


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


def blur(a, axis, k=41):
    total = np.cumsum(np.pad(a, [(k // 2 + 1, k // 2) if i == axis else (0, 0) for i in range(a.ndim)]), axis)
    n = a.shape[axis]
    return (np.take(total, np.arange(k, n + k), axis) - np.take(total, np.arange(n), axis)) / k


px = read(os.path.join(HERE, "board-frame-source.png")).astype(np.float64)
H, W = px.shape[:2]
assert H % 2 == W % 2 == 0, "the panel is written at half the size"
rgb = px[..., :3]
# its solid parts are 99% solid, the halo of specks round it under a quarter; its outline is black all round, so its soft edge is
alpha = np.clip((px[..., 3] - 60) / (246 - 60), 0, 1)
# the brown left of its background between the pink coral's branches (its bottom left corner), nearly solid: out up to their outlines
bright = rgb.max(-1)
left_over = reach((px[..., 3] < 60) | (px[..., 3] < 251) & (bright > 40), (0, 0))
left_over[:H - CORNER] = left_over[:, CORAL:] = False
alpha = np.where(grow(left_over), np.minimum(alpha, 1 - np.clip((bright - 10) / 110, 0, 1)), alpha)
solid = reach(alpha > 0.5, (H // 2, W // 2))
alpha[~grow(solid, 3)] = 0
inside = ~grow(alpha < 0.5, 3)
alpha[inside] = 1
rim = ~inside & (alpha < 0.98)
rgb[rim] = np.minimum(rgb[rim], 14)

# the panel: its blue, out from its middle, and its light running on under the wood
core = reach((rgb[..., 2] > 70) & (rgb[..., 2] > rgb[..., 0] + 50), (H // 2, W // 2))
soft, weight = np.where(core[..., None], rgb, 0), core.astype(np.float64)
for _ in range(3):
    soft, weight = (blur(blur(a, 0), 1) for a in (soft, weight))
light = np.where(core[..., None], rgb, soft / np.maximum(weight, 1e-6)[..., None])
# how much of it is in each px of its soft edge with the outline
edge = grow(core, 3) & ~core
much = np.where(core, 1, np.where(edge & (rgb[..., 0] < 40), np.clip((rgb[..., 2] - 12) / (light[..., 2] - 12), 0, 1), 0))
wood = np.dstack([np.where((edge & (much > 0))[..., None], 8, rgb), alpha * (1 - much) * 255])
write("board-wood.webp", wood, 93)
panel = np.dstack([light, grow(core, UNDER) * 255.0])
write("board-panel.webp", panel.reshape(H // 2, 2, W // 2, 2, 4).mean((1, 3)), 95)

# the opening, and the cells in it: as big as fit it
mid = slice(H // 2 - 200, H // 2 + 200), slice(W // 2 - 300, W // 2 + 300)
left, right = np.argmax(core[mid[0]], 1).max(), W - np.argmax(core[mid[0], ::-1], 1).max()
top, bottom = np.argmax(core[:, mid[1]], 0).max(), H - np.argmax(core[::-1, mid[1]], 0).max()
cell = min((bottom - top) / (ROWS - 1 + ART), (right - left) / (REELS - 1 + ART))
grid = (left + right - REELS * cell) / 2, (top + bottom - ROWS * cell) / 2
print("opening %d..%d x %d..%d: %.1f px of its width and %.1f of its height over" % (
    left, right, top, bottom, right - left - cell * (REELS - 1 + ART), bottom - top - cell * (ROWS - 1 + ART)))

# the box the wood fills, without what stands out at its corners, and how far that reaches past it
seen = wood[..., 3] > 128
span = lambda m, axis: (int(np.nonzero(m.any(axis))[0].min()), int(np.nonzero(m.any(axis))[0].max()) + 1)
x0, x1 = span(seen[CORNER:H - CORNER], 0)
y0, y1 = span(seen[:, CORNER:W - CORNER], 1)
all_x, all_y = span(seen, 0), span(seen, 1)
print("BOARD_FRAME = { picture: { width: %d, height: %d }, box: { x: %d, y: %d, width: %d, height: %d }, grid: { x: %.1f, y: %.1f, cell: %.1f } }"
      % (W, H, x0, y0, x1 - x0, y1 - y0, *grid, cell))
print("past the wood: top %d, bottom %d, left %d, right %d; the top beam's middle: %.0f" % (
    y0 - all_y[0], all_y[1] - y1, x0 - all_x[0], all_x[1] - x1, (y0 + top) / 2))
# where the symbols may still show past the cells (BOARD_REACH): the wood's outer edge where it is thinnest
across = seen[:, round(grid[0]):round(grid[0] + REELS * cell)]
print("the wood covers at least %.1f px over the cells and %.1f under them" % (
    grid[1] - across[:H // 2].argmax(0).max(), H - across[::-1][:H // 2].argmax(0).max() - grid[1] - ROWS * cell))
