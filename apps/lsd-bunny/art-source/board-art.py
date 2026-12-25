"""The board's art from the user's pictures, for BoardFrame.svelte and Symbol.svelte:

  art-source/grid.png     a cloud frame round a lavender swirl panel, transparent outside
  art-source/symbols.png  the symbols on a transparent sheet, two rows of five:
                            A K Q J 10
                            FS (the old one: fs-spine.py makes the scatter), bag, syringe, mushroom, blotter
  art-source/wild.png     the wild (the bunny) on its own, transparent round it
  art-source/carrot.png   the EAT ME carrot, on its own too

and writes

  static/assets/grid.webp              the frame as it is (under the reels)
  static/assets/grid-front.webp        only its clouds, the panel cut out (over the reels: the symbols
                                       tuck under the clouds' corners and the swirls at its sides)
  static/assets/grid-shadow.webp       the soft shadow the frame casts on the room behind it (`SHADOW`), a
                                       `SHADOW_SHRINK`th of its size and `SHADOW_PAD` px wider all round
                                       (GRID_ART.shadow in constants.ts)
  static/assets/grid-clear-<name>.webp what covers a swirl on its clouds where the game writes (`SWIRLS`): the
                                       cloud's own crayon stripes drawn on through it (GRID_ART.clear in
                                       constants.ts: where each goes)
  static/assets/symbols/<name>.webp    each symbol cut out, cropped to what is drawn; the wild and the
                                       carrot cropped and scaled to the sheet's symbols' size (their
                                       longest side)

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
from PIL import Image, ImageDraw, ImageFilter

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GRID_SRC = os.path.join(APP, "art-source", "grid.png")
SYMBOLS_SRC = os.path.join(APP, "art-source", "symbols.png")
WILD_SRC = os.path.join(APP, "art-source", "wild.png")
CARROT_SRC = os.path.join(APP, "art-source", "carrot.png")
GRID_OUT = os.path.join(APP, "static", "assets", "grid.webp")
GRID_FRONT_OUT = os.path.join(APP, "static", "assets", "grid-front.webp")
GRID_SHADOW_OUT = os.path.join(APP, "static", "assets", "grid-shadow.webp")
SYMBOLS_DIR = os.path.join(APP, "static", "assets", "symbols")

# the sheet's symbols, row by row, left to right (the names of their files)
SYMBOL_NAMES = [
    ["a", "k", "q", "j", "10"],
    ["fs", "bag", "syringe", "mushroom", "blotter"],
]
SPECK = 4  # alpha this low or lower is leftover haze round the cut-outs: cleared
SOLID = 64  # alpha over this is a symbol's solid part, what the cuts go round
MADE_ELSEWHERE = {"fs"}  # on the sheet, but its picture in the game is another script's (fs-spine.py): left alone
PAD = 2  # px of transparency kept round each cut, so its edge pixels filter cleanly
QUALITY = 92
EDGE_PERCENTILE = 50  # the cells' sides: where the panel's edge is along them, this often or more
PANEL_LIGHT = 130  # the panel is the light area round the picture's middle, inside the dark outline
# the frame's shadow: a tight one where it meets the room and a wide soft one below it (px of grid.png: how far right
# and down, how soft; and how dark)
SHADOW = [(5, 14, 11, 0.7), (16, 48, 40, 0.8)]
SHADOW_COLOR = (13, 4, 23)
SHADOW_PAD = 171
SHADOW_SHRINK = 3
# the swirls in the way of what is written on the clouds (the multiplier on the top right one, the free spins' count on
# the hill in the middle; all px of grid.png): the way the crayon runs there (degrees, up to the right), a clean piece
# of the cloud (x, y, width, height: its grain goes on what is filled in), the swirl's `line` (points along its middle, and
# half its width there) and the `tip` of it that stays, so the outline it grows out of ends in a point as the others do
SWIRLS = {
    "corner": {
        "way": 32,
        "clean": (1206, 48, 96, 60),
        "line": [(1326, 188, 1), (1318, 184, 6), (1308, 177, 7), (1297, 164, 7), (1291, 150, 7), (1291, 138, 7),
                 (1295, 126, 7), (1303, 115, 7), (1314, 107, 7), (1328, 102, 7), (1345, 101, 7), (1360, 105, 7),
                 (1371, 113, 7), (1374, 123, 7), (1371, 135, 7), (1362, 145, 7), (1350, 148.5, 7), (1340, 146, 7),
                 (1336, 139, 6), (1339, 133, 5), (1344, 131, 3)],
        "tip": [(1332, 187, 5.5), (1318, 182.5, 4), (1307, 175.5, 2), (1300, 168, 0.3)],
    },
    "hill": {
        "way": 24,
        "clean": (640, 24, 120, 13),
        "line": [(606, 97, 1), (622, 89, 6), (642, 75, 11), (662, 64, 16), (682, 59, 17), (702, 53, 14), (722, 47, 11),
                 (745, 45, 10), (765, 47, 11), (779, 55, 12), (785, 67, 13), (781, 80, 11), (770, 90, 9), (755, 95, 8),
                 (741, 91, 8), (734, 82, 8), (738, 73, 8), (748, 70, 7), (755, 74, 5)],
        "tip": [],
    },
}
CLOUD_LIGHT = 165  # a cloud's white is lighter than this, its outlines and swirls darker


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
            if name in MADE_ELSEWHERE:
                continue
            save(out, os.path.join(SYMBOLS_DIR, name + ".webp"))
            print("%-9s %4d x %4d  (sheet x %d-%d, y %d-%d)" % (name, out.shape[1], out.shape[0], x0 + left, x0 + right, y0 + top, y0 + bottom))
            sizes.append(max(out.shape[:2]))
    return max(sizes)


def alone(source, name, size):
    """a symbol on a picture of its own: cropped to what is drawn, its longest side `size` (the sheet's symbols')"""
    pixels = load(source)
    pixels[pixels[..., 3] <= SPECK] = 0
    ys, xs = np.where(pixels[..., 3] > 0)
    part = Image.fromarray(pixels[ys.min():ys.max() + 1, xs.min():xs.max() + 1], "RGBA")
    scale = (size - 2 * PAD) / max(part.size)
    part = part.resize((round(part.width * scale), round(part.height * scale)), Image.LANCZOS)
    out = np.zeros((part.height + 2 * PAD, part.width + 2 * PAD, 4), np.uint8)
    out[PAD:PAD + part.height, PAD:PAD + part.width] = np.asarray(part)
    save(out, os.path.join(SYMBOLS_DIR, name + ".webp"))
    print("%-9s %4d x %4d  (%s scaled %.3f)" % (name, out.shape[1], out.shape[0], os.path.basename(source), scale))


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


def shadow():
    shape = Image.open(GRID_SRC).convert("RGBA").getchannel("A")
    size = tuple(v + 2 * SHADOW_PAD for v in shape.size)
    light = 1.0
    for x, y, soft, dark in SHADOW:
        layer = Image.new("L", size)
        layer.paste(shape, (SHADOW_PAD + x, SHADOW_PAD + y))
        light = light * (1 - dark * np.asarray(layer.filter(ImageFilter.GaussianBlur(soft)), float) / 255)
    alpha = Image.fromarray(np.round(255 * (1 - light)).astype(np.uint8), "L")
    alpha = alpha.resize([round(v / SHADOW_SHRINK) for v in size], Image.BOX)
    out = Image.new("RGBA", alpha.size, SHADOW_COLOR)
    out.putalpha(alpha)
    save(np.asarray(out), GRID_SHADOW_OUT)
    print("grid-shadow.webp %d x %d, %d KB" % (*out.size, os.path.getsize(GRID_SHADOW_OUT) // 1024))
    print("GRID_ART shadow: { pad: %d, shrink: %d }" % (SHADOW_PAD, SHADOW_SHRINK))


def stroke(line, size):
    """how much of each pixel a line covers (0 to 1), its points' third number half its width there"""
    k = 4
    mask = Image.new("L", (size[0] * k, size[1] * k))
    draw = ImageDraw.Draw(mask)
    for a, b in zip(line, line[1:]):
        for t in np.linspace(0, 1, 24):
            x, y, r = (np.array(a) * (1 - t) + np.array(b) * t) * k
            draw.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return np.asarray(mask.resize(size, Image.BOX), float) / 255


def clear():
    """what covers each of the SWIRLS: every pixel of it is a mix of the cloud's white on both its sides along the way the
    crayon runs (the nearer side counts for more), and the crayon's grain on it"""
    grid = load(GRID_SRC)
    H, W = grid.shape[:2]
    rgb = grid[..., :3].astype(float)
    white = (rgb @ [0.3, 0.5, 0.2] > CLOUD_LIGHT) & (grid[..., 3] > 250)
    grain = rgb - np.asarray(Image.fromarray(grid[..., :3], "RGB").filter(ImageFilter.GaussianBlur(2.2)), float)
    for name, swirl in SWIRLS.items():
        mask = stroke(swirl["line"], (W, H))
        if swirl["tip"]:
            mask *= 1 - stroke(swirl["tip"], (W, H))
        ys, xs = np.where(mask > 0.02)
        free = (mask <= 0.02) & white
        # (a pixel right beside an outline has some of its dark in it)
        for shift in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            free &= np.roll(white, shift, (0, 1))
        ux, uy = np.cos(np.radians(swirl["way"])), -np.sin(np.radians(swirl["way"]))
        total, weight = np.zeros((len(xs), 3)), np.zeros(len(xs))
        for side in (1, -1):
            # five lines beside one another, so no single one shows
            for off in (-2, -1, 0, 1, 2):
                looking = np.ones(len(xs), bool)
                for d in range(1, 170):
                    x = np.clip(np.round(xs + side * ux * d - uy * off).astype(int), 0, W - 1)
                    y = np.clip(np.round(ys + side * uy * d + ux * off).astype(int), 0, H - 1)
                    out = looking & (mask[y, x] <= 0.02)
                    found = out & free[y, x]
                    w = found / d**1.3
                    total += w[:, None] * rgb[y, x]
                    weight += w
                    # past the swirl but not on the cloud: nothing on that side
                    looking &= ~out | (~free[y, x] & (d < 6))
        assert (weight > 0).all(), "%s: %d px with no cloud on either side" % (name, (weight == 0).sum())
        px, py, pw, ph = swirl["clean"]
        mirrored = lambda v, n: np.abs(v % (2 * n - 2) - (n - 1))
        fill = total / weight[:, None] + 0.8 * grain[py + mirrored(ys, ph), px + mirrored(xs, pw)]

        soft = Image.fromarray(np.round(255 * mask).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(1.2))
        alpha = np.clip(1.6 * np.asarray(soft, float), 0, 255)
        patch = np.zeros((H, W, 4), np.uint8)
        patch[ys, xs, :3] = np.clip(fill, 0, 255)
        patch[ys, xs, 3] = alpha[ys, xs]
        top, left, bottom, right = ys.min() - PAD, xs.min() - PAD, ys.max() + 1 + PAD, xs.max() + 1 + PAD
        path = os.path.join(APP, "static", "assets", "grid-clear-%s.webp" % name)
        save(patch[top:bottom, left:right], path)
        print("GRID_ART clear %s: { x: %d, y: %d } (%d x %d, %d KB)" % (name, left, top, right - left, bottom - top, os.path.getsize(path) // 1024))


if __name__ == "__main__":
    longest = cut_symbols()
    alone(WILD_SRC, "wild", longest)
    alone(CARROT_SRC, "carrot", longest)
    frame()
    shadow()
    clear()
