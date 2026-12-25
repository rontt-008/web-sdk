"""The smoke the bong fills the board with as the free spins come (SmokeCloud.svelte), from the user's onlycloud.png: a
Spine 4.2 skeleton, static/assets/spines/cloud/cloud.json, cloud.atlas and cloud.webp.

One skeleton for every cloud and puff of it; what it shows is the attachment on its slot `cloud`:
- `cloud`: the user's cloud without the wisp that rises from its left end (WISP), its outline closed there.
- `plain`: the same cloud without the three swirls in its middle (SWIRLED), painted over along the crayon's stripes: for
  the one the bonus's name stands on.
- `puff_1` ... `puff_3`: small puffs for the stream out of the bong, drawn as the cloud is (PUFFS): its ink, its striped
  white from the picture itself, its lavender in the shade.

The skeleton: 1 unit = 1 px of the picture, the cloud's middle at 0, 0 (the puffs' too). The cloud is a grid mesh on a bone
in each of its lobes (LOBES) and one in the middle of each swirl (SWIRLS), turning most in the middle and not at all at its
rim, so it winds and unwinds. Its `idle` (IDLE s, looping): a swell goes round the lobes, one after another, the swirls
wind to and fro, and the puffs breathe and turn a little.

Run with any Python with numpy and Pillow (e.g. math-sdk's env): python cloud-spine.py (~10 s)
"""
import importlib.util, json, math, os

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "onlycloud.png")
ASSETS = os.path.join(HERE, "..", "static", "assets")
NAME = "cloud"


def load(file):
    """A script beside this one (their names aren't Python's)."""
    spec = importlib.util.spec_from_file_location(file.replace("-", "_"), os.path.join(HERE, file + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


logo = load("logo-spine")
rig, motion = logo.rig, logo.motion
blur, dilate, erode, smooth = rig.blur, rig.dilate, rig.erode, rig.smooth

ATLAS_SCALE = 0.7       # the picture's size in the atlas (the biggest cloud shows at ~0.7 of it on a full HD screen)
PAGE_W = 2048
CELL = 30               # the mesh's cells, px
MIDDLE = (822, 618)     # the cloud's middle (px of the picture)
OUTLINE = 21            # how wide its outline is, px
INK = (0.33, 0.265, 0.325)
SHADE = (0.865, 0.838, 0.952)       # the lavender in its shade, of its white
STRIPES = (-0.73, 0.683)            # the way the crayon's stripes run (x, y down)

# The wisp's side of the cloud's own outline there (px, along the middle of the ink), and the bit of that outline the
# picture leaves out, where the two run into each other
WISP = [(462, 380), (456, 412), (430, 421), (402, 436), (368, 461), (341, 498), (325, 540), (300, 550), (262, 556), (226, 574),
        (204, 598), (188, 617), (170, 637), (157, 660), (149, 688), (147, 722), (0, 750), (0, 0), (462, 0)]
CLOSED = [(242, 566), (223, 578), (206, 596), (189, 617), (172, 638), (159, 661), (150, 692)]

# The lines of the three swirls the plain cloud is without (inside these polygons), and the end of the line that is left of
# the first, thinning out along here
SWIRLED = [
    [(1332, 440), (1290, 440), (1240, 400), (1160, 385), (1060, 410), (1015, 500), (1040, 575), (1130, 605), (1240, 600),
     (1300, 565), (1332, 520)],
    [(1050, 640), (1010, 575), (920, 562), (820, 580), (752, 650), (748, 730), (790, 795), (850, 822), (888, 806),
     (870, 770), (1000, 750), (1045, 700)],
    [(600, 640), (560, 570), (470, 545), (400, 548), (330, 590), (312, 650), (345, 712), (440, 725), (490, 690),
     (520, 730), (560, 735), (600, 690)],
]
TAPER = [(1309, 404), (1311, 432), (1309, 462), (1302, 494), (1288, 526)]

# where its lobes are (and how wide their share of it is), and its swirls (middle, radius, how far they wind, degrees)
LOBES = {"left": ((250, 690), 170), "top_L": ((440, 500), 170), "top": ((715, 410), 170), "top_R": ((1140, 400), 200),
         "right": ((1430, 570), 160), "low_R": ((1230, 730), 170), "low": ((1040, 800), 170), "low_M": ((730, 870), 170),
         "low_L": ((440, 810), 170)}
SWIRLS = {"swirl_1": ((1168, 484), 135, 26), "swirl_2": ((936, 690), 125, -24), "swirl_3": ((428, 652), 105, 26),
          "swirl_4": ((672, 846), 85, -30)}
IDLE = 6.0

# the puffs: the circles each is made of (x, y, radius; px from its middle)
PUFFS = {
    "puff_1": [(4, -44, 66), (-64, 22, 58), (52, 32, 62), (-6, 44, 48)],
    "puff_2": [(-82, 14, 56), (-22, -38, 66), (56, -14, 62), (96, 34, 44), (18, 40, 56), (-44, 48, 44)],
    "puff_3": [(-34, -10, 58), (36, 12, 54), (-16, 34, 44)],
}
PUFF_BOX = 360          # their pictures' size
WHITE = (985, 560)      # the middle of a white, striped part of the plain cloud, for them


def lined(points, width, box):
    """A line through the points in the box, `width` px wide (or from the first to the second of them along it): 0..1."""
    x0, y0, x1, y1 = box
    line = rig.curve(points)
    if np.isscalar(width):
        return rig.shape(line, box, width)
    k, img = 4, Image.new("L", ((x1 - x0) * 4, (y1 - y0) * 4), 0)
    draw = ImageDraw.Draw(img)
    for i, (x, y) in enumerate(line):
        r = k * (width[0] + (width[1] - width[0]) * i / (len(line) - 1)) / 2
        draw.ellipse(((x - x0) * k - r, (y - y0) * k - r, (x - x0) * k + r, (y - y0) * k + r), fill=255)
    return np.asarray(img.resize((x1 - x0, y1 - y0), Image.LANCZOS), float) / 255


def inked(shape, seed):
    """The outline's crayon, dark and a little grainy, over a picture of this shape."""
    noise = blur(np.random.default_rng(seed).normal(size=shape), 1)
    return np.clip(np.array(INK) + 0.045 * (noise / noise.std())[..., None], 0, 1)


def over(pic, top, m):
    """The colours `top` laid over pic where m (0..1)."""
    a = pic[..., 3] + (1 - pic[..., 3]) * m
    rgb = pic[..., :3] * (pic[..., 3] * (1 - m))[..., None] + top * m[..., None]
    return np.dstack([rgb / np.maximum(a, 1e-6)[..., None], a])


def without_wisp(pic, lum):
    """The cloud on its own: the wisp taken off along the outer edge of the cloud's outline, and that outline closed."""
    H, W = lum.shape
    wisp = rig.drawn_in(WISP, (W, H))
    # the outline's outer half is on the wisp's side of its middle: the ink within that of the cloud stays
    ink = smooth(0.80, 0.52, lum) * dilate(~wisp, OUTLINE // 2 + 1)
    keep = np.where(wisp, ink, 1)
    out = pic.copy()
    out[..., 3] *= keep
    core = (lum < 0.45).astype(float)
    near = np.dstack([blur(pic[..., i] * core, 3) for i in range(3)]) / np.maximum(blur(core, 3), 1e-3)[..., None]
    edge = wisp & (keep > 0.01)
    out[edge, :3] = near[edge]
    # (where the wisp's own outline joined it, stubs of that are left: thinner than the outline)
    whole = rig.component(rig.opened(out[..., 3] > 0.5, 11), (MIDDLE[1], MIDDLE[0]))
    out[..., 3] *= np.clip(2 * blur(dilate(whole, 1).astype(float), 1), 0, 1)
    x0, y0, x1, y1 = box = (120, 540, 260, 720)
    line = lined(CLOSED, OUTLINE, box)
    out[y0:y1, x0:x1] = over(out[y0:y1, x0:x1], inked(line.shape, 1), line)
    # rounded where the two outlines met it
    for x0, y0, x1, y1 in (box, (385, 380, 480, 450)):
        round_ = smooth(0.40, 0.60, blur(out[y0 - 30:y1 + 30, x0 - 30:x1 + 30, 3], 9)[30:-30, 30:-30])
        out[y0:y1, x0:x1, 3] = np.minimum(out[y0:y1, x0:x1, 3], round_)
    return out


def along_stripes(pic, gone, far=130):
    """pic with what `gone` (a mask) covers painted over: each px between the two nearest that are left, going the way the
    crayon's stripes run, and its own grain put back over it."""
    ys, xs = np.nonzero(gone)
    H, W = gone.shape
    total, weight = np.zeros((len(ys), 3)), np.zeros(len(ys))
    lum = pic[..., :3] @ np.array([0.3, 0.59, 0.11])
    light = ~gone & ~dilate(lum < 0.72, 3) & (pic[..., 3] > 0.9)
    even = np.dstack([blur(pic[..., i] * light, 1) for i in range(3)])
    even /= np.maximum(blur(light.astype(float), 1), 1e-3)[..., None]
    for way in (1, -1):
        left = np.ones(len(ys), bool)
        for k in range(1, far):
            y = np.clip(np.round(ys + way * STRIPES[1] * k).astype(int), 0, H - 1)
            x = np.clip(np.round(xs + way * STRIPES[0] * k).astype(int), 0, W - 1)
            hit = left & light[y, x]
            total[hit] += even[y[hit], x[hit]] / k
            weight[hit] += 1 / k
            left &= ~hit
    bumps = lum - blur(lum, 3)
    clean = erode((lum > 0.86) & (pic[..., 3] > 0.98), 3)
    out = pic.copy()
    fresh = np.zeros((H, W, 3))
    fresh[ys, xs] = total / np.maximum(weight, 1e-6)[:, None]
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    grainy = logo.grain(bumps, clean, (y1 - y0, x1 - x0), 5) * bumps[clean].std()
    fresh[y0:y1, x0:x1] += grainy[..., None]
    out[gone, :3] = np.clip(fresh[gone], 0, 1)
    return out


def without_swirls(pic, lum):
    H, W = lum.shape
    ink = dilate((lum < 0.80) & (pic[..., 3] > 0.5), 4)
    inside = np.zeros((H, W), bool)
    for polygon in SWIRLED:
        inside |= rig.drawn_in(polygon, (W, H))
    # (the shade is darker than the white, but nowhere near the ink)
    dark = dilate(rig.opened((lum < 0.66) & (pic[..., 3] > 0.5), 1), 6)
    out = along_stripes(pic, inside & ink & dark)
    box = (1270, 380, 1350, 550)
    x0, y0, x1, y1 = box
    line = lined(TAPER, (OUTLINE - 1, 2), box) * (np.arange(y0, y1) > 430)[:, None]
    out[y0:y1, x0:x1] = over(out[y0:y1, x0:x1], inked(line.shape, 2), line)
    return out


def puff(circles, plain, seed):
    """A puff drawn as the cloud is."""
    n = PUFF_BOX
    yy, xx = np.mgrid[0:n, 0:n] - n / 2 + 0.5
    rng = np.random.default_rng(seed)

    def rough(size, much):
        noise = blur(rng.normal(size=(n, n)), size)
        return much * noise / noise.std()

    def far_in(circles):
        """How far in from its edge each px is (px; negative outside)."""
        return np.max([r - np.hypot(xx - x, yy - y) for x, y, r in circles], axis=0)

    edge = far_in(circles) + rough(5, 0.6)
    x, y = WHITE[0] - n // 2 + int(rng.integers(-40, 40)), WHITE[1] - n // 2
    white = plain[y:y + n, x:x + n, :3].copy()
    # its own shade, not that of the cloud there: the white is evened out over 40 px
    lum = white @ np.array([0.3, 0.59, 0.11])
    white *= (0.95 / np.maximum(blur(lum, 24) / np.maximum(blur(np.ones((n, n)), 24), 1e-3), 0.5))[..., None]
    lit = far_in([(x - 0.3 * r, y - 0.36 * r, 0.86 * r) for x, y, r in circles]) + rough(4, 1.2)
    shade = smooth(1.5, -1.5, lit)[..., None]
    rgb = white * (1 - shade + shade * np.array(SHADE))
    ink = 1 - blur(erode(edge > 0, OUTLINE - 2).astype(float), 1)[..., None]
    rgb = rgb * (1 - ink) + inked((n, n), seed + 9) * ink
    return np.dstack([np.clip(rgb, 0, 1), np.clip(edge + 0.5, 0, 1)])


def cut():
    pic = np.asarray(Image.open(SOURCE).convert("RGBA"), float) / 255
    lum = pic[..., :3] @ np.array([0.3, 0.59, 0.11])
    cloud = without_wisp(pic, lum)
    plain = without_swirls(cloud, cloud[..., :3] @ np.array([0.3, 0.59, 0.11]))
    return {"cloud": cloud, "plain": plain, **{name: puff(c, plain, k) for k, (name, c) in enumerate(PUFFS.items())}}


# ---------------------------------------------------------------- the skeleton

def unit(p):
    return p[0] - MIDDLE[0], MIDDLE[1] - p[1]


def skeleton_bones():
    bones = [{"name": "root"}]
    for name, (at, *_) in {**LOBES, **SWIRLS}.items():
        x, y = unit(at)
        bones.append({"name": name, "parent": "root", "x": round(x, 2), "y": round(y, 2)})
    return bones + [{"name": "puff", "parent": "root"}]


def shares(px, py):
    """Which bones the cloud's points follow, and how much."""
    near = {name: np.exp(-((px - x) ** 2 + (py - y) ** 2) / wide ** 2) for name, ((x, y), wide) in LOBES.items()}
    total = 0.35 + sum(near.values())
    w = {"root": 0.35 / total, **{name: v / total for name, v in near.items()}}
    for swirl, ((x, y), wide, _) in SWIRLS.items():
        k = smooth(1.0, 0.1, np.hypot(px - x, py - y) / wide)
        w = {**{b: v * (1 - k) for b, v in w.items()}, swirl: k}
    return w


def idle(bones):
    take = motion.Take(bones, IDLE, loop=True)
    t, w, sin = take.t, 2 * math.pi / IDLE, np.sin
    for k, (name, ((x, y), _)) in enumerate(LOBES.items()):
        dx, dy = unit((x, y))
        far = math.hypot(dx, dy)
        swell = sin(2 * w * t - 2 * math.pi * k / len(LOBES)) + 0.35 * sin(w * t + 1.7 * k)
        take.move[name] = (9 * dx / far * swell, 9 * dy / far * swell + 3 * sin(w * t + 0.9 * k))
        take.scale[name] = (1 + 0.03 * swell, 1 + 0.03 * swell)
    for k, (name, (_, _, winds)) in enumerate(SWIRLS.items()):
        take.turn[name] = winds * sin(w * t + 1.5 * k)
        take.move[name] = (5 * sin(w * t + 1.5 * k + 1.2), 5 * sin(2 * w * t + 0.8 * k))
    take.turn["puff"] = 5 * sin(w * t)
    breath = 0.05 * sin(2 * w * t)
    take.scale["puff"] = (1 + breath, 1 - 0.6 * breath)
    return {"bones": take.work_out().spine()}


def build(parts):
    bones = skeleton_bones()
    index = {bone["name"]: i for i, bone in enumerate(bones)}
    pictures, shown = {}, {}
    pts, triangles, (x0, y0, x1, y1) = rig.grid_mesh(parts["cloud"][..., 3], CELL)
    px, py = pts[:, 0], pts[:, 1]
    weights = np.zeros((len(pts), len(bones)))
    for bone, w in shares(px, py).items():
        weights[:, index[bone]] = w
    size = {"width": float(x1 - x0), "height": float(y1 - y0)}
    shown["cloud"] = {
        "type": "mesh", "uvs": [round(v, 5) for x, y in pts for v in ((x - x0) / (x1 - x0), (y - y0) / (y1 - y0))],
        "triangles": triangles, "hull": 0, **size,
        "vertices": rig.weighted([unit(p) for p in pts], weights, bones, rig.posed(bones, {}))}
    shown["plain"] = {"type": "linkedmesh", "parent": "cloud", **size}
    for name in ("cloud", "plain"):
        pictures[name] = rig.resized(rig.bleed(parts[name][y0:y1, x0:x1]), ATLAS_SCALE)
    for name in PUFFS:
        ys, xs = np.nonzero(parts[name][..., 3] > 0.01)
        a, b, c, d = xs.min() - 2, ys.min() - 2, xs.max() + 3, ys.max() + 3
        pictures[name] = rig.resized(rig.bleed(parts[name][b:d, a:c]), ATLAS_SCALE)
        shown[name] = {"x": float(a + c - PUFF_BOX) / 2, "y": float(PUFF_BOX - b - d) / 2, "width": int(c - a),
                       "height": int(d - b)}
    rig.NAME, rig.OUT_DIR, rig.PAGE_W = NAME, os.path.join(ASSETS, "spines", NAME), PAGE_W
    rig.write_atlas(pictures)
    left, top = unit((x0, y0))
    skeleton = {
        "skeleton": {"spine": rig.SPINE_VERSION, "x": float(left), "y": float(top) - size["height"], **size, "fps": 30, "images": "",
                     "audio": ""},
        "bones": bones, "slots": [{"name": "cloud", "bone": "puff", "attachment": "cloud"}],
        "skins": [{"name": "default", "attachments": {"cloud": shown}}],
        "animations": {"idle": idle(bones)},
    }
    with open(os.path.join(rig.OUT_DIR, NAME + ".json"), "w", newline="\n") as f:
        json.dump(skeleton, f, separators=(",", ":"))
    print("the cloud: %d x %d px, %d points; %s.json %d KB" % (x1 - x0, y1 - y0, len(pts), NAME, rig.size_of(".json")))


if __name__ == "__main__":
    build(cut())
