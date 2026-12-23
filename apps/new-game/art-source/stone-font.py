"""The game's lettering, the user's stone font (2026-12-16: "this is the font of the game"): a picture of glyphs, cut
apart here into one sheet for the game (StoneText draws words with it). Adapted from Snow Blind's ice-font.py.

  stone-font-source.png (this folder: the chat copy, 2158 x 729, real alpha)
      A B C D E F G H I J K L M
      N O P Q R S T U V W X Y Z
      0 1 2 3 4 5 6 7 8 9 ! ? . , % x  (the last a multiplication sign)

  static/assets/stone-font.webp + .json   the glyphs, at the letters' px, as a sheet (TexturePacker's hash format:
                                          frames stoneFont/<glyph>)
  src/game/stoneFont.ts                   each glyph's size and place on the line, and the spacing (GENERATED)

Cutting: the glyphs' dark outlines touch their neighbours', so they can't be cut at empty columns. Each glyph's inside
is light (mauve grey stone) and the outlines dark, so the insides are found first (alpha >= 128 and the brightest
channel >= BODY), each row's insides grouped into its glyphs left to right (a dot under its bar or hook, as in ! and
?, joins the glyph above it; so does a bit of an inside split off by one of the stone's cracks), and every other pixel
of the picture goes to the glyph whose inside is nearest (spreading out from the insides a pixel at a time, through
the picture's pixels only), so where two outlines run into each other they're shared out down the middle. The
picture's faint haze (alpha SPECK or less) is cleared and its insides, stored a touch see-through, made solid
(OPAQUE).

Measuring: in each row the glyphs stand on one line. Its baseline is the median bottom of the row's letters or digits
(their outlines', not the comma's or Q's tail) and its cap height their median height; a glyph's size and place are
kept in units of its row's cap height (`em`: 1 = a capital's height, outline and all), so the rows, drawn a touch
apart in size, come out the same size. The spacing is the median gap between neighbours' boxes (negative: their
outlines overlap), in em, as is the space's width (SPACE).

Run from apps/new-game (~15 s):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/stone-font.py
"""
import os, json
import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
SOURCE = os.path.join(HERE, "stone-font-source.png")
OUT = os.path.join(APP, "static", "assets")
NAME = "stone-font"
TS = os.path.join(APP, "src", "game", "stoneFont.ts")
ROWS = ["ABCDEFGHIJKLM", "NOPQRSTUVWXYZ", "0123456789!?.,%\u00d7"]   # (the last: the multiplication sign)
NOT_ON_THE_LINE = set("Q,.!?%\u00d7")   # left out of a row's baseline and cap height (tails, small or raised glyphs)
SPECK = 8
OPAQUE = 240
BODY = 0.42                         # the brightest channel of a glyph's inside, at least (outlines are ~0.15)
SEED = 150                          # px: smaller bright bits are left to the nearest glyph
PAD = 3                             # px of clear edge round each glyph in the sheet (bilinear and the mip levels)
SPACE = 0.32                        # the space's width, em
PAGE_W = 2048
QUALITY = 92
NEIGHBOURS = ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1))


def load(path):
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    buf = oiio.ImageBuf(path, 0, 0, config)
    return buf.get_pixels(oiio.UINT8)


def shift(a, dy, dx):
    """Each pixel's neighbour dy down and dx right (zeros where that is off the edge)."""
    out = np.zeros_like(a)
    ys = slice(max(dy, 0), a.shape[0] + min(dy, 0))
    yd = slice(max(-dy, 0), a.shape[0] + min(-dy, 0))
    xs = slice(max(dx, 0), a.shape[1] + min(dx, 0))
    xd = slice(max(-dx, 0), a.shape[1] + min(-dx, 0))
    out[yd, xd] = a[ys, xs]
    return out


def label(mask):
    """Connected parts of a mask (4-neighbours): an int map, 0 off the mask, each part one number."""
    h, w = mask.shape
    lab = np.where(mask, np.arange(1, h * w + 1).reshape(h, w), 0)
    big = h * w + 1
    while True:
        l = np.where(mask, lab, big)
        m = l.copy()
        m[1:] = np.minimum(m[1:], l[:-1])
        m[:-1] = np.minimum(m[:-1], l[1:])
        m[:, 1:] = np.minimum(m[:, 1:], l[:, :-1])
        m[:, :-1] = np.minimum(m[:, :-1], l[:, 1:])
        m = np.where(mask, m, 0)
        flat = m.ravel()
        m = np.where(mask, flat[np.maximum(m, 1) - 1], 0)               # jump to the label's own label
        if np.array_equal(m, lab):
            return lab
        lab = m


def spread(seeds, within):
    """Each pixel of `within` given the seed number nearest it (8-neighbours, a pixel a step, through `within`)."""
    lab = seeds.copy()
    while True:
        grow = lab.copy()
        for dy, dx in NEIGHBOURS:
            shifted = shift(lab, dy, dx)
            grow = np.where((grow == 0) & within & (shifted > 0), shifted, grow)
        if np.array_equal(grow, lab):
            return lab
        lab = grow


def dilate(mask, n):
    for _ in range(n):
        grown = mask.copy()
        for dy, dx in NEIGHBOURS:
            grown |= shift(mask, dy, dx)
        mask = grown
    return mask


def cut_rows(img, rows):
    """A picture's glyphs, cut apart: {glyph: its picture with a PAD px clear edge}, {glyph: (x0, y0, x1, y1, its
    row's line)} and the rows' lines ({base, cap, gap}, px)."""
    img = img.copy()
    H, W = img.shape[:2]
    alpha = img[..., 3]
    img[alpha <= SPECK] = 0
    img[..., 3][alpha >= OPAQUE] = 255
    alpha = img[..., 3]
    shown = alpha > 0
    bright = img[..., :3].max(axis=2) / 255.0
    body = (alpha >= 128) & (bright >= BODY)

    # the rows: bands of the picture with something in them
    rows_on = shown.any(axis=1)
    bands, y = [], 0
    while y < H:
        if rows_on[y]:
            y0 = y
            while y < H and rows_on[y]:
                y += 1
            bands.append((y0, y))
        y += 1
    assert len(bands) == len(rows), "%d rows of glyphs, not %d: %s" % (len(bands), len(rows), bands)

    # the glyphs' insides, row by row, left to right
    parts = label(body)
    seeds = np.zeros((H, W), np.int32)
    glyphs = []                                                          # (char, row)
    for r, ((y0, y1), chars) in enumerate(zip(bands, rows)):
        found = []
        ids, counts = np.unique(parts[y0:y1], return_counts=True)
        for i, n in zip(ids, counts):
            if i == 0 or n < SEED:
                continue
            ys, xs = np.nonzero(parts[y0:y1] == i)
            found.append({"ids": [i], "x0": xs.min(), "x1": xs.max() + 1, "n": n})
        found.sort(key=lambda f: -f["n"])
        merged = []
        for f in found:                                                  # a dot joins the glyph it's under
            mid = (f["x0"] + f["x1"]) / 2
            home = next((g for g in merged if g["x0"] <= mid < g["x1"]), None)
            if home:
                home["ids"] += f["ids"]
                home["x0"], home["x1"] = min(home["x0"], f["x0"]), max(home["x1"], f["x1"])
            else:
                merged.append(dict(f))
        merged.sort(key=lambda g: g["x0"])
        assert len(merged) == len(chars), "row %d: %d glyphs found, not %d: %s" % (
            r + 1, len(merged), len(chars), [(int(g["x0"]), int(g["x1"])) for g in merged])
        for c, g in zip(chars, merged):
            glyphs.append((c, r))
            seeds[y0:y1][np.isin(parts[y0:y1], g["ids"])] = len(glyphs)

    owner = spread(seeds, shown)

    # each glyph's picture and box
    cut, boxes = {}, {}
    for n, (c, r) in enumerate(glyphs, 1):
        mine = owner == n
        ys, xs = np.nonzero(mine)
        x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        piece = img[y0:y1, x0:x1].copy()
        piece[~mine[y0:y1, x0:x1]] = 0
        cut[c] = np.pad(piece, ((PAD, PAD), (PAD, PAD), (0, 0)))
        boxes[c] = (x0, y0, x1, y1, r)

    # each row's line
    lines = []
    for r, chars in enumerate(rows):
        on = [boxes[c] for c in chars if c not in NOT_ON_THE_LINE]
        base = float(np.median([b[3] for b in on]))
        cap = base - float(np.median([b[1] for b in on]))
        ordered = [boxes[c] for c in chars]
        gaps = [b[0] - a[2] for a, b in zip(ordered, ordered[1:])]
        lines.append({"base": base, "cap": cap, "gap": float(np.median(gaps)) / cap})
        print("row %s...: baseline y %.0f, cap height %.0f px, gaps between boxes %d..%d px, median %.1f px" % (
            chars[:3], base, cap, min(gaps), max(gaps), np.median(gaps)))
    return cut, {c: b[:4] + (lines[b[4]],) for c, b in boxes.items()}, lines


# ---------------------------------------------------------------- the letters
cut, boxes, lines = cut_rows(load(SOURCE), ROWS)
cap = float(np.mean([l["cap"] for l in lines]))
gap = float(np.mean([l["gap"] for l in lines]))
ALL = "".join(ROWS)
# ---------------------------------------------------------------- the sheet
items = sorted(cut.items(), key=lambda kv: (-kv[1].shape[0], ALL.find(kv[0])))
x = y = shelf = 0
placed = {}
for c, piece in items:
    h, w = piece.shape[:2]
    if x + w > PAGE_W:
        x, y, shelf = 0, y + shelf, 0
    placed[c] = (x, y, w, h)
    x += w
    shelf = max(shelf, h)
page_h = y + shelf
page = np.zeros((page_h, PAGE_W, 4), np.uint8)
for c, (x, y, w, h) in placed.items():
    page[y:y + h, x:x + w] = cut[c]
os.makedirs(OUT, exist_ok=True)
webp = os.path.join(OUT, NAME + ".webp")
spec = oiio.ImageSpec(PAGE_W, page_h, 4, oiio.UINT8)
spec.attribute("oiio:UnassociatedAlpha", 1)
spec.attribute("compression", "webp:%d" % QUALITY)
out = oiio.ImageOutput.create(webp)
out.open(webp, spec)
out.write_image(np.ascontiguousarray(page))
out.close()

key = lambda c: "stoneFont/%s" % c
sheet = {"frames": {key(c): {"frame": {"x": x, "y": y, "w": w, "h": h}, "rotated": False, "trimmed": False,
                             "spriteSourceSize": {"x": 0, "y": 0, "w": w, "h": h}, "sourceSize": {"w": w, "h": h}}
                    for c, (x, y, w, h) in sorted(placed.items())},
         "meta": {"image": NAME + ".webp", "format": "RGBA8888", "size": {"w": PAGE_W, "h": page_h}, "scale": "1"}}
with open(os.path.join(OUT, NAME + ".json"), "w", newline="\n") as fh:
    json.dump(sheet, fh, indent="\t")    # (the multiplication sign's frame name as a \u escape)
print("sheet %dx%d, %d glyphs, %s %d KB (%.1f MB on the graphics card with its mipmaps)" % (
    PAGE_W, page_h, len(placed), os.path.basename(webp), os.path.getsize(webp) // 1024, PAGE_W * page_h * 16 / 3 / 1e6))

# ---------------------------------------------------------------- the glyphs' measures
with open(TS, "w", newline="\n", encoding="utf-8") as fh:
    fh.write("// Made by art-source/stone-font.py from the user's stone font (art-source/stone-font-source.png):\n")
    fh.write("// don't edit, rerun it. In em (1 = a capital's height, its outline\n")
    fh.write("// included): each glyph's picture (key: its frame in assets stoneFont), its width and height and where its\n")
    fh.write("// top is (above the baseline: negative), all with its clear edge; the spacing between neighbouring\n")
    fh.write("// glyphs' pictures and the space's width.\n")
    fh.write("export const STONE_FONT = {\n")
    fh.write("\t// the clear edge round each picture, em (a glyph's own box is that much inside it)\n")
    fh.write("\tpad: %.4f,\n" % (PAD / cap))
    fh.write("\tgap: %.4f,\n\tspace: %.4f,\n\tglyphs: {\n" % (gap, SPACE))
    for c in ALL:
        x0, y0, x1, y1, line = boxes[c]
        h, w = cut[c].shape[:2]
        fh.write("\t\t%s: { key: '%s', width: %.4f, height: %.4f, top: %.4f },\n" % (
            json.dumps(c, ensure_ascii=False), key(c),
            w / line["cap"], h / line["cap"], (y0 - PAD - line["base"]) / line["cap"]))
    fh.write("\t},\n} as const;\n\nexport type StoneGlyph = keyof typeof STONE_FONT.glyphs;\n")
print("measures ->", os.path.relpath(TS, APP), "gap %.3f em" % gap)
