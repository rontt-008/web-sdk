"""LSD Bunny's multiplier balloons (M) as a Spine 4.2 skeleton (MultiplierRig.svelte): one for all ten, a skin each ("x2" ...
"x1000"). Writes static/assets/spines/multi/multi.json, .atlas and .webp.

Made of the layers multi-art.py takes the user's balloons apart into (balloons.png), its number in the game's own font on
it: at rest each is exactly its picture (static/assets/symbols/multi/x<value>.webp), which is what spins by on a reel.

1 unit = 1/100 of the balloon's width (constants MULTI_ART), y up, 0, 0 its middle.

The rig:
- `float` carries it, `body` squashes and stretches it. Its skin (the slot `ball`) is a mesh held by twelve points round its
  edge (`rim_0` ... `rim_11`), so it can wobble as a bubble's does.
- On it the shines (`gloss`: they turn round its middle, so the light stays where it is as the balloon tips) and the number.
- x500's and x1000's spiky rims turn behind them (`rays`), x1000's rainbow in its dark ring (`swirl`) and its two stars in
  front (`star_1`, `star_2`); each on a bone for `spin` inside the one the other animations use.
- For the pop: its skin once more (`skin`), which can open up in the middle, the ink along that edge (`lip`), and the DROPS
  it breaks into, each a mesh whose ink stays as wide whatever its shape.

Animations:
- `land` (LAND s): it comes down soft: squashed flat, up off the ground, and wobbling itself still, the number a little
  behind. It ends as the idle starts.
- `idle` (IDLE s, looping): it floats, tipping from side to side, its skin wobbling all the time.
- `spin` (SPIN s, looping, on a track over those): what turns and twinkles on x500 and x1000.
- `swell` (SWELL s): the first part of its hit. It draws in, then fills faster and faster, trembling, till it is too full.
- `burst` (BURST s): it pops as a bubble does. Its skin opens from the middle and snaps back to its edge, breaks up there,
  and draws together into round drops that shoot out, slow down and are gone. Nothing else (no rings, sparkles, flashes or
  crumbs: the user had them all taken off). The number is not in it: the game's own comes out of the middle, as big as this
  one was (boardPlay collectPoses).

Run with math-sdk's env python (numpy, Pillow), after multi-art.py: python multi-spine.py (~15 s)
"""
import importlib.util, json, math, os
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))


def load(file):
    spec = importlib.util.spec_from_file_location(file.replace("-", "_").replace(".py", ""), os.path.join(HERE, file))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


symbols = load("symbols-spine.py")
art = load("multi-art.py")
rig = symbols.rig
smooth, keyed = rig.smooth, rig.eased
symbols.TOLERANCE = {"rotate": 0.1, "translate": 0.08, "scale": 0.001}   # (all of it is small, and there are many points)

NAME = "multi"
OUT_DIR = os.path.join(HERE, "..", "static", "assets", "spines", NAME)
PAGE_W = 1024
VALUES = art.VALUES
UNIT = 50.0             # the balloon's radius, units
PX = 110                # and in the atlas, px
BALL_BOX = 1.06         # how far from its middle the ball's picture reaches, radii
FPS = 60

RIM = 12                # the points that hold the skin
STARS = {"star_1": (-0.545, 0.745), "star_2": (0.62, -0.62)}    # x1000's stars' middles, radii (y up)

LAND, IDLE, SPIN, SWELL, BURST = 0.72, 4.8, 9.6, 0.30, 0.40
FULL = 1.34             # how big it is as it pops
FULL_NUMBER = 1.16      # and how much more than that its number has grown

# the pop: when its skin has broken up, and the drops: which way each goes (degrees, 0 right, 90 up), how big it is (its
# radius, units), how far it flies (units) and when it is gone (s)
BROKEN = 0.034
DROPS = [(9, 13.0, 27, 0.36), (43, 7.0, 66, 0.30), (77, 10.5, 40, 0.34), (106, 6.0, 74, 0.28), (141, 12.5, 30, 0.38),
         (183, 8.5, 54, 0.32), (214, 13.5, 24, 0.40), (249, 6.5, 70, 0.29), (283, 11.0, 38, 0.36), (321, 8.0, 60, 0.31)]
EDGE = 62.0             # how far from the middle the skin gathers (units), and half as thick as it is there
GATHERED = 10.0
INK = (0.115, 0.05, 0.145)
INK_WIDTH = 3.0         # of the line round a drop, units

# what the drops are coloured like: x500's are its rim's reds too, x1000's each what the rainbow is on their side
FAMILY = {2: "purple", 3: "purple", 5: "purple", 10: "purple", 15: "purple", 50: "pink", 100: "red", 250: "orange", 500: "yellow"}
EMBER = ((0.88, 0.33, 0.10), (0.68, 0.17, 0.07))


# --- the pictures

def crop(layer, radius):
    """What there is of a layer, as an atlas picture, and where it is: its middle and its size (units, y up)."""
    ys, xs = np.nonzero(layer[..., 3] > 0.01)
    y0, y1, x0, x1 = ys.min() - 2, ys.max() + 3, xs.min() - 2, xs.max() + 3
    middle, unit = layer.shape[0] / 2, UNIT / radius
    place = dict(x=((x0 + x1) / 2 - middle) * unit, y=(middle - (y0 + y1) / 2) * unit, width=(x1 - x0) * unit, height=(y1 - y0) * unit)
    return atlas_picture(layer[y0:y1, x0:x1], PX / radius), place


def boxed(layer, radius):
    """A layer on the ball's box (BALL_BOX), as an atlas picture."""
    size = 2 * round(BALL_BOX * PX)
    c = (np.arange(size * 2) + 0.5) / (size * 2) * 2 * BALL_BOX - BALL_BOX
    x, y = np.meshgrid(layer.shape[1] / 2 - 0.5 + c * radius, layer.shape[0] / 2 - 0.5 + c * radius)
    clear = layer.copy()
    clear[..., :3] *= clear[..., 3:]
    out = art.sampled(clear, x, y)
    out[..., :3] /= np.maximum(out[..., 3:], 1e-4)
    return atlas_picture(out, 0.5)


def atlas_picture(rgba, scale):
    small = np.asarray(rig.resized(rgba, scale), float) / 255
    return Image.fromarray((rig.bleed(small) * 255 + 0.5).astype(np.uint8), "RGBA")


def drop_picture(light, dark, size=64):
    """A drop, round: the ink round it, its colour with a darker crescent low on the right and a shine up on the left, as on
    the balloons. (Its mesh's rings are at DROP_RINGS of its radius.)"""
    c = (np.arange(size * 4) + 0.5) / (size * 2) - 1
    x, y = np.meshgrid(c, c)
    far = np.hypot(x, y)
    rgb = np.where((np.hypot(x + 0.15, y + 0.18) > 0.60)[..., None], dark, light)
    turn = math.radians(-32)
    along, across = (x + 0.24) * math.cos(turn) + (y + 0.30) * math.sin(turn), -(x + 0.24) * math.sin(turn) + (y + 0.30) * math.cos(turn)
    shine = (along / 0.20) ** 2 + (across / 0.115) ** 2 < 1
    rgb = np.where(shine[..., None], np.array(light) * 0.12 + 0.88, rgb)
    rgb = np.where((far > DROP_RINGS[1])[..., None], INK, rgb)
    return atlas_picture(np.dstack([rgb, (far < DROP_RINGS[2]).astype(float)]), 0.25)


def two_tones(ball):
    """A ball's colour and the darker one of its shades."""
    way, far = art.disc_places(ball.shape[:2], ball.shape[1] / 2, ball.shape[0] / 2)
    disc = ball[far < 0.7 * ball.shape[0] / 2 / art.BOX][:, :3]
    light = disc @ np.array([0.3, 0.59, 0.11])
    parts = np.percentile(light, (6, 45))
    return tuple(tuple(np.median(disc[m], axis=0)) for m in (light > parts[1], light < parts[0]))


def pictures():
    """The atlas's pictures, where each skin's are (units), and which of the drops' pictures each drop is, by skin."""
    face, sheet = art.font(), art.cuts()

    def taken_apart(value):
        layers, radius = art.balloon(value, sheet[value])
        found, places = {}, {}
        for name, layer in layers.items():
            if name == "ball":
                found["ball_x%d" % value] = boxed(layer, radius)
                continue
            found["%s_x%d" % (name, value)], places[name] = crop(layer, radius)
        lettering, _ = art.number(value, radius, face)
        half = max(lettering.shape[:2]) // 2 + 4
        page = np.zeros((2 * half, 2 * half, 4))
        found["number_x%d" % value], places["number"] = crop(art.on(page, lettering), radius)
        if value == 1000:
            found["skin_x1000"] = boxed(art.over(layers["swirl"], layers["ball"]), radius)
        return found, places, layers

    with ThreadPoolExecutor(4) as pool:
        taken = dict(zip(VALUES, pool.map(taken_apart, VALUES)))
    out = {name: picture for found, _, _ in taken.values() for name, picture in found.items()}
    drops = {}
    for value, (_, _, layers) in taken.items():
        if value == 1000:
            rainbow = layers["swirl"]
            way, far = art.disc_places(rainbow.shape[:2], rainbow.shape[1] / 2, rainbow.shape[0] / 2)
            off = lambda a: np.abs((way + math.radians(a) + math.pi) % (2 * math.pi) - math.pi)
            unit = rainbow.shape[0] / 2 / art.BOX
            for k, (a, *_) in enumerate(DROPS):
                colour = np.median(rainbow[(off(a) < 0.3) & (far > 0.45 * unit) & (far < 0.75 * unit)][:, :3], axis=0)
                out["drop_x1000_%d" % (k + 1)] = drop_picture(np.clip(colour * 1.06, 0, 1), colour * np.array([0.74, 0.70, 0.86]))
            drops[value] = ["drop_x1000_%d" % (k + 1) for k in range(len(DROPS))]
            continue
        name = "drop_" + FAMILY[value]
        if name not in out:
            out[name] = drop_picture(*two_tones(layers["ball"]))
        drops[value] = [name] * len(DROPS)
    out["drop_ember"] = drop_picture(*EMBER)
    drops[500] = ["drop_ember" if k % 2 else "drop_yellow" for k in range(len(DROPS))]
    # the ink along the skin's edge as it opens: clear, ink, clear, going out
    c = (np.arange(24) + 0.5) / 24
    line = smooth(0.06, 0.20, c) * smooth(0.94, 0.80, c)
    out["lip"] = Image.fromarray((np.dstack([np.broadcast_to(INK, (8, 24, 3)), np.tile(line, (8, 1))]) * 255 + 0.5).astype(np.uint8), "RGBA")
    return out, {value: places for value, (_, places, _) in taken.items()}, drops


# --- the meshes (points in units, y up; uvs of their picture)

def ringed(rings):
    """Rings of points round the middle, each (how many, or 1: the middle), zipped to the one inside it: the triangles."""
    triangles, first = [], 0
    for inside, count in zip(rings, rings[1:]):
        start, first = first, first + inside
        if inside == 1:
            triangles += [(start, first + i, first + (i + 1) % count) for i in range(count)]
            continue
        i = j = 0
        while i < inside or j < count:
            a, b = start + i % inside, first + j % count
            if j >= count or (i < inside and (i + 1) / inside <= (j + 1) / count):
                triangles.append((a, b, start + (i + 1) % inside))
                i += 1
            else:
                triangles.append((a, b, first + (j + 1) % count))
                j += 1
    return np.array(triangles)


def round_points(rings):
    """The points of rings (how far out, how many), and their ways."""
    way = np.concatenate([2 * math.pi * np.arange(n) / n for _, n in rings])
    far = np.concatenate([np.full(n, r, float) for r, n in rings])
    return far, way


def places(far, way):
    return np.stack([far * np.cos(way), far * np.sin(way)], -1)


def mesh(points, triangles, uvs, path, width, height, vertices=None):
    flat = [round(float(v), 3) for v in points.reshape(-1)] if vertices is None else vertices
    return {"type": "mesh", "path": path, "uvs": [round(float(v), 5) for v in uvs.reshape(-1)],
            "triangles": [int(v) for v in triangles.reshape(-1)], "vertices": flat, "hull": 4,
            "width": round(width, 2), "height": round(height, 2)}


def ball_uvs(far, way):
    """Where points (how far out, radii) are on the ball's picture."""
    at = places(far, way) / (2 * BALL_BOX)
    return np.stack([0.5 + at[:, 0], 0.5 - at[:, 1]], -1)


BALL_RINGS = [(0, 1), (0.30, 8), (0.56, 16), (0.78, 24), (0.90, 24), (1.05, 24)]
SKIN_RINGS = [(s, 54) for s in (0, 0.42, 0.80, 0.90, 1.035)]
LIP = (-0.6, 0.0, 2.4, 3.2)     # the lip's rings: how far out of the skin's edge (units)
DROP_RINGS = (0, 0.72, 0.94, 1.0)   # a drop's rings on its picture: its middle, the ink's two edges, clear
# the ways from a drop's middle to the points round it (degrees from its tail's): closer together there
DROP_WAYS = [0, 8, 20, 36, 56, 78, 102, 127, 153, 180, 207, 233, 258, 282, 304, 324, 340, 352]


def rim_way(i):
    return 2 * math.pi * i / RIM


def ball_mesh(path, order, setup):
    """The skin on `body` and the points round it: the further out, the more it goes with the two points nearest."""
    far, way = round_points(BALL_RINGS)
    at = places(far * UNIT, way)
    weights = []
    for r, a in zip(far, way):
        held = min(1.0, r) ** 2
        w = np.zeros(len(order))
        w[order.index("body")] = 1 - held
        for i in range(RIM):
            off = abs((a - rim_way(i) + math.pi) % (2 * math.pi) - math.pi)
            if off < 2 * math.pi / RIM:
                w[order.index("rim_%d" % i)] = held * math.cos(off * RIM / 4) ** 2
        weights.append(w)
    size = 2 * BALL_BOX * UNIT
    vertices = rig.weighted(at, weights, [{"name": n} for n in order], setup)
    return mesh(at, ringed([n for _, n in BALL_RINGS]), ball_uvs(far, way), path, size, size, vertices)


# --- the motion

def rim_moved(out):
    """The rim's points each moved out by out(way) units."""
    return {"rim_%d" % i: {"translate": (out(rim_way(i)) * math.cos(rim_way(i)), out(rim_way(i)) * math.sin(rim_way(i)))} for i in range(RIM)}


def idle(t):
    w = 2 * math.pi / IDLE
    tip = 3.4 * math.sin(w * t + 0.5)
    give = 0.017 * math.sin(2 * w * t + 2.2)
    return {
        "float": {"translate": (1.1 * math.sin(w * t + 1.4), 3.1 * math.sin(2 * w * t)), "rotate": tip},
        "body": {"scale": (1 + give, 1 - give)},
        "gloss": {"rotate": -1.1 * tip, "translate": (0.0, -0.5 * math.sin(2 * w * t - 0.5))},
        "number": {"rotate": -0.55 * tip, "translate": (0.0, 0.7 * math.sin(2 * w * t - 0.9)), "scale": (1 - 0.5 * give, 1 + 0.5 * give)},
        **rim_moved(lambda a: 1.05 * math.sin(2 * a - 3 * w * t) + 0.30 * math.sin(3 * a + 4 * w * t + 0.8)),
    }


def faded(pose, much):
    """That much of a pose."""
    return {bone: {channel: tuple(1 + (v - 1) * much for v in value) if channel == "scale"
                   else tuple(v * much for v in value) if channel == "translate" else value * much
                   for channel, value in channels.items()} for bone, channels in pose.items()}


# how flat it is as it lands (a share of its height), and how high it is off the ground (units)
FLAT = [(0, 0), (0.055, 0.20, "out"), (0.165, -0.125), (0.285, 0.09), (0.395, -0.05), (0.50, 0.024), (0.60, -0.009), (LAND, 0)]
HOP = [(0, 0), (0.06, 0), (0.175, 7.0, "out"), (0.285, 0, "in"), (0.39, 1.6, "out"), (0.49, 0, "in"), (LAND, 0)]


def land(t):
    flat, late = keyed(FLAT, t), keyed(FLAT, max(0.0, t - 0.04))
    wide, tall = 1 + 0.8 * flat, 1 - flat
    shake = 3.4 * float(smooth(0, 0.05, t)) * math.exp(-t / 0.17) * float(smooth(LAND, 0.4, t))
    own = {
        # (its foot stays on the ground as it is squashed)
        "float": {"translate": (0.0, keyed(HOP, t) - UNIT * flat)},
        "body": {"scale": (wide, tall)},
        "gloss": {"rotate": -38 * (late - 0.4 * flat), "translate": (0.0, 9 * late)},
        "number": {"scale": ((1 + 0.55 * late) / wide, (1 - 0.65 * late) / tall),
                   "translate": (0.0, 0.45 * (keyed(HOP, max(0.0, t - 0.045)) - keyed(HOP, t)) + 12 * (flat - late))},
        "rays": {"scale": (keyed([(0, 1), (0.055, 0.98), (0.17, 1.04), (0.285, 0.99), (0.40, 1.01), (0.55, 1)], t),) * 2,
                 "rotate": keyed([(0, 0), (0.10, 9), (0.28, -5), (0.46, 2), (LAND, 0)], t)},
        **{"star_%d" % (k + 1): {"scale": (keyed([(0, 1), (0.06, 0.72), (0.20, 1.34), (0.33, 0.92), (0.46, 1.05), (0.62, 1)], t - 0.045 * k),) * 2,
                                 "rotate": (-1) ** k * keyed([(0, 0), (0.06, -10), (0.22, 22), (0.38, -8), (0.54, 0)], t - 0.045 * k)} for k in range(2)},
        # (its foot spreads out flat, then narrows as it springs up, and so on)
        **rim_moved(lambda a: -shake * math.sin(3 * a) * math.cos(27 * max(0.0, t - 0.02))),
    }
    return symbols.merge(own, faded(idle(0), float(smooth(0.2, LAND, t))))


SIZE = [(0, 1), (0.075, 0.90), (SWELL, FULL, "in")]


def swell(t):
    size = keyed(SIZE, t)
    flat = keyed([(0, 0), (0.075, 0.085), (0.145, -0.06), (0.20, 0.045), (0.25, -0.028), (SWELL, 0)], t)
    fill = float(smooth(0.09, SWELL, t))
    shake = 2.0 * float(smooth(0.07, 0.17, t)) * float(smooth(SWELL + 0.02, 0.23, t))
    wide, tall = size * (1 + flat), size * (1 - flat)
    return {
        "body": {"scale": (wide, tall)},
        "float": {"translate": (1.5 * math.sin(2 * math.pi * 13 * t) * fill * float(smooth(SWELL, 0.26, t)), 0.0)},
        "number": {"scale": ((1 + (FULL_NUMBER - 1) * fill) * (1 - 0.4 * flat), (1 + (FULL_NUMBER - 1) * fill) * (1 + 0.4 * flat))},
        "gloss": {"rotate": -16 * flat / 0.085 * (1 - fill), "scale": (1 + 0.04 * fill,) * 2},
        "rays": {"scale": (1 + 0.05 * math.sin(math.pi * fill),) * 2, "rotate": 16 * fill ** 2},
        **{"star_%d" % (k + 1): {"scale": (1 + 0.22 * fill,) * 2, "rotate": (-1) ** k * 26 * fill ** 2} for k in range(2)},
        **rim_moved(lambda a: shake * math.sin(3 * a - 62 * t) / size),
    }


def spin(t):
    osc = lambda much, times, phase: much * (math.sin(2 * math.pi * times * t / SPIN + phase) - math.sin(phase))
    return {
        "swirl": {"rotate": 360 * t / SPIN},
        "rays_spin": {"rotate": osc(5, 2, 0), "scale": (1 + osc(0.022, 4, 0),) * 2},
        "star_1_spin": {"rotate": osc(11, 3, 0), "scale": (1 + osc(0.09, 4, 0),) * 2},
        "star_2_spin": {"rotate": osc(-11, 3, 0.9), "scale": (1 + osc(0.09, 5, 2.0),) * 2},
    }


# --- the pop

def quick(t, tau):
    """Fast, then slower and slower: 0 at 0, towards 1."""
    return 1 - np.exp(-np.maximum(t, 0) / tau)


def bunches(way):
    """How much of the skin gathers that way: most at the biggest drops, down to 0 between two of them."""
    big = sorted(math.radians(a) for a, size, *_ in DROPS if size > 10)
    spots = np.array([big[-1] - 2 * math.pi] + big + [big[0] + 2 * math.pi])
    way = np.asarray(way) % (2 * math.pi)
    return 0.5 + 0.5 * np.cos(2 * math.pi * np.interp(way, spots, np.arange(len(spots))))


def opened(way, t):
    """The skin's inner and outer edge that way (units), t s after it opened: from its middle back to its rim, less where it
    gathers into a drop."""
    radius = FULL * UNIT
    hole = radius * (0.24 + 0.61 * float(quick(t, 0.017)))
    return hole * (1 - 0.17 * bunches(way) * float(smooth(0, 0.03, t))), radius * (1 + 0.09 * float(quick(t, 0.02)))


def skin_points(t):
    """The skin's points, its middle at the hole's edge and its rings keeping most of their width."""
    far, way = round_points(SKIN_RINGS)
    hole, rim = opened(way, t)
    room = rim - hole
    ring = np.minimum(0.17 * rim, 0.45 * room)      # (as thick as the rings round the ball are)
    inner = rim - ring
    out = np.where(far <= 0.80, hole + (inner - hole) * far / 0.80, inner + ring * (far - 0.80) / 0.20)
    return places(out, way)


def lip_points(t):
    count = SKIN_RINGS[0][1]
    way = np.tile(2 * math.pi * np.arange(count) / count, len(LIP))
    return places(opened(way, t)[0] + np.repeat(LIP, count), way)


def drop_ways(k):
    """The ways to the points round drop k (radians): its tail points to the middle."""
    return np.radians(np.array(DROP_WAYS) + DROPS[k][0] + 180.0)


def sector(k):
    """Half of how much of the edge is drop k's (radians): to half way to the drops beside it."""
    ways = [d[0] for d in DROPS]
    before, after = (ways[k] - ways[k - 1]) % 360, (ways[(k + 1) % len(ways)] - ways[k]) % 360
    return math.radians((before + after) / 4)


def drop_place(k, t):
    """How far from the middle drop k is, t s after the pop."""
    return EDGE + DROPS[k][2] * float(0.76 * quick(t - BROKEN, 0.040) + 0.42 * quick(t - BROKEN, 0.24))


def drop_shape(k, t):
    """Drop k's points round its own middle, t s after the pop: its piece of the skin's edge (a curved bean), drawing together
    into a round drop, its tail behind it as long as it goes fast. The ink round it is as wide all the way."""
    a, size, _, _ = DROPS[k]
    a, at, since = math.radians(a), drop_place(k, t), t - BROKEN
    drawn = float(smooth(-0.016, 0.045, since))
    half = sector(k) * 0.86 * (1 - drawn)
    thick = GATHERED + (size - GATHERED) * drawn
    half -= min(half, thick / at) * 0.9     # (its round ends are in its share too)
    tail = (1.2 * size + 0.40 * DROPS[k][2]) * float(smooth(-0.010, 0.022, since)) * math.exp(-max(0.0, since - 0.012) / 0.05)
    ways = drop_ways(k)
    far = np.linspace(0, 46, 231)
    x = at * math.cos(a) + far[None, :] * np.cos(ways)[:, None]
    y = at * math.sin(a) + far[None, :] * np.sin(ways)[:, None]
    # how far each place is out of the bean ...
    off = (np.arctan2(y, x) - a + math.pi) % (2 * math.pi) - math.pi
    held = np.clip(off, -half, half)
    bean = np.hypot(x - at * np.cos(a + held), y - at * np.sin(a + held)) - thick
    # ... and out of the tail, thinner towards its end; the two run together
    along = np.clip((at - (x * math.cos(a) + y * math.sin(a))) / max(tail, 1e-3), 0, 1)
    behind = np.hypot(x - (at - tail * along) * math.cos(a), y - (at - tail * along) * math.sin(a)) - thick * (0.94 - 0.80 * along)
    near = np.clip(0.5 + 0.5 * (behind - bean) / 4.0, 0, 1)
    out = behind + (bean - behind) * near - 4.0 * near * (1 - near)

    def edge(level):
        inside = out < level
        last = inside.shape[1] - 1 - np.argmax(inside[:, ::-1], 1)
        last = np.clip(np.where(inside.any(1), last, 0), 0, len(far) - 2)
        rows = np.arange(len(ways))
        v0, v1 = out[rows, last], out[rows, last + 1]
        return far[last] + np.clip((level - v0) / np.maximum(v1 - v0, 1e-6), 0, 1) * (far[1] - far[0])

    whole = edge(0.0)
    ink = min(INK_WIDTH, 0.30 * size)
    fill = np.maximum(edge(-ink), 0.22 * whole)
    rings = [np.zeros(1), fill, whole, whole + 0.6]
    return np.concatenate([places(r, np.zeros(1) if len(r) == 1 else ways) for r in rings])


def burst_bones(t):
    pose = {"body": {"scale": (FULL, FULL)}, "gloss": {"scale": (1 + 0.16 * float(quick(t, 0.02)),) * 2},
            "rays": {"scale": (1 + 0.10 * float(quick(t, 0.02)),) * 2, "rotate": 16.0}}
    for k, (a, _, _, gone) in enumerate(DROPS):
        since = max(0.0, t - BROKEN)
        at, way = drop_place(k, max(t, BROKEN)), math.radians(a)
        size = 1 - float(smooth(gone - 0.17, gone, t)) ** 1.5
        # (how far from where the skeleton has it: at rest it is on the middle)
        pose["drop_%d" % (k + 1)] = {"translate": (at * math.cos(way), at * math.sin(way) - 340 * since ** 2), "scale": (size, size)}
    for k, (name, (x, y)) in enumerate(STARS.items()):
        far = 46 * float(quick(t, 0.09))
        out = math.hypot(x, y)
        size = 1.22 * (1 - float(smooth(0.18, 0.36, t)) ** 1.5)
        pose[name] = {"translate": (far * x / out, far * y / out - 90 * t ** 2), "rotate": (-1) ** k * (26 + 150 * float(quick(t, 0.14))),
                      "scale": (size, size)}
    return pose


# --- the skeleton

def deformed(setup, at, times, tol=0.2):
    """Spine deform keys from at(t) (points), as few as keep every point within `tol` units."""
    moves = np.array([(at(float(t)) - setup) for t in times]).reshape(len(times), -1)
    return [{"time": round(float(times[k]), 4), "vertices": [round(float(v), 1) + 0.0 for v in moves[k]]} for k in symbols.thin(np.array(times), moves, tol)]


def region(place, path, bone=(0.0, 0.0)):
    return {"path": path, "x": round(place["x"] - bone[0], 2), "y": round(place["y"] - bone[1], 2),
            "width": round(place["width"], 2), "height": round(place["height"], 2)}


def build(made=None):
    rig.NAME, rig.OUT_DIR, rig.PAGE_W = NAME, OUT_DIR, PAGE_W
    atlas, where, drops = made or pictures()
    rig.write_atlas(atlas)

    # --- the bones
    lower = -art.LOWER * 2 * UNIT
    bones = [{"name": "root"}, {"name": "float", "parent": "root"}, {"name": "body", "parent": "float"}]
    bones += [{"name": "rim_%d" % i, "parent": "body", "x": round(UNIT * math.cos(rim_way(i)), 3), "y": round(UNIT * math.sin(rim_way(i)), 3)} for i in range(RIM)]
    bones += [{"name": "rays", "parent": "body"}, {"name": "rays_spin", "parent": "rays"}, {"name": "swirl", "parent": "body"},
              {"name": "gloss", "parent": "body"}, {"name": "number", "parent": "body", "y": round(lower, 2)}]
    for name, (x, y) in STARS.items():
        bones += [{"name": name, "parent": "body", "x": round(x * UNIT, 2), "y": round(y * UNIT, 2)}, {"name": name + "_spin", "parent": name}]
    bones += [{"name": "drop_%d" % (k + 1), "parent": "root"} for k in range(len(DROPS))]
    order = [b["name"] for b in bones]
    setup = rig.posed(bones, {})

    # --- the slots, back to front
    at_rest = [("rays", "rays_spin"), ("swirl", "swirl"), ("ball", "body"), ("gloss", "gloss"), ("number", "number"),
               ("star_1", "star_1_spin"), ("star_2", "star_2_spin")]
    names = ["drop_%d" % (k + 1) for k in range(len(DROPS))]
    slots = [{"name": slot, "bone": bone, "attachment": slot} for slot, bone in at_rest[:3]]
    slots += [{"name": "skin", "bone": "root"}, {"name": "lip", "bone": "root"}]
    slots += [{"name": slot, "bone": bone, "attachment": slot} for slot, bone in at_rest[3:5]]
    slots += [{"name": name, "bone": name} for name in names]
    slots += [{"name": slot, "bone": bone, "attachment": slot} for slot, bone in at_rest[5:]]

    # --- the shapes (the first skin's: the others' are linked to them, and move with them)
    first = "x%d" % VALUES[0]
    far, way = round_points(SKIN_RINGS)
    lip_uvs = np.stack([np.repeat([0.02, 0.24, 0.76, 0.98], SKIN_RINGS[0][1]), np.full(SKIN_RINGS[0][1] * len(LIP), 0.5)], -1)
    size = 2 * BALL_BOX * UNIT
    drop_uvs = []
    for k in range(len(DROPS)):
        at = np.concatenate([np.zeros((1, 2))] + [places(r, drop_ways(k)) for r in DROP_RINGS[1:]])
        drop_uvs.append(np.stack([0.5 + at[:, 0] / 2, 0.5 - at[:, 1] / 2], -1))
    drop_setup = [drop_shape(k, BURST) for k in range(len(DROPS))]
    shapes = {
        "ball": ball_mesh("ball_" + first, order, setup),
        "skin": mesh(skin_points(0), ringed([n for _, n in SKIN_RINGS]), ball_uvs(far, way), "ball_" + first, size, size),
        **{name: mesh(drop_setup[k], ringed([1] + [len(DROP_WAYS)] * (len(DROP_RINGS) - 1)), drop_uvs[k], drops[VALUES[0]][k], 2 * DROPS[k][1], 2 * DROPS[k][1])
           for k, name in enumerate(names)},
    }
    lip = mesh(lip_points(0), ringed([SKIN_RINGS[0][1]] * len(LIP)), lip_uvs, "lip", 24, 8)

    skins = []
    for value in VALUES:
        name, shown = "x%d" % value, {}
        for slot, bone in at_rest:
            if slot in where[value]:
                spot = STARS.get(slot)
                own = (spot[0] * UNIT, spot[1] * UNIT) if spot else (0.0, 0.0)
                shown[slot] = {slot: region(where[value][slot], "%s_x%d" % (slot, value), own)}
        for slot, shape in shapes.items():
            path = drops[value][names.index(slot)] if slot in names else "skin_x1000" if slot == "skin" and value == 1000 else "ball_" + name
            linked = {"type": "linkedmesh", "skin": first, "parent": slot, "path": path, "width": shape["width"], "height": shape["height"]}
            shown[slot] = {slot: shape if name == first else linked}
        skins.append({"name": name, "attachments": shown})

    # --- the animations
    opening = [0, 1 / 120, 1 / 60, 3 / 120, BROKEN]
    drawing = [BROKEN + k / FPS for k in range(round((0.26 - BROKEN) * FPS))] + [0.28]
    held = lambda slot, *keys: {slot: {"attachment": [{"time": t, "name": n} for t, n in keys]}}
    burst = {
        "slots": {
            **{slot: {"attachment": [{"time": 0, "name": None}]} for slot in ("ball", "swirl", "number")},
            **held("rays", (0, "rays"), (BROKEN, None)), **held("gloss", (0, "gloss"), (0.012, None)),
            **held("skin", (0, "skin"), (BROKEN, None)), **held("lip", (0, "lip"), (BROKEN, None)),
            **{name: {"attachment": [{"time": BROKEN, "name": name}, {"time": DROPS[k][3], "name": None}]} for k, name in enumerate(names)},
        },
        "bones": symbols.timelines(burst_bones, BURST),
        "attachments": {
            "default": {"lip": {"lip": {"deform": deformed(lip_points(0), lip_points, opening)}}},
            first: {"skin": {"skin": {"deform": deformed(skin_points(0), skin_points, opening)}},
                    **{name: {name: {"deform": deformed(drop_setup[k], lambda t, k=k: drop_shape(k, t), drawing)}} for k, name in enumerate(names)}},
        },
    }
    skeleton = {
        "skeleton": {"spine": symbols.SPINE_VERSION, "x": -UNIT, "y": -UNIT, "width": 2 * UNIT, "height": 2 * UNIT, "fps": FPS, "images": "", "audio": ""},
        "bones": bones, "slots": slots,
        "skins": [{"name": "default", "attachments": {"lip": {"lip": lip}}}] + skins,
        "animations": {
            "land": {"bones": symbols.timelines(land, LAND)}, "idle": {"bones": symbols.timelines(idle, IDLE)},
            "spin": {"bones": symbols.timelines(spin, SPIN)}, "swell": {"bones": symbols.timelines(swell, SWELL)}, "burst": burst,
        },
    }
    with open(os.path.join(OUT_DIR, NAME + ".json"), "w", newline="\n") as f:
        json.dump(skeleton, f, separators=(",", ":"))
    print("%s.json %d KB, %d bones, %d slots" % (NAME, rig.size_of(".json"), len(bones), len(slots)))


if __name__ == "__main__":
    build()
