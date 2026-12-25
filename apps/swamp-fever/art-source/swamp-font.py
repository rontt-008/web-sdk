"""The game's lettering, the user's wooden font (2026-12-22: "this is the font of the game cut each letter and use when
needed like showing wins and the text on coming wilds"): a picture of glyphs, cut apart here into one sheet for the game
(SwampText draws words with it).

  swamp-font-source.png (this folder: the chat copy, 1254 x 1254, real alpha): A-Z, then 0-9, six in a row

  static/assets/swamp-font.webp + .json   the glyphs, at the picture's px, as a sheet (TexturePacker's hash format:
                                          frames swampFont/<glyph>)
  src/game/swampFont.ts                   each glyph's size, its place on the line and its sides (GENERATED)

Cutting: the glyphs stand clear of each other, so each one is a connected part of the picture. Round them the picture has
a haze of stray red, green and yellow, left by whatever took its background away: all of it is nearly clear (alpha HAZE
or less), so that is cleared; the glyphs' insides, stored a touch see-through (alpha 236-255), are made solid.

Measuring: a glyph's size is kept in units of its row's cap height (`em`: 1 = a capital's height, its outline and side
included), as the rows are drawn a little apart in size (the last one's digits are smaller than 0-3), and each stands on
the line, Q's tail under it. The letters lean, each its own way, so neighbours are spaced by their shapes, not their
boxes: `left` and `right` say how far in from its box a glyph starts and ends in each of BANDS strips from the top of the
capitals to the line.

Run from apps/swamp-fever (~10 s):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/swamp-font.py
"""
import json
import os

import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
SOURCE = os.path.join(HERE, "swamp-font-source.png")
OUT = os.path.join(APP, "static", "assets")
NAME = "swamp-font"
TS = os.path.join(APP, "src", "game", "swampFont.ts")
ROWS = ["ABCDEF", "GHIJKL", "MNOPQR", "STUVWX", "YZ0123", "456789"]
TAIL = {"Q": "O"}                   # hangs under the line: stands as this one does
HAZE = 24
SOLID = 236
BIT = 400                           # px: smaller loose bits are not glyphs
PAD = 8                             # px of clear edge round each glyph in the sheet, for its small mip levels
BANDS = 12
PAGE_W = 2048
QUALITY = 92


def load(path):
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    return oiio.ImageBuf(path, 0, 0, config).get_pixels(oiio.UINT8)


def label(mask):
    """Connected parts of a mask (4-neighbours): an int map, 0 off the mask, each part one number."""
    h, w = mask.shape
    lab = np.where(mask, np.arange(1, h * w + 1).reshape(h, w), 0)
    big = h * w + 1
    while True:
        near = np.where(mask, lab, big)
        low = near.copy()
        low[1:] = np.minimum(low[1:], near[:-1])
        low[:-1] = np.minimum(low[:-1], near[1:])
        low[:, 1:] = np.minimum(low[:, 1:], near[:, :-1])
        low[:, :-1] = np.minimum(low[:, :-1], near[:, 1:])
        low = np.where(mask, low, 0)
        low = np.where(mask, low.ravel()[np.maximum(low, 1) - 1], 0)     # jump to the label's own label
        if np.array_equal(low, lab):
            return lab
        lab = low


# ---------------------------------------------------------------- the glyphs
img = load(SOURCE)
alpha = img[..., 3].astype(np.float32)
alpha = np.where(alpha <= HAZE, 0, np.where(alpha >= SOLID, 255, alpha))
img[..., 3] = alpha
img[alpha == 0] = 0

parts = label(alpha > 0)
ids, first, counts = np.unique(parts, return_index=True, return_counts=True)
found = []
dropped = 0
for i, n in zip(ids, counts):
    if i == 0:
        continue
    if n < BIT:
        dropped += int(n)
        continue
    ys, xs = np.nonzero(parts == i)
    found.append((int(ys.min()), int(xs.min()), int(ys.max()) + 1, int(xs.max()) + 1, int(i)))
total = sum(map(len, ROWS))
assert len(found) == total, "%d glyphs found, not %d" % (len(found), total)
found.sort()
cut, boxes, caps = {}, {}, {}
for r, chars in enumerate(ROWS):
    row = sorted(found[r * 6:r * 6 + 6], key=lambda f: f[1])
    for c, (y0, x0, y1, x1, i) in zip(chars, row):
        piece = img[y0:y1, x0:x1].copy()
        piece[parts[y0:y1, x0:x1] != i] = 0
        cut[c] = np.pad(piece, ((PAD, PAD), (PAD, PAD), (0, 0)))
        boxes[c] = (x0, y0, x1, y1)
    heights = [boxes[c][3] - boxes[c][1] for c in chars if c not in TAIL]
    cap = float(np.median(heights))
    caps.update({c: cap for c in chars})
    print("row %s: cap height %.0f px; heights %s" % (chars, cap, " ".join(
        "%s %.2f" % (c, (boxes[c][3] - boxes[c][1]) / cap) for c in chars)))
print("%d px in loose bits dropped" % dropped)

# ---------------------------------------------------------------- the sheet
ALL = "".join(ROWS)
x = y = shelf = 0
placed = {}
for c, piece in sorted(cut.items(), key=lambda kv: (-kv[1].shape[0], ALL.find(kv[0]))):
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
webp = os.path.join(OUT, NAME + ".webp")
spec = oiio.ImageSpec(PAGE_W, page_h, 4, oiio.UINT8)
spec.attribute("oiio:UnassociatedAlpha", 1)
spec.attribute("compression", "webp:%d" % QUALITY)
out = oiio.ImageOutput.create(webp)
out.open(webp, spec)
out.write_image(np.ascontiguousarray(page))
out.close()

key = lambda c: "swampFont/%s" % c
sheet = {"frames": {key(c): {"frame": {"x": x, "y": y, "w": w, "h": h}, "rotated": False, "trimmed": False,
                             "spriteSourceSize": {"x": 0, "y": 0, "w": w, "h": h}, "sourceSize": {"w": w, "h": h}}
                    for c, (x, y, w, h) in sorted(placed.items())},
         "meta": {"image": NAME + ".webp", "format": "RGBA8888", "size": {"w": PAGE_W, "h": page_h}, "scale": "1"}}
with open(os.path.join(OUT, NAME + ".json"), "w", newline="\n") as fh:
    json.dump(sheet, fh, indent="\t")
print("sheet %dx%d, %d glyphs, %s %d KB (%.1f MB on the graphics card with its mipmaps)" % (
    PAGE_W, page_h, len(placed), os.path.basename(webp), os.path.getsize(webp) // 1024, PAGE_W * page_h * 16 / 3 / 1e6))

# ---------------------------------------------------------------- the glyphs' measures
lines = []
for c in ALL:
    h, w = cut[c].shape[:2]
    cap = caps[c]
    solid = cut[c][PAD:-PAD, PAD:-PAD, 3] >= 128
    # how far under the line it hangs: a tail as much longer as it is than the glyph it stands like
    tail = 0.0
    if c in TAIL:
        o = TAIL[c]
        tail = max(0.0, (solid.shape[0] / cap) - (boxes[o][3] - boxes[o][1]) / caps[o])
    top = -(solid.shape[0] / cap) + tail
    left, right = [], []
    for band in range(BANDS):
        lo = (-1 + band / BANDS - top) * cap
        hi = (-1 + (band + 1) / BANDS - top) * cap
        # (a glyph shorter than the capitals has its nearest strip there)
        lo = int(min(max(lo, 0), solid.shape[0] - 1))
        hi = int(min(max(hi, lo + 1), solid.shape[0]))
        xs = np.nonzero(solid[lo:hi].any(axis=0))[0]
        left.append(xs.min() / cap)
        right.append((solid.shape[1] - 1 - xs.max()) / cap)
    nums = lambda v: "[%s]" % ", ".join("%.3f" % n for n in v)
    lines.append("\t\t'%s': {\n\t\t\tkey: '%s',\n\t\t\twidth: %.4f,\n\t\t\theight: %.4f,\n\t\t\ttop: %.4f,\n"
                 "\t\t\tleft: %s,\n\t\t\tright: %s,\n\t\t},\n" % (
                     c, key(c), w / cap, h / cap, top - PAD / cap, nums(left), nums(right)))
with open(TS, "w", newline="\n", encoding="utf-8") as fh:
    fh.write("// Made by art-source/swamp-font.py from the user's wooden font (art-source/swamp-font-source.png): don't\n")
    fh.write("// edit, rerun it. In em (1 = a capital's height, its outline and side included): each glyph's picture (key:\n")
    fh.write("// its frame in assets swampFont), its width and height and where its top is (above the line it stands on:\n")
    fh.write("// negative), all with its clear edge (`pad`); and how far in from its box (inside that edge) it starts and\n")
    fh.write("// ends in each strip from the capitals' top to the line, to space it by its shape.\n")
    fh.write("export const SWAMP_FONT = {\n\tpad: %.4f,\n\tglyphs: {\n" % (PAD / float(np.mean(list(caps.values())))))
    fh.writelines(lines)
    fh.write("\t},\n} as const;\n\nexport type SwampGlyph = keyof typeof SWAMP_FONT.glyphs;\n")
print("measures ->", os.path.relpath(TS, APP))
