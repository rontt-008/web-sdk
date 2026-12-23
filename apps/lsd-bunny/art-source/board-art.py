"""The board's art from the user's two pictures, for BoardFrame.svelte and Symbol.svelte:

  art-source/grid.png     a cloud frame round a lavender swirl panel, transparent outside
  art-source/symbols.png  the symbols on a transparent sheet, two rows of five:
                            A K Q J 10
                            FS (scatter), bag, syringe, mushroom, blotter
  art-source/wild.png     the wild (the bunny) on its own, transparent round it

and writes

  static/assets/grid.webp              the frame as it is (under the reels)
  static/assets/grid-front.webp        only its clouds, the panel cut out (over the reels: the symbols
                                       tuck under the clouds' corners and the swirls at its sides)
  static/assets/symbols/<name>.webp    each symbol cut out, cropped to what is drawn; the wild cropped
                                       and scaled to the sheet's symbols' size (their longest side)

It prints where the reels go in the frame's picture (GRID_ART.cells in constants.ts): the panel's inside,
out to where its edge usually is (each side at the `EDGE_PERCENTILE` of the panel's edge along it, so
the rounded corners and the swirls are left to cover the reels' edges); and the panel's bounding box
(GRID_ART.panel: where the reels can be seen at all, the mask).

The symbols are cut apart where their solid parts (alpha over `SOLID`) leave a gap: rows across the whole
sheet, then each row at the middle of the gaps between its five symbols (their soft glows can touch).

Run with any Python with numpy and Pillow (e.g. math-sdk's env), from the app's folder:
  python -I art-source/board-art.py
"""
import os

import numpy as np
from PIL import Image, ImageDraw

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GRID_SRC = os.path.join(APP, "art-source", "grid.png")
SYMBOLS_SRC = os.path.join(APP, "art-source", "symbols.png")
WILD_SRC = os.path.join(APP, "art-source", "wild.png")
GRID_OUT = os.path.join(APP, "static", "assets", "grid.webp")
GRID_FRONT_OUT = os.path.join(APP, "static", "assets", "grid-front.webp")
SYMBOLS_DIR = os.path.join(APP, "static", "assets", "symbols")

# the sheet's symbols, row by row, left to right (the names of their files)
SYMBOL_NAMES = [
    ["a", "k", "q", "j", "10"],
    ["fs", "bag", "syringe", "mushroom", "blotter"],
]
SPECK = 4  # alpha this low or lower is leftover haze round the cut-outs: cleared
SOLID = 64  # alpha over this is a symbol's solid part, what the cuts go round
PAD = 2  # px of transparency kept round each cut, so its edge pixels filter cleanly
QUALITY = 92
EDGE_PERCENTILE = 50  # the cells' sides: where the panel's edge is along them, this often or more
PANEL_LIGHT = 130  # the panel is the light area round the picture's middle, inside the dark outline


def load(path):
    return np.asarray(Image.open(path).convert("RGBA")).copy()


def save(pixels, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(pixels, "RGBA").save(path, "WEBP", quality=QUALITY, alpha_quality=100, method=6)


def runs(mask):
    """the (first, last) index of each run of True"""
    edges = np.diff(np.concatenate([[0], mask.astype(np.int8), [0]]))
    return list(zip(np.where(edges == 1)[0], np.where(edges == -1)[0] - 1))


def five_runs(solid, count):
    """the column runs of a row's symbols: specks merged into their nearest neighbour till `count` are left"""
    found = runs(solid.any(0))
    while len(found) > count:
        i = min(range(len(found)), key=lambda k: found[k][1] - found[k][0])
        j = i - 1 if i == len(found) - 1 or (i > 0 and found[i][0] - found[i - 1][1] < found[i + 1][0] - found[i][1]) else i + 1
        a, b = sorted([i, j])
        found[a:b + 1] = [(found[a][0], found[b][1])]
    return found


def cut_symbols():
    """cuts the sheet's symbols; returns the longest side of any of them"""
    sizes = []
    sheet = load(SYMBOLS_SRC)
    sheet[sheet[..., 3] <= SPECK] = 0
    solid = sheet[..., 3] > SOLID
    rows = [r for r in runs(solid.any(1)) if r[1] - r[0] > 40]
    assert len(rows) == len(SYMBOL_NAMES), "expected %d rows of symbols, found %s" % (len(SYMBOL_NAMES), rows)
    # rows cut at the middle of the gaps between them, the first and last out to the sheet's edges
    row_cuts = [0] + [(rows[i][1] + rows[i + 1][0]) // 2 for i in range(len(rows) - 1)] + [sheet.shape[0]]
    for r, names in enumerate(SYMBOL_NAMES):
        y0, y1 = row_cuts[r], row_cuts[r + 1]
        cols = five_runs(solid[y0:y1], len(names))
        col_cuts = [0] + [(cols[i][1] + cols[i + 1][0] + 1) // 2 for i in range(len(cols) - 1)] + [sheet.shape[1]]
        for c, name in enumerate(names):
            x0, x1 = col_cuts[c], col_cuts[c + 1]
            part = sheet[y0:y1, x0:x1]
            ys, xs = np.where(part[..., 3] > 0)
            top, left = max(ys.min() - PAD, 0), max(xs.min() - PAD, 0)
            bottom, right = min(ys.max() + 1 + PAD, part.shape[0]), min(xs.max() + 1 + PAD, part.shape[1])
            out = np.zeros((bottom - top + 2 * PAD, right - left + 2 * PAD, 4), np.uint8)
            out[PAD:PAD + bottom - top, PAD:PAD + right - left] = part[top:bottom, left:right]
            save(out, os.path.join(SYMBOLS_DIR, name + ".webp"))
            print("%-9s %4d x %4d  (sheet x %d-%d, y %d-%d)" % (name, out.shape[1], out.shape[0], x0 + left, x0 + right, y0 + top, y0 + bottom))
            sizes.append(max(out.shape[:2]))
    return max(sizes)


def wild(size):
    """the wild on its own picture: cropped to what is drawn, its longest side `size` (the sheet's symbols')"""
    pixels = load(WILD_SRC)
    pixels[pixels[..., 3] <= SPECK] = 0
    ys, xs = np.where(pixels[..., 3] > 0)
    part = Image.fromarray(pixels[ys.min():ys.max() + 1, xs.min():xs.max() + 1], "RGBA")
    scale = (size - 2 * PAD) / max(part.size)
    part = part.resize((round(part.width * scale), round(part.height * scale)), Image.LANCZOS)
    out = np.zeros((part.height + 2 * PAD, part.width + 2 * PAD, 4), np.uint8)
    out[PAD:PAD + part.height, PAD:PAD + part.width] = np.asarray(part)
    save(out, os.path.join(SYMBOLS_DIR, "wild.webp"))
    print("%-9s %4d x %4d  (wild.png scaled %.3f)" % ("wild", out.shape[1], out.shape[0], scale))


def frame():
    grid = load(GRID_SRC)
    save(grid, GRID_OUT)
    H, W = grid.shape[:2]
    lum = grid[..., 0] * 0.3 + grid[..., 1] * 0.5 + grid[..., 2] * 0.2
    light = Image.fromarray(((lum > PANEL_LIGHT) & (grid[..., 3] > 200)).astype(np.uint8) * 255, "L").copy()
    ImageDraw.floodfill(light, (W // 2, H // 2), 128, thresh=0)
    panel = np.asarray(light) == 128
    # the panel's darker swirl lines are holes in it: everything not reached from outside is panel
    outside = Image.fromarray((~panel).astype(np.uint8) * 255, "L").copy()
    ImageDraw.floodfill(outside, (0, 0), 128, thresh=0)
    panel = np.asarray(outside) != 128

    front = grid.copy()
    front[panel] = 0
    save(front, GRID_FRONT_OUT)

    ys, xs = np.where(panel)
    rows = range(ys.min(), ys.max() + 1)
    cols = range(xs.min(), xs.max() + 1)
    lefts = [np.where(panel[y])[0].min() for y in rows]
    rights = [np.where(panel[y])[0].max() + 1 for y in rows]
    tops = [np.where(panel[:, x])[0].min() for x in cols]
    bottoms = [np.where(panel[:, x])[0].max() + 1 for x in cols]
    q = EDGE_PERCENTILE
    x0, x1 = round(np.percentile(lefts, q)), round(np.percentile(rights, 100 - q))
    y0, y1 = round(np.percentile(tops, q)), round(np.percentile(bottoms, 100 - q))
    print("grid.webp %d x %d, %d KB; grid-front.webp %d KB" % (W, H, os.path.getsize(GRID_OUT) // 1024, os.path.getsize(GRID_FRONT_OUT) // 1024))
    print("GRID_ART cells: { x: %d, y: %d, width: %d, height: %d } (reels %.1f px wide)" % (x0, y0, x1 - x0, y1 - y0, (x1 - x0) / 6))
    print("GRID_ART panel: { x: %d, y: %d, width: %d, height: %d }" % (xs.min(), ys.min(), xs.max() + 1 - xs.min(), ys.max() + 1 - ys.min()))


wild(cut_symbols())
frame()
