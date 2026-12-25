"""LSD Bunny's logo for the loading screen (Logo.svelte), from the user's lsdbunnylogo.png: cut into its parts as a Spine
4.2 skeleton that moves, static/assets/spines/logo/logo.json, logo.atlas and logo.webp; and the pictures of the loading
bar under it in the same crayon (LoadingBar.svelte), static/assets/loading-bar/.

The parts, back to front (PARTS): the smoke, the two big mushrooms, the two small ones, the leaves, the letters of LSD
and those of BUNNY. The picture's dark outlines split it into pieces of colour; each part is the pieces its points are
in (the smoke all the rest) with the outline round them (RING), so every part has its whole outline to itself. What the
parts hide of each other is painted in, in the logo's own colours and grain: the smoke behind the letters, the outlines
behind what is in front of them, and the undersides of L, S and D behind BUNNY. Laid over each other they are the picture.

The skeleton: 1 unit = 1 px of the picture, its middle at 0, 0. Each part is a grid mesh. The smoke's follow the middle of
each of its swirls, most in the middle and not at all at the rim, so they wind and unwind; a mushroom's cap, a letter's
top and each blade of the leaves hang on bones of their own, on springs (bunny-motion.py's Take).
- `idle` (IDLE s, looping): the smoke curls and drifts, the mushrooms and the leaves sway, LSD floats, each letter in its
  own time, and once a loop a hop runs through BUNNY.
- `intro` (INTRO s): what it adds to the idle as the logo comes in, ending at nothing, to play on top of it
  (playOnTop.ts): BUNNY hops up letter by letter, L, S and D fall on it one after another, and with the last the smoke
  bursts out from behind them, its swirls unwinding, the leaves and the mushrooms coming up out of it. So front to back:
  nothing the parts hide of each other shows.

The bar (BAR, twice its size on screen): the track, the frame round it, the fill (FILL px that repeat, LoadingBar.svelte
moves them along: yellow with flames of pink, as L, S and D are) and one of the mushrooms, that rides at its front.

And static/assets/logo-shadow.webp: the soft shadow it casts on the room's wall, where it hangs in the game (RoomLogo.svelte),
made as the frame's (board-art.py): WALL_SHADOW, SHADOW_PAD px wider than the picture all round, a SHADOW_SHRINKth of its size.

Run with any Python with numpy and Pillow (e.g. math-sdk's env): python logo-spine.py (~35 s)
"""
import importlib.util, json, math, os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "lsdbunnylogo.png")
ASSETS = os.path.join(HERE, "..", "static", "assets")
NAME = "logo"


def load(file):
    """A script beside this one (their names aren't Python's)."""
    spec = importlib.util.spec_from_file_location(file.replace("-", "_"), os.path.join(HERE, file + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


rig, motion = load("bunny-spine"), load("bunny-motion")
blur, dilate, erode, smooth, ease_curve = rig.blur, rig.dilate, rig.erode, rig.smooth, motion.ease_curve

ATLAS_SCALE = 0.69      # the picture's size in the atlas (it shows at ~0.5 of its size, twice that on a sharp screen)
PAGE_W = 2048
CELL = {"smoke": 26}    # the meshes' cells, px: small where the smoke winds, 44 for the rest

# its shadow on the wall: its shape moved right and down, blurred, that dark (px of the picture): close under it, and wider
WALL_SHADOW = [(21, 58, 40, 0.7), (42, 120, 95, 0.65)]
SHADOW_COLOR = (13, 4, 23)
SHADOW_PAD, SHADOW_SHRINK = 324, 6

# The parts but the smoke, back to front: points (px of the picture) in the pieces of colour that are theirs, where it
# stands (what it turns and squashes round) and where its top's bone is
PARTS = {
    "mush_L": {"in": [(230, 300), (260, 490)], "at": (262, 545), "top": (238, 400)},
    "mush_R": {"in": [(1600, 360), (1480, 590)], "at": (1500, 640), "top": (1560, 430)},
    "mushlet_L": {"in": [(215, 575)], "at": (232, 712), "top": (218, 630)},
    "mushlet_R": {"in": [(1570, 590)], "at": (1545, 708), "top": (1562, 640)},
    "leaf_L": {"in": [(385, 430), (330, 465), (290, 520), (320, 575)], "at": (405, 505)},
    "leaf_R": {"in": [(1385, 400), (1430, 470), (1330, 495), (1470, 520)], "at": (1385, 512)},
    "L": {"in": [(470, 430)], "at": (555, 500), "top": (545, 290)},
    "S": {"in": [(800, 200)], "at": (850, 500), "top": (840, 290)},
    "D": {"in": [(1060, 230)], "at": (1165, 500), "top": (1165, 290)},
    "B": {"in": [(400, 560)], "at": (470, 795), "top": (470, 600)},
    "U": {"in": [(620, 620)], "at": (697, 775), "top": (697, 610)},
    "N": {"in": [(840, 600)], "at": (900, 780), "top": (900, 610)},
    "N2": {"in": [(1040, 620)], "at": (1120, 792), "top": (1120, 610)},
    "Y": {"in": [(1310, 620)], "at": (1305, 788), "top": (1318, 610)},
}
LSD, BUNNY = ("L", "S", "D"), ("B", "U", "N", "N2", "Y")
MUSHROOMS = ("mush_L", "mush_R", "mushlet_L", "mushlet_R")
# the leaves' blades: where each one's tip is
BLADES = {"leaf_L": [(372, 392), (272, 430), (248, 546), (318, 592)],
          "leaf_R": [(1412, 312), (1476, 436), (1532, 540), (1300, 520), (1344, 438)]}
# the smoke's swirls and tails: the middle, how far round it moves with it, and how far the middle winds (degrees)
SWIRLS = {
    "swirl_L": ((548, 100), 118, 26), "hump_L": ((350, 190), 110, 9), "swirl_R": ((1246, 100), 118, -26),
    "swirl_R2": ((1470, 246), 100, -24), "tail_L": ((262, 700), 90, 8), "tail_R": ((1470, 700), 100, -8),
    "low": ((930, 830), 120, 6),
}
RING = {"leaf": 13, "mush": 17, "letter": 19}   # how wide the outlines are, px
RIM = 7                 # how much wider they are along the logo's outside
ROUNDED = (75, 34)      # L, S and D go on behind BUNNY: their undersides rounded off over this many px across, and down
SMOKE_IN = (12, 9)      # the smoke behind the letters stops this far in from the logo's edge, and is edged this wide
SMOKE_UNDER = 34        # it goes on this far under the mushrooms and the leaves
GRAIN = (36, 26)        # painted grain is squares of the logo's own this big, one every so many px
MARKER = ("mushlet_R", 15, 128)         # the part riding on the loading bar, how wide its outline is, how tall it is

IDLE = 6.0
HOP, HOP_EVERY = 3.2, 0.13              # when the hop starts in BUNNY, and from letter to letter
INTRO = 2.3
# when each part comes in, in the intro
COMES = {"B": 0.20, "U": 0.28, "N": 0.36, "N2": 0.44, "Y": 0.52, "L": 0.56, "S": 0.68, "D": 0.80, "smoke": 1.06,
         "leaf_L": 1.10, "leaf_R": 1.16, "mushlet_L": 1.14, "mushlet_R": 1.22, "mush_L": 1.20, "mush_R": 1.28}
FALL = 0.30             # how long L, S and D fall


def kind(part):
    return "mush" if part in MUSHROOMS else "leaf" if part in BLADES else "letter"


# ---------------------------------------------------------------- cutting it

def numbered(m):
    """The mask's pieces (what hangs together side by side), each with a number of its own; 0 outside."""
    def along(number, on):
        """The highest number of each stretch along the rows, all over it."""
        starts = np.ones(on.shape, bool)
        starts[:, 1:] = on[:, 1:] != on[:, :-1]
        at = np.flatnonzero(starts)
        most = np.maximum.reduceat(number.ravel(), at)
        return np.repeat(most, np.diff(np.append(at, number.size))).reshape(on.shape) * on

    number = np.where(m, np.arange(1, m.size + 1).reshape(m.shape), 0)
    while True:
        new = along(along(number, m).T, m.T).T
        if (new == number).all():
            return number
        number = new


def grain(bumps, clean, shape, seed):
    """The logo's own crayon grain (bumps, where the mask `clean` is nothing but that) over a picture of this shape:
    how much lighter or darker each px is (spread 1). It goes on from the right edge into the left if the picture is a
    multiple of GRAIN[1] px wide."""
    rng = np.random.default_rng(seed)
    size, step = GRAIN
    u = (np.arange(size - step) + 0.5) / (size - step) * math.pi / 2
    ramp = np.concatenate([np.sin(u), np.ones(2 * step - size), np.cos(u)])
    ys, xs = np.nonzero(erode(clean, int(0.75 * size)))
    rows, cols = (math.ceil(n / step) for n in shape)
    out, k = np.zeros((rows * step, cols * step)), size // 2
    for j in range(rows):
        for i in range(cols):
            n = rng.integers(len(ys))
            patch = bumps[ys[n] - k:ys[n] + k, xs[n] - k:xs[n] + k]
            at = np.ix_((j * step + np.arange(size)) % out.shape[0], (i * step + np.arange(size)) % out.shape[1])
            out[at] += (patch - patch.mean()) * ramp[:, None] * ramp
    out = out[:shape[0], :shape[1]]
    return out / out.std()


def rounded_off(m, under):
    """The mask gone on down where `under` is, its underside rounded off (ROUNDED)."""
    rows = np.arange(m.shape[0])[:, None]
    low = np.where(m.any(0), m.shape[0] - 1 - m[::-1].argmax(0), -999).astype(float)      # each column's lowest px
    across, down = ROUNDED
    beside = np.pad(low, across, constant_values=-999)
    lowest = np.max([beside[across + d:across + d + len(low)] - down * (d / across) ** 2 for d in range(-across, across + 1)],
                    axis=0)
    return m | (rows > low) & (rows <= lowest) & (low >= 0) & under


def cut():
    """The logo's parts, the smoke first, each a picture and where its top left corner is (px); what rides on the loading
    bar; and its crayons, to paint with: paint(colour, shape, seed, light) gives a picture of this shape in one."""
    rgba = np.asarray(Image.open(SOURCE).convert("RGBA"), float) / 255
    rgba[..., 3] = np.clip((rgba[..., 3] - 0.08) / 0.92, 0, 1)            # its edge's faint specks
    H, W = rgba.shape[:2]
    alpha = rgba[..., 3]
    solid = alpha > 0.5
    even = np.dstack([blur(rgba[..., i] * alpha, 2) for i in range(3)]) / np.maximum(blur(alpha, 2), 1e-3)[..., None]
    number = numbered((even.max(2) > 0.47) & (blur(alpha, 2) > 0.6))
    size = np.bincount(number.ravel())
    size[0] = 0

    body = {}
    for name, part in PARTS.items():
        ids = {int(number[y, x]) for x, y in part["in"]}
        assert 0 not in ids and all(size[i] > 250 for i in ids), (name, ids)
        body[name] = np.isin(number, list(ids))
    taken = np.any(list(body.values()), axis=0)
    colours = (size > 250)[number]
    smoke = colours & ~taken

    # its crayons: each colour's mean and how far its grain goes from it
    rough = rgba[..., :3] - even
    red, green, blue = (even[..., i] for i in range(3))
    letter = np.any([body[n] for n in LSD], axis=0)
    crayons = {name: (even[m].mean(0), rough[m].std(0)) for name, m in {
        "plum": solid & (even.max(2) < 0.3), "purple": smoke, "yellow": letter & (green > 0.7) & (blue < 0.3),
        "pink": letter & (red > 0.8) & (green < 0.45)}.items()}
    bumps = rough @ np.array([0.3, 0.6, 0.1])

    def paint(colour, shape, seed, light=1.0):
        mean, spread = crayons[colour] if isinstance(colour, str) else colour
        return np.clip(mean * light + spread * grain(bumps, smoke, shape, seed)[..., None], 0, 1)

    # the parts, front to back: each with the outline round it, and more of it where the parts in front hide it
    ink = paint("plum", (H, W), 3)
    outside = dilate(~solid, RIM + 2)
    out, fronts, bunny = {}, np.zeros((H, W), bool), np.zeros((H, W), bool)
    for name in reversed(PARTS):
        ys, xs = np.nonzero(body[name])
        x0, x1 = max(0, xs.min() - 48), min(W, xs.max() + 49)
        y0, y1 = max(0, ys.min() - 48), min(H, ys.max() + 49)
        box, wide = np.s_[y0:y1, x0:x1], RING[kind(name)]
        mine, pic = body[name][box], rgba[box].copy()
        others = (dilate(taken[box] & ~mine, 2) | smoke[box]) & ~dilate(mine, 2)
        own = (dilate(mine, wide) | dilate(mine, wide + RIM) & outside[box]) & ~others & (alpha[box] > 0)
        own &= rig.opened(own, 8) | dilate(mine, 4)                       # no thorns where outlines meet
        inked, whole = np.dstack([ink[box], np.ones(mine.shape)]), mine
        if name in LSD:
            whole = rounded_off(mine, dilate(bunny[box], 3))
            near = sum(k * np.dstack([blur(even[box][..., i] * mine, r) for i in range(3)] + [blur(mine.astype(float), r)])
                       for k, r in ((1, 10), (0.02, 40)))
            near = near[..., :3] / np.maximum(near[..., 3:], 1e-6)
            more = whole & ~mine
            pic[more] = np.dstack([paint((near, crayons["pink"][1]), mine.shape, 9), np.ones(mine.shape)])[more]
        hidden = dilate(whole, wide) & erode(fronts[box], 2) & ~own & ~whole
        pic[hidden] = inked[hidden]
        if name in LSD:                                                   # the old outline where it goes on
            line = dilate(whole, wide) & ~dilate(mine, 3) & erode(bunny[box], 2) & ~whole
            pic[line] = inked[line]
            hidden |= line
        pic[..., 3] *= np.clip(blur((own | whole | hidden).astype(float), 1), 0, 1)
        out[name] = pic, (x0, y0)
        fronts[box] |= own
        if name in BUNNY:
            bunny[box] |= own

    # what rides on the loading bar, on its own: with an outline all round
    name, wide, _ = MARKER
    ys, xs = np.nonzero(body[name])
    box = np.s_[ys.min() - 24:ys.max() + 25, xs.min() - 24:xs.max() + 25]
    mine = body[name][box]
    marker = np.where(rig.fill_holes(dilate(mine, 4))[..., None], rgba[box][..., :3], ink[box])
    marker = np.dstack([marker, np.clip(blur(dilate(mine, wide).astype(float), 1), 0, 1)])

    # the smoke: as drawn where nothing is in front of it, going on behind the letters and a little behind the rest
    letters = np.any([dilate(body[n], RING["letter"]) for n in LSD + BUNNY], axis=0)
    dark = solid & (even.max(2) < 0.35) & ~dilate(colours, 2)
    shows = solid & ~fronts & (~dilate(fronts, 3) | dark)
    inner = erode(solid, SMOKE_IN[0])
    whole = blur((shows | letters | dilate(smoke & shows, SMOKE_UNDER)).astype(float), 9) > 0.5
    whole = shows | inner & rig.fill_holes(whole | shows)
    purple = smoke & shows
    near, far = (np.dstack([blur(even[..., i] * purple, r) for i in range(3)] + [blur(purple.astype(float), r)])
                 for r in (26, 130))
    colour = near + 0.03 * far
    colour = paint((colour[..., :3] / np.maximum(colour[..., 3:], 1e-6), crayons["purple"][1]), (H, W), 7)
    edge = np.clip(blur((whole & ~erode(whole, SMOKE_IN[1]) & ~shows).astype(float), 1), 0, 1)[..., None]
    colour = colour * (1 - edge) + ink * edge
    k = np.clip(blur(shows.astype(float), 1), 0, 1)[..., None]
    k = np.where(shows[..., None], np.maximum(k, 0.5), k * 0.5)
    base = np.dstack([np.clip(colour * (1 - k) + rgba[..., :3] * k, 0, 1),
                      np.where(shows, alpha, np.clip(blur(whole.astype(float), 1), 0, 1))])
    return {"smoke": (base, (0, 0)), **{name: out[name] for name in PARTS}}, marker, paint


# ---------------------------------------------------------------- the skeleton

def unit(p, middle):
    return p[0] - middle[0], middle[1] - p[1]


def shares(name, px, py):
    """Which bones a part's points follow, and how much."""
    if name == "smoke":
        w = {"smoke": np.ones(len(px))}
        for swirl, ((x, y), wide, _) in SWIRLS.items():
            k = smooth(1.0, 0.12, np.hypot(px - x, py - y) / wide)
            w = {**{b: v * (1 - k) for b, v in w.items()}, swirl: k}
        return w
    part = PARTS[name]
    if name in BLADES:
        # a point is on the blade it is nearest, the more the further out it is
        x, y = part["at"]
        far = np.stack([rig.to_segment(px, py, (x, y), tip) for tip in BLADES[name]])
        near = np.exp(-(far - far.min(axis=0)) / 7)
        near /= near.sum(axis=0)
        out = smooth(10, 70, np.hypot(px - x, py - y))
        return {name: 1 - out, **{f"{name}{k + 1}": near[k] * out for k in range(len(near))}}
    foot, top = part["at"][1], part["top"][1]
    k = smooth(foot - 0.25 * (foot - top), top - 0.35 * (foot - top), py)
    return {name: 1 - k, name + "_top": k}


def skeleton_bones(middle):
    where = {"root": middle, "smoke": middle, **{n: s[0] for n, s in SWIRLS.items()}}
    parent = {"smoke": "root", **{n: "smoke" for n in SWIRLS}}
    for name, part in PARTS.items():
        where[name], parent[name] = part["at"], "root"
        if "top" in part:
            where[name + "_top"], parent[name + "_top"] = part["top"], name
        for k in range(len(BLADES.get(name, ()))):
            where[f"{name}{k + 1}"], parent[f"{name}{k + 1}"] = part["at"], name
    bones = [{"name": "root"}]
    for name, up in parent.items():
        (x, y), (ux, uy) = unit(where[name], middle), unit(where[up], middle)
        bones.append({"name": name, "parent": up, "x": round(x - ux, 2), "y": round(y - uy, 2)})
    return bones


# ---------------------------------------------------------------- its animations

def hang(take):
    """The tops of the mushrooms and the letters, and the leaves' blades, on springs."""
    for name in PARTS:
        if name in BLADES:
            for k, (x, y) in enumerate(BLADES[name]):
                ax, ay = PARTS[name]["at"]
                take.spring(f"{name}{k + 1}", 2.6 + 0.25 * k, 0.3, 260, 0.6, math.degrees(math.atan2(ay - y, x - ax)), 16)
        elif name in MUSHROOMS:
            take.spring(name + "_top", 2.3 if "let" not in name else 2.9, 0.26, 260, 0.8, 90, 12)
        else:
            take.spring(name + "_top", 3.2, 0.3, 420, 0.7, 90, 8)


def idle(bones):
    take = motion.Take(bones, IDLE, loop=True)
    t, w, sin = take.t, 2 * math.pi / IDLE, np.sin
    turn, move, scale = take.turn, take.move, take.scale
    still = 0 * t
    move["root"] = (still, 4 * sin(2 * w * t))
    scale["smoke"] = (1 + 0.008 * sin(w * t), 1 + 0.012 * sin(w * t + 0.8))
    for k, (name, (_, _, winds)) in enumerate(SWIRLS.items()):
        turn[name] = winds * sin(w * t + 1.3 * k)
        move[name] = (5 * sin(w * t + 1.3 * k + 1.9), 4 * sin(2 * w * t + 0.9 * k))
    for k, name in enumerate(MUSHROOMS):
        small, side = "let" in name, 1 if name.endswith("_L") else -1
        turn[name] = side * (2.4 if small else 1.7) * sin(2 * w * t + 0.9 * k)
        turn[name + "_top"] = side * (2.6 if small else 1.8) * sin(2 * w * t + 0.9 * k - 0.9)
        breath = (0.022 if small else 0.014) * sin(4 * w * t + 1.7 * k)
        scale[name] = (1 - 0.7 * breath, 1 + breath)
    for name, blades in BLADES.items():
        turn[name] = 1.6 * sin(2 * w * t + (0.4 if name == "leaf_L" else 2.0))
        for k in range(len(blades)):
            turn[f"{name}{k + 1}"] = 2.6 * sin(2 * w * t + 1.1 * k) + 1.4 * sin(4 * w * t + 2.3 * k)
    for k, name in enumerate(LSD):
        move[name] = (2 * sin(w * t + 2.1 * k), 6 * sin(2 * w * t - 1.0 * k))
        turn[name] = 1.3 * sin(2 * w * t - 1.0 * k - 0.8)
        turn[name + "_top"] = 1.2 * sin(2 * w * t - 1.0 * k - 1.6)
        swell = 0.012 * sin(2 * w * t - 1.0 * k + 0.6)
        scale[name] = (1 + swell, 1 + swell)
    for k, name in enumerate(BUNNY):
        at = HOP + HOP_EVERY * k
        y, squash = hop(t, at, 30)
        move[name] = (still, 2.5 * sin(2 * w * t - 0.8 * k) + y)
        turn[name] = 0.7 * sin(2 * w * t - 0.8 * k + 1.0)
        turn[name + "_top"] = 1.0 * sin(2 * w * t - 0.8 * k) + ease_curve(t, [
            (0, 0), (at + 0.12, 0), (at + 0.3, 3.5 * (-1) ** k), (at + 0.62, -2 * (-1) ** k), (at + 1.0, 0), (IDLE, 0)])
        scale[name] = (1 - 0.75 * squash, 1 + squash)
    hang(take)
    return {"bones": take.work_out().spine()}


def hop(t, at, high):
    """A hop starting at `at`: how high it is up to `high`, and how much taller it is (less than 0: squashed down)."""
    y = ease_curve(t, [(-1, 0), (at + 0.13, 0), (at + 0.31, high), (at + 0.5, 0), (at + 0.62, 0.16 * high), (at + 0.74, 0),
                       (IDLE + 1, 0)], soft=0.016)
    squash = ease_curve(t, [(-1, 0), (at, 0), (at + 0.12, -0.08), (at + 0.22, 0.09), (at + 0.33, 0.02), (at + 0.46, 0.06),
                            (at + 0.55, -0.08), (at + 0.68, 0.03), (at + 0.84, -0.01), (at + 1.0, 0), (IDLE + 1, 0)],
                        soft=0.018)
    return y, squash


def intro(bones):
    take = motion.Take(bones, INTRO, loop=False)
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    still = 0 * t

    def after(at, *keys, soft=0.016):
        """A curve through keys at times from `at` on, holding its first value before and its last after."""
        return ease_curve(t, [(-1, keys[0][1]), *[(at + k, v) for k, v in keys], (INTRO + 1, keys[-1][1])], soft)

    # L, S and D fall on BUNNY, faster and faster; each landing squashes what is under it and shakes it all
    bump, pressed = still, {name: still for name in BUNNY}
    for name in LSD:
        at, lands = COMES[name], COMES[name] + FALL
        fall = [(FALL * u, 900 * (1 - u * u)) for u in (0, 0.25, 0.5, 0.7, 0.85, 0.94, 1)]
        bounce = [(FALL + 0.12, 28), (FALL + 0.24, 0), (FALL + 0.31, 5), (FALL + 0.38, 0)]
        move[name] = (still, after(at, *fall, *bounce, soft=0.008))
        tall = after(lands, (-0.2, 1.1), (-0.02, 1.1), (0.05, 0.8), (0.15, 1.07), (0.26, 0.95), (0.38, 1.02), (0.5, 1),
                     soft=0.012)
        scale[name] = (1 - 0.8 * (tall - 1), tall)
        turn[name] = after(at, (0, {"L": 10, "S": -8, "D": -10}[name]), (FALL, 0), (FALL + 0.12, -2), (FALL + 0.26, 0))
        bump = bump - after(lands, (0, 0), (0.05, 9), (0.16, -4), (0.28, 1.5), (0.4, 0))
        for under in BUNNY:
            near = float(smooth(330, 90, abs(PARTS[under]["at"][0] - PARTS[name]["at"][0])))
            pressed[under] = pressed[under] + near * after(lands, (0, 0), (0.05, -0.1), (0.17, 0.04), (0.3, -0.015), (0.42, 0))
    move["root"] = (still, bump)
    for k, name in enumerate(BUNNY):
        at = COMES[name]
        size = after(at, (0, 0), (0.16, 1.06), (0.26, 1), soft=0.014)
        y = after(at, (0, -70), (0.17, 46), (0.33, 0), (0.43, 9), (0.52, 0), soft=0.014)
        squash = pressed[name] + after(at, (0, 0.12), (0.12, 0.12), (0.24, 0.03), (0.37, -0.15), (0.5, 0.06),
                                       (0.64, -0.02), (0.78, 0))
        move[name], scale[name] = (still, y), (size * (1 - 0.75 * squash), size * (1 + squash))
        turn[name] = (-1) ** k * after(at, (0, 14), (0.2, -5), (0.36, 1.5), (0.52, 0))

    # the smoke bursts out from behind them, its swirls unwinding, and the rest comes up out of it
    puff = after(COMES["smoke"], (0, 0.5), (0.26, 1.07), (0.42, 0.975), (0.6, 1.01), (0.8, 1), soft=0.03)
    scale["smoke"] = (puff, puff)
    for k, (name, (_, _, winds)) in enumerate(SWIRLS.items()):
        wound = -math.copysign(1, winds) * (115 if abs(winds) > 20 else 40)
        turn[name] = after(COMES["smoke"] + 0.03 * k, (0, wound), (0.42, -0.11 * wound), (0.66, 0.045 * wound), (0.9, 0),
                           soft=0.04)
    for name in MUSHROOMS:
        at, side = COMES[name], 1 if name.endswith("_L") else -1
        tall = after(at, (0, 0), (0.17, 1.2), (0.3, 0.9), (0.44, 1.05), (0.6, 0.985), (0.76, 1))
        wide = after(at, (0, 0), (0.17, 0.86), (0.3, 1.09), (0.44, 0.965), (0.6, 1.01), (0.76, 1))
        scale[name] = (wide, tall)
        turn[name] = side * after(at, (0, -16), (0.2, 7), (0.4, -4), (0.62, 1.5), (0.85, 0))
    for name in BLADES:
        at, side = COMES[name], 1 if name == "leaf_L" else -1
        size = after(at, (0, 0), (0.2, 1.16), (0.34, 0.95), (0.5, 1.02), (0.66, 1))
        scale[name], turn[name] = (size, size), side * after(at, (0, -34), (0.24, 9), (0.44, -4), (0.66, 0))
    hang(take)
    take.work_out().settle(0.25)
    # nothing shows before it comes in
    slots = {name: {"alpha": [{"time": 0, "value": 0}, {"time": round(at, 4), "value": 0},
                              {"time": round(at + 0.03, 4), "value": 1}]} for name, at in COMES.items()}
    return {"bones": take.spine(), "slots": slots}


# ---------------------------------------------------------------- the loading bar, in the logo's crayon

# its pictures are twice its size on screen (px): the frame an outline of plum, a rim of smoke and a line of plum
BAR = {"width": 1000, "height": 112, "outline": 17, "rim": 12, "line": 7}
UNDER = 5               # how far the track and the fill go on under the frame
FILL = 338              # the fill repeats every so many px (a multiple of GRAIN[1])
# its flames: how wide each is (px) and how high (of the fill's height), side by side
FLAMES = [(84, 0.54), (50, 0.28), (74, 0.46), (44, 0.24), (86, 0.4)]


def flames(height):
    """The fill's flames: pointed tongues leaning the way it fills, over a band along its bottom."""
    k = 4
    pic = Image.new("L", (FILL * k, height * k), 0)
    draw = ImageDraw.Draw(pic)
    low = 0.32 * height
    draw.rectangle((0, (height - low) * k, FILL * k, height * k), fill=255)

    def bend(a, b, c):
        u = np.linspace(0, 1, 24)[:, None]
        return (1 - u) ** 2 * np.array(a) + 2 * u * (1 - u) * np.array(b) + u * u * np.array(c)

    x = 0
    for wide, high in FLAMES:
        h = high * height
        line = np.vstack([bend((-0.06 * wide, -1), (0.6 * wide, 0.1 * h), (0.98 * wide, h)),
                          bend((0.98 * wide, h), (0.8 * wide, 0.42 * h), (1.06 * wide, -1))])
        for shift in (-FILL, 0, FILL):
            draw.polygon([((x + shift + px) * k, (height - low - py) * k) for px, py in line], fill=255)
        x += wide
    assert x == FILL, x
    return np.asarray(pic.resize((FILL, height), Image.BOX), float) / 255


def loading_bar(marker, paint):
    """Its pictures: the track, the frame round it, the fill and what rides at its front."""
    w, h = BAR["width"], BAR["height"]
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    rng = np.random.default_rng(5)
    wobble = np.ones((h, w)) * blur(rng.normal(size=(h, w)), 14)          # drawn by hand
    wobble *= 1.2 / wobble.std()

    def pill(inset):
        """The mask of the bar `inset` px in from its edge, and how far in from there each px is."""
        r = h / 2 - inset
        deep = r - np.hypot(xx - np.clip(xx, inset + r, w - inset - r), yy - h / 2) + wobble
        return np.clip(deep + 0.5, 0, 1)[..., None], deep

    rim, line = BAR["outline"], BAR["outline"] + BAR["rim"]
    hole = line + BAR["line"]
    light = np.linspace(1.1, 0.84, h)[:, None, None]
    plum, purple = paint("plum", (h, w), 21), paint("purple", (h, w), 22, light)
    band = pill(rim)[0] * (1 - pill(line)[0])
    frame = np.dstack([plum * (1 - band) + purple * band, pill(2)[0] * (1 - pill(hole)[0])])
    under, deep = pill(hole - UNDER)
    # the track: dark smoke, darker still along its top
    sunk = smooth(24, 4, deep) * smooth(0.62, 0.3, yy / h)
    track = np.dstack([paint("purple", (h, w), 23, 0.36) * np.array([0.72, 0.8, 1.0]) * (1 - 0.5 * sunk)[..., None], under])

    fh = h - 2 * (hole - UNDER)
    flame = flames(fh)[..., None]
    fill = paint("yellow", (fh, FILL), 24) * (1 - flame) + paint("pink", (fh, FILL), 25) * flame
    down = (np.arange(fh)[:, None, None] + 0.5 - UNDER) / (fh - 2 * UNDER)
    fill += (np.array([1.0, 0.96, 0.6]) - fill) * 0.6 * smooth(0.2, 0.1, down) * (1 - flame)
    fill *= 1 - 0.34 * smooth(0.8, 1.0, down) * np.array([0.6, 1.0, 0.1])

    ys, xs = np.nonzero(marker[..., 3] > 0.03)
    marker = rig.bleed(marker)[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    marker = rig.resized(marker, MARKER[2] / marker.shape[0])
    return {"track": picture(track), "frame": picture(frame), "fill": picture(fill), "marker": marker}


def picture(pic):
    return Image.fromarray((np.clip(pic, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA" if pic.shape[2] == 4 else "RGB")


def build(parts, size):
    """The skeleton and its atlas, from the parts of a picture this size (px)."""
    W, H = size
    middle = (W / 2, H / 2)
    bones = skeleton_bones(middle)
    index = {bone["name"]: i for i, bone in enumerate(bones)}
    setup = rig.posed(bones, {})
    pictures, attachments, slots = {}, {}, []
    for name, (pic, (left, top)) in parts.items():
        pic = np.where(pic[..., 3:] > 0.02, pic, 0)
        pts, triangles, (x0, y0, x1, y1) = rig.grid_mesh(pic[..., 3], CELL.get(name, 44))
        px, py = pts[:, 0] + left, pts[:, 1] + top
        weights = np.zeros((len(pts), len(bones)))
        for bone, w in shares(name, px, py).items():
            weights[:, index[bone]] = w
        attachments[name] = {name: {
            "type": "mesh", "uvs": [round(v, 5) for x, y in pts for v in ((x - x0) / (x1 - x0), (y - y0) / (y1 - y0))],
            "triangles": triangles, "hull": 0, "width": float(x1 - x0), "height": float(y1 - y0),
            "vertices": rig.weighted([unit(p, middle) for p in zip(px, py)], weights, bones, setup)}}
        pictures[name] = rig.resized(rig.bleed(pic[y0:y1, x0:x1]), ATLAS_SCALE)
        slots.append({"name": name, "bone": name, "attachment": name})
        print("%s: %d x %d px, %d points" % (name, x1 - x0, y1 - y0, len(pts)))
    rig.NAME, rig.OUT_DIR, rig.PAGE_W = NAME, os.path.join(ASSETS, "spines", NAME), PAGE_W
    rig.write_atlas(pictures)
    animations = {"idle": idle(bones), "intro": intro(bones)}
    # what the intro adds to has to have a key in the idle, or it would pile up frame after frame
    for bone, lines in animations["intro"]["bones"].items():
        for line in lines:
            animations["idle"]["bones"].setdefault(bone, {}).setdefault(line, [{"time": 0}])
    skeleton = {
        "skeleton": {"spine": rig.SPINE_VERSION, "x": -W / 2, "y": -H / 2, "width": float(W), "height": float(H),
                     "fps": 30, "images": "", "audio": ""},
        "bones": bones, "slots": slots, "skins": [{"name": "default", "attachments": attachments}],
        "animations": animations,
    }
    with open(os.path.join(rig.OUT_DIR, NAME + ".json"), "w", newline="\n") as f:
        json.dump(skeleton, f, separators=(",", ":"))
    print("%s.json %d KB" % (NAME, rig.size_of(".json")))


def wall_shadow():
    with Image.open(SOURCE) as im:
        shape = im.convert("RGBA").getchannel("A")
    size = tuple(v + 2 * SHADOW_PAD for v in shape.size)
    light = 1.0
    for x, y, soft, dark in WALL_SHADOW:
        layer = Image.new("L", size)
        layer.paste(shape, (SHADOW_PAD + x, SHADOW_PAD + y))
        light = light * (1 - dark * np.asarray(layer.filter(ImageFilter.GaussianBlur(soft)), float) / 255)
    alpha = Image.fromarray(np.round(255 * (1 - light)).astype(np.uint8), "L")
    alpha = alpha.resize([round(v / SHADOW_SHRINK) for v in size], Image.BOX)
    out = Image.new("RGBA", alpha.size, SHADOW_COLOR)
    out.putalpha(alpha)
    path = os.path.join(ASSETS, "logo-shadow.webp")
    out.save(path, quality=90, method=6)
    print("logo-shadow.webp %d x %d px, %d KB" % (*out.size, os.path.getsize(path) // 1024))


def main():
    wall_shadow()
    parts, marker, paint = cut()
    build(parts, parts["smoke"][0].shape[1::-1])
    folder = os.path.join(ASSETS, "loading-bar")
    os.makedirs(folder, exist_ok=True)
    for name, pic in loading_bar(marker, paint).items():
        pic.save(os.path.join(folder, name + ".webp"), quality=92, method=6)
        print("loading-bar/%s.webp %d x %d px" % (name, *pic.size))


if __name__ == "__main__":
    main()
