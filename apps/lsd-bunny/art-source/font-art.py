"""Makes the game's font from the user's letters (font.png: A to Z without an I, and 0 to 9) and currency signs
(currency.png): a picture font (static/assets/fonts/lsd-bunny/lsd-bunny.xml and .webp) that pixi's BitmapText
writes with in the letters' own colours (the GameText component).

- The letters, digits and currency signs are the user's, cut out as they are, every row brought to the same
  height.
- The I the sheet doesn't have is the right leg of its H, the cut where the crossbar was closed.
- What else the game writes is made in the same style (paint: the purple outline, the light top edge, the
  pink underside): . , : ! ' + - / and the currency signs of utils-shared/amount.ts that aren't on the user's
  sheet, those built on the user's letters where they can be.
- The multiplication sign of "x12" is a small X.
- Every pair of characters is set equally close (kerning), as their shapes allow.

Run from apps/lsd-bunny, with a Python that has numpy and Pillow:  python art-source/font-art.py"""

import math
import os
from collections import deque

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "static", "assets", "fonts", "lsd-bunny")
FACE = "LSD Bunny"

# the sheets' rows
LETTERS = ["ABCDEFGH", "JKLMNOPQR", "STUVWXYZ", "0123456789"]
# the currency sheet's own R, for the R$ of Brazil (GameText writes it): R is a letter already
CURRENCY_R = "\ue000"
CURRENCY = [
    "$\u20ac\u00a3\u00a5\u20a3\u20bd\u20a9\u20b9",  # dollar, euro, pound, yen, franc, rouble, won, Indian rupee
    "\u20bf\u039e\u0141\u20ae\u20b5" + CURRENCY_R + "\u20ba\u20b4",  # bitcoin, ether, zloty (litecoin), tether, cedi, R, lira, hryvnia
]
# Sizes in the sheet's px: a letter's height without its outline, the outline round it, the space between
# two letters (so they share one outline), a space's width, a line's height
CAP = 175
LINE = 11
GAP = 13
SPACE = 58
LINE_HEIGHT = 214
# the font's size: a letter's whole height, outline and all. The files are made at this share of the sheet: all
# of it, as what the free spins won is written about that big on a large screen (TotalWin)
SIZE = CAP + 2 * LINE
SCALE = 1.0
ATLAS_WIDTH = 2048
# room between the letters on it (px): the game draws them from smaller copies of it (mipmaps), where letters
# too near each other would run into each other
APART = 12
# how much of the room between two shapes the kerning takes up, and at most (px)
KERN = 0.8
KERN_MAX = 46


# ---------------------------------------------------------------- pictures: float RGBA, 0 to 1, with the
# place of their top left corner in the letter's own px: x from its body's left edge, y down from its top


class Glyph:
    def __init__(self, rgba, x, y):
        self.rgba, self.x, self.y = rgba, x, y

    def scaled(self, k, kx=None):
        """k times as big, from the letter's origin"""
        kx = kx or k
        h, w = self.rgba.shape[:2]
        size = (max(1, round(w * kx)), max(1, round(h * k)))
        rgba = self.rgba.copy()
        rgba[..., :3] *= rgba[..., 3:]
        bands = [Image.fromarray(rgba[..., i].astype("float32")).resize(size, Image.LANCZOS) for i in range(4)]
        out = np.stack([np.array(band) for band in bands], axis=-1).clip(0, 1)
        out[..., :3] = np.where(out[..., 3:] > 0.002, out[..., :3] / out[..., 3:].clip(0.002), 0).clip(0, 1)
        return Glyph(out, self.x * kx, self.y * k)

    def moved(self, dx, dy=0):
        return Glyph(self.rgba, self.x + dx, self.y + dy)

    def body(self):
        """where its fill is: not the dark outline, nor the pink edge the currency signs have outside of that"""
        clear = np.pad(self.rgba[..., 3] <= 0.6, 1, constant_values=True)
        fill = np.pad(self.rgba[..., 0] > 0.72, 1) & ~clear
        # that edge: what the clear part reaches without crossing the outline
        for _ in range(16):
            clear |= grown(clear) & fill
        return (fill & ~clear)[1:-1, 1:-1]

    def box(self):
        """its body's left, top, right and bottom (rows and columns with a few stray pixels don't count)"""
        body = self.body()
        rows, columns = np.nonzero(body.sum(1) >= 5)[0], np.nonzero(body.sum(0) >= 5)[0]
        return self.x + columns[0], self.y + rows[0], self.x + columns[-1] + 1, self.y + rows[-1] + 1


def grown(mask):
    """the mask, a pixel bigger on every side"""
    out = mask.copy()
    out[1:] |= mask[:-1]
    out[:-1] |= mask[1:]
    out[:, 1:] |= mask[:, :-1]
    out[:, :-1] |= mask[:, 1:]
    return out


def stack(*glyphs):
    """one on top of the other, the last in front"""
    x0 = math.floor(min(g.x for g in glyphs))
    y0 = math.floor(min(g.y for g in glyphs))
    x1 = max(round(g.x) + g.rgba.shape[1] for g in glyphs)
    y1 = max(round(g.y) + g.rgba.shape[0] for g in glyphs)
    out = np.zeros((y1 - y0, x1 - x0, 4))
    for g in glyphs:
        x, y = round(g.x) - x0, round(g.y) - y0
        h, w = g.rgba.shape[:2]
        under, over = out[y : y + h, x : x + w], g.rgba
        alpha = over[..., 3:] + under[..., 3:] * (1 - over[..., 3:])
        color = over[..., :3] * over[..., 3:] + under[..., :3] * under[..., 3:] * (1 - over[..., 3:])
        out[y : y + h, x : x + w] = np.concatenate([color / alpha.clip(1e-6), alpha], axis=-1)
    return Glyph(out, x0, y0)


# ---------------------------------------------------------------- the user's letters and signs


def parts(mask):
    """the mask's separate parts, numbered"""
    numbers, count = np.zeros(mask.shape, int), 0
    for start in zip(*np.nonzero(mask)):
        if numbers[start]:
            continue
        count += 1
        numbers[start] = count
        queue = deque([start])
        while queue:
            y, x = queue.popleft()
            for near in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= near[0] < mask.shape[0] and 0 <= near[1] < mask.shape[1] and mask[near] and not numbers[near]:
                    numbers[near] = count
                    queue.append(near)
    return numbers, count


def cut(file, rows):
    """a sheet's letters, by character"""
    sheet = np.array(Image.open(os.path.join(HERE, file)).convert("RGBA")).astype(float) / 255
    # its solid parts are not quite solid (0.98), and there is a faint haze round the letters
    sheet[..., 3] = ((sheet[..., 3] - 0.12) / 0.85).clip(0, 1)
    h, w = (size // 2 * 2 for size in sheet.shape[:2])
    solid = sheet[:h, :w, 3] > 0.35
    numbers, count = parts(solid.reshape(h // 2, 2, w // 2, 2).any(axis=(1, 3)))
    found = []
    for number in range(1, count + 1):
        ys, xs = np.nonzero(numbers == number)
        if len(ys) > 400:
            found.append((number, xs.min() * 2 - 2, ys.min() * 2 - 2, xs.max() * 2 + 4, ys.max() * 2 + 4))
    assert len(found) == sum(map(len, rows)), len(found)
    found.sort(key=lambda box: (box[2] + box[4]) / 2)

    letters = {}
    for names in rows:
        row, found = found[: len(names)], found[len(names) :]
        cuts = {}
        for name, (number, x0, y0, x1, y1) in zip(names, sorted(row, key=lambda box: box[1])):
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w), min(y1, h)
            rgba = sheet[y0:y1, x0:x1].copy()
            # only the letter itself: not a neighbour's edge, nor specks of the haze
            own = grown(grown(numbers == number)) & np.isin(numbers, [0, number])
            rgba[~own.repeat(2, 0).repeat(2, 1)[y0:y1, x0:x1]] = 0
            cuts[name] = Glyph(rgba, x0, y0)
        # the row's own height: its letters stand on one line, a little up and down as they were drawn
        top = np.median([glyph.box()[1] for glyph in cuts.values()])
        bottom = np.median([glyph.box()[3] for glyph in cuts.values()])
        for name, glyph in cuts.items():
            letters[name] = glyph.moved(-glyph.box()[0], -top).scaled(CAP / (bottom - top))
    return letters


def make_i(h):
    """The right leg of the H. Beside it, where the crossbar comes out of it, its left edge is made of the
    edge over the crossbar and the edge under it, each mirrored, one turning into the other."""
    rgba, body = h.rgba.copy(), h.body()
    left = np.full(len(rgba), -1)
    for y, row in enumerate(body):
        # the row's runs of fill, wider than a few px: the leg is the last one
        edges = np.flatnonzero(np.diff(np.concatenate([[0], row.astype(int), [0]])))
        runs = [(a, b) for a, b in zip(edges[::2], edges[1::2]) if b - a > 8]
        if runs and runs[-1][0] > rgba.shape[1] * 0.4:
            left[y] = runs[-1][0]
    rows = np.flatnonzero(left >= 0)

    def follow(y, step):
        """down or up along the leg's left edge, to where the crossbar comes out of it"""
        while left[y + 3 * step] >= 0 and abs(left[y + 3 * step] - left[y]) <= 4:
            y += step
        return y

    # (from below its rounded top and above its rounded foot; the crossbar slants, and its outline reaches
    # further down beside the leg than up)
    first, last = rows[0] + 25, rows[-1] - 25
    y0 = follow(first, 1) - 8
    y1 = follow(last, -1) + 20
    good = [y for y in rows if y <= y0 or y >= y1]
    left = np.interp(np.arange(len(rgba)), good, left[good])
    # (a smooth edge: the drawn one is a little rough)
    left = np.convolve(np.pad(left, 3, mode="edge"), np.ones(7) / 7, mode="valid")

    out, columns = rgba.copy(), np.arange(rgba.shape[1])
    side = np.arange(-LINE - 4, 9)

    def edge(y):
        return np.stack([np.interp(left[y] + side, columns, rgba[y, :, i]) for i in range(4)], axis=-1)

    for y in range(len(rgba)):
        at = columns - left[y]
        if y0 < y < y1:
            t = (y - y0) / (y1 - y0)
            t = t * t * (3 - 2 * t)
            strip = edge(max(2 * y0 - y, first)) * (1 - t) + edge(min(2 * y1 - y, last)) * t
            new = np.stack([np.interp(at, side, strip[:, i]) for i in range(4)], axis=-1)
            keep = ((at - 4) / 4).clip(0, 1)[:, None]
            out[y] = out[y] * keep + new * (1 - keep)
        # nothing left of the outline: the other leg (the outline goes round the leg's ends, so it is wider there)
        out[y, :, 3] *= (columns - left[max(y - 16, 0) : y + 17].min() + LINE + 3).clip(0, 1)
    glyph = Glyph(out, h.x, h.y)
    x0 = int(left.min()) - LINE - 4
    glyph = Glyph(out[:, x0:], 0, h.y)
    return glyph.moved(-glyph.box()[0])


# ---------------------------------------------------------------- the rest, in the same style

YELLOW, LIGHT = np.array([[253, 207, 5], [253, 239, 122]]) / 255
PINK, PINK_LIGHT = np.array([[243, 42, 140], [251, 118, 178]]) / 255
DARK, PURPLE = np.array([[52, 13, 35], [112, 38, 100]]) / 255


def shape(*strokes):
    """How far every pixel is from the strokes' edge (px; inside, below 0), and where the picture's top left
    corner is. A stroke: its points and its radius, or a radius for each point."""
    points = [(x, y, r) for line, radius in strokes for (x, y), r in zip(line, np.broadcast_to(radius, len(line)))]
    margin = LINE + 4
    x0 = math.floor(min(x - r for x, _, r in points)) - margin
    y0 = math.floor(min(y - r for _, y, r in points)) - margin
    x1 = math.ceil(max(x + r for x, _, r in points)) + margin
    y1 = math.ceil(max(y + r for _, y, r in points)) + margin
    ys, xs = np.mgrid[y0:y1, x0:x1] + 0.5
    away = np.full(xs.shape, 1e9)
    for line, radius in strokes:
        radii = np.broadcast_to(radius, len(line))
        for (ax, ay), (bx, by), ra, rb in zip(line, line[1:] or line, radii, radii[1:] if len(line) > 1 else radii):
            long = (bx - ax) ** 2 + (by - ay) ** 2
            t = (((xs - ax) * (bx - ax) + (ys - ay) * (by - ay)) / long).clip(0, 1) if long else np.zeros(xs.shape)
            away = np.minimum(away, np.hypot(xs - ax - t * (bx - ax), ys - ay - t * (by - ay)) - (ra + t * (rb - ra)))
    return away, x0, y0


def paint(away, x0, y0, line=LINE, pink=12):
    """The shape as the user's letters are painted: lit from above, pink underneath (a crescent `pink` px
    deep along the bottom), a dark outline `line` wide that is lighter further out."""
    h, w = away.shape
    down, right = np.gradient(away)
    steep = np.hypot(down, right).clip(1e-6)
    down, right = down / steep, right / steep
    inside = -away
    tall = np.count_nonzero((away < 0).any(1))

    def mix(color, other, share):
        return color * (1 - share[..., None]) + other * share[..., None]

    color = np.broadcast_to(YELLOW, (h, w, 3))
    # what isn't in the shape any more when it is moved up and a little to the left
    moved = np.pad(away, ((0, pink), (0, pink // 3)), constant_values=99)[pink:, pink // 3 :]
    color = mix(color, PINK, (moved / 1.5 + 0.5).clip(0, 1))
    rim = min(6, tall * 0.2)
    under = (right * 0.45 + down * 0.9).clip(0, 1)
    color = mix(color, PINK_LIGHT, (rim * under * 1.15 - inside + 1).clip(0, 1))
    color = mix(color, LIGHT, (rim * (-down * 1.1 - 0.15).clip(0, 1) - inside + 1).clip(0, 1))
    # the felt's short slanted threads
    rng = np.random.default_rng(3)
    noise = rng.normal(size=(h + 8, w + 8))
    threads = sum(np.roll(noise, (k, -k), (0, 1)) for k in range(4))[4:-4, 4:-4] / 2
    color = color * (1 + 0.022 * threads[..., None])
    # the outline
    out = (away / line).clip(0, 1)
    dark = mix(np.broadcast_to(DARK, (h, w, 3)), PURPLE, (out**1.6 * (0.75 + 0.35 * down.clip(0, 1))).clip(0, 1))
    color = mix(color, dark * (1 + 0.05 * threads[..., None]), (away + 0.5).clip(0, 1))
    alpha = (line + 0.5 - away).clip(0, 1)
    return Glyph(np.concatenate([color.clip(0, 1), alpha[..., None]], axis=-1), x0, y0)


def arc(x, y, rx, ry, start, end, steps=24):
    """points on an ellipse, from an angle to another (degrees, clockwise from the right)"""
    return [
        (x + rx * math.cos(math.radians(start + (end - start) * i / steps)),
         y + ry * math.sin(math.radians(start + (end - start) * i / steps)))
        for i in range(steps + 1)
    ]  # fmt: skip


def barred(letter, *bars, radius=10):
    """The letter with bars across it, grown together as on the user's signs: the bars' outlines go behind the
    letter, their fill over its edge, and the letter's own fill goes on through them."""
    # how deep inside its fill every pixel is, up to 12 px
    left, deep = letter.body(), 0
    for _ in range(12):
        deep = deep + left
        left = ~grown(~left)
    inside = ((np.pad(deep, 200) - 4) / 6).clip(0, 1)
    behind, over = [], []
    for x1, y1, x2, y2 in bars:
        away, x0, y0 = shape(([(x1, y1), (x2, y2)], radius))
        painted = paint(away, x0, y0, pink=7)
        behind.append(painted)
        fill = painted.rgba.copy()
        y, x = y0 - round(letter.y) + 200, x0 - round(letter.x) + 200
        h, w = away.shape
        fill[..., 3] = (0.5 - away).clip(0, 1) * (1 - inside[y : y + h, x : x + w])
        over.append(Glyph(fill, x0, y0))
    return stack(*behind, letter, *over)


def make_slash(i):
    """The I, a little thinner, leaning over"""
    thin = i.scaled(1, 0.8)
    h, w = thin.rgba.shape[:2]
    lean = 0.36
    out = np.zeros((h, w + math.ceil(h * lean), 4))
    columns = np.arange(out.shape[1])
    for y in range(h):
        row, at = thin.rgba[y], columns - (h - 1 - y) * lean
        alpha = np.interp(at, np.arange(w), row[:, 3], 0, 0)
        color = [np.interp(at, np.arange(w), row[:, k] * row[:, 3], 0, 0) / alpha.clip(1e-6) for k in range(3)]
        out[y] = np.stack([*color, alpha], axis=-1)
    return Glyph(out.clip(0, 1), 0, thin.y)


def make_signs(letters):
    """what the sheet doesn't have, by character"""
    foot = CAP - 21
    dot = paint(*shape(([(22, foot)], 22)), pink=15)
    comma = paint(*shape(([(24, foot), (26, foot + 10), (20, foot + 25), (8, foot + 39)], [22, 20, 13, 5])), pink=15)
    signs = {
        ".": dot,
        ",": comma,
        "'": comma.scaled(0.8).moved(0, -CAP * 0.8 + 32),
        ":": stack(dot, dot.moved(0, -82)),
        "-": paint(*shape(([(18, 98), (70, 96)], 18))),
        "+": paint(*shape(([(18, 100), (100, 98)], 19), ([(60, 58), (58, 140)], 19))),
        "/": make_slash(letters["I"]),
        "!": stack(letters["I"].scaled(0.66, 0.86), dot.moved(8)),
        # the multiplication sign
        "\u00d7": letters["X"].scaled(0.64).moved(0, CAP * 0.36),
    }

    def width(name):
        return letters[name].box()[2]

    # the currency signs that aren't on the user's sheet
    r, d = letters["R"].scaled(0.92).moved(0, CAP * 0.08), letters["D"].scaled(0.82)
    signs |= {
        "\u20b1": barred(letters["P"], (-16, 38, width("P") + 14, 32), (-16, 78, width("P") + 10, 72), radius=8),  # peso
        "\u20a6": barred(letters["N"], (-16, 70, width("N") + 16, 64), (-16, 110, width("N") + 16, 104), radius=9),  # naira
        "\u20a1": barred(letters["C"], (88, -14, 50, CAP + 14), (126, -10, 88, CAP + 14), radius=8),  # colon
        "\u20a8": stack(r, letters["S"].scaled(0.62).moved(r.box()[2] + 8, CAP * 0.38)),  # rupee (Rs)
        "\u20ab": barred(d, (-16, 72, 58, 68), (4, CAP - 6, d.box()[2] - 6, CAP - 10), radius=9),  # dong
        "\u20aa": paint(*shape(  # shekel
            ([(14, 160), (14, 16), *arc(58, 46, 32, 30, -90, 0), (90, 104)], 13),
            ([(138, 14), *arc(106, 130, 32, 30, 0, 90), (52, 160), (52, 72)], 13),
        )),
        "\u20be": paint(*shape(  # lari
            (arc(76, 92, 60, 58, 28, -208, 40), 13),
            ([(20, 160), (132, 160)], 14),
            ([(60, 12), (60, 78)], 10),
            ([(92, 12), (92, 78)], 10),
        )),
    }  # fmt: skip
    # every one's body starts at x 0, like the letters'
    return {name: glyph.moved(-glyph.box()[0]) for name, glyph in signs.items()}


# ---------------------------------------------------------------- the font


def sides(glyph, reach=9):
    """How far left and right its body reaches at every height, from a little over the letters' top to under
    their foot; near a height (`reach` px) counts too, so corners keep apart as well."""
    top, tall = 60, CAP + 120
    lefts, rights = np.full(tall, np.inf), np.full(tall, -np.inf)
    for y, row in enumerate(glyph.body()):
        filled = np.flatnonzero(row)
        at = round(glyph.y) + y + top
        if len(filled) and 0 <= at < tall:
            lefts[at], rights[at] = glyph.x + filled[0], glyph.x + filled[-1] + 1
    near = range(-reach, reach + 1)
    return (
        np.min([np.roll(lefts, k) for k in near], axis=0),
        np.max([np.roll(rights, k) for k in near], axis=0),
    )


def kernings(glyphs):
    """how much closer than side by side every pair goes (px), where it is more than a hair"""
    shapes = {name: sides(glyph) for name, glyph in glyphs.items()}
    advance = {name: glyph.box()[2] + GAP for name, glyph in glyphs.items()}
    pairs = {}
    for first in glyphs:
        for second in glyphs:
            room = (advance[first] + shapes[second][0] - shapes[first][1]).min() - GAP
            closer = min(KERN * max(room, 0), KERN_MAX) if np.isfinite(room) else 0
            # a digit after a digit keeps more of its own place, so a number stays even
            if first.isdigit() and second.isdigit():
                closer *= 0.6
            if closer * SCALE >= 1.5:
                pairs[first, second] = round(closer * SCALE)
    return pairs


def pack(pictures):
    """where every picture goes on the atlas: rows of them, the tallest first"""
    places, x, y, tall = {}, 1, 1, 0
    for name, picture in sorted(pictures.items(), key=lambda item: -item[1].height):
        if x + picture.width + 1 > ATLAS_WIDTH:
            x, y, tall = 1, y + tall + APART, 0
        places[name] = (x, y)
        x += picture.width + APART
        tall = max(tall, picture.height)
    return places, y + tall + 1


def main():
    letters = cut("font.png", LETTERS)
    letters["I"] = make_i(letters["H"])
    glyphs = {**letters, **cut("currency.png", CURRENCY), **make_signs(letters)}

    pictures, chars = {}, {}
    over = (LINE_HEIGHT - SIZE) / 2 + LINE
    for name, glyph in glyphs.items():
        small = glyph.scaled(SCALE)
        # whole px, for the font file: the picture moved by the rest
        x, y = math.floor(small.x), math.floor(small.y + over * SCALE)
        solid = np.argwhere(small.rgba[..., 3] > 0.02)
        (y0, x0), (y1, x1) = solid.min(0), solid.max(0) + 1
        pictures[name] = Image.fromarray((small.rgba[y0:y1, x0:x1] * 255).round().astype("uint8"), "RGBA")
        chars[name] = (x + x0, y + y0, round((glyph.box()[2] + GAP) * SCALE))
    places, height = pack(pictures)
    atlas = Image.new("RGBA", (ATLAS_WIDTH, height))
    for name, place in places.items():
        atlas.paste(pictures[name], place)
    os.makedirs(OUT, exist_ok=True)
    atlas.save(os.path.join(OUT, "lsd-bunny.webp"), quality=86, alpha_quality=95, method=6)

    # characters that look the same: other languages' digits, separators and spaces (amounts are written in
    # the player's language), the cent sign
    same = {".": "\u066b", ",": "\u066c", "'": "\u2019", "-": "\u2212", "\u20b5": "\u00a2"}
    for digits in ("\u0660", "\u06f0"):
        same |= {str(i): same.get(str(i), "") + chr(ord(digits) + i) for i in range(10)}
    kerns = kernings(glyphs)
    space = round(SPACE * SCALE)
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<!-- made by art-source/font-art.py from the user's letters and signs (art-source/font.png, currency.png) -->",
        "<font>",
        f'  <info face="{FACE}" size="{round(SIZE * SCALE)}"/>',
        f'  <common lineHeight="{round(LINE_HEIGHT * SCALE)}" base="{round(LINE_HEIGHT * SCALE)}" '
        f'scaleW="{ATLAS_WIDTH}" scaleH="{height}" pages="1" packed="0"/>',
        '  <pages><page id="0" file="lsd-bunny.webp"/></pages>',
        "  <chars>",
    ]
    for code in (0x20, 0xA0, 0x2009, 0x202F):
        lines.append(f'    <char id="{code}" x="0" y="0" width="1" height="1" xoffset="0" yoffset="0" xadvance="{space}"/>')
    for name, (x, y, advance) in sorted(chars.items()):
        place, size = places[name], pictures[name].size
        for char in name + same.get(name, ""):
            lines.append(
                f'    <char id="{ord(char)}" x="{place[0]}" y="{place[1]}" width="{size[0]}" height="{size[1]}" '
                f'xoffset="{x}" yoffset="{y}" xadvance="{advance}"/>'
            )
    lines += ["  </chars>", "  <kernings>"]
    lines += [f'    <kerning first="{ord(a)}" second="{ord(b)}" amount="{-k}"/>' for (a, b), k in sorted(kerns.items())]
    lines += ["  </kernings>", "</font>", ""]
    with open(os.path.join(OUT, "lsd-bunny.xml"), "w", encoding="utf8", newline="\n") as f:
        f.write("\n".join(lines))
    print(
        f"{len(glyphs)} characters, {len(kerns)} pairs, atlas {ATLAS_WIDTH}x{height}, "
        + ", ".join(f"{name} {os.path.getsize(os.path.join(OUT, name)) // 1000} kB" for name in ("lsd-bunny.webp", "lsd-bunny.xml"))
    )


if __name__ == "__main__":
    main()
