"""LSD Bunny's symbols as Spine 4.2 skeletons, one each on one shared atlas, so they move on the reels the way Crystal
Hollows' symbols do: idle at rest, a squash as they land, a hit as they win. Made from the game's own pictures of them
(static/assets/symbols/*.webp, cut by board-art.py), so a skeleton at rest is exactly its picture and the game can
show the picture while the reels spin and the skeleton once they stop. Writes static/assets/spines/symbols/<name>.json
(one skeleton each), symbols.atlas and symbols.webp. (The free spins symbol, S, is made from parts of its own:
fs-spine.py.)

The rig (places in the picture's px, y down; Spine's units are its px too, y up, from the picture's middle):
- One weighted grid mesh of the picture (GRID px cells). Its lower part follows `base` (the middle of its bottom
  edge), its upper part `top` (TOP of the way up), blended in between, so it squashes onto its base and bends like
  jelly. Parts of some pictures have bones of their own (PARTS: the mushroom's caps, the syringe's plunger and drop,
  the bag's seal, the wild's head, ears, tongue and drool, the carrot's leaves, words and smoke), their points on them
  by soft masks (polygons or circles, softened by `feather` px).
- The wild's spiral eyes spin, as the bunny's do (bunny-spine.py, whose eye helpers this uses): what shows of each
  eye's spiral is a clipping polygon on the head, and inside it a new spiral in the drawing's two colours turns.

Animations (keyed every 1/FPS s, then thinned to the keys that matter):
- `idle` (IDLE s, looping; it starts and ends on the picture, so it follows on from the still with no jump): it
  breathes and sways from its base, its parts each their own way (MOTION, and the parts' motions in each maker).
- `land` (LAND s): Crystal Hollows' LAND_POSE: it squashes onto its base as it lands, stretches back and settles.
- `hit` (HIT s): Crystal Hollows' hit: it crouches, springs up swelling and leaning, drops back, lands with a squash
  and settles on the picture, its parts reacting. The wild's (TWEAK s) is its tweak: it goes crazy (its head shaking,
  ears flailing, tongue wagging and eyes whirling, the whole of it shuddering) and calms down.

Run with math-sdk's env python (numpy, Pillow): python symbols-spine.py
"""
import importlib.util, json, math, os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("bunny_spine", os.path.join(HERE, "bunny-spine.py"))
rig = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rig)

PICTURES = os.path.join(HERE, "..", "static", "assets", "symbols")
OUT_DIR = os.path.join(HERE, "..", "static", "assets", "spines", "symbols")
SPINE_VERSION = "4.2.40"
GRID = 18              # the mesh's cells, px (the wild's: WILD_GRID, for its smaller parts)
WILD_GRID = 10
ATLAS_SCALE = 0.85     # the pictures' size in the atlas (they show at ~100-260 px in the game)
PAD = 4
PAGE_W = 2048
FPS = 60
IDLE = 4.0
LAND = 0.45
HIT = 1.0
TWEAK = 1.5
TOP = 0.55             # where `top` is, of the way up the picture
EYE_SEARCH = 32        # how far round each guess to look for the wild's spirals (px)
EYE_TURNS = 3          # turns its spirals make in IDLE (clockwise); TWEAK_TURNS more in its tweak
TWEAK_TURNS = 5
SPIRAL_TURNS = 2.2     # how many times its spirals' bands wind out (as drawn: fewer than the bunny's, so the bands
                       # stay apart at the wild's size and don't blur into orange)
SPIRAL_VIVID = 1.25    # their two colours that much further from grey than the drawing's (the median is duller)

# the pictures (their files' names) and which of the game's symbols each is
SYMBOLS = {"blotter": "H1", "mushroom": "H2", "syringe": "H3", "bag": "H4", "a": "L1", "k": "L2", "q": "L3",
           "j": "L4", "10": "L5", "wild": "W", "carrot": "C"}

# How each moves (fractions of its height and degrees). idle: `breath` (how much it squashes and stretches, once a
# loop, `breaths` times), `sway` (the whole, from its base), `bend` (its top, a little later), `bob` (px up and down);
# hit: `hop` (how high it springs), `lean`, `swell` (its top). The letters differ a little so they don't move as one.
DEFAULT = dict(breath=0.022, breaths=1, sway=1.2, bend=2.4, bob=0.0, hop=0.09, lean=1.0, swell=0.08)
MOTION = {
    "blotter": dict(sway=1.6, bend=3.0),
    "mushroom": dict(breath=0.015, sway=0.8, bend=1.6),
    "syringe": dict(breath=0.012, sway=1.0, bend=1.4),
    "bag": dict(breath=0.03, bend=2.0),
    "a": dict(sway=1.4, bend=3.0, breaths=2),
    "k": dict(sway=1.0, bend=2.6, lean=-1.0),
    "q": dict(sway=1.6, bend=2.2, breaths=2, lean=1.2),
    "j": dict(sway=1.2, bend=3.2, lean=-1.1),
    "10": dict(sway=1.3, bend=2.8, breaths=2),
    "wild": dict(breath=0.012, sway=0.5, bend=0.8, hop=0.06, swell=0.05),
    "carrot": dict(breath=0.02, sway=1.6, bend=2.6, hop=0.12, lean=1.3, swell=0.1),
}

# Parts with bones of their own: name -> parent bone, pivot (px), region (a polygon, or ("circle", x, y, r)), how
# soft its edge is (px), whether it is only within its parent part's region, and whether it is only the drawing's
# fur (`fur`: its light fur and pink insides, outlines and what they enclose; not the purple and gold behind it,
# so that stays put as the ears and head swing).
PARTS = {
    "blotter": {
        # the front sheet, with the smiley, flutters over the ones behind it
        "tab": dict(parent="top", at=(150, 165), feather=10, region=[
            (20, 40), (90, 20), (205, 15), (255, 30), (262, 95), (288, 125), (296, 200), (280, 245), (235, 270),
            (160, 290), (85, 298), (22, 288), (12, 200), (15, 110)]),
    },
    "mushroom": {
        "cap": dict(parent="top", at=(150, 168), feather=8, region=[
            (0, 0), (330, 0), (330, 120), (300, 145), (240, 160), (185, 172), (120, 176), (60, 172), (0, 165)]),
        "cap2": dict(parent="base", at=(258, 255), feather=7, region=[
            (172, 200), (195, 168), (250, 150), (305, 160), (348, 200), (348, 252), (290, 258), (230, 262),
            (178, 252)]),
    },
    "syringe": {
        "plunger": dict(parent="top", at=(255, 62), feather=6, region=[
            (190, 45), (228, 0), (305, 0), (305, 85), (262, 112), (215, 104)]),
        "drop": dict(parent="base", at=(20, 322), feather=4, region=[(0, 326), (40, 326), (42, 389), (0, 389)]),
    },
    "bag": {
        "seal": dict(parent="top", at=(178, 90), feather=10, region=[
            (15, 40), (80, 28), (250, 12), (337, 26), (337, 112), (180, 118), (20, 138)]),
    },
    "carrot": {
        "smoke_L": dict(parent="base", at=(100, 230), feather=11, region=[
            (0, 30), (120, 30), (195, 40), (190, 84), (150, 118), (112, 152), (86, 184), (84, 250), (76, 380), (0, 380)]),
        "smoke_R": dict(parent="base", at=(300, 260), feather=11, region=[
            (322, 145), (396, 145), (396, 270), (345, 350), (262, 330), (258, 372), (180, 398), (134, 384), (186, 336),
            (262, 284), (310, 220)]),
        "words": dict(parent="top", at=(197, 230), feather=9, region=[
            (84, 158), (200, 140), (290, 133), (304, 140), (300, 174), (276, 218), (267, 232), (270, 306), (202, 326),
            (102, 314), (102, 254), (90, 251)]),
        "leaves": dict(parent="top", at=(278, 101), feather=9, region=[
            (188, -10), (402, -10), (402, 152), (338, 150), (322, 120), (292, 113), (268, 100), (248, 88), (226, 72),
            (188, 58)]),
    },
    "wild": {
        "head": dict(parent="top", at=(180, 238), feather=8, fur=True, region=[
            (70, 120), (110, 100), (240, 100), (275, 130), (290, 175), (280, 215), (245, 235), (215, 246),
            (185, 256), (145, 252), (110, 236), (80, 215), (60, 180)]),
        "ear_L": dict(parent="head", at=(150, 108), feather=6, fur=True, region=[
            (40, 118), (42, 70), (70, 35), (110, 10), (150, 0), (178, 8), (182, 45), (176, 95), (165, 112),
            (140, 108), (115, 112), (90, 122), (60, 128)]),
        "ear_L_tip": dict(parent="ear_L", at=(150, 25), feather=10, within=True, region=[
            (0, 0), (128, 0), (128, 140), (0, 140)]),
        "ear_R": dict(parent="head", at=(228, 112), feather=6, fur=True, region=[
            (198, 108), (205, 70), (225, 40), (255, 30), (290, 45), (318, 75), (338, 120), (340, 180), (325, 195),
            (300, 185), (285, 150), (268, 125), (245, 115), (220, 118)]),
        "ear_R_tip": dict(parent="ear_R", at=(262, 42), feather=10, within=True, region=[
            (282, 0), (349, 0), (349, 210), (282, 210)]),
        "tongue": dict(parent="head", at=(158, 210), feather=4, region=[
            (135, 205), (170, 200), (178, 225), (170, 248), (150, 252), (135, 240), (130, 220)]),
        "drool": dict(parent="tongue", at=(156, 250), feather=3, within=True, region=[
            (146, 246), (168, 246), (168, 290), (146, 290)]),
    },
}
# where to look for the wild's spirals (px)
WILD_EYES = {"eye_L": (160, 160), "eye_R": (215, 182)}

# Crystal Hollows' LAND_POSE (its constants.ts): squash up to `squash` of its height onto its base, the width the other
# way by `widen` of that, `cycles` half-waves dying away by `decay`
LAND_POSE = dict(squash=0.12, cycles=3, decay=3.5, widen=0.5)

# The hit's keys (times as fractions of HIT; eased in and out unless said): the base's spring (of `hop`), its squash,
# the whole's lean (of `lean`) and the top's bend and swell (of `swell`)
HIT_Y = [(0, 0), (0.12, 0), (0.34, 1, "out"), (0.44, 0.9), (0.56, 0, "in"), (1, 0)]
HIT_SX = [(0, 1), (0.12, 1.08), (0.34, 0.95), (0.56, 0.98), (0.62, 1.1), (0.74, 0.97), (0.86, 1.02), (1, 1)]
HIT_SY = [(0, 1), (0.12, 0.88), (0.34, 1.08), (0.56, 1.03), (0.62, 0.86), (0.74, 1.04), (0.86, 0.985), (1, 1)]
HIT_LEAN = [(0, 0), (0.12, -1.5), (0.34, 4), (0.56, -2), (0.7, 1.5), (0.85, -0.5), (1, 0)]
HIT_BEND = [(0, 0), (0.12, -3), (0.34, 7), (0.5, 4), (0.62, -4), (0.76, 2.5), (0.9, -1), (1, 0)]
HIT_SWELL = [(0, 0), (0.12, 0), (0.34, 1), (0.56, 0.7), (0.66, 0), (1, 0)]
# how a part with give in it (a cap, the bag) squashes through the hit, a little after the whole
HIT_JIGGLE = [(0, 1), (0.14, 0.92), (0.36, 1.12), (0.56, 1.06), (0.65, 0.82), (0.77, 1.1), (0.89, 0.96), (1, 1)]

# what is close enough when thinning keys: degrees, units, scale
TOLERANCE = {"rotate": 0.05, "translate": 0.05, "scale": 0.0006}


def soft_region(region, size, feather):
    """1 inside the region, 0 outside, softened over ~feather px (the picture's size)."""
    img = Image.new("L", size, 0)
    draw = ImageDraw.Draw(img)
    if region[0] == "circle":
        _, x, y, r = region
        draw.ellipse((x - r, y - r, x + r, y + r), fill=255)
    else:
        draw.polygon(region, fill=255)
    return np.asarray(img.filter(ImageFilter.GaussianBlur(feather)), float) / 255


def osc(amplitude, t, cycles=1, phase=0.0, period=IDLE):
    """A sine `cycles` times a loop, 0 at the loop's start (so the loop starts and ends on the picture)."""
    w = 2 * math.pi * cycles / period
    return amplitude * (math.sin(w * t + phase) - math.sin(phase))


def breath(t, cycles=1, phase=0.0, period=IDLE):
    """0 to 1 and back, `cycles` times a loop, starting at 0 (with a phase it is shifted, and still 0 at the start:
    with pi it goes 0 to -1 and back, the other way)."""
    w = 2 * math.pi * cycles / period
    return 0.5 * (math.cos(phase) - math.cos(w * t + phase))


def keyed(keys, u):
    return rig.eased(keys, u)


def thin(times, vals, tol):
    """The fewest keys (indexes) such that straight lines between them stay within tol of every sampled value."""
    keep = {0, len(times) - 1}
    stack = [(0, len(times) - 1)]
    while stack:
        i0, i1 = stack.pop()
        if i1 - i0 < 2:
            continue
        u = (times[i0 + 1:i1] - times[i0]) / (times[i1] - times[i0])
        lerp = vals[i0] + (vals[i1] - vals[i0]) * u[:, None]
        err = np.abs(vals[i0 + 1:i1] - lerp).max(axis=1)
        k = int(np.argmax(err))
        if err[k] > tol:
            keep.add(i0 + 1 + k)
            stack += [(i0, i0 + 1 + k), (i0 + 1 + k, i1)]
    return sorted(keep)


def timelines(pose_at, duration):
    """Spine bone timelines from pose_at(t) -> {bone: {"rotate": deg, "translate": (x, y), "scale": (x, y)}}."""
    times = np.round(np.arange(0, duration + 1e-9, 1 / FPS), 4)
    if times[-1] < duration - 1e-6:
        times = np.append(times, duration)
    poses = [pose_at(float(t)) for t in times]
    rest = {"rotate": (0.0,), "translate": (0.0, 0.0), "scale": (1.0, 1.0)}
    out = {}
    for bone in sorted({b for p in poses for b in p}):
        for channel in ("rotate", "translate", "scale"):
            raw = [p.get(bone, {}).get(channel, rest[channel]) for p in poses]
            vals = np.array([v if isinstance(v, tuple) else (v,) for v in raw], float)
            if np.abs(vals - np.array(rest[channel])).max() < TOLERANCE[channel]:
                continue
            keys = []
            for k in thin(times, vals, TOLERANCE[channel]):
                key = {"time": float(times[k])}
                if channel == "rotate":
                    key["value"] = round(float(vals[k][0]), 3)
                else:
                    key["x"], key["y"] = (round(float(v), 4 if channel == "scale" else 2) for v in vals[k])
                keys.append(key)
            out.setdefault(bone, {})[channel] = keys
    return out


def merge(*poses):
    """Poses added together: turns and moves added, scales multiplied."""
    out = {}
    for pose in poses:
        for bone, channels in pose.items():
            mine = out.setdefault(bone, {})
            for channel, v in channels.items():
                if channel == "rotate":
                    mine[channel] = mine.get(channel, 0.0) + v
                elif channel == "translate":
                    x, y = mine.get(channel, (0.0, 0.0))
                    mine[channel] = (x + v[0], y + v[1])
                else:
                    x, y = mine.get(channel, (1.0, 1.0))
                    mine[channel] = (x * v[0], y * v[1])
    return out


# --- every symbol's motion: the generic idle, land and hit, and each one's own parts

def idle_generic(m, H):
    def pose(t):
        b = breath(t, m["breaths"])
        return {
            "base": {"scale": (1 - 0.5 * m["breath"] * b, 1 + m["breath"] * b), "rotate": osc(m["sway"], t),
                     "translate": (0.0, osc(m["bob"] * H, t, 1, 1.2))},
            "top": {"rotate": osc(m["bend"], t, 1, -0.8)},
        }
    return pose


def land_pose(t):
    """Crystal Hollows' landPose: how much it is squashed (of its height) at t s."""
    u = min(t / LAND, 1.0)
    return LAND_POSE["squash"] * math.exp(-LAND_POSE["decay"] * u) * math.sin(math.pi * LAND_POSE["cycles"] * u)


def land_generic(t):
    s = land_pose(t)
    lag = land_pose(max(0.0, t - 0.05))
    return {"base": {"scale": (1 + s * LAND_POSE["widen"], 1 - s)}, "top": {"scale": (1 - 0.3 * lag, 1 + 0.3 * lag)}}


def hit_generic(m, H):
    def pose(t):
        u = t / HIT
        swell = 1 + m["swell"] * keyed(HIT_SWELL, u)
        return {
            "base": {"translate": (0.0, m["hop"] * H * keyed(HIT_Y, u)), "scale": (keyed(HIT_SX, u), keyed(HIT_SY, u)),
                     "rotate": m["lean"] * keyed(HIT_LEAN, u)},
            "top": {"rotate": m["lean"] * keyed(HIT_BEND, u), "scale": (swell, swell)},
        }
    return pose


def jiggle(u, lag=0.0, amount=1.0):
    """A soft part's squash through the hit, `lag` (of HIT) after the whole: (scale x, scale y)."""
    sy = 1 + amount * (keyed(HIT_JIGGLE, max(0.0, u - lag)) - 1)
    return (1 + 0.6 * (1 - sy), sy)


def settle(u, start, cycles, decay=4.0):
    """A wobble dying away from `start` (fractions of the animation) to its end: 0 before, -1..1 after."""
    if u <= start:
        return 0.0
    v = (u - start) / (1 - start)
    return math.exp(-decay * v) * math.sin(math.pi * 2 * cycles * v) * (1 - v)


def extra_idle(name, axis):
    if name == "blotter":
        return lambda t: {"tab": {"rotate": osc(2.2, t, 2, 0.6)}}
    if name == "mushroom":
        def pose(t):
            b1, b2 = breath(t, 1), breath(t, 1, math.pi)
            return {"cap": {"scale": (1 - 0.02 * b1, 1 + 0.04 * b1), "rotate": osc(1.8, t, 1, 0.5)},
                    "cap2": {"scale": (1 - 0.025 * b2, 1 + 0.05 * b2), "rotate": osc(-2.6, t, 1, 1.5)}}
        return pose
    if name == "syringe":
        def pose(t):
            push = 5 * breath(t, 1)
            # the drop swells slowly, then lets go (back in the last tenth), twice a loop
            half = IDLE / 2
            v = (t % half) / half
            grow = v ** 2 if v < 0.9 else (1 - (v - 0.9) / 0.1) ** 2 * 0.81
            return {"plunger": {"translate": (axis[0] * push, axis[1] * push)},
                    "drop": {"scale": (1 - 0.12 * grow, 1 + 0.4 * grow)}}
        return pose
    if name == "bag":
        def pose(t):
            b = breath(t, 1, 0)
            return {"top": {"scale": (1 + 0.025 * b, 1 + 0.012 * b)}, "seal": {"rotate": osc(2.4, t, 2)}}
        return pose
    if name == "carrot":
        def pose(t):
            b = breath(t, 2)
            return {"leaves": {"rotate": osc(4.5, t, 1, -0.7) + osc(1.6, t, 3, 0.4)},
                    "words": {"scale": (1 + 0.035 * b, 1 + 0.035 * b)},
                    "smoke_L": {"translate": (osc(3.0, t, 1, 0.8), osc(4.0, t, 1, 2.1)), "rotate": osc(1.6, t, 1, 0.3)},
                    "smoke_R": {"translate": (osc(-3.0, t, 1, 0.2), osc(4.0, t, 1, 3.6)), "rotate": osc(-1.6, t, 1, 1.4)}}
        return pose
    if name == "wild":
        def pose(t):
            turn = -360 * EYE_TURNS * t / IDLE
            b = breath(t, 2)
            return {"head": {"rotate": osc(2.0, t), "translate": (0.0, osc(2.0, t, 2))},
                    "ear_L": {"rotate": osc(4.0, t, 1, -0.9)}, "ear_L_tip": {"rotate": osc(7.0, t, 1, -1.5)},
                    "ear_R": {"rotate": osc(-4.0, t, 1, -1.1)}, "ear_R_tip": {"rotate": osc(-7.5, t, 1, -1.8)},
                    "tongue": {"rotate": osc(7.0, t, 2)},
                    "drool": {"scale": (1 - 0.06 * b, 1 + 0.25 * b)},
                    "eye_L_spin": {"rotate": turn}, "eye_R_spin": {"rotate": turn}}
        return pose
    return lambda t: {}


def extra_land(name):
    def lagged(part, lag=0.05, amount=1.6):
        return lambda t: {part: {"scale": (1 + 0.5 * amount * land_pose(max(0.0, t - lag)),
                                           1 - amount * land_pose(max(0.0, t - lag)))}}
    if name == "mushroom":
        return lambda t: merge(lagged("cap")(t), lagged("cap2", 0.08)(t))
    if name == "syringe":
        return lambda t: {"drop": {"scale": (1 - 0.6 * land_pose(t), 1 + 3 * land_pose(t))}}
    if name == "bag":
        return lagged("seal", 0.06, 1.2)
    if name == "carrot":
        return lambda t: merge(lagged("words", 0.05, 0.9)(t), {"leaves": {"rotate": 70 * land_pose(max(0.0, t - 0.05))}})
    if name == "wild":
        return lambda t: merge(lagged("head", 0.04, 1.2)(t),
                               {"ear_L": {"rotate": 60 * land_pose(max(0.0, t - 0.06))},
                                "ear_R": {"rotate": -60 * land_pose(max(0.0, t - 0.06))}})
    return lambda t: {}


def extra_hit(name, axis):
    if name == "blotter":
        return lambda t: {"tab": {"rotate": 9 * settle(t / HIT, 0.1, 2.5, 2.5)}}
    if name == "mushroom":
        return lambda t: {"cap": {"scale": jiggle(t / HIT, 0.02, 1.2)}, "cap2": {"scale": jiggle(t / HIT, 0.06, 1.4)}}
    if name == "syringe":
        def pose(t):
            u = t / HIT
            push = 22 * keyed([(0, 0), (0.56, 0), (0.62, 1, "out"), (0.8, 1), (1, 0)], u)
            drip = keyed([(0, 0), (0.58, 0), (0.66, 1, "out"), (0.8, 0.3), (0.9, 0.6), (1, 0)], u)
            return {"plunger": {"translate": (axis[0] * push, axis[1] * push)},
                    "drop": {"scale": (1 - 0.25 * drip, 1 + 0.9 * drip)}}
        return pose
    if name == "bag":
        def pose(t):
            u = t / HIT
            puff = 1 + 0.06 * keyed(HIT_SWELL, u)
            return {"top": {"scale": (puff, puff)}, "seal": {"rotate": 10 * settle(u, 0.1, 3, 2.0)}}
        return pose
    if name == "carrot":
        def pose(t):
            u = t / HIT
            s = keyed([(0, 1), (0.12, 0.94), (0.34, 1.16), (0.56, 1.06), (0.64, 0.95), (0.8, 1.03), (1, 1)], u)
            return {"words": {"scale": (s, s)}, "leaves": {"rotate": 16 * settle(u, 0.1, 3, 2.2)}}
        return pose
    return lambda t: {}


def tweak(t):
    """The wild going crazy: everything shaking fast, dying away to rest at TWEAK s; its eyes whirling round."""
    u = t / TWEAK
    env = (1 - math.exp(-t / 0.05)) * (1 - u) ** 2
    two_pi = 2 * math.pi
    spin = -360 * TWEAK_TURNS * (1 - (1 - u) ** 2)
    bulge = 1 + 0.22 * env * (0.5 + 0.5 * math.sin(two_pi * 8 * t))
    return {
        "base": {"scale": (1 + 0.04 * env * math.sin(two_pi * 6 * t), 1 - 0.06 * env * math.sin(two_pi * 6 * t)),
                 "rotate": 3 * env * math.sin(two_pi * 9 * t + 1)},
        "top": {"rotate": 4 * env * math.sin(two_pi * 7 * t + 0.3)},
        "head": {"rotate": 9 * env * math.sin(two_pi * 7.5 * t),
                 "translate": (6 * env * math.sin(two_pi * 11 * t + 0.5), 4 * env * math.sin(two_pi * 13 * t)),
                 "scale": (1 + 0.07 * env * math.sin(two_pi * 5 * t) ** 2, 1 + 0.07 * env * math.sin(two_pi * 5 * t) ** 2)},
        "ear_L": {"rotate": 15 * env * math.sin(two_pi * 6 * t + 1)},
        "ear_L_tip": {"rotate": 22 * env * math.sin(two_pi * 6 * t - 0.2)},
        "ear_R": {"rotate": -15 * env * math.sin(two_pi * 6.5 * t + 2)},
        "ear_R_tip": {"rotate": -24 * env * math.sin(two_pi * 6.5 * t + 0.8)},
        "tongue": {"rotate": 30 * env * math.sin(two_pi * 9 * t)},
        "drool": {"scale": (1 - 0.2 * env * abs(math.sin(two_pi * 4 * t)), 1 + 0.9 * env * abs(math.sin(two_pi * 4 * t)))},
        "eye_L": {"scale": (bulge, bulge)}, "eye_R": {"scale": (bulge, bulge)},
        "eye_L_spin": {"rotate": spin}, "eye_R_spin": {"rotate": spin},
    }


# --- one symbol's skeleton

def fur_of(rgba):
    """The wild's bunny (soft, 0 to 1): its light fur and pink insides, grown over their outlines and the soft dark
    glow round the drawing (so they go with it), with what they enclose (eyes, mouth) filled in; not the purple swirl
    and gold badge behind it."""
    r, g, b = (rgba[..., k] * 255 for k in range(3))
    fur = (np.minimum(np.minimum(r, g), b) > 165) | ((r > 190) & (g > 95) & (b > 120))
    fur = rig.fill_holes(rig.dilate(fur & (rgba[..., 3] > 0.5), 8))
    img = Image.fromarray((fur * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
    return np.asarray(img, float) / 255


def build(name, pictures):
    m = {**DEFAULT, **MOTION.get(name, {})}
    rgba = np.asarray(Image.open(os.path.join(PICTURES, name + ".webp")).convert("RGBA"), float) / 255
    H, W = rgba.shape[:2]
    parts = PARTS.get(name, {})

    def sk(p):
        return (p[0] - W / 2, H / 2 - p[1])

    where = {"root": (W / 2, H / 2), "base": (W / 2, H), "top": (W / 2, H * (1 - TOP))}
    where.update({part: spec["at"] for part, spec in parts.items()})
    parent = {"base": "root", "top": "base", **{part: spec["parent"] for part, spec in parts.items()}}
    bones_json = [{"name": "root"}]
    for bone in ["base", "top", *parts]:
        (x, y), (px, py) = sk(where[bone]), sk(where[parent[bone]])
        bones_json.append({"name": bone, "parent": parent[bone], "x": round(x - px, 2), "y": round(y - py, 2)})

    # the wild's eyes: found from their colours, as the bunny's are
    eyes = {}
    if name == "wild":
        rig.EYE_SEARCH = EYE_SEARCH
        for eye_name, guess in WILD_EYES.items():
            eye = eyes[eye_name] = rig.measure_eye(rgba, guess)
            eye["outline"] = rig.eye_outline(eye)
            ys, xs = np.nonzero(eye["mask"])
            eye["radius"] = max(math.hypot(*rig.to_spin(eye, eye["corner"][0] + x + 0.5, eye["corner"][1] + y + 0.5))
                                for x, y in zip(xs, ys)) + 2
            at, head = sk(eye["centre"]), sk(where["head"])
            bones_json.append({"name": eye_name, "parent": "head", "x": round(at[0] - head[0], 2),
                               "y": round(at[1] - head[1], 2), "rotation": round(eye["angle"], 2),
                               "scaleY": round(eye["b"] / eye["a"], 4)})
            bones_json.append({"name": eye_name + "_spin", "parent": eye_name})
            print("  %s: centre (%.1f, %.1f), semi-axes %.1f x %.1f, angle %.1f, clip %d points" % (
                eye_name, eye["centre"][0], eye["centre"][1], eye["a"], eye["b"], eye["angle"], len(eye["outline"])))
    index = {bone["name"]: i for i, bone in enumerate(bones_json)}
    setup = rig.posed(bones_json, {})

    # the mesh and each point's weights: base to top up the picture, then each part takes its share
    pts, triangles, (x0, y0, x1, y1) = rig.grid_mesh(rgba[..., 3], WILD_GRID if name == "wild" else GRID)
    px, py = pts[:, 0], pts[:, 1]
    up = (H - py) / H
    weights = np.zeros((len(pts), len(bones_json)))
    weights[:, index["top"]] = rig.smooth(0.15, 0.85, up)
    weights[:, index["base"]] = 1 - weights[:, index["top"]]
    masks = {}
    fur = rig.sample(fur_of(rgba), px, py) if any(spec.get("fur") for spec in parts.values()) else None
    for part, spec in parts.items():
        mask = rig.sample(soft_region(spec["region"], (W, H), spec["feather"]), px, py)
        if spec.get("fur"):
            mask = mask * fur
        if spec.get("within"):
            mask = mask * masks[spec["parent"]]
        masks[part] = mask
        weights *= (1 - mask)[:, None]
        weights[:, index[part]] += mask
    vertices = rig.weighted([sk(p) for p in pts], weights, bones_json, setup)
    cw, ch = x1 - x0, y1 - y0
    uvs = [round(v, 5) for k in range(len(pts)) for v in ((px[k] - x0) / cw, (py[k] - y0) / ch)]
    pictures[name] = rig.resized(rig.bleed(rgba[y0:y1, x0:x1]), ATLAS_SCALE)

    attachments = {name: {name: {"type": "mesh", "uvs": uvs, "triangles": triangles, "vertices": vertices,
                                 "hull": 0, "width": float(cw), "height": float(ch)}}}
    slots = [{"name": name, "bone": "root", "attachment": name}]
    rig.SPIRAL_TURNS = SPIRAL_TURNS
    for seed, (eye_name, eye) in enumerate(eyes.items()):
        eye["colours"] = [np.clip(c.mean() + (c - c.mean()) * SPIRAL_VIVID, 0, 1) for c in eye["colours"]]
        pic, n = rig.spiral_picture(eye, eye["radius"], seed + 7)
        region = "%s_%s" % (name, eye_name)
        pictures[region] = rig.resized(rig.bleed(pic), ATLAS_SCALE)
        head = sk(where["head"])
        clip = [round(v, 2) for x, y in eye["outline"] for v in (sk((x, y))[0] - head[0], sk((x, y))[1] - head[1])]
        slots += [{"name": eye_name + "_clip", "bone": "head", "attachment": eye_name + "_clip"},
                  {"name": eye_name, "bone": eye_name + "_spin", "attachment": region}]
        attachments[eye_name + "_clip"] = {eye_name + "_clip": {"type": "clipping", "end": eye_name,
                                                                "vertexCount": len(eye["outline"]), "vertices": clip}}
        attachments[eye_name] = {region: {"width": float(n), "height": float(n)}}

    # the animations
    plunger = np.array(sk((22, 318))) - np.array(sk((265, 35)))     # the syringe's way, plunger to needle
    axis = tuple(plunger / np.linalg.norm(plunger))
    idle = lambda t: merge(idle_generic(m, H)(t), extra_idle(name, axis)(t))
    land = lambda t: merge(land_generic(t), extra_land(name)(t))
    if name == "wild":
        hit, hit_time = tweak, TWEAK
    else:
        hit, hit_time = (lambda t: merge(hit_generic(m, H)(t), extra_hit(name, axis)(t))), HIT
    animations = {"idle": {"bones": timelines(idle, IDLE)}, "land": {"bones": timelines(land, LAND)},
                  "hit": {"bones": timelines(hit, hit_time)}}

    skeleton = {
        "skeleton": {"spine": SPINE_VERSION, "x": -W / 2, "y": -H / 2, "width": float(W), "height": float(H),
                     "fps": FPS, "images": "", "audio": ""},
        "bones": bones_json,
        "slots": slots,
        "skins": [{"name": "default", "attachments": attachments}],
        "animations": animations,
    }
    with open(os.path.join(OUT_DIR, name + ".json"), "w", newline="\n") as f:
        json.dump(skeleton, f, separators=(",", ":"))
    keys = sum(len(v) for a in animations.values() for b in a["bones"].values() for v in b.values())
    print("%-8s %s: %dx%d px, %d points, %d triangles, %d bones, %d keys, %d KB" % (
        name, SYMBOLS[name], W, H, len(pts), len(triangles) // 3, len(bones_json), keys,
        os.path.getsize(os.path.join(OUT_DIR, name + ".json")) // 1024))


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pictures = {}
    for name in SYMBOLS:
        build(name, pictures)

    # the atlas: every picture (and the wild's spirals) on one page, in shelves
    place, x, y, shelf = {}, PAD, PAD, 0
    for name, pic in pictures.items():
        if x + pic.width + PAD > PAGE_W:
            x, y, shelf = PAD, y + shelf + PAD, 0
        place[name] = (x, y)
        x += pic.width + PAD
        shelf = max(shelf, pic.height)
    page_h = 1 << int(math.ceil(math.log2(y + shelf + PAD)))
    page = Image.new("RGBA", (PAGE_W, page_h), (0, 0, 0, 0))
    for name, pic in pictures.items():
        page.paste(pic, place[name])
    page.save(os.path.join(OUT_DIR, "symbols.webp"), quality=92, alpha_quality=100, method=6)
    lines = ["symbols.webp", "\tsize: %d, %d" % (PAGE_W, page_h), "\tfilter: MipMapLinearLinear, Linear"]
    for name, pic in pictures.items():
        lines += [name, "\tbounds: %d, %d, %d, %d" % (place[name][0], place[name][1], pic.width, pic.height)]
    with open(os.path.join(OUT_DIR, "symbols.atlas"), "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("atlas %dx%d, %d KB" % (PAGE_W, page_h, os.path.getsize(os.path.join(OUT_DIR, "symbols.webp")) // 1024))


if __name__ == "__main__":
    main()
