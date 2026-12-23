"""The multiplier symbols (M) from the user's pictures, for MultiplierSymbol.svelte:

  art-source/multi.png          two rows of five orbs: x2 x3 x5 x10 x15, and bigger ones x50 x100 x250
                                (x500 and x1000 in a spiky burst), round them a smoky purple haze that
                                is all but transparent (alpha under ~35)
  art-source/multi-labels.png   the user's first sheet: the same orbs touching, and under them a row of
                                the ten values as plain lettering (only that row is used)

and writes

  static/assets/symbols/multi/x<value>.webp        each orb, cropped to what is drawn
  static/assets/symbols/multi/label-x<value>.webp  each value's lettering

The haze is cleared: alpha is remapped so `HAZE` and under is transparent (and solid stays solid).
The rows are cut apart at the middle of the gaps between them. Within a row, its pictures are cut apart
where they touch least: for each pair, the column with the least solid art between them (the deepest
`count - 1` dips of the row's solid-pixel count, at least `MIN_APART` px apart: the lettering is closer),
then from there a seam, top to bottom, along the least solid path within `SEAM_REACH` px of it; what is
left of a neighbouring orb's ball is cleared.

For each orb it prints its size and its ball's middle and diameter in px (constants MULTI_ART): the ball is
what fills a reel's cell (x500's and x1000's burst counts as theirs: only its tips and the sparkles reach
out past it). The ball's edge is
found along rays from the middle of its solid part: at each angle the furthest solid pixel, and the
ball's radius the `BALL_PERCENTILE` of those (the spikes only stick out at some angles).

Run with any Python with numpy and Pillow (e.g. math-sdk's env), from the app's folder:
  python -I art-source/multi-art.py
"""
import os

import numpy as np
from PIL import Image

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(APP, "art-source", "multi.png")
LABELS_SRC = os.path.join(APP, "art-source", "multi-labels.png")
OUT = os.path.join(APP, "static", "assets", "symbols", "multi")

ORBS = [[2, 3, 5, 10, 15], [50, 100, 250, 500, 1000]]
LABELS = [2, 3, 5, 10, 15, 50, 100, 250, 500, 1000]
HAZE = 40  # alpha this low or lower is the haze round the pictures: cleared (the rest rescaled)
SOLID = 64  # alpha over this is a picture's solid part, what the cuts go round
PAD = 2  # px of transparency kept round each cut
MIN_APART = {"orbs": 120, "labels": 60}  # px: two cuts in a row are at least this far apart
SEAM_REACH = 50  # px a seam strays from its column, at most
QUALITY = 92
BALL_PERCENTILE = 30


def runs(mask):
    """the (first, last) index of each run of True"""
    edges = np.diff(np.concatenate([[0], mask.astype(np.int8), [0]]))
    return list(zip(np.where(edges == 1)[0], np.where(edges == -1)[0] - 1))


def dips(solid, count, apart):
    """the columns where a row's pictures touch least: the deepest `count - 1` dips of its solid count"""
    profile = np.convolve(solid.sum(0), np.ones(5) / 5, "same")
    xs = np.where(solid.any(0))[0]
    order = sorted(range(xs.min() + apart // 2, xs.max() - apart // 2), key=lambda x: profile[x])
    found = []
    for x in order:
        if all(abs(x - f) >= apart for f in found):
            # the middle of the dip's floor (an empty gap is many columns wide)
            a, b = x, x
            while profile[a - 1] <= profile[x] + 0.5:
                a -= 1
            while profile[b + 1] <= profile[x] + 0.5:
                b += 1
            found.append((a + b) // 2)
            if len(found) == count - 1:
                break
    return sorted(found)


def seam(alpha, column):
    """the least solid path from top to bottom near `column`: its x on each row (a step of at most 1 px
    a row)"""
    lo, hi = column - SEAM_REACH, column + SEAM_REACH + 1
    # a little pull to the column, so a seam through an empty gap keeps to its middle
    cost = alpha[:, lo:hi].astype(float) + 0.01 * np.abs(np.arange(hi - lo) - SEAM_REACH)[None, :]
    total = cost.copy()
    for y in range(1, len(total)):
        prev = total[y - 1]
        best = np.minimum(prev, np.minimum(np.r_[np.inf, prev[:-1]], np.r_[prev[1:], np.inf]))
        total[y] += best
    path = [int(np.argmin(total[-1]))]
    for y in range(len(total) - 2, -1, -1):
        x = path[-1]
        options = [(total[y, k], k) for k in (x - 1, x, x + 1) if 0 <= k < total.shape[1]]
        path.append(min(options)[1])
    return np.array(path[::-1]) + lo


def cut_row(block, count, apart, balls=False):
    """the row's `count` pictures, each the block with all but its part between the seams cleared; with
    `balls`, also what is in its neighbours' balls (a bit of a touching orb's outline)"""
    seams = [seam(block[..., 3], x) for x in dips(block[..., 3] > SOLID, count, apart)]
    edges = [np.zeros(len(block), int)] + seams + [np.full(len(block), block.shape[1])]
    ys, xs = np.mgrid[0:block.shape[0], 0:block.shape[1]]
    parts = []
    for i in range(count):
        keep = (xs >= edges[i][:, None]) & (xs < edges[i + 1][:, None])
        part = block.copy()
        part[~keep] = 0
        parts.append(part)
    if balls:
        found = [ball(part) for part in parts]
        for i, part in enumerate(parts):
            cx, cy, d = found[i]
            own = (xs - cx) ** 2 + (ys - cy) ** 2 <= (d / 2) ** 2
            for j in (i - 1, i + 1):
                if 0 <= j < count:
                    nx, ny, nd = found[j]
                    part[((xs - nx) ** 2 + (ys - ny) ** 2 <= (nd / 2 + 2) ** 2) & ~own] = 0
    return [crop(part) for part in parts]


def crop(part):
    ys, xs = np.where(part[..., 3] > 0)
    top, left, bottom, right = ys.min(), xs.min(), ys.max() + 1, xs.max() + 1
    out = np.zeros((bottom - top + 2 * PAD, right - left + 2 * PAD, 4), np.uint8)
    out[PAD:PAD + bottom - top, PAD:PAD + right - left] = part[top:bottom, left:right]
    return out


def save(pixels, name):
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(pixels, "RGBA").save(os.path.join(OUT, name + ".webp"), "WEBP", quality=QUALITY, alpha_quality=100, method=6)


def ball(pixels):
    """the ball's middle and diameter (px): from the solid part's middle, the furthest solid pixel along
    each ray, the ball's radius a low percentile of those"""
    solid = pixels[..., 3] > SOLID
    ys, xs = np.where(solid)
    cx, cy = xs.mean(), ys.mean()
    reach = []
    for angle in np.linspace(0, 2 * np.pi, 360, endpoint=False):
        r = np.arange(0, max(pixels.shape))
        x = np.round(cx + r * np.cos(angle)).astype(int)
        y = np.round(cy + r * np.sin(angle)).astype(int)
        inside = (x >= 0) & (y >= 0) & (x < pixels.shape[1]) & (y < pixels.shape[0])
        hit = np.where(solid[y[inside], x[inside]])[0]
        reach.append(r[inside][hit].max() if len(hit) else 0)
    return cx, cy, 2 * np.percentile(reach, BALL_PERCENTILE)


def load(path):
    pixels = np.asarray(Image.open(path).convert("RGBA")).copy()
    alpha = (pixels[..., 3].astype(float) - HAZE) / (255 - HAZE) * 255
    pixels[..., 3] = np.clip(np.round(alpha), 0, 255).astype(np.uint8)
    pixels[pixels[..., 3] == 0] = 0
    return pixels


def rows_of(sheet, count):
    """the sheet cut into its `count` rows, at the middle of the gaps between them"""
    found = [r for r in runs((sheet[..., 3] > SOLID).any(1)) if r[1] - r[0] > 20]
    assert len(found) == count, "expected %d rows, found %s" % (count, found)
    cuts = [0] + [(found[i][1] + found[i + 1][0]) // 2 for i in range(count - 1)] + [sheet.shape[0]]
    return [sheet[cuts[i]:cuts[i + 1]] for i in range(count)]


print("MULTI_ART (constants):")
for values, row in zip(ORBS, rows_of(load(SRC), len(ORBS))):
    for value, out in zip(values, cut_row(row, len(values), MIN_APART["orbs"], balls=True)):
        save(out, "x%d" % value)
        cx, cy, d = ball(out)
        print("\t%d: { key: 'multi%d', width: %d, height: %d, ball: { x: %.0f, y: %.0f, size: %.0f } }," % (value, value, out.shape[1], out.shape[0], cx, cy, d))

print("labels:")
lettering = rows_of(load(LABELS_SRC), 3)[2]
for value, out in zip(LABELS, cut_row(lettering, len(LABELS), MIN_APART["labels"])):
    save(out, "label-x%d" % value)
    print("\tx%d %d x %d" % (value, out.shape[1], out.shape[0]))
