"""LSD Bunny's bait as a Spine 4.2 skeleton: the light in the reels that could still bring the third FS (Bait.svelte,
bait.svelte.ts), in the colours of the FS's own portal. Writes static/assets/spines/bait/bait.json, .atlas and .webp.

1 unit = 1 board unit (constants), y up, 0, 0 the middle of what it lights. Two loops, both on one beat (BEAT s; the
FS symbols' `tease` in fs-spine.py shakes on the same one):
- `column` (LOOP s): one reel's column, as wide as a reel and as tall as the board's window. The panel in it goes dark
  violet (`shade`), so that light shows on it; the bunny's eye turns in it, a spiral of violet and pink light seen at a
  slant (`spiral` on `spin` in `tilt`, clipped to the column); light comes up from below (`floor`) and runs up its two
  sides (`side`), swelling on the beat and shining out on the panel beside it (`spill`); and small puffs of the bong's
  smoke (cut from the cloud's atlas: cloud-spine.py) drift up it.
- `fs`: the light behind an FS that is already down (`aura`, AURA units across: Bait scales it to the symbol's size),
  swelling on the beat. The FS itself doesn't swell.

Run with math-sdk's env python (numpy, Pillow), after cloud-spine.py: python bait-spine.py
"""
import importlib.util, json, math, os

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))


def load(file):
    spec = importlib.util.spec_from_file_location(file.replace("-", "_").replace(".py", ""), os.path.join(HERE, file))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


symbols = load("symbols-spine.py")
rig = symbols.rig

NAME = "bait"
SPINES = os.path.join(HERE, "..", "static", "assets", "spines")
W, H = 110.0, 467.6         # constants REEL_WIDTH and WINDOW.height
BEAT = 0.6
LOOP = 4 * BEAT
PX = 1.4                    # px a unit, of what is drawn sharp (the lights are smaller)
PAGE_W = 1024

EDGE = 4.0                  # how far past the column its shade fades out
SHADE = ("24084a", "4c1488")    # top, bottom
SHADE_ALPHA = 0.94

TILT = 0.62                 # the spiral's width, of its height
PITCH = 66.0                # from one band to the next
ARMS = 2
BAND = 0.46                 # how much of that is band
VIOLET, PINK, CORE = "8a2cff", "ff62d8", "ffd9f6"

SIDE = 34.0                 # how far in the sides' light reaches
SPILL = 30.0                # and how far out
SPILL_COLOURS = ("d040ff", "8a2cff")
FLOOR = 300.0               # how far up the light from below does
WARM = "ffc27a"

AURA = 200.0
AURA_COLOURS = ("ff5fd2", "7a1fe0")     # middle, edge

# the puffs: which of the cloud's, how wide (units), where across the column, how far through the loop it sets off,
# how far it sways (units)
PUFFS = [("puff_2", 34, -30, 0.00, 5), ("puff_1", 24, 27, 0.17, 6), ("puff_3", 22, -8, 0.36, 7),
         ("puff_1", 30, 34, 0.52, 5), ("puff_3", 26, -36, 0.66, 6), ("puff_2", 24, 12, 0.83, 7)]
PUFF_TINT = "e6ccff"
RISE = 350.0                # how far one rises in the loop


def colour(text):
    return np.array([int(text[k:k + 2], 16) for k in (0, 2, 4)]) / 255


def mix(a, b, t):
    t = np.asarray(t, float)[..., None]
    return colour(a) * (1 - t) + colour(b) * t if isinstance(a, str) else a * (1 - t) + colour(b) * t


def grain(shape, seed):
    """The drawing's pencil: fine noise and faint diagonal strokes (about 1)."""
    rng = np.random.default_rng(seed)
    noise = Image.fromarray((rng.random(shape) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    j, i = np.mgrid[0:shape[0], 0:shape[1]]
    return 1 + 0.3 * (np.asarray(noise, float) / 255 - 0.5) + 0.05 * np.sin((i + j) * 0.55)


def grid(w, h, px):
    """x and y (units, from the picture's middle, y up) of every px of a picture w x h units."""
    nw, nh = round(w * px), round(h * px)
    x = ((np.arange(nw) + 0.5) / nw - 0.5) * w
    y = (0.5 - (np.arange(nh) + 0.5) / nh) * h
    return np.meshgrid(x, y)


def picture(rgb, alpha):
    return np.dstack([np.clip(rgb, 0, 1), np.clip(alpha, 0, 1)])


def shade():
    x, y = grid(W + 2 * EDGE, H, PX)
    rgb = mix(*SHADE, rig.smooth(0.1, 1, 0.5 - y / H)) * grain(x.shape, 1)[..., None]
    return picture(rgb, SHADE_ALPHA * rig.smooth(W / 2 + EDGE, W / 2 - 1.5, np.abs(x)))


def spiral():
    """Its bands: pink with a light core along their one edge, going over into violet and out at the other."""
    size = 2 * (math.hypot(W / 2 / TILT, H / 2) + 2)
    x, y = grid(size, size, PX)
    r = np.hypot(x, y)
    at = np.mod(ARMS * np.arctan2(y, x) / (2 * math.pi) + r / PITCH, 1) * PITCH
    wide = BAND * PITCH
    u = at / wide                                                   # across the band, 0 to 1
    inside = rig.smooth(0, 2.0, at) * rig.smooth(wide, 0.25 * wide, at)
    rgb = mix(PINK, VIOLET, rig.smooth(0.05, 0.8, u))
    rgb = rgb * (1 - 0.8 * np.exp(-(at / 3.4) ** 2))[..., None] + colour(CORE) * (0.8 * np.exp(-(at / 3.4) ** 2))[..., None]
    # the light it throws on what is round it
    before = np.minimum(at, PITCH - at)
    halo = 0.3 * np.exp(-before / 7.0) * (at > wide * 0.5)
    alpha = np.maximum(inside, halo) * rig.smooth(3, 15, r) * grain(x.shape, 2)
    return picture(rgb, alpha), size


def side():
    """The left side's light: x from EDGE outside the column to SIDE inside it."""
    w = EDGE + SIDE
    x, y = grid(w, H, 1)
    into = x + w / 2 - EDGE                                         # how far inside the column
    far = np.abs(into)
    rgb = mix(CORE, VIOLET, rig.smooth(0.5, 11, far))
    alpha = 0.4 * np.exp(-((into - 2.5) / 2.6) ** 2) + 0.7 * np.exp(-far / 10.0) * rig.smooth(SIDE, SIDE * 0.4, far)
    alpha *= rig.smooth(-0.5, 3.0, into) * (0.55 + 0.45 * (0.5 - y / H))
    return picture(rgb, alpha), w


def spill():
    """The left side's light on the panel, from the column's edge out (x: 0 its right end, there)."""
    x, y = grid(SPILL, H, 1)
    out = (SPILL / 2 - x) / SPILL
    return picture(mix(*SPILL_COLOURS, out), 0.62 * (1 - out) ** 2 * (0.6 + 0.4 * (0.5 - y / H)))


def floor():
    x, y = grid(W, FLOOR, 0.8)
    up = y + FLOOR / 2
    rgb = mix(mix(WARM, PINK, rig.smooth(0, 60, up)), VIOLET, rig.smooth(45, 190, up))
    alpha = (0.75 * np.exp(-up / 42.0) + 0.6 * np.exp(-up / 120.0)) * rig.smooth(FLOOR, FLOOR * 0.55, up)
    return picture(rgb, alpha * (0.8 + 0.2 * (2 * x / W) ** 2))


def aura():
    x, y = grid(AURA, AURA, 0.9)
    r = np.hypot(x, y) / (AURA / 2)
    return picture(mix(*AURA_COLOURS, rig.smooth(0.45, 0.95, r)), 0.95 * rig.smooth(1.0, 0.42, r))


def smoke():
    """The cloud's puffs, from its atlas, as big as they show here."""
    place, name = {}, None
    with open(os.path.join(SPINES, "cloud", "cloud.atlas")) as f:
        for line in f.read().splitlines():
            if "bounds:" in line:
                place[name] = [int(v) for v in line.split(":")[1].split(",")]
            elif not line.startswith("\t"):
                name = line
    page = Image.open(os.path.join(SPINES, "cloud", "cloud.webp")).convert("RGBA")
    out = {}
    for name in sorted({p[0] for p in PUFFS}):
        x, y, w, h = place[name]
        pic = page.crop((x, y, x + w, y + h))
        wide = max(p[1] for p in PUFFS if p[0] == name)
        out[name] = pic.convert("RGBa").resize((round(wide * 2), round(wide * 2 * h / w)), Image.LANCZOS).convert("RGBA")
    return out


# ---------------------------------------------------------------- the motion

def swell(t):
    """0 to 1: up softly on each beat, then away till the next."""
    u = (t % BEAT) / BEAT
    return float(rig.smooth(0, 0.24, u) * (1 - rig.smooth(0.24, 1.0, u)))


def alphas(at, duration, fps=30):
    """A slot's alpha timeline from at(t)."""
    times = np.round(np.linspace(0, duration, round(duration * fps) + 1), 4)
    vals = np.array([[at(float(t))] for t in times])
    return [{"time": float(times[k]), "value": round(float(vals[k][0]), 3)} for k in symbols.thin(times, vals, 0.006)]


def puff_at(k, t):
    """The k-th puff at t s: how far up (0 to 1) and what it does there."""
    _, _, x, off, sway = PUFFS[k]
    u = (t / LOOP + off) % 1
    grow = 0.55 + 0.45 * float(rig.smooth(0, 0.6, u))
    turn = 9 * math.sin(2 * math.pi * (u + off))
    return {"translate": (x + sway * math.sin(2 * math.pi * (1.5 * u + off)), -H / 2 - 8 + RISE * u),
            "scale": (grow, grow), "rotate": turn}, float(rig.smooth(0, 0.12, u) * (1 - rig.smooth(0.5, 0.97, u)))


def puff_keys(k):
    """Its bone's and its alpha's keys, every 1/30 s, with a jump back down where it sets off again (unseen there)."""
    off = PUFFS[k][3]
    times = sorted({round(v, 4) for v in np.linspace(0, LOOP, round(LOOP * 30) + 1)} | {round((1 - off) * LOOP - 1e-3, 4)})
    times = [t for t in times if abs(t - (1 - off) * LOOP) > 0.012 or abs(t - ((1 - off) * LOOP - 1e-3)) < 2e-4]
    if off:
        times = sorted(set(times) | {round((1 - off) * LOOP + 1e-4, 4)})
    last = lambda t: t - 1e-6 if t >= LOOP - 1e-9 else t            # (the loop's end is just before its start)
    poses = [puff_at(k, last(t)) for t in times]
    bone = {"rotate": [{"time": t, "value": round(p["rotate"], 2)} for t, (p, _) in zip(times, poses)]}
    for channel, digits in (("translate", 2), ("scale", 3)):
        bone[channel] = [{"time": t, "x": round(p[channel][0], digits), "y": round(p[channel][1], digits)}
                         for t, (p, _) in zip(times, poses)]
    return bone, [{"time": t, "value": round(a, 3)} for t, (_, a) in zip(times, poses)]


def build():
    spiral_pic, spiral_size = spiral()
    side_pic, side_wide = side()
    smokes = smoke()
    pictures = {"spiral": rig.resized(spiral_pic, 1), "shade": rig.resized(shade(), 1), "side": rig.resized(side_pic, 1),
                "floor": rig.resized(floor(), 1), "aura": rig.resized(aura(), 1), "spill": rig.resized(spill(), 1),
                **smokes}
    rig.NAME, rig.OUT_DIR, rig.PAGE_W = NAME, os.path.join(SPINES, NAME), PAGE_W
    rig.write_atlas(pictures)

    bones = [{"name": "root"}, {"name": "tilt", "parent": "root", "scaleX": TILT}, {"name": "spin", "parent": "tilt"},
             {"name": "floor", "parent": "root", "y": -H / 2}, {"name": "aura", "parent": "root"}]
    slots = [{"name": "aura", "bone": "aura"}, {"name": "spill_left", "bone": "root"}, {"name": "spill_right", "bone": "root"},
             {"name": "shade", "bone": "root"}, {"name": "clip", "bone": "root"},
             {"name": "spiral", "bone": "spin", "blend": "additive"}, {"name": "floor", "bone": "floor", "blend": "additive"}]
    shown = {
        "aura": {"aura": {"width": AURA, "height": AURA}},
        "shade": {"shade": {"width": W + 2 * EDGE, "height": H}},
        "clip": {"clip": {"type": "clipping", "end": "spiral", "vertexCount": 4,
                          "vertices": [-W / 2, -H / 2, W / 2, -H / 2, W / 2, H / 2, -W / 2, H / 2]}},
        "spiral": {"spiral": {"width": round(spiral_size, 2), "height": round(spiral_size, 2)}},
        "floor": {"floor": {"y": FLOOR / 2, "width": W, "height": FLOOR}},
    }
    turning, alpha = {}, {}
    for k, (name, wide, *_) in enumerate(PUFFS):
        one = "smoke_%d" % (k + 1)
        bones.append({"name": one, "parent": "root"})
        slots.append({"name": one, "bone": one, "color": PUFF_TINT + "ff"})
        pic = smokes[name]
        shown[one] = {name: {"width": float(wide), "height": round(wide * pic.height / pic.width, 2)}}
        turning[one], alpha[one] = puff_keys(k)
    for way, x in (("left", -1), ("right", 1)):
        slots.append({"name": way, "bone": "root", "blend": "additive"})
        shown[way] = {"side": {"x": x * (W / 2 + EDGE - side_wide / 2), "scaleX": -x, "width": side_wide, "height": H}}
        shown["spill_" + way] = {"spill": {"x": x * (W / 2 + SPILL / 2 - 0.5), "scaleX": -x, "width": SPILL, "height": H}}

    def loop(t):
        return {"floor": {"scale": (1.0, 0.86 + 0.28 * swell(t))}}

    on = lambda slot, attachment: {slot: {"attachment": [{"time": 0, "name": attachment}]}}
    column = {}
    for slot in shown:
        if slot != "aura":
            column.update(on(slot, next(iter(shown[slot]))))
    for one, keys in alpha.items():
        column[one]["alpha"] = keys
    column["spiral"]["alpha"] = alphas(lambda t: 0.62 + 0.3 * swell(t), LOOP)
    column["floor"]["alpha"] = alphas(lambda t: 0.5 + 0.5 * swell(t), LOOP)
    for way in ("left", "right"):
        column[way]["alpha"] = column["spill_" + way]["alpha"] = alphas(lambda t: 0.5 + 0.5 * swell(t), LOOP)
    moving = symbols.timelines(loop, LOOP)
    moving["spin"] = {"rotate": [{"time": 0, "value": 0}, {"time": LOOP, "value": 360}]}

    glow = {**on("aura", "aura")}
    glow["aura"]["alpha"] = alphas(lambda t: 0.45 + 0.5 * swell(t), BEAT)
    size = lambda t: 0.9 + 0.14 * swell(t)
    skeleton = {
        "skeleton": {"spine": symbols.SPINE_VERSION, "x": -W / 2 - EDGE, "y": -H / 2, "width": W + 2 * EDGE, "height": H,
                     "fps": 30, "images": "", "audio": ""},
        "bones": bones, "slots": slots, "skins": [{"name": "default", "attachments": shown}],
        "animations": {
            "column": {"slots": column, "bones": {**moving, **turning}},
            "fs": {"slots": glow, "bones": symbols.timelines(lambda t: {"aura": {"scale": (size(t), size(t))}}, BEAT)},
        },
    }
    with open(os.path.join(rig.OUT_DIR, NAME + ".json"), "w", newline="\n") as f:
        json.dump(skeleton, f, separators=(",", ":"))
    print("%s.json %d KB, spiral %d units" % (NAME, rig.size_of(".json"), spiral_size))


if __name__ == "__main__":
    build()
