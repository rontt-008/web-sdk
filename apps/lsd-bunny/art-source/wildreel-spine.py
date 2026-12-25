"""LSD Bunny's full reel wild as a Spine 4.2 skeleton, from the user's picture of it (wildreel.png): what the whole reel
turns into once the bunny has bitten the carrot on it (WildReel.svelte). Writes static/assets/spines/wildreel/wildreel.json,
wildreel.atlas and wildreel.webp.

The rig (places in the picture's px, 724x2172, y down; Spine's units are its px too, y up, from the picture's middle):
- `card`: the picture without its bunny, which is cut out along its own ink outline. What it hid is painted in: the glow
  round it goes on in behind it, and the gold frame straight on where its ear and tail lie over it.
- `bunny`: it, on a weighted grid mesh (GRID px cells) whose points follow the bones they are near (shares): its body on
  `bunny`, and on that its `tail`, its `arm` and the `hand` it reaches out at us with (a bone for each finger), and its
  `head` with its ears and tongue. The ears' floppy ends (FLAPS), which hang close by its head, are layers of their own
  over it. Its spiral eyes are holes; under each a new spiral in the drawing's colours turns, as the other bunnies' do
  (bunny-spine.py, whose helpers this uses).
- `ways`: a slot for how many ways the reel counts for, which the game writes there (WildReelWays.svelte): on the card,
  under the bunny, where the user marked it.

Animations (keyed as symbols-spine.py's):
- `show` (SHOW s, from the moment the teeth are shut over the reel): nothing shows till they open (OPENS s); then the
  bunny, ducked into the card, springs out of it, its hand after it, and settles. The ways pop up as the lower teeth
  are off their place.
- `idle` (IDLE s, looping; it starts and ends on the picture).
- `hit` (HIT s): the reel wins: it lunges out at us and goes crazy, as the wild on its own does, and calms down.

And static/assets/symbols/wildreel.webp: the picture shorter and small, for the FEATURE SPIN's card in the buy menu
(BonusArt.svelte): short_reel().

Run with math-sdk's env python (numpy, Pillow): python wildreel-spine.py
"""
import importlib.util, json, math, os, sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "wildreel.png")
NAME = "wildreel"
OUT_DIR = os.path.join(HERE, "..", "static", "assets", "spines", NAME)


# the menu's shorter reel: these rows of the picture, swirls only, are left out (what is over them fades into what is under
# them over SHORT_FADE px), and it is this tall
SHORT_OUT = (1290, 1980)
SHORT_FADE = 90
SHORT_HEIGHT = 340


def load(file):
    """A script beside this one (their names aren't Python's)."""
    spec = importlib.util.spec_from_file_location(file.replace("-", "_"), os.path.join(HERE, file + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


symbols, teeth = load("symbols-spine"), load("teeth-spine")
rig = symbols.rig
smooth, dilate, erode, blur = rig.smooth, rig.dilate, rig.erode, rig.blur
osc, breath, keyed, settle, merge = symbols.osc, symbols.breath, symbols.keyed, symbols.settle, symbols.merge

ATLAS_SCALE = 0.66      # the picture's size in the atlas (a reel is some 650 px tall on a big screen, twice that on a sharp one)
EYE_SCALE = 0.9
PAD = 4
PAGE_W = 708
GRID = 17

INK = 0.27              # darker than this (its brightest channel) is the drawing's ink
# points outside the bunny, all round it (the frame's bars are walled off by their own dark lines), and one on it
OUTSIDE = [(362, 200), (200, 480), (520, 480), (560, 1000), (160, 1250), (500, 1300), (120, 300), (605, 300), (120, 1500),
           (605, 1500), (120, 700), (605, 700), (250, 720), (420, 700), (110, 300), (130, 300), (596, 300), (615, 300)]
ON_IT = (330, 800)
# the glow seen between its tail and its head, closed in by ink: the card's
GAPS = [(214, 833), (232, 888)]
BARS = (139, 585)       # the frame's gold bars: left of the first x and right of the second
GLOW = (1.0, 0.68, 0.10)    # the light behind it, in the middle of what it hid

# where to look for each eye's spiral, and how far round; its turns, as drawn
EYES = {"eye_L": (362, 800), "eye_R": (456, 824)}
EYE_SEARCH = 58
SPIRAL_TURNS = 1.75     # (fewer than drawn: at the size it shows, the bands would blur into orange)

# the bones: name, parent, where (px)
BONES = [
    ("root", None, (362, 1086)),
    ("card", "root", (362, 1086)),
    ("ways", "card", (362, 1604)),
    ("bunny", "root", (300, 985)),
    ("tail", "bunny", (212, 905)),
    ("arm", "bunny", (262, 965)),
    ("hand", "arm", (338, 1092)),
    ("finger_1", "hand", (312, 1150)),
    ("finger_2", "hand", (352, 1112)),
    ("finger_3", "hand", (404, 1096)),
    ("finger_4", "hand", (462, 1124)),
    ("head", "bunny", (372, 938)),
    ("tongue", "head", (362, 908)),
    ("ear_L", "head", (340, 728)),
    ("ear_L2", "ear_L", (372, 572)),
    ("ear_R", "head", (446, 738)),
    ("ear_R2", "ear_R", (500, 636)),
]
# each finger's pad, from its knuckle (its bone) out
PADS = {"finger_1": (277, 1200), "finger_2": (352, 1160), "finger_3": (445, 1118), "finger_4": (524, 1162)}
HEAD = [(110, 500), (660, 500), (660, 880), (545, 905), (505, 958), (440, 962), (425, 992), (372, 994), (338, 958),
        (292, 922), (247, 888), (222, 858), (206, 800), (110, 745)]
EAR_L = [(110, 520), (412, 520), (412, 690), (380, 726), (322, 738), (300, 704), (284, 690), (262, 712), (110, 760)]
EAR_R = [(404, 585), (520, 585), (660, 640), (660, 765), (520, 765), (500, 754), (456, 756), (440, 738), (418, 704),
         (404, 660)]
# the ears' floppy ends: along the glow between them and the head, and at the end cut straight across the ear; under
# that cut the ear goes on for LAP px
FLAPS = {
    "flap_L": [(283, 671), (277, 684), (262, 702), (245, 716), (225, 731), (200, 740), (110, 750), (110, 555), (232, 555)],
    "flap_R": [(498, 740), (502, 762), (507, 788), (518, 812), (532, 830), (548, 850), (575, 862), (660, 870), (660, 667)],
}
LAP = 7
TONGUE = [(338, 896), (380, 898), (414, 915), (416, 962), (390, 980), (362, 978), (346, 950), (336, 920)]
ARM = [(212, 940), (300, 905), (345, 930), (350, 985), (430, 1010), (434, 1060), (560, 1080), (660, 1090), (660, 1275),
       (200, 1275), (205, 1160), (262, 1100), (235, 1010)]

IDLE = 4.0
EYE_TURNS = 3
HIT = 1.5
# `show` starts as the teeth shut: they open this long after, and what is under them shows from then on
OPENS = teeth.OPENS - teeth.SHUT
SHOW = OPENS + 1.0


def skel(p):
    return p[0] - 362, 1086 - p[1]


def in_ink(rgba):
    """The bunny (a mask), out to the outside of its ink outline."""
    H, W = rgba.shape[:2]
    ink = (rgba[..., :3].max(2) < INK) & (rgba[..., 3] > 0.5)

    def at(points):
        m = np.zeros((H, W), bool)
        for x, y in points:
            m[y, x] = True
        return m

    rest = ~rig.spread(~ink, at(OUTSIDE)) & (rgba[..., 3] > 0.5)
    bunny = rig.component(rest, ON_IT[::-1])
    gaps = rig.spread(~ink, at(GAPS))
    assert 300 < gaps.sum() < 1500, "the glow in the gaps runs out into the rest of it"
    return bunny & ~gaps


def without(rgba, bunny):
    """The card: the picture with what the bunny hid painted in."""
    H, W = bunny.shape
    hole = dilate(bunny, 5)
    known = (~hole & (rgba[..., 3] > 0.5)).astype(float)
    out = rgba.copy()
    left = hole.copy()
    for r in (2, 4, 8, 16, 32, 64, 128):                       # the nearest colours, wider and wider
        share = blur(known, r)
        fill = np.dstack([blur(rgba[..., i] * known, r) for i in range(3)]) / np.maximum(share, 1e-6)[..., None]
        now = left & (share > 0.12)
        out[now, :3] = fill[now]
        left &= ~now
    # (softened where one width met the next, and glowing behind the middle of it)
    even = np.dstack([blur(out[..., i], 5) for i in range(3)])
    even += (np.array(GLOW) - even) * smooth(0.55, 0.95, blur(hole.astype(float), 14))[..., None]
    inside = np.clip(blur(erode(hole, 3).astype(float), 3), 0, 1)[..., None]
    out[..., :3] = out[..., :3] * (1 - inside) + even * inside
    # the frame's bars: straight on from the rows over the hole to the ones under it
    for bar in (np.arange(BARS[0]), np.arange(BARS[1], W)):
        rows = np.nonzero(hole[:, bar].any(1))[0]
        y0, y1 = rows.min(), rows.max() + 1
        over, under = (rgba[a:b, bar].mean(0) for a, b in ((y0 - 14, y0 - 2), (y1 + 2, y1 + 14)))
        u = ((np.arange(y0, y1) - y0) / (y1 - y0))[:, None, None]
        out[np.ix_(np.arange(y0, y1), bar)] = over * (1 - u) + under * u
    return out


def measure_eye(rgba, guess):
    """An eye's spiral, as bunny-spine.py's measure_eye finds it, by this drawing's yellow and red."""
    gx, gy = guess
    s = EYE_SEARCH
    box = rgba[gy - s:gy + s, gx - s:gx + s]
    r, g, b = box[..., 0], box[..., 1], box[..., 2]
    yellow, red = (r > 0.7) & (g > 0.55) & (b < 0.45), (r > 0.7) & (g < 0.5) & (r - g > 0.3)
    m = rig.component(rig.fill_holes(erode(dilate(yellow | red, 3), 3)), (s, s))
    ys, xs = np.nonzero(m)
    cx, cy = xs.mean(), ys.mean()
    evals, evecs = np.linalg.eigh(np.cov(np.stack([xs - cx, ys - cy])))
    vx, vy = evecs[:, 1]
    eye = dict(mask=m, corner=(gx - s, gy - s), centre=(gx - s + cx, gy - s + cy), a=2 * math.sqrt(evals[1]),
               b=2 * math.sqrt(evals[0]), angle=math.degrees(math.atan2(-vy, vx)),
               colours=[np.median(box[part & m][:, :3], axis=0) for part in (red, yellow)])
    x, y = eye["corner"]
    eye["radius"] = np.hypot(*rig.to_spin(eye, x + xs + 0.5, y + ys + 0.5)).max() + 6
    return eye


def shares(px, py):
    """Which bones the bunny's points follow, and how much: {bone: 0..1}."""
    size = (724, 2172)
    at = {name: p for name, _, p in BONES}

    def soft(region, feather):
        return rig.sample(symbols.soft_region(region, size, feather), px, py)

    def give(w, bone, k):
        return {**{b: v * (1 - k) for b, v in w.items()}, bone: k}

    w = {"bunny": np.ones(len(px))}
    w = give(w, "tail", smooth(78, 46, np.hypot(px - 175, py - 872)))
    # the arm, into the hand past its wrist, and each finger from its knuckle out
    arm = soft(ARM, 12)
    down = rig.along(px, py, [at["arm"], at["hand"], (430, 1185)])
    wrist = smooth(105, 175, down)
    w = give(w, "arm", arm)
    w["hand"] = w["arm"] * wrist
    w["arm"] = w["arm"] * (1 - wrist)
    far = {f: rig.to_segment(px, py, at[f], pad) for f, pad in PADS.items()}
    near = np.min(list(far.values()), axis=0)
    for f, pad in PADS.items():
        out = rig.along(px, py, [at[f], pad])
        w[f] = w["hand"] * smooth(-14, 26, out) * smooth(14, 0, far[f] - near) * 0.9
    w["hand"] = w["hand"] - sum(w[f] for f in PADS)
    # the head over it all, its ears bending at their folds
    w = give(w, "head", soft(HEAD, 11))
    w = give(w, "tongue", soft(TONGUE, 7) * smooth(0, 26, py - 908))
    for ear, region in (("ear_L", EAR_L), ("ear_R", EAR_R)):
        along, bent = ear_bend(ear, px, py)
        w = give(w, ear, soft(region, 7) * smooth(-4, 40, along))
        w[ear + "2"] = w[ear] * bent
        w[ear] = w[ear] * (1 - bent)
    return w


def ear_bend(ear, px, py):
    """How far up an ear the points are (px), and how much of them is past its fold, on its second bone."""
    at = {name: p for name, _, p in BONES}
    tip, fold = {"ear_L": ((180, 660), (70, 185)), "ear_R": ((585, 800), (50, 150))}[ear]
    along = rig.along(px, py, [at[ear], at[ear + "2"], tip])
    return along, smooth(*fold, along)


def flap_shares(name, px, py):
    ear = "ear_" + name[-1]
    bent = ear_bend(ear, px, py)[1]
    return {ear: 1 - bent, ear + "2": bent}


def cut_flaps(cut):
    """The bunny's picture without the ears' floppy ends, and each of them."""
    H, W = cut.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    rest, flaps = cut.copy(), {}
    for name, region in FLAPS.items():
        soft = np.clip(blur(rig.drawn_in(region, (W, H)).astype(float), 1), 0, 1)
        flaps[name] = np.dstack([cut[..., :3], cut[..., 3] * soft])
        rest[..., 3] *= 1 - soft * (rig.to_segment(xx, yy, region[0], region[-1]) > LAP)
    return {"bunny": rest, **flaps}


# --- what it does

def idle(t):
    b, b2 = breath(t, 1), breath(t, 2)
    turn = -360 * EYE_TURNS * t / IDLE
    ways = 1 + 0.02 * breath(t, 1, -0.6)
    pose = {
        "ways": {"scale": (ways, ways)},
        "bunny": {"rotate": osc(0.9, t, 1, 0.5), "scale": (1 + 0.012 * b, 1 + 0.016 * b)},
        "head": {"rotate": osc(2.2, t, 1, -0.5), "translate": (osc(2.5, t, 1, 0.9), osc(3.0, t, 2, 0.4))},
        "ear_L": {"rotate": osc(3.2, t, 1, -1.1)}, "ear_L2": {"rotate": osc(6.5, t, 1, -1.8)},
        "ear_R": {"rotate": 4 * breath(t, 1, 0.5)}, "ear_R2": {"rotate": 9 * breath(t, 1, -0.4)},
        "tongue": {"rotate": osc(6.0, t, 2, -0.6)},
        "tail": {"rotate": osc(6.0, t, 3, 0.3)},
        "arm": {"rotate": osc(1.4, t, 1, -0.9)},
        "hand": {"rotate": osc(2.0, t, 1, -1.5), "scale": (1 + 0.045 * b2, 1 + 0.045 * b2)},
        "eye_L_spin": {"rotate": turn}, "eye_R_spin": {"rotate": turn},
    }
    for k, name in enumerate(PADS):
        pose[name] = {"rotate": osc(5.0, t, 2, -0.7 * k) * (1 if k > 1 else -1)}
    return pose


def ears(left, right):
    """The ears' turns, their roots' and their ends' (up: over 0), the right one kept off the eye beside it."""
    down = lambda v, much: v if v > 0 else much * v
    return {"ear_L": {"rotate": -left[0]}, "ear_L2": {"rotate": -left[1]},
            "ear_R": {"rotate": down(right[0], 0.3)}, "ear_R2": {"rotate": down(right[1], 0.3)}}


def swing(t, hz, dies):
    """Let go at 0: from -1, past 0 and back, dying away."""
    return -math.exp(-dies * t) * math.cos(2 * math.pi * hz * t) if t > 0 else -1.0


def show(t):
    """Ducked into the card behind the teeth, then out of it like a jack-in-the-box."""
    end = min(1.0, (SHOW - t) / 0.3)
    end = end * end * (3 - 2 * end)
    out = lambda late, hz, dies: swing(t - OPENS - late, hz, dies) * end
    body, head, hand = out(0.0, 2.3, 5.2), out(0.035, 2.3, 4.8), out(0.06, 2.2, 4.4)
    ear, tip = out(0.07, 2.0, 3.8), out(0.12, 1.8, 3.2)
    ways = 1 + out(0.1, 2.2, 12.0)
    u = min(t / SHOW, 1.0)
    turn = -360 * 4 * (1 - (1 - u) ** 2)
    pose = {
        "ways": {"scale": (ways, ways)},
        "bunny": {"scale": (1 + 0.26 * body, 1 + 0.38 * body), "translate": (0.0, 60 * body), "rotate": 5 * body},
        "head": {"scale": (1 + 0.10 * head, 1 + 0.12 * head), "rotate": -7 * head, "translate": (0.0, 16 * head)},
        **ears((14 * ear, 28 * tip), (14 * ear, 28 * tip)),
        "tongue": {"rotate": 16 * ear}, "tail": {"rotate": 20 * ear},
        "arm": {"rotate": 6 * hand},
        "hand": {"scale": (1 + 0.30 * hand, 1 + 0.30 * hand), "rotate": -8 * hand},
        "eye_L_spin": {"rotate": turn}, "eye_R_spin": {"rotate": turn},
    }
    for k, name in enumerate(PADS):
        pose[name] = {"rotate": (-1 if k > 1 else 1) * 12 * out(0.07 + 0.015 * k, 2.4, 4.0)}
    return pose


# the lunge: how far out of the card it is (1: all of it)
LUNGE = [(0, 0), (0.07, -0.35), (0.2, 1.12, "out"), (0.28, 0.95), (0.62, 1.0), (0.8, -0.08), (0.9, 0.03), (1, 0)]


def hit(t):
    u = t / HIT
    two_pi = 2 * math.pi
    out, late = keyed(LUNGE, u), keyed(LUNGE, max(0.0, u - 0.03))
    crazy = keyed([(0, 0), (0.12, 0), (0.24, 1), (0.6, 0.75), (0.9, 0), (1, 0)], u)
    wave = lambda hz, phase=0.0: crazy * math.sin(two_pi * hz * t + phase)
    turn = -360 * 5 * (1 - (1 - u) ** 2)
    bulge = 1 + 0.16 * crazy * (0.5 + 0.5 * math.sin(two_pi * 8 * t))
    pose = {
        "card": {"scale": (1 + 0.035 * out, 1 + 0.012 * out)},
        "ways": {"scale": (1 + 0.1 * late, 1 + 0.12 * late)},
        "bunny": {"scale": (1 + 0.13 * out, 1 + 0.14 * out), "translate": (0.0, 10 * out), "rotate": 1.6 * wave(6.5)},
        "head": {"scale": (1 + 0.05 * late, 1 + 0.05 * late), "rotate": 7 * wave(7), "translate": (5 * wave(10, 0.5), 4 * wave(12))},
        **ears((11 * wave(6, 1) + 5 * late, 20 * wave(6, -0.2) + 9 * late),
               (10 * wave(6.5, 2) + 7 * late, 18 * wave(6.5, 0.8) + 12 * late)),
        "tongue": {"rotate": 24 * wave(8.5)}, "tail": {"rotate": 16 * wave(8, 0.6)},
        "arm": {"rotate": 3 * wave(6, 0.8)},
        "hand": {"scale": (1 + 0.17 * late, 1 + 0.17 * late), "rotate": 5 * wave(6, 1.4)},
        "pop_L": {"scale": (bulge, bulge)}, "pop_R": {"scale": (bulge, bulge)},
        "eye_L_spin": {"rotate": turn}, "eye_R_spin": {"rotate": turn},
    }
    for k, name in enumerate(PADS):
        pose[name] = {"rotate": (-1 if k > 1 else 1) * (13 * wave(5.5, 0.7 * k) + 4 * late)}
    return pose


def main():
    rgba = np.asarray(Image.open(SOURCE).convert("RGBA"), float) / 255
    bunny = in_ink(rgba)
    card = without(rgba, bunny)

    eyes = {name: measure_eye(rgba, guess) for name, guess in EYES.items()}
    cut = rgba.copy()
    cut[~bunny, 3] = 0
    cut = rig.bleed(cut, 4)
    alpha = np.clip(blur(dilate(bunny, 1).astype(float), 1), 0, 1)
    for name, eye in eyes.items():
        print("%s: centre (%.1f, %.1f), semi-axes %.1f x %.1f, angle %.1f" % (name, *eye["centre"], eye["a"], eye["b"], eye["angle"]))
        (x, y), (h, w) = eye["corner"], eye["mask"].shape
        part = np.s_[y:y + h, x:x + w]
        ring = dilate(eye["mask"], 3) & ~erode(eye["mask"], 1)
        cut[part][ring, :3] = (0.09, 0.03, 0.11)
        alpha[part] *= 1 - np.clip(blur(eye["mask"].astype(float), 1), 0, 1)
    cut[..., 3] = alpha

    # --- the bones
    where = {name: skel(p) for name, _, p in BONES}
    bones = []
    for name, parent, _ in BONES:
        x, y = where[name]
        px, py = where[parent] if parent else (x, y)
        bones.append({"name": name, **({"parent": parent, "x": round(x - px, 2), "y": round(y - py, 2)} if parent else {})})
    for name, eye in eyes.items():
        (x, y), (hx, hy), pop = skel(eye["centre"]), where["head"], "pop" + name[-2:]
        bones += [{"name": pop, "parent": "head", "x": round(x - hx, 2), "y": round(y - hy, 2)},
                  {"name": name, "parent": pop, "rotation": round(eye["angle"], 2), "scaleY": round(eye["b"] / eye["a"], 4)},
                  {"name": name + "_spin", "parent": name}]
    index = {bone["name"]: i for i, bone in enumerate(bones)}
    setup = rig.posed(bones, {})

    # --- the pictures and the bunny's mesh
    ys, xs = np.nonzero(card[..., 3] > 0.02)
    box = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    pictures = {"card": rig.resized(rig.bleed(card)[box[1]:box[3], box[0]:box[2]], ATLAS_SCALE)}
    (cx, cy) = skel(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2))
    attachments = {"card": {"card": {"x": cx, "y": cy, "width": float(box[2] - box[0]), "height": float(box[3] - box[1])}}}
    layers, points = cut_flaps(cut), []
    for name, layer in layers.items():
        pts, triangles, (x0, y0, x1, y1) = rig.grid_mesh(layer[..., 3], GRID)
        px, py = pts[:, 0], pts[:, 1]
        weights = np.zeros((len(pts), len(bones)))
        for bone, w in (shares if name == "bunny" else lambda *at: flap_shares(name, *at))(px, py).items():
            weights[:, index[bone]] = w
        for eye_name, eye in eyes.items() if name == "bunny" else ():      # round its eyes it swells with them
            k = smooth(1.7, 1.15, np.hypot(*rig.to_spin(eye, px, py)) / eye["a"])
            weights *= (1 - k)[:, None]
            weights[:, index["pop" + eye_name[-2:]]] += k
        attachments[name] = {name: {
            "type": "mesh", "uvs": [round(v, 5) for x, y in pts for v in ((x - x0) / (x1 - x0), (y - y0) / (y1 - y0))],
            "triangles": triangles, "hull": 0, "width": float(x1 - x0), "height": float(y1 - y0),
            "vertices": rig.weighted([skel(p) for p in pts], weights, bones, setup)}}
        pictures[name] = rig.resized(rig.bleed(layer[y0:y1, x0:x1]), ATLAS_SCALE)
        points.append(len(pts))
    rig.SPIRAL_TURNS = SPIRAL_TURNS
    for seed, (name, eye) in enumerate(eyes.items()):
        pic, n = rig.spiral_picture(eye, eye["radius"], seed + 3)
        pictures[name] = rig.resized(rig.bleed(pic), EYE_SCALE)
        attachments[name] = {name: {"width": float(n), "height": float(n)}}

    attachments["ways"] = {"ways": {"type": "point"}}

    # --- the atlas: the card, and the rest beside it
    os.makedirs(OUT_DIR, exist_ok=True)
    place = {"card": (PAD, PAD)}
    x, y = pictures["card"].width + 2 * PAD, PAD
    for name in (*layers, *eyes):
        place[name] = (x, y)
        y += pictures[name].height + PAD
    width = max(place[n][0] + pictures[n].width for n in pictures) + PAD
    height = max(place[n][1] + pictures[n].height for n in pictures) + PAD
    size = tuple(4 * math.ceil(v / 4) for v in (width, height))
    page = Image.new("RGBA", size, (0, 0, 0, 0))
    for name, at in place.items():
        page.paste(pictures[name], at)
    page.save(os.path.join(OUT_DIR, NAME + ".webp"), quality=90, alpha_quality=100, method=6)
    lines = [NAME + ".webp", "\tsize: %d, %d" % size, "\tfilter: MipMapLinearLinear, Linear"]
    for name, at in place.items():
        lines += [name, "\tbounds: %d, %d, %d, %d" % (*at, *pictures[name].size)]
    with open(os.path.join(OUT_DIR, NAME + ".atlas"), "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")

    skeleton = {
        "skeleton": {"spine": symbols.SPINE_VERSION, "x": -362.0, "y": -1086.0, "width": 724.0, "height": 2172.0,
                     "fps": symbols.FPS, "images": "", "audio": ""},
        "bones": bones,
        "slots": [*({"name": name, "bone": name, "attachment": name} for name in ("card", "ways")),
                  *({"name": name, "bone": name + "_spin", "attachment": name} for name in eyes),
                  *({"name": name, "bone": "bunny", "attachment": name} for name in layers)],
        "skins": [{"name": "default", "attachments": attachments}],
        "animations": {name: {"bones": symbols.timelines(pose, seconds)}
                       for name, pose, seconds in (("idle", idle, IDLE), ("show", show, SHOW), ("hit", hit, HIT))},
    }
    # (while the teeth chew on it there is nothing to see beside them)
    skeleton["animations"]["show"]["slots"] = {slot["name"]: {"attachment": [
        {"time": 0, "name": None}, {"time": round(OPENS - 0.01, 4), "name": slot["attachment"]}]} for slot in skeleton["slots"]}
    with open(os.path.join(OUT_DIR, NAME + ".json"), "w", newline="\n") as f:
        json.dump(skeleton, f, separators=(",", ":"))
    kb = lambda end: os.path.getsize(os.path.join(OUT_DIR, NAME + end)) // 1024
    print("card %dx%d px; %s points, %d bones; atlas %dx%d, %d KB; json %d KB; show %.2f s, opens at %.2f s" % (
        box[2] - box[0], box[3] - box[1], points, len(bones), *size, kb(".webp"), kb(".json"), SHOW, OPENS))
    if "--look" in sys.argv:                                   # the layers on their own, to check the cut
        folder = sys.argv[sys.argv.index("--look") + 1]
        rig.resized(card, 0.5).save(os.path.join(folder, "wr_card.png"))
        rig.resized(layers["bunny"][540:1250, 115:635], 1).save(os.path.join(folder, "wr_cut.png"))


def short_reel():
    """static/assets/symbols/wildreel.webp (SHORT_OUT, SHORT_HEIGHT)."""
    with Image.open(SOURCE) as im:
        picture = np.asarray(im.convert("RGBA").crop(im.convert("RGBA").getbbox()), dtype=np.float32)
    picture = picture * np.concatenate([np.repeat(picture[..., 3:] / 255, 3, axis=2), np.ones_like(picture[..., 3:])], axis=2)
    start, end = SHORT_OUT
    under = smooth(0, SHORT_FADE - 1, np.arange(SHORT_FADE))[:, None, None]
    faded = picture[start:start + SHORT_FADE] * (1 - under) + picture[end:end + SHORT_FADE] * under
    short = np.concatenate([picture[:start], faded, picture[end + SHORT_FADE:]])
    alpha = short[..., 3:]
    short[..., :3] = np.where(alpha > 0, short[..., :3] / np.maximum(alpha, 1) * 255, 0)
    short = Image.fromarray(np.clip(short.round(), 0, 255).astype(np.uint8), "RGBA")
    short = short.resize((round(short.width * SHORT_HEIGHT / short.height), SHORT_HEIGHT), Image.LANCZOS)
    path = os.path.join(HERE, "..", "static", "assets", "symbols", "wildreel.webp")
    short.save(path, quality=90, method=6)
    print("the menu's reel %dx%d, %d KB" % (*short.size, os.path.getsize(path) // 1024))


if __name__ == "__main__":
    main()
    short_reel()
