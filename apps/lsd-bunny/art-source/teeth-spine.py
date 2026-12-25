"""The bunny's mouth that eats a reel (WildReel.svelte), as a Spine 4.2 skeleton: its upper jaw comes down over the reel
from the top and its lower one up from the bottom, they bite shut on it, chew and open again. Drawn here, in the way of
the bunny on the user's picture of the wild reel (wildreel.png): its colours, dark ink outlines and pencil strokes.
Writes static/assets/spines/teeth/teeth.json, teeth.atlas and teeth.webp.

One unit is one of the board's (a reel is 110 wide, 435.9 tall), the origin the reel's middle; the drawing's places are
in units too, y down. At rest (the setup pose) the mouth is shut. Its parts, back to front:
- `mouth`: the dark inside of it, seen while it is shut or chewing.
- `teeth_low` (on `low`): two small teeth in their gum, behind `chin`: the lower lip and the fur under it.
- `teeth_up` (on `up`): the two big ones, in front of the small ones, in their gum, behind `snout`: the two cheeks they
  hang out from under, the nose over them. The cheeks and the nose give (`cheek_L`, `cheek_R`, `nose`).
Every part has a soft shadow baked in, that falls on what is behind it.

Animation `bite` (END s): the teeth show at the top and the bottom and wait a moment, bite shut (at SHUT, when the reel
under them becomes the wild one), chew twice, and open (from OPENS) and go. The bunny's own `bite` (bunny-motion.py)
bites and chews with it.

Run with math-sdk's env python (numpy, Pillow): python teeth-spine.py
"""
import importlib.util, json, math, os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("symbols_spine", os.path.join(HERE, "symbols-spine.py"))
symbols = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(symbols)
rig = symbols.rig
keyed, smooth = symbols.keyed, rig.smooth

NAME = "teeth"
OUT_DIR = os.path.join(HERE, "..", "static", "assets", "spines", NAME)
S = 3                  # px a unit in the atlas
FINE = 4               # drawn this much finer still, for smooth edges
GRID = 8               # the snout's mesh, units
PAD = 4
PAGE_W = 1024

# when (s): the teeth show, have bitten shut, open again, are gone; the two chews in between
PEEK, WAIT, SHUT, CHEWS, OPENS, END = 0.22, 0.40, 0.52, (0.67, 0.87), 1.12, 1.52
CHEW = 0.2             # how long one is
OUT = 262              # how far out of the reel each jaw is before and after

INK = (0.095, 0.028, 0.075)
FUR, FUR_MID, FUR_SHADE = (0.99, 0.925, 0.955), (0.985, 0.855, 0.915), (0.80, 0.60, 0.86)
PINK, PINK_LIGHT, PINK_DARK = (0.975, 0.36, 0.50), (0.995, 0.66, 0.72), (0.80, 0.20, 0.40)
GUM, GUM_LIGHT, GUM_DARK = (0.90, 0.33, 0.50), (0.98, 0.56, 0.65), (0.66, 0.17, 0.36)
TOOTH, TOOTH_SHADE = (1.0, 0.975, 0.965), (0.79, 0.71, 0.90)
MOUTH, MOUTH_DEEP = (0.235, 0.035, 0.145), (0.10, 0.015, 0.075)
SHADOW = dict(alpha=0.42, soft=4.0, down=2.5)          # (units)

LINE = 4.4             # the ink's width, units
THIN = 3.0


def mirror(points):
    return [(-x, y) for x, y in points][::-1]


def tufts(down, side, x=54.5):
    """The fur's edge down one side (from its top end down): tufts hanging out one over the other, their tips at these
    heights."""
    out = []
    for y in down:
        out += rig.curve([(x * side, y - 38), ((x + 2.6) * side, y - 22), ((x + 10.5) * side, y)], 8)
        out += rig.curve([((x + 10.5) * side, y), ((x + 4) * side, y - 7), ((x - 1.5) * side, y - 11.5)], 6)
    return out


# the upper lip: two round cheeks with a cleft between them
LIP = [(-55.5, -132), (-54.5, -116), (-46, -100), (-28, -93), (-12, -97.5), (-3.5, -107), (0, -117)]
LIP = rig.curve(LIP) + rig.curve(mirror(LIP))[1:]
SNOUT = [(-54.5, -274), *tufts((-206, -152), -1), *LIP, *tufts((-206, -152), 1)[::-1], (54.5, -274)]
NOSE = [(0, -190), (13, -190), (23, -185), (22, -175), (12, -164), (0, -156), (-12, -164), (-22, -175), (-23, -185),
        (-13, -190), (0, -190)]
CLEFT = [(0, -157), (0.8, -140), (0, -117)]
DOTS = [(-39, -121), (-29, -128), (-26, -116)]

BIG = [(-45.5, -112), (-48, -66), (-48.5, -28), (-47, -5), (-41, 6), (-29, 10), (-14, 9.5), (-4.5, 5), (-0.6, -7),
       (0, -60), (0, -112)]
GUM_UP = [(-54, -140), (-53, -106), (-49, -88), (-44.5, -80), (-36, -84), (-25, -87), (-13, -84), (-5, -77), (0, -71)]
SMALL = [(0, 74), (0, 20), (-0.8, -5), (-5.5, -13), (-15, -16), (-24, -13.5), (-29.5, -6), (-31, 20), (-30, 74)]
GUM_LOW = [(-52, 78), (-45, 60), (-37, 48), (-30.5, 41), (-24, 47), (-16, 50), (-7, 46), (0, 38)]

LOWER_LIP = [(-54.5, 53), (-51, 58.5), (-41, 63), (-22, 66.5), (0, 67.5)]
LOWER_LIP = rig.curve(LOWER_LIP) + rig.curve(mirror(LOWER_LIP))[1:]
# the chin: its fur hangs in tufts from the jaws' corners round to its middle, over the neck
CHIN_L = [*tufts((112, 146), -1), *rig.curve([(-55, 134), (-52, 150), (-42, 166)], 8), *rig.curve([(-42, 166), (-41, 159), (-38, 154)], 5),
          *rig.curve([(-38, 154), (-30, 166), (-17, 178)], 8), *rig.curve([(-17, 178), (-18, 171), (-16, 165)], 5),
          *rig.curve([(-16, 165), (-9, 173), (0, 184)], 8)]
CHIN = [*LOWER_LIP, *mirror(CHIN_L)[::-1], *CHIN_L[::-1]]
NECK = [(-54.5, 100), (54.5, 100), (54.5, 274), (-54.5, 274)]
CREASE = [(-19, 95), (-9, 100), (0, 101.5), (9, 100), (19, 95)]


class Sheet:
    """A picture of the part of the drawing in `box` (units): painted on layer by layer."""

    def __init__(self, box, seed):
        self.box = box
        self.size = tuple(int(round((box[i + 2] - box[i]) * S)) for i in (0, 1))
        w, h = self.size
        self.rgb, self.a = np.zeros((h, w, 3)), np.zeros((h, w))
        self.rng = np.random.default_rng(seed)
        y, x = np.mgrid[0:h, 0:w]
        self.x, self.y = (x + 0.5) / S + box[0], (y + 0.5) / S + box[1]

    def mask(self, draw_on):
        k = S * FINE
        img = Image.new("L", tuple(n * FINE for n in self.size), 0)
        draw_on(ImageDraw.Draw(img), lambda x, y: ((x - self.box[0]) * k, (y - self.box[1]) * k), k)
        return np.asarray(img.resize(self.size, Image.BOX), float) / 255

    def inside(self, polygon):
        return self.mask(lambda d, at, k: d.polygon([at(*p) for p in polygon], fill=255))

    def line(self, points, width, ends=1.0):
        """An ink line along the points, `ends` as wide at its ends."""
        def on(d, at, k):
            p = np.array([at(*q) for q in points])
            step = np.hypot(*np.diff(p, axis=0).T)
            far = np.concatenate([[0], np.cumsum(step)])
            for s in np.arange(0, far[-1] + 1, 2):
                x, y = (np.interp(s, far, p[:, i]) for i in (0, 1))
                r = width * k / 2 * (ends + (1 - ends) * max(0.0, math.sin(math.pi * min(s / far[-1], 1))) ** 0.6)
                d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        return self.mask(on)

    def paint(self, m, colour, solid=True):
        """The colour where m is (on what is there already, if not `solid`)."""
        if not solid:
            m = m * (self.a > 0)
        colour = np.asarray(colour, float)
        a = m + self.a * (1 - m)
        under = self.rgb * (self.a * (1 - m))[..., None]
        self.rgb = np.where(a[..., None] > 1e-6, (under + colour * m[..., None]) / np.maximum(a, 1e-6)[..., None], self.rgb)
        self.a = a

    def strokes(self, slope, length=7.0, soft=0.35):
        """Pencil strokes, -1..1 or so: noise drawn out `length` units along the slope (dx, dy)."""
        w, h = self.size
        n = int(length * S)
        more = n + 4
        noise = self.rng.normal(size=(h + 2 * more, w + 2 * more))
        d = np.array(slope, float) / math.hypot(*slope)
        out = sum(np.roll(noise, (int(round(d[1] * k)), int(round(d[0] * k))), (0, 1)) for k in range(-n // 2, n // 2 + 1))
        out = rig.blur(out, max(1, soft * S))[more:-more, more:-more]
        return out / (2.2 * out.std())

    def picture(self):
        """What is painted, with its shadow under it."""
        soft, down = SHADOW["soft"] * S, int(round(SHADOW["down"] * S))
        shade = rig.shifted(self.a, down, 0)
        shade = np.asarray(Image.fromarray((shade * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(soft)), float) / 255
        return rig.stacked(np.dstack([np.zeros(self.rgb.shape) + np.array(INK) * 0.6, shade * SHADOW["alpha"]]),
                           np.dstack([self.rgb, self.a]))


def mix(p, q, k):
    p, q = np.asarray(p, float), np.asarray(q, float)
    return p + (q - p) * np.asarray(k)[..., None]


def fur(sheet, silhouette, shade):
    """The fur's colours in the silhouette: strokes hanging down, a little out to the sides, and `shade` (0..1; its edge
    in strokes too)."""
    m = sheet.inside(silhouette)
    out = sheet.strokes((-0.35, 1), 9)
    out = np.where(sheet.x > 0, out[:, ::-1], out)
    colour = mix(FUR, FUR_MID, np.clip(0.42 + 0.5 * out, 0, 1))
    streak = np.clip(smooth(0.3, 0.7, shade + 0.17 * out), 0, 1)
    colour = mix(colour, mix(FUR_SHADE, (0.90, 0.72, 0.90), np.clip(0.4 + 0.45 * out, 0, 1)), 0.88 * streak)
    sheet.paint(m, colour)


def teeth(sheet, shapes, up):
    """Two teeth, lit from the left as the bunny's are: shade down their right sides and by the gum."""
    pencil = sheet.strokes((0.12, 1), 8)
    for shape in shapes:
        line = rig.curve(shape)
        x0, x1 = min(p[0] for p in shape), max(p[0] for p in shape)
        u = (sheet.x - x0) / (x1 - x0)
        near_gum = smooth(-58, -80, sheet.y) if up else smooth(22, 44, sheet.y)
        shade = np.clip(smooth(0.66, 0.86, u + 0.05 * pencil) * 0.75 + near_gum * 0.7, 0, 1)
        colour = mix(np.clip(mix(TOOTH, (0.965, 0.915, 0.945), np.clip(0.3 + 0.4 * pencil, 0, 1)), 0, 1), TOOTH_SHADE, shade)
        sheet.paint(sheet.inside(line), colour)
        sheet.paint(sheet.line(line, LINE if up else 3.6), INK)


def gum(sheet, edge, far):
    """The gum: from its edge along the teeth (left half, mirrored) back to y `far`."""
    line = rig.curve(edge)
    line = line + [(-x, y) for x, y in line[::-1]][1:]
    m = sheet.inside(line + [(line[-1][0], far), (line[0][0], far)])
    pencil = sheet.strokes((1, 0.25), 5)
    # lit along its edge, darker in under the lip
    edge_y = np.interp(sheet.x, [p[0] for p in line], [p[1] for p in line])
    deep = np.abs(sheet.y - edge_y)
    colour = mix(mix(GUM_LIGHT, GUM, smooth(1.5, 7.5, deep + 1.6 * pencil)), GUM_DARK, 0.75 * smooth(10, 24, deep + 2 * pencil))
    sheet.paint(m, colour)
    sheet.paint(sheet.line(line, THIN), INK)


def draw_teeth_up():
    s = Sheet((-62, -146, 62, 26), 11)
    teeth(s, (BIG, mirror(BIG)), True)
    gum(s, GUM_UP, -140)
    return s


def draw_teeth_low():
    s = Sheet((-62, -30, 62, 84), 12)
    teeth(s, (SMALL, mirror(SMALL)), False)
    gum(s, GUM_LOW, 78)
    return s


def draw_snout():
    s = Sheet((-76, -270, 76, -78), 13)
    lip = np.interp(s.x, [p[0] for p in LIP], [p[1] for p in LIP])
    over = lip - s.y                                           # how far over the lip each px is
    side = np.abs(s.x)
    # in shade: along the lip, beside the cleft, down the sides, and round the nose
    shade = np.maximum.reduce([smooth(17, 5, over), 0.9 * smooth(40, 54, side) * smooth(-120, -150, s.y),
                               0.8 * smooth(9, 2, side) * smooth(-158, -150, s.y),
                               0.95 * smooth(33, 25, np.hypot(s.x, (s.y + 173) * 1.35)) * smooth(-176, -164, s.y)])
    fur(s, SNOUT, shade)
    s.paint(s.line(SNOUT, LINE), INK)
    s.paint(s.line(rig.curve(CLEFT), LINE * 0.92, 0.9), INK)
    for x, y in DOTS + mirror(DOTS):
        s.paint(s.line([(x - 0.4, y), (x + 0.4, y)], 3.1), INK)
    for tick in ([(-44, -186), (-38, -176), (-36, -164)], [(-31, -226), (-22, -219), (-17, -209)],
                 [(-49, -238), (-41, -230), (-38, -219)]):     # the fur's own lines
        for line in (tick, mirror(tick)):
            s.paint(s.line(rig.curve(line), 3.4, 0.12), INK)
    # the nose, wet
    nose = rig.curve(NOSE)
    m = s.inside(nose)
    pencil = s.strokes((1, 0.2), 4)
    s.paint(m, mix(mix(PINK_LIGHT, PINK, smooth(-187, -176, s.y + 1.5 * pencil)), PINK_DARK, 0.8 * smooth(-170, -160, s.y + pencil)))
    s.paint(m * smooth(1.0, 0.75, np.hypot((s.x + 7) / 9.5, (s.y + 183) / 3.4)), (1.0, 0.93, 0.95))
    s.paint(s.line(nose, LINE), INK)
    return s


def draw_chin():
    s = Sheet((-76, 26, 76, 270), 14)
    lip = np.interp(s.x, [p[0] for p in LOWER_LIP], [p[1] for p in LOWER_LIP])
    under = s.y - lip
    side = np.abs(s.x)
    # the neck, in the chin's shade
    fur(s, NECK, np.maximum(smooth(250, 205, s.y + 0.25 * side), 0.9 * smooth(38, 54, side)))
    for x in (-54.5, 54.5):
        s.paint(s.line([(x, 120), (x, 280)], LINE), INK)
    edge = np.interp(side, [0, 17, 30, 42, 54], [176, 172, 160, 156, 132])          # (about where its tufts hang from)
    crease = 101.5 - 6.5 * (s.x / 19) ** 2
    wide = np.clip(1 - (s.x / 27) ** 2, 0, 1)
    shade = np.maximum.reduce([0.9 * smooth(40, 54, side) * smooth(66, 90, s.y), smooth(24, 9, edge - s.y),
                               smooth(17 * wide + 1, 5 * wide, s.y - crease) * smooth(-1, 1, s.y - crease) * smooth(0, 0.2, wide)])
    fur(s, CHIN, shade)
    s.paint(s.line([*CHIN, CHIN[0]], LINE), INK)
    s.paint(s.line(rig.curve(CREASE), 3.8, 0.15), INK)
    # the lip itself, lit
    s.paint(0.55 * smooth(2.4, 3.2, under) * smooth(7.2, 5.4, under) * smooth(50, 40, side), (1.0, 0.97, 0.98), solid=False)
    for tick in ([(-43, 98), (-36, 107), (-34, 118)], [(-27, 126), (-20, 134), (-18, 144)], [(-30, 212), (-23, 220), (-21, 231)]):
        for line in (tick, mirror(tick)):
            s.paint(s.line(rig.curve(line), 3.4, 0.12), INK)
    return s


def draw_mouth():
    s = Sheet((-56, -132, 56, 76), 15)
    s.paint(np.ones(s.a.shape), mix(MOUTH_DEEP, MOUTH, smooth(56, 30, np.abs(s.x)) * smooth(-132, -60, s.y)))
    return s


# the bones: name, parent, where (units, y down)
BONES = [
    ("root", None, (0, 0)),
    ("low", "root", (0, 110)),
    ("up", "root", (0, -150)),
    ("cheek_L", "up", (-28, -134)),
    ("cheek_R", "up", (28, -134)),
    ("nose", "up", (0, -170)),
]


# --- what it does

def chew(t, k):
    """0, up to 1 and back over the k-th chew: the mouth open."""
    u = np.clip((t - CHEWS[k]) / CHEW, 0, 1)
    return math.sin(math.pi * u) ** 2


rig.EASE.update(snap=lambda u: u ** 3, fling=lambda u: 1 - (1 - u) ** 2.6)
# how far each jaw is from shut (of OUT; under 0: pressed in further)
WAY = [(0, 1), (PEEK, 0.79, "out"), (WAIT, 0.845), (SHUT, 0, "snap"), (SHUT + 0.035, -0.022, "out"), (SHUT + 0.12, 0),
       (OPENS - 0.09, 0), (OPENS, -0.02), (END, 1, "fling")]


def up_at(t):
    return OUT * keyed(WAY, t) + 3.5 * (chew(t, 0) + chew(t, 1))


def low_at(t):
    return -OUT * keyed(WAY, t) - 15 * (chew(t, 0) + chew(t, 1))


def hanging(path, hz, die):
    """How far what hangs on it by a spring (hz, dying away by `die` of the critical) is behind the path, units: t -> it."""
    step = 1 / 960
    at = np.array([path(k * step) for k in range(-1, int(END / step) + 3)])
    push = np.diff(at, 2) / step
    w = 2 * math.pi * hz
    x = v = 0.0
    out = []
    for p in push:
        v -= p + (w * w * x + 2 * die * w * v) * step
        x += v * step
        out.append(x)
    return lambda t: out[int(round(t / step))]


CHEEKS, NOSED, CHINNED = hanging(up_at, 5.0, 0.38), hanging(up_at, 6.5, 0.35), hanging(low_at, 4.6, 0.4)


def give(lag, much, most):
    """What a lag (units) makes of a soft part: (scale x, scale y)."""
    s = most * math.tanh(much * lag / most)
    return (1 - 0.6 * s, 1 + s)


def bite(t):
    left, right = chew(t, 0), chew(t, 1)
    way = right - left                                         # it chews to one side, then the other
    twitch = smooth(SHUT, SHUT + 0.08, t) * smooth(OPENS + 0.05, OPENS - 0.05, t) * math.sin(2 * math.pi * 7.5 * t)
    cheek, nose, chin = (hung(t) for hung in (CHEEKS, NOSED, CHINNED))
    (lx, ly), (rx, ry), (nx, ny), (cx, cy) = (give(cheek, 0.006, 0.16), give(cheek, 0.006, 0.16), give(nose, 0.005, 0.14),
                                              give(-chin, 0.004, 0.10))
    return {
        "up": {"translate": (1.2 * way, up_at(t)), "rotate": -0.8 * way},
        "low": {"translate": (6.0 * way, low_at(t)), "rotate": 2.4 * way, "scale": (cx, cy)},
        "cheek_L": {"scale": (lx * (1 + 0.10 * left), ly * (1 + 0.09 * left)), "translate": (0.0, 2.5 * left)},
        "cheek_R": {"scale": (rx * (1 + 0.10 * right), ry * (1 + 0.09 * right)), "translate": (0.0, 2.5 * right)},
        "nose": {"scale": (nx, ny), "rotate": 5.0 * float(twitch), "translate": (0.0, 1.2 * float(twitch))},
    }


# the mouth's inside shows only while the jaws are (nearly) shut on it, and comes and goes at once. It hangs between them,
# in MOUTH_ROWS rows from under the upper lip to under the chin, so that no edge of it ever shows
MOUTH_ON = [(0, 0), (SHUT - 0.013, 0), (SHUT - 0.012, 1), (OPENS + 0.009, 1), (OPENS + 0.01, 0)]
MOUTH_ROWS = 8


def main():
    skel = lambda p: (p[0], -p[1])
    where = {name: skel(p) for name, _, p in BONES}
    bones = []
    for name, parent, _ in BONES:
        x, y = where[name]
        px, py = where[parent] if parent else (0, 0)
        bones.append({"name": name, **({"parent": parent, "x": round(x - px, 2), "y": round(y - py, 2)} if parent else {})})
    index = {bone["name"]: i for i, bone in enumerate(bones)}
    setup = rig.posed(bones, {})

    pictures, attachments = {}, {}
    for name, bone, sheet in (("mouth", "root", draw_mouth()), ("teeth_low", "low", draw_teeth_low()), ("chin", "low", draw_chin()),
                              ("teeth_up", "up", draw_teeth_up()), ("snout", "up", draw_snout())):
        x0, y0, x1, y1 = sheet.box
        pic = np.dstack([sheet.rgb, sheet.a]) if name == "mouth" else sheet.picture()
        pictures[name] = rig.resized(rig.bleed(pic), 0.25 if name == "mouth" else 1)
        if name == "mouth":
            down = np.repeat(np.arange(MOUTH_ROWS + 1) / MOUTH_ROWS, 2)
            across = np.tile([0.0, 1.0], MOUTH_ROWS + 1)
            across[[0, -2]], across[[1, -1]] = 0.015, 0.985      # (a little in at its ends, behind the fur)
            weights = np.zeros((len(down), len(bones)))
            weights[:, index["up"]], weights[:, index["low"]] = 1 - down, down
            attachments[name] = {name: {
                "type": "mesh", "uvs": [round(v, 5) for uv in zip(across, down) for v in uv], "hull": 0,
                "triangles": [i + k for i in range(0, 2 * MOUTH_ROWS, 2) for k in (0, 1, 2, 1, 3, 2)],
                "width": float(x1 - x0), "height": float(y1 - y0),
                "vertices": rig.weighted([skel((x0 + u * (x1 - x0), y0 + v * (y1 - y0))) for u, v in zip(across, down)],
                                         weights, bones, setup)}}
            continue
        if name != "snout":
            bx, by = where[bone]
            attachments[name] = {name: {"x": (x0 + x1) / 2 - bx, "y": -(y0 + y1) / 2 - by, "width": float(x1 - x0),
                                        "height": float(y1 - y0)}}
            continue
        pts, triangles, (a, b, c, d) = rig.grid_mesh(pic[..., 3], GRID * S)
        w, h = sheet.size
        ux, uy = pts[:, 0] / S + x0, pts[:, 1] / S + y0
        weights = np.zeros((len(pts), len(bones)))
        weights[:, index["up"]] = 1
        for part, (cx, cy, rx, ry) in (("cheek_L", (-28, -120, 33, 36)), ("cheek_R", (28, -120, 33, 36)), ("nose", (0, -174, 30, 24))):
            k = smooth(1.15, 0.55, np.hypot((ux - cx) / rx, (uy - cy) / ry)) * (0.95 if part != "nose" else 1)
            weights *= (1 - k)[:, None]
            weights[:, index[part]] += k
        attachments[name] = {name: {
            "type": "mesh", "uvs": [round(v, 5) for x, y in pts for v in (x / w, y / h)], "triangles": triangles, "hull": 0,
            "width": float(x1 - x0), "height": float(y1 - y0),
            "vertices": rig.weighted([skel(p) for p in zip(ux, uy)], weights, bones, setup)}}

    # --- the atlas, in rows, the tallest first
    os.makedirs(OUT_DIR, exist_ok=True)
    place, x, y, shelf, wide = {}, PAD, PAD, 0, 0
    for name in sorted(pictures, key=lambda n: -pictures[n].height):
        w, h = pictures[name].size
        if x + w + PAD > PAGE_W:
            x, y, shelf = PAD, y + shelf + PAD, 0
        place[name] = (x, y)
        x += w + PAD
        shelf, wide = max(shelf, h), max(wide, x)
    size = tuple(4 * math.ceil(v / 4) for v in (wide, y + shelf + PAD))
    page = Image.new("RGBA", size, (0, 0, 0, 0))
    for name, at in place.items():
        page.paste(pictures[name], at)
    page.save(os.path.join(OUT_DIR, NAME + ".webp"), quality=92, alpha_quality=100, method=6)
    lines = [NAME + ".webp", "\tsize: %d, %d" % size, "\tfilter: MipMapLinearLinear, Linear"]
    for name, at in place.items():
        lines += [name, "\tbounds: %d, %d, %d, %d" % (*at, *pictures[name].size)]
    with open(os.path.join(OUT_DIR, NAME + ".atlas"), "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")

    skeleton = {
        "skeleton": {"spine": symbols.SPINE_VERSION, "x": -76.0, "y": -270.0, "width": 152.0, "height": 540.0,
                     "fps": symbols.FPS, "images": "", "audio": ""},
        "bones": bones,
        "slots": [{"name": name, "bone": bone, "attachment": name} for name, bone in (
            ("mouth", "root"), ("teeth_low", "low"), ("chin", "low"), ("teeth_up", "up"), ("snout", "up"))],
        "skins": [{"name": "default", "attachments": attachments}],
        "animations": {"bite": {
            "slots": {"mouth": {"rgba": [{"time": round(t, 4), "color": "ffffff%02x" % round(255 * v)} for t, v in MOUTH_ON]}},
            "bones": symbols.timelines(bite, END)}},
    }
    with open(os.path.join(OUT_DIR, NAME + ".json"), "w", newline="\n") as f:
        json.dump(skeleton, f, separators=(",", ":"))
    kb = lambda end: os.path.getsize(os.path.join(OUT_DIR, NAME + end)) // 1024
    print("atlas %dx%d, %d KB; json %d KB; shut at %.2f s, opens at %.2f s, gone at %.2f s" % (
        *size, kb(".webp"), kb(".json"), SHUT, OPENS, END))


if __name__ == "__main__":
    main()
