"""The multiplier balloons (M) from the user's picture of them (balloons.png: x2 x3 x5 x10 x15 over x50 x100 x250 x500
x1000, the order of their earlier sheet multi.png, which had the numbers in them). Writes each one with its number in it,
static/assets/symbols/multi/x<value>.webp: what spins by on a reel, and what the buy menu and the bonuses' tabs show. Prints
MULTI_ART for constants.ts.

Each is taken apart (balloon()) for its skeleton too (multi-spine.py, whose rest is this very picture):
- rays    x500's and x1000's gold rim with its spikes, going on under the ball, so it can turn behind it
- swirl   x1000's rainbow, going on under the dark ring round it, so it can turn in it
- ball    the ball with the rings round it (x1000's: only its dark ring)
- gloss   the two white shines, off the ball (what they hid is painted in)
- star_1, star_2   x1000's (what they hid is made of the rim beside them and the rainbow's own colours)
- number  the value in the game's own font (static/assets/fonts/lsd-bunny, as GameText writes it), with a soft shadow

The sheet's faint haze and specks are left out: a balloon is what is joined to its solid part.

Run from anywhere with math-sdk's env python (numpy, Pillow), then multi-spine.py: python multi-art.py (~15 s)
"""
import importlib.util, math, os, re
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))


def load(file):
    spec = importlib.util.spec_from_file_location(file.replace("-", "_").replace(".py", ""), os.path.join(HERE, file))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


rig = load("bunny-spine.py")

SHEET = os.path.join(HERE, "balloons.png")
ASSETS = os.path.join(HERE, "..", "static", "assets")
OUT = os.path.join(ASSETS, "symbols", "multi")
FONT = os.path.join(ASSETS, "fonts", "lsd-bunny", "lsd-bunny.xml")
VALUES = [2, 3, 5, 10, 15, 50, 100, 250, 500, 1000]
SPIKY = (500, 1000)

# how tall each picture is, px (the first sheet's sizes, which the bonuses' tabs go by), with PAD clear px all round
HEIGHTS = {2: 295, 3: 296, 5: 296, 10: 296, 15: 296, 50: 313, 100: 315, 250: 315, 500: 339, 1000: 356}
PAD = 2
BOX = 1.2               # a balloon is worked on in a box this many of its radii each way, its middle in the box's
HAZE = 0.16             # alpha up to this is the sheet's haze
INK = 0.16              # darker than this is the dark ring round a ball's colours
UNDER = 9               # how far (px) the rainbow goes on under its dark ring
SHINE = (0.79, 0.45)    # a shine is where it is lighter than this, and even the weakest of red, green and blue over that
STAR_LINE = 11.7        # how wide the ink round x1000's stars is, px

# the numbers: how tall their letters are, by how many digits, or as tall as fits WIDE, and how far under the balloon's middle
# they sit (shares of its width); and how much nearer to each other than the font has them (its px)
LETTERS = {1: 0.50, 2: 0.40, 3: 0.33, 4: 0.28}
WIDE = 0.84
LOWER = 0.012
TIGHT = {1: 0, 2: 4, 3: 9, 4: 14}
SHADOW = dict(colour=(0.10, 0.04, 0.17), alpha=0.42, down=0.075, soft=0.055)   # (down, soft: shares of the letters' height)


# --- small helpers

def disc_places(size, cx, cy):
    """Every px's way (radians) and distance from (cx, cy)."""
    ys, xs = np.mgrid[0:size[0], 0:size[1]]
    return np.arctan2(ys - cy, xs - cx), np.hypot(xs - cx, ys - cy)


def sampled(picture, x, y):
    """The picture between its px."""
    x, y = np.clip(x, 0, picture.shape[1] - 1.001), np.clip(y, 0, picture.shape[0] - 1.001)
    x0, y0 = x.astype(int), y.astype(int)
    fx, fy = x - x0, y - y0
    if picture.ndim == 3:
        fx, fy = fx[..., None], fy[..., None]
    top = picture[y0, x0] * (1 - fx) + picture[y0, x0 + 1] * fx
    return top * (1 - fy) + (picture[y0 + 1, x0] * (1 - fx) + picture[y0 + 1, x0 + 1] * fx) * fy


def softened(mask, r=1.5):
    """The mask with smooth, softened edges, where they were."""
    return rig.smooth(0.25, 0.75, rig.blur(mask.astype(float), r))


def filled(known, colours, sweeps=300):
    """The colours spread smoothly over the px that aren't known, from coarse to fine."""
    if min(known.shape) > 24:
        h, w = (n - n % 2 for n in known.shape)
        four = lambda a: a[:h, :w].reshape(h // 2, 2, w // 2, 2, -1).sum((1, 3))
        k = four(known[..., None].astype(float))
        small = np.where(k > 0, four(colours * known[..., None]) / np.maximum(k, 1), 0)
        guess = np.repeat(np.repeat(filled(k[..., 0] > 0, small, sweeps), 2, 0), 2, 1)
        guess = np.pad(guess, [(0, known.shape[0] - h), (0, known.shape[1] - w), (0, 0)], mode="edge")
        sweeps = 16
    else:
        guess = np.broadcast_to(colours[known].mean(0), colours.shape)
    out = np.where(known[..., None], colours, guess)
    for _ in range(sweeps):
        p = np.pad(out, [(1, 1), (1, 1), (0, 0)], mode="edge")
        out = np.where(known[..., None], colours, (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4)
    return out


def painted_in(colours, known, where):
    """The colours, with those of `known` spread over the rest of `where`, in crayon strokes like the drawing's."""
    solved = filled(known, np.where(known[..., None], colours, 0))
    noise = np.random.default_rng(3).normal(size=known.shape)
    strokes = sum(np.roll(np.roll(noise, round(k * 0.62), 0), -k, 1) for k in range(-7, 8))
    strokes = strokes - rig.blur(strokes, 5)
    light = colours @ np.array([0.3, 0.59, 0.11])
    fine = light - rig.blur(light, 3)
    strokes *= fine[rig.erode(known, 6)].std() / strokes.std()
    new = np.clip(solved * (1 + 0.8 * strokes[..., None]), 0, 1)
    soft = np.where(known, rig.blur((~known & where).astype(float), 1), 1.0)[..., None]
    return np.where(where[..., None] | (soft > 0), colours * (1 - soft) + new * soft, colours)


def over(under, top):
    """top over under."""
    a = top[..., 3:] + under[..., 3:] * (1 - top[..., 3:])
    rgb = (top[..., :3] * top[..., 3:] + under[..., :3] * under[..., 3:] * (1 - top[..., 3:])) / np.maximum(a, 1e-6)
    return np.concatenate([np.where(a > 1e-6, rgb, top[..., :3]), a], -1)


# --- the balloons

def cuts():
    """Each balloon's picture off the sheet (float RGBA) with nothing else on it, by value."""
    sheet = np.asarray(Image.open(SHEET).convert("RGBA"), float) / 255
    solid, found = sheet[..., 3] > 0.5, []
    left = solid.copy()
    while left.any():
        y, x = (int(v) for v in np.argwhere(left)[0])
        part = rig.component(left, (y, x))
        left &= ~part
        if part.sum() > 5000:
            ys, xs = np.nonzero(part)
            found.append((ys.mean() > sheet.shape[0] / 2, xs.mean(), part, (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1)))
    assert len(found) == len(VALUES), "%d balloons on the sheet" % len(found)
    out = {}
    for value, (_, _, part, (y0, y1, x0, x1)) in zip(VALUES, sorted(found, key=lambda f: f[:2])):
        m = 60
        window = np.s_[max(0, y0 - m):y1 + m, max(0, x0 - m):x1 + m]
        picture = sheet[window].copy()
        alpha = np.clip((picture[..., 3] - HAZE) / (0.97 - HAZE), 0, 1)
        picture[..., 3] = np.where(rig.dilate(part[window], 2), alpha, 0)
        out[value] = picture
    return out


def ring_edge(ways, found, order=4):
    """A closed edge (its distance from the middle, any way), smooth, from distances found at some ways: a few waves
    fitted to them, those far off it left out."""
    def waves(a):
        return np.stack([np.ones_like(a)] + [f(k * a) for k in range(1, order + 1) for f in (np.cos, np.sin)], -1)
    good = np.isfinite(found) & (np.abs(found - np.nanmedian(found)) < 8)
    for _ in range(6):
        fit = np.linalg.lstsq(waves(ways[good]), found[good], rcond=None)[0]
        off = np.abs(waves(ways) @ fit - found)
        good = np.isfinite(found) & (off < max(0.8, 2.2 * np.nanstd(off[good])))
    return lambda a: waves(np.asarray(a, float)) @ fit


def balloon(value, picture):
    """A balloon taken apart: its layers, back to front, each on the same box (float RGBA, BOX radii each way), and its
    radius (px of the sheet)."""
    light = picture[..., :3] @ np.array([0.3, 0.59, 0.11])
    alpha = picture[..., 3]
    ways = np.radians(np.arange(0, 360, 1.0))
    ys, xs = np.nonzero(alpha > 0.5)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    steps = np.arange(95, 215, 0.25)

    def seen(what, cx, cy):
        return sampled(what, cx + steps * np.cos(ways)[:, None], cy + steps * np.sin(ways)[:, None])

    def first(hits):
        return np.where(hits.any(1), steps[np.argmax(hits, 1)], np.nan)

    # its middle, the middle of the dark ring round its colours; that ring's two edges and the balloon's own
    for _ in range(4):
        inner = ring_edge(ways, first(seen(light, cx, cy) < INK), 1)(ways)
        x, y = cx + inner * np.cos(ways), cy + inner * np.sin(ways)
        cx, cy = np.linalg.lstsq(np.c_[2 * x, 2 * y, np.ones(len(x))], x ** 2 + y ** 2, rcond=None)[0][:2]
    look = seen(light, cx, cy)
    inner = ring_edge(ways, first(look < INK))
    past = steps[None, :] > inner(ways)[:, None] + 6
    dark = ring_edge(ways, first(past & (look > 0.30)))
    see = seen(alpha, cx, cy)
    ends = steps[see.shape[1] - 1 - np.argmax(see[:, ::-1] > 0.5, 1)]
    edge = ring_edge(ways, ends, 1)
    radius = float(edge(ways).mean())

    # onto its box, its middle in the box's
    half = math.ceil(BOX * radius)
    grid = np.arange(-half, half + 1)
    X, Y = np.meshgrid(cx + grid, cy + grid)
    inside = (X >= 0) & (Y >= 0) & (X <= picture.shape[1] - 1.01) & (Y <= picture.shape[0] - 1.01)
    whole = sampled(rig.bleed(picture), X, Y)
    whole[..., 3] *= inside
    rgb = whole[..., :3]
    way, far = disc_places(whole.shape[:2], half, half)
    inner_at, dark_at = inner(way.ravel()).reshape(way.shape), dark(way.ravel()).reshape(way.shape)

    layers = {}
    hidden = np.zeros(way.shape, bool)
    stars = []
    if value == 1000:
        r, g = rgb[..., 0], rgb[..., 1]
        for sx, sy in ((-0.545, -0.745), (0.62, 0.62)):
            spot = np.hypot(grid[None, :] - sx * radius, grid[:, None] - sy * radius)
            gold = (r > 0.62) & (g > 0.45) & (spot < 46)
            seed = np.unravel_index(np.argmin(np.where(gold, spot, 999)), spot.shape)
            star = rig.fill_holes(rig.component(gold, tuple(int(v) for v in seed)))
            line = rig.dilate(star, round(STAR_LINE)) & ~rig.dilate(star, 2)
            shade = rgb @ np.array([0.3, 0.59, 0.11])
            ink = np.median(rgb[line & (shade < 0.2)], axis=0)
            # (nothing but ink in the line round it: no bit of the rim or the ball)
            lit = np.where(line, rig.smooth(0.16, 0.26, shade), 0)[..., None]
            stars.append(np.dstack([rgb * (1 - lit) + ink * lit, softened(line | rig.dilate(star, 2), 1) * whole[..., 3]]))
            hidden |= rig.dilate(star, round(STAR_LINE) + 2)

    # the shines: the two biggest pale patches up on the left
    pale = (rgb @ np.array([0.3, 0.59, 0.11]) > SHINE[0]) & (rgb.min(-1) > SHINE[1])
    pale = rig.opened(pale & (far < inner_at - 4) & (way < -math.pi / 2 + 0.35) & ~hidden, 3)
    shines, left = [], pale.copy()
    while left.any():
        part = rig.component(left, tuple(int(v) for v in np.argwhere(left)[0]))
        left &= ~part
        shines.append(part)
    shines = sorted(shines, key=lambda m: -m.sum())[:2]
    shine = rig.fill_holes(shines[0] | shines[1])
    layers["gloss"] = np.dstack([rgb, softened(rig.dilate(shine, 1), 1)])

    # the colours without them (and under the dark ring round them, for what turns there)
    colours = far < inner_at - 1.5
    known = colours & ~rig.dilate(shine, 4) & ~hidden
    if value == 1000:
        known &= far < inner_at - 3
        disc = far < inner_at + UNDER + 2
        layers["swirl"] = np.dstack([painted_in(rgb, known, disc), rig.smooth(UNDER + 1, UNDER - 1, far - inner_at)])
        bare = rgb
    else:
        bare = np.where(rig.dilate(shine, 6)[..., None], painted_in(rgb, known, rig.dilate(shine, 4)), rgb)

    # what the stars hid of the rim and the ring: the same of them a little further round
    if value == 1000:
        shift = np.where((way > -math.pi * 0.95) & (way < 0), -math.radians(50), -math.radians(45))
        there = way + shift
        reach = far * dark(there.ravel()).reshape(way.shape) / dark_at
        other = sampled(whole, half + reach * np.cos(there), half + reach * np.sin(there))
        soft = rig.blur(rig.dilate(hidden, 1).astype(float), 1)[..., None]
        rest = whole * (1 - soft) + other * soft
    else:
        rest = np.dstack([bare, whole[..., 3]])

    if value in SPIKY:
        # the ball's edge is the dark ring's; behind it the rim, dark on under the ball
        ball = rig.smooth(0.75, -0.75, far - dark_at + 1)
        ring = rest[..., :3]
        if value == 1000:
            ball = ball * rig.smooth(-0.75, 0.75, far - inner_at)
        layers["ball"] = np.dstack([ring, ball])
        ink = np.median(ring[np.abs(far - (inner_at + dark_at) / 2) < 1.5], axis=0)
        under = rig.smooth(0.5, -1.5, far - dark_at)[..., None]
        layers["rays"] = np.dstack([ring * (1 - under) + ink * under, rest[..., 3] * rig.smooth(0.70 * radius, 0.72 * radius, far)])
    else:
        layers["ball"] = rest
    for k, star in enumerate(stars):
        layers["star_%d" % (k + 1)] = star
    order = ["rays", "swirl", "ball", "gloss", "star_1", "star_2"]
    return {name: layers[name] for name in order if name in layers}, radius


# --- the numbers

def font():
    """The game's font: its picture, its characters (x, y, width, height, xoffset, yoffset, xadvance), its kerning and its
    size (all in its px)."""
    with open(FONT, encoding="utf-8") as f:
        xml = f.read()
    page = re.search(r'<page id="0" file="([^"]+)"', xml).group(1)
    picture = np.asarray(Image.open(os.path.join(os.path.dirname(FONT), page)).convert("RGBA"), float) / 255
    numbers = lambda tag: [[int(v) for v in re.findall(r'"(-?\d+)"', line)] for line in re.findall("<%s [^>]*>" % tag, xml)]
    return picture, {c[0]: c[1:8] for c in numbers("char")}, {(a, b): k for a, b, k in numbers("kerning")}, int(
        re.search(r'<info [^>]*size="(\d+)"', xml).group(1))


def written(value, face):
    """The value as GameText writes it (x is the font's times sign), in the font's px."""
    picture, chars, kerning, _ = face
    text = [0xD7] + [ord(c) for c in str(value)]
    tight = TIGHT[len(text) - 1]
    x, places = 0, []
    for k, char in enumerate(text):
        if k:
            x += kerning.get((text[k - 1], char), 0) - tight
        places.append(x + chars[char][4])
        x += chars[char][6]
    left, top = min(places), min(chars[c][5] for c in text)
    width = max(p + chars[c][2] for p, c in zip(places, text)) - left
    height = max(chars[c][5] + chars[c][3] for c in text) - top
    out = np.zeros((height, width, 4))
    for place, char in zip(places, text):
        x0, y0, w, h, _, yoffset, _ = chars[char]
        spot = np.s_[yoffset - top:yoffset - top + h, place - left:place - left + w]
        out[spot] = over(out[spot], picture[y0:y0 + h, x0:x0 + w])
    return out


def letters(value, face):
    """How tall the letters of the balloon's number are (a share of its width)."""
    return min(LETTERS[len(str(value))], WIDE * face[3] / written(value, face).shape[1])


def number(value, radius, face, per=1.0):
    """The balloon's number with its shadow (float RGBA, `per` px a px of the sheet) and how far under the balloon's middle
    its own middle is (px)."""
    tall = letters(value, face) * 2 * radius * per
    lettering = np.asarray(rig.resized(written(value, face), tall / face[3]), float) / 255
    room = math.ceil(tall * 0.3)
    lettering = np.pad(lettering, [(room, room), (room, room), (0, 0)])
    down = round(SHADOW["down"] * tall)
    shade = rig.blur(np.roll(lettering[..., 3], down, 0), max(1, SHADOW["soft"] * tall))
    under = np.dstack([np.broadcast_to(SHADOW["colour"], shade.shape + (3,)), SHADOW["alpha"] * shade])
    return over(under, lettering), LOWER * 2 * radius * per


def on(under, top, dx=0.0, dy=0.0):
    """top over the middle of under, moved (whole px)."""
    out = under.copy()
    y = round((under.shape[0] - top.shape[0]) / 2 + dy)
    x = round((under.shape[1] - top.shape[1]) / 2 + dx)
    spot = np.s_[y:y + top.shape[0], x:x + top.shape[1]]
    out[spot] = over(out[spot], top)
    return out


def whole(value, picture, face):
    """The balloon put together again, with its number, and its radius (px of the sheet)."""
    layers, radius = balloon(value, picture)
    out = np.zeros(next(iter(layers.values())).shape)
    for name in layers:
        if not name.startswith("star"):
            out = over(out, layers[name])
    lettering, lower = number(value, radius, face)
    out = on(out, lettering, 0, lower)
    for name in layers:
        if name.startswith("star"):
            out = over(out, layers[name])
    return out, radius


def still(value, picture, face, out):
    """Writes the balloon's picture: its line of MULTI_ART."""
    drawn, radius = whole(value, picture, face)
    ys, xs = np.nonzero(drawn[..., 3] > 0.03)
    top, bottom, left, right = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    scale = (HEIGHTS[value] - 2 * PAD) / (bottom - top)
    small = rig.resized(drawn[top:bottom, left:right], scale)
    page = Image.new("RGBA", (small.width + 2 * PAD, HEIGHTS[value]))
    page.paste(small, (PAD, PAD))
    bled = (rig.bleed(np.asarray(page, float) / 255) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(bled, "RGBA").save(os.path.join(out, "x%d.webp" % value), quality=92, alpha_quality=100, method=6, exact=True)
    middle = drawn.shape[0] / 2
    return "\t%d: { key: 'multi%d', width: %d, height: %d, ball: { x: %.0f, y: %.0f, size: %.0f }, text: %.0f }," % (
        value, value, *page.size, (middle - left) * scale + PAD, (middle - top) * scale + PAD, 2 * radius * scale,
        letters(value, face) * 2 * radius * scale)


def main(out=OUT):
    os.makedirs(out, exist_ok=True)
    face, pictures = font(), cuts()
    with ThreadPoolExecutor(4) as pool:
        lines = list(pool.map(lambda value: still(value, pictures[value], face, out), VALUES))
    print("MULTI_ART (constants):")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
