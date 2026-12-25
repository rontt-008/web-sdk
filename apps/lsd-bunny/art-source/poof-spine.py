"""LSD Bunny's puff of smoke as a Spine 4.2 skeleton: what a winning symbol goes up in as the board tumbles, and the win's
cloud as it goes (SymbolPoof.svelte). Writes static/assets/spines/poof/poof.json, .atlas and .webp.

It is drawn as the user's cloud is (onlycloud.png): the crayon stripes of its white (cut from the cloud's atlas,
cloud-spine.py), its lavender in the shade, its ink round it. The game tints each one in its symbol's colour.

1 unit = 1/100 of the symbol's size, y up, 0, 0 the symbol's middle. One animation, `poof` (POOF s, once): a cloud
swells up over the symbol (CORE) and others come out from behind it (PUFFS), each slowing down, then rising as it
shrinks away; nothing else flies off it (the user had the bits round the symbols taken off). Every puff is two pictures on one bone, its ink and its white, and all the ink is
under all the white: so where puffs overlap they are one cloud with one outline round it.

Run with math-sdk's env python (numpy, Pillow), after cloud-spine.py: python poof-spine.py (~3 s)
"""
import importlib.util, json, math, os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))


def load(file):
    spec = importlib.util.spec_from_file_location(file.replace("-", "_").replace(".py", ""), os.path.join(HERE, file))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


symbols = load("symbols-spine.py")
rig = symbols.rig

NAME = "poof"
SPINES = os.path.join(HERE, "..", "static", "assets", "spines")
PAGE_W = 1024
PX = 3.0                    # px a unit
POOF = 0.62

INK = (0.33, 0.265, 0.325)          # as the cloud's
SHADE = (0.865, 0.838, 0.952)
OUTLINE = 3.6                       # how wide the ink round a puff is (units, on one of its own size)

# the shapes: the circles each is made of (x, y down, radius), scaled to 1 wide
SHAPES = {
    "a": [(-52, 16, 54), (-4, -34, 62), (50, 12, 56), (0, 22, 60)],
    "b": [(-86, 14, 46), (-42, -24, 58), (24, -38, 60), (80, 0, 52), (44, 30, 54), (-30, 34, 54), (4, 2, 64)],
    "c": [(-30, -8, 50), (30, 6, 48), (-2, 20, 46), (0, -4, 48)],
    "d": [(-78, 20, 42), (-40, -24, 52), (24, -40, 62), (80, 2, 48), (46, 36, 44), (-14, 38, 46), (4, 0, 66)],
}
SIZE = {"a": 56, "b": 64, "c": 44, "d": 108}    # how wide each is drawn (units), its ink not counted

# shape, size (of that), the way it goes (degrees, 90 up), how far (units), when it sets off (s), how long it lasts (s),
# how much it turns (degrees). No two go as far or last as long, one stays in the middle and those below are gone first:
# it breaks up as it rises, and never makes a ring
CORE = ("d", 1.0, 100, 5, 0.0, 0.40, 14)
PUFFS = [("b", 0.90, 197, 30, 0.015, 0.40, -26), ("a", 0.92, 341, 34, 0.030, 0.43, 30), ("c", 0.96, 258, 24, 0.040, 0.32, -22),
         ("a", 0.72, 80, 12, 0.090, 0.51, -16), ("b", 0.80, 131, 37, 0.030, 0.56, 20), ("c", 1.02, 27, 49, 0.040, 0.47, -34),
         ("a", 0.90, 66, 33, 0.020, 0.58, 24)]
RISE = 30.0                 # how far up they drift in their time


def crayon():
    """The striped white of the user's cloud: a clean piece of it (from the cloud's atlas), evened out, without its own
    pinkish colour (the game gives each poof its colour)."""
    page = Image.open(os.path.join(SPINES, "cloud", "cloud.webp")).convert("RGB")
    lum = np.asarray(page.crop((1416, 158, 1586, 288)), float) / 255 @ np.array([0.3, 0.59, 0.11])
    flat = rig.blur(lum, 16) / rig.blur(np.ones_like(lum), 16)
    return np.repeat(np.clip(0.965 + 1.25 * (lum / flat - 1), 0, 1)[..., None], 3, 2)


def drawn(name, white, seed):
    """A shape's two pictures: its white, and the ink under it (the same box, so they lie on each other)."""
    circles = np.array(SHAPES[name], float)
    left, right = (circles[:, 0] - circles[:, 2]).min(), (circles[:, 0] + circles[:, 2]).max()
    top, bottom = (circles[:, 1] - circles[:, 2]).min(), (circles[:, 1] + circles[:, 2]).max()
    k = SIZE[name] * PX / (right - left)
    circles = (circles - [(left + right) / 2, (top + bottom) / 2, 0]) * k
    room = OUTLINE * PX + 5
    w, h = (2 * math.ceil(v * k / 2 + room) for v in (right - left, bottom - top))
    yy, xx = np.mgrid[0:h, 0:w]
    xx, yy = xx - w / 2 + 0.5, yy - h / 2 + 0.5
    rng = np.random.default_rng(seed)

    def rough(size, much):
        noise = rig.blur(rng.normal(size=(h, w)), size)
        return much * noise / noise.std()

    far_in = lambda cs: np.max([r - np.hypot(xx - x, yy - y) for x, y, r in cs], axis=0)
    edge = far_in(circles) + rough(4, 0.5)
    lit = far_in([(x - 0.24 * r, y - 0.34 * r, 0.9 * r) for x, y, r in circles]) + rough(4, 0.9)
    tile = np.tile(white, (math.ceil(h / white.shape[0]), math.ceil(w / white.shape[1]), 1))[:h, :w]
    shade = rig.smooth(1.6, -1.6, lit)[..., None]
    fill = np.dstack([tile * (1 - shade + shade * np.array(SHADE)), np.clip(edge + 0.5, 0, 1)])
    # the ink reaches out round it, a little uneven as a crayon's, and in under it
    ink = np.clip(np.array(INK) + 0.04 * rough(1, 1)[..., None], 0, 1)
    ink = np.dstack([ink, np.clip(edge + OUTLINE * PX + rough(7, 0.9) + 0.5, 0, 1)])
    return {name + "_white": rig.resized(rig.bleed(fill), 1), name + "_ink": rig.resized(rig.bleed(ink), 1)}


def out(u):
    return 1 - (1 - min(max(u, 0.0), 1.0)) ** 3


def puff(p, t):
    """Where one is t s into the poof, and how big."""
    _, size, way, far, start, life, turn = p
    u = (t - start) / life
    if u <= 0 or u >= 1:
        return {"translate": (0.0, 0.0), "scale": (0.0, 0.0)}
    # shooting out, swelling a little too big, then shrinking away as it rises
    gone = far * out(u / 0.62)
    grow = symbols.keyed([(0, 0.42), (0.16, 1.1, "out"), (0.3, 1.0), (0.46, 0.96), (1, 0, "in")], u)
    up = RISE * max(0.0, u - 0.12) ** 1.35
    a = math.radians(way)
    return {"translate": (gone * math.cos(a), gone * math.sin(a) + up), "scale": (size * grow, size * grow),
            "rotate": turn * out(u)}


def build():
    white = crayon()
    pictures = {}
    for k, name in enumerate(SHAPES):
        pictures.update(drawn(name, white, k))
    rig.NAME, rig.OUT_DIR, rig.PAGE_W = NAME, os.path.join(SPINES, NAME), PAGE_W
    rig.write_atlas(pictures)

    # (the big one in front)
    parts = {**{"puff_%d" % (k + 1): p for k, p in enumerate(PUFFS)}, "core": CORE}
    bones = [{"name": "root"}] + [{"name": one, "parent": "root", "scaleX": 1, "scaleY": 1} for one in parts]
    slots, shown, on = [], {}, {}
    for layer in ("ink", "white"):
        for one, p in parts.items():
            slot, picture = one + "_" + layer, p[0] + "_" + layer
            pic = pictures[picture]
            slots.append({"name": slot, "bone": one})
            shown[slot] = {picture: {"width": round(pic.width / PX, 2), "height": round(pic.height / PX, 2)}}
            on[slot] = {"attachment": [{"time": 0, "name": picture}]}
    skeleton = {
        "skeleton": {"spine": symbols.SPINE_VERSION, "x": -100, "y": -100, "width": 200, "height": 200, "fps": 60, "images": "",
                     "audio": ""},
        "bones": bones, "slots": slots, "skins": [{"name": "default", "attachments": shown}],
        "animations": {"poof": {"slots": on, "bones": symbols.timelines(
            lambda t: {one: puff(p, t) for one, p in parts.items()}, POOF)}},
    }
    with open(os.path.join(rig.OUT_DIR, NAME + ".json"), "w", newline="\n") as f:
        json.dump(skeleton, f, separators=(",", ":"))
    print("%s.json %d KB, %d puffs" % (NAME, rig.size_of(".json"), len(parts)))


if __name__ == "__main__":
    build()
