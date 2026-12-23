"""LSD Bunny's bunny as a Spine 4.2 skeleton with an idle animation, from the user's drawing (bunny.webp, a lossless copy
of their bunny.png, already cut out). Writes static/assets/spines/bunny/bunny.json, bunny.atlas and bunny.webp.

The rig (all places in source px of the drawing, 1024x1536, y down; Spine's units are source px too, y up, from ORIGIN):
- One weighted grid mesh of the whole drawing (GRID px cells, only those with any picture in them). Each of its points
  follows the bones it is weighted to, blended softly, so the bunny bends without seams: the legs and feet stay on
  `root`; the body above the hips on `hips`; the head above the neck on `head`; each ear on `ear_*` (from its base)
  and its floppy end on `ear_*_tip` (from the fold); the tongue on `tongue` and the drop of drool on `drool`.
- The spiral eyes: what shows of each eye's spiral (found from its colours: the left eye a lemon, the right a tall oval
  with the nose over its corner) is a clipping polygon on the head, `eye_*_clip`. Inside it spins a new spiral in the
  drawing's own two colours with a pencil grain (the drawn one can't turn: it is no circle, and turning it would carry
  bits of the outline and the nose round), on `eye_*_spin`, whose parent `eye_*` is turned to the eye's ellipse and
  squashed to it (scaleY = minor/major), so the spiral winds and spins oval, as drawn. The outline and nose stay put.

- The throwing arm (its right, the board's side in the game) on its own: the body has it taken out (from the user's
  redrawing without it, bunny-no-arm.png, patched in where it was), and in its place is its other arm, cut out of the
  drawing and mirrored, so the two match: a mesh on `arm`, `forearm` and `hand`, at rest on its hip as drawn. What it
  throws is the game's to draw: the slot `held` (on the bone `grip`, in its fist, behind it) has a point attachment
  while it holds it, and `thrown` (on `flight`) while it flies off after it lets go; the game puts its picture there.

The animation `idle` (DURATION s, looping): the bunny sways and breathes from the hips, the head sways a little later,
the ears swing after it (their ends later still), the tongue wags twice and the drool stretches, and the spirals spin
EYE_TURNS turns. Every motion is a sine (or a steady turn), keyed every 1/FPS s. The animation `throw` (see THROW...),
played over it on another track: it winds up behind its head, whips what it holds out towards the board and lets go (the
event `release`), and puts its hand back on its hip.

Run with any Python with numpy and Pillow (e.g. math-sdk's env): python bunny-spine.py
"""
import json, math, os, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "bunny.webp")
OUT_DIR = os.path.join(HERE, "..", "static", "assets", "spines", "bunny")
NAME = "bunny"

SPINE_VERSION = "4.2.40"
ORIGIN = (512, 1500)   # the skeleton's root, in source px: between the feet, on the ground
GRID = 24              # the mesh's cells, in source px
BODY_SCALE = 0.6       # the drawing's size in the atlas (it shows at ~0.3-0.45 of its source size in the game)
EYE_SCALE = 0.8        # the eyes' size in the atlas
PAD = 4                # px between the atlas's pictures
PAGE_W = 1024
FPS = 30
DURATION = 2.4
EYE_TURNS = 2          # turns each spiral makes in DURATION (clockwise)
SPIRAL_TURNS = 3.2     # how many times each spiral's bands wind from its middle to the ellipse's edge

# the bones: name, parent, where (source px). The eyes' bones are added once the eyes are measured.
BONES = [
    ("root", None, ORIGIN),
    ("hips", "root", (512, 1230)),
    ("head", "hips", (480, 800)),
    ("ear_L", "head", (425, 415)),
    ("ear_L_tip", "ear_L", (470, 75)),
    ("ear_R", "head", (610, 455)),
    ("ear_R_tip", "ear_R", (790, 175)),
    ("tongue", "head", (425, 700)),
    ("drool", "tongue", (432, 795)),
]

# the parts the ears, tongue and drool are (polygons in source px; softened by FEATHER px)
EAR_L = [(40, 0), (560, 0), (530, 90), (490, 250), (462, 330), (458, 405), (420, 428), (340, 425), (250, 440), (40, 440)]
EAR_R = [(548, 420), (560, 330), (640, 180), (720, 90), (850, 70), (1024, 180), (1024, 720), (850, 720), (780, 620),
         (735, 545), (690, 505), (640, 480), (590, 465)]
TONGUE = [(395, 680), (450, 690), (455, 800), (420, 805), (330, 790), (295, 745), (300, 705)]
DROOL = [(410, 788), (454, 788), (454, 892), (410, 892)]
FEATHER = 6

# where to look for each eye's spiral (source px), and how far round
EYES = {"eye_L": (430, 518), "eye_R": (612, 568)}
EYE_SEARCH = 115

# The throwing arm (the drawing's right arm, on the board's side when mirrored in the game) is its own part. The body
# without it: the user's redrawing of the bunny with it taken out (bunny-no-arm.png, ChatGPT, every line ~1-2 px off
# the original), used only where the arm was: where its picture differs from the drawing inside PATCH_AREA, grown by
# PATCH_GROW px and softened, shifted PATCH_SHIFT px across to sit on the drawing, and at the hip leaning over by
# PATCH_LEAN's px more (from none to all of it, down its rows), so its outline runs on into the drawing's below it.
# Everywhere else (the face and its eyes) stays the drawing.
NO_ARM = os.path.join(HERE, "bunny-no-arm.png")
PATCH_AREA = (470, 760, 820, 1122)
ARM_WAS = [(538, 805), (548, 772), (640, 766), (720, 762), (752, 790), (745, 870), (745, 960), (720, 1040),
           (700, 1125), (630, 1130), (590, 1090), (560, 1000), (525, 900)]
PATCH_GROW = 8
PATCH_SHIFT = -2
PATCH_LEAN = (9, 1000, 1104)
# The arm put in its place: the drawing's other arm (its left, hand on hip), cut out along OTHER_ARM (source px; soft
# by ARM_FEATHER px where it is cut through fur, below the chin and across the chest) and mirrored round x =
# ARM_MIRROR_X onto the right, so the two arms match: in front of the body, but down to ARM_TUCKED (y) it comes out from
# behind it (the chin and the chest's fur), as the other does. Lit with the body, as it is there at rest.
# Its joints (in the left arm, before mirroring): the shoulder, the elbow, the wrist, the middle of the fist. A mesh
# of ARM_GRID px cells, each point on the bones arm (shoulder to elbow), forearm (elbow to wrist) and hand (wrist to
# fist, and the fist round it) by how near it is to each (blended over ~JOINT_BLEND px round the joints); the top of
# the shoulder SHOULDER_STAY on the body too, so it stays tucked under the chin as the arm turns. Its rest (and setup)
# pose is as drawn; it sways a little.
OTHER_ARM = [(322, 768), (345, 788), (385, 800), (392, 830), (385, 865), (365, 882), (348, 890), (343, 920),
             (340, 948), (348, 956), (366, 972), (373, 1000), (371, 1035), (357, 1066), (330, 1092), (265, 1102),
             (215, 1100), (185, 1075), (175, 1040), (160, 990), (148, 950), (150, 912), (160, 882), (182, 845),
             (208, 818), (245, 798), (288, 780)]
ARM_FEATHER = 2
ARM_MIRROR_X = 457.5
ARM_TUCKED = 870
ARM_JOINTS = {"shoulder": (340, 830), "elbow": (205, 915), "wrist": (320, 975), "fist": (285, 1045)}
FIST_RADIUS = 50
ARM_GRID = 10
JOINT_BLEND = 14
SHOULDER_STAY = 0.7
# Where what it throws is held: in the fist (behind it, poking out), its middle half way from GRIP_IN_FIST[0] to [1]
# and turned that way (in the left arm's fist).
GRIP_IN_FIST = ((232, 1062), (176, 1116))
# The animation `throw` (THROW s, played over `idle` on a track above it, so the eyes keep spinning): it leans back winding the arm up behind its head (the arm drawn behind the body while it is up there), whips it
# over and lets go (the event `release`, at RELEASE s), follows through leaning in, and settles back to its rest. The
# thing then flies FLIGHT (x, y units: towards the board when mirrored) in FLIGHT_SECONDS, ARC units high, spinning
# and growing to FLIGHT_GROWS its size.
THROW = 1.4
RELEASE = 0.68
FLIGHT = (900, -40)
FLIGHT_SECONDS = 0.55
ARC = 180
FLIGHT_GROWS = 1.4
# Its keys: each bone's turns (degrees, y up) at times (s), eased into each ("io" in and out, "in" speeding up, "out"
# slowing down, "lin" steady). The arm's: the upper arm's way from pointing straight out to the drawing's right, the
# forearm's and the hand's bends from straight (REST: as drawn; (REST, d): d more); the rest from the setup pose. The
# elbow stays bent the way it is drawn (a drawn bend unbent looks kinked). It holds the thing from HELD_FROM s
# (hidden behind the head), and the arm is behind the body from BEHIND[0] to BEHIND[1] s.
REST = "rest"
THROW_KEYS = {
    "arm": [(0, REST), (0.30, 140), (0.48, 150), (0.62, 70, "in"), (0.68, 25, "lin"), (0.82, -25, "out"),
            (1.10, (REST, -8)), (1.40, REST)],
    "forearm": [(0, REST), (0.30, -100), (0.48, -110), (0.62, -80, "in"), (0.68, -45, "lin"), (0.82, -60, "out"),
                (1.10, (REST, 6)), (1.40, REST)],
    "hand": [(0, REST), (0.30, 60), (0.48, 70), (0.62, 30, "in"), (0.68, 10, "lin"), (0.82, 30, "out"),
             (1.10, (REST, -4)), (1.40, REST)],
    "hips": [(0, 0), (0.30, 5), (0.48, 6), (0.62, -2, "in"), (0.68, -6, "lin"), (0.82, -7, "out"), (1.10, 1), (1.40, 0)],
    "head": [(0, 0), (0.30, 7), (0.48, 8), (0.62, -3, "in"), (0.68, -8, "lin"), (0.82, -10, "out"), (1.10, 2),
             (1.40, 0)],
    "ear_L": [(0, 0), (0.30, -6), (0.68, 10), (0.90, -5), (1.40, 0)],
    "ear_L_tip": [(0, 0), (0.35, -8), (0.75, 14), (0.98, -6), (1.40, 0)],
    "ear_R": [(0, 0), (0.30, -10), (0.68, 16), (0.90, -8), (1.40, 0)],
    "ear_R_tip": [(0, 0), (0.35, -12), (0.75, 20), (0.98, -9), (1.40, 0)],
    "tongue": [(0, 0), (0.30, -8), (0.70, 14), (0.90, -10), (1.10, 5), (1.40, 0)],
}
HELD_FROM = 0.3
BEHIND = (0.13, 0.67)

# The light of the game's room (art-source/background.png) on the bunny, baked into its drawing (not its eyes, which keep
# their colours and seem to glow): it stands right of the board, mirrored (MIRRORED), with the room's lamp up to its
# left on screen and the sunset window behind it to its right. The room is painted in clean shapes of light and shade,
# so the bunny is too:
# - It is swollen up into smooth round forms, one for each part of it: they end at its ink outlines and at CHIN, where
#   its head ends over its chest; the lines inside FACE are only drawn on the head; the tongue (the pink in TONGUE_FORM)
#   is a form of its own.
# - A form is lit where it faces LAMP (towards the lamp on screen: x right, y down, z at the viewer) by more than
#   LIT_FROM, in shade where it doesn't, and in deep shade past DEEP_FROM; (where, how softly). The shade painted in the
#   drawing (fur darker than PAINTED, from all to none of it, its pencil grain smoothed out) is PAINTED_SHADE as dark.
# - LIGHT multiplies the drawing's colours: `lit`, turning `warm` where it faces the lamp most (WARM_FROM, from none to
#   all of it) and stands nearest it; `shade` and `deep`, the room's violet. It dims by up to FAR_DARK away from the
#   lamp. The drawing's grey ink turns into the room's, INK.
# - The window lights the outline's edges facing WINDOW (on screen): RIM, a crisp band RIM_WIDTH px wide inside the ink.
MIRRORED = True
LAMP = (-0.62, -0.55, 0.56)
WINDOW = (1.0, -0.3)
FACE = [(300, 560), (330, 450), (380, 380), (512, 384), (535, 450), (566, 474), (650, 476), (704, 560), (712, 650),
        (690, 690), (640, 740), (560, 772), (512, 800), (500, 870), (455, 900), (405, 890), (392, 800), (355, 730),
        (318, 640), (270, 596), (282, 548)]
CHIN = [(350, 776), (400, 800), (450, 806), (530, 808)]
TONGUE_FORM = [(388, 684), (420, 670), (456, 684), (476, 704), (508, 740), (510, 800), (474, 822), (450, 822), (412, 816),
               (392, 770)]
LIT_FROM = (0.36, 0.05)
DEEP_FROM = (0.0, 0.08)
PAINTED = (0.775, 0.825)
PAINTED_SHADE = 0.7
WARM_FROM = (0.45, 1.0)
LIGHT = {"lit": (1.05, 0.97, 1.02), "warm": (1.12, 0.96, 0.76), "shade": (0.56, 0.42, 0.82),
         "deep": (0.4, 0.28, 0.66)}
FAR_DARK = 0.18
INK = (0.085, 0.03, 0.13)
RIM = (1.0, 0.47, 0.42)
RIM_WIDTH = 15


def smooth(e0, e1, v):
    """0 at e0, 1 at e1 (either way round), smooth in between."""
    t = np.clip((np.asarray(v, float) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def skel(p):
    """Source px -> Spine units (from ORIGIN, y up)."""
    return (p[0] - ORIGIN[0], ORIGIN[1] - p[1])


def soft_mask(polygons, size):
    """1 inside any of the polygons, 0 outside, softened over ~FEATHER px."""
    img = Image.new("L", size, 0)
    draw = ImageDraw.Draw(img)
    for poly in polygons:
        draw.polygon(poly, fill=255)
    return np.asarray(img.filter(ImageFilter.GaussianBlur(FEATHER)), float) / 255


def sample(mask, xs, ys):
    h, w = mask.shape
    return mask[np.clip(np.round(ys).astype(int), 0, h - 1), np.clip(np.round(xs).astype(int), 0, w - 1)]


def dilate(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


def erode(m, r):
    return ~dilate(~m, r)


def fill_holes(m):
    """The mask with everything not reachable from its border filled in."""
    h, w = m.shape
    outside = np.zeros_like(m)
    stack = [(y, x) for y in range(h) for x in (0, w - 1)] + [(y, x) for x in range(w) for y in (0, h - 1)]
    while stack:
        y, x = stack.pop()
        if 0 <= y < h and 0 <= x < w and not m[y, x] and not outside[y, x]:
            outside[y, x] = True
            stack += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
    return ~outside


def component(m, start):
    """The part of the mask joined to start (y, x)."""
    h, w = m.shape
    out = np.zeros_like(m)
    stack = [start]
    while stack:
        y, x = stack.pop()
        if 0 <= y < h and 0 <= x < w and m[y, x] and not out[y, x]:
            out[y, x] = True
            stack += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
    return out


def measure_eye(rgba, guess):
    """An eye's spiral: what shows of it inside its outline (a mask of the search box, the nose's bite left out), the
    ellipse that fits it (centre in source px, semi-axes a >= b, angle of a in degrees, y up) and its two colours."""
    gx, gy = guess
    box = rgba[gy - EYE_SEARCH:gy + EYE_SEARCH, gx - EYE_SEARCH:gx + EYE_SEARCH] * 255
    r, g, b, al = box[..., 0], box[..., 1], box[..., 2], box[..., 3]
    yellow = (r > 190) & (g > 140) & (b < 120) & (al > 200)
    magenta = (r > 140) & (b > 90) & (g < 110) & (r - g > 60) & (al > 200)
    # the spiral's own blob (the one round the guess), its pencil gaps closed and holes filled
    m = fill_holes(erode(dilate(yellow | magenta, 4), 4))
    m = component(m, (EYE_SEARCH, EYE_SEARCH))
    ys, xs = np.nonzero(m)
    cx, cy = xs.mean(), ys.mean()
    cov = np.cov(np.stack([xs - cx, ys - cy]))
    evals, evecs = np.linalg.eigh(cov)
    a, b = 2 * math.sqrt(evals[1]), 2 * math.sqrt(evals[0])
    vx, vy = evecs[:, 1]
    angle = math.degrees(math.atan2(-vy, vx))          # y up
    colours = [np.median(box[sel & m][:, :3], axis=0) / 255 for sel in (magenta, yellow)]
    return dict(mask=m, corner=(gx - EYE_SEARCH, gy - EYE_SEARCH), centre=(gx - EYE_SEARCH + cx, gy - EYE_SEARCH + cy),
                a=a, b=b, angle=angle, colours=colours)


def to_spin(eye, x, y):
    """Source px -> the spin bone's units: from the eye's centre, turned to its ellipse, its minor axis stretched to
    the major's (the eye's bone squashes it back)."""
    t = math.radians(eye["angle"])
    dx, dy = x - eye["centre"][0], eye["centre"][1] - y
    return math.cos(t) * dx + math.sin(t) * dy, (-math.sin(t) * dx + math.cos(t) * dy) * eye["a"] / eye["b"]


def eye_outline(eye, rays=120, tol=0.6):
    """The edge of what shows of the spiral (source px): from its centre out along each ray to where the mask ends,
    thinned to the fewest points within tol px."""
    m = eye["mask"]
    cx, cy = eye["centre"][0] - eye["corner"][0], eye["centre"][1] - eye["corner"][1]
    pts = []
    for k in range(rays):
        t = 2 * math.pi * k / rays
        d = 0.0
        while True:
            x, y = cx + math.cos(t) * (d + 0.25), cy + math.sin(t) * (d + 0.25)
            if not (0 <= int(y) < m.shape[0] and 0 <= int(x) < m.shape[1]) or not m[int(y), int(x)]:
                break
            d += 0.25
        pts.append((eye["corner"][0] + cx + math.cos(t) * d, eye["corner"][1] + cy + math.sin(t) * d))
    pts = np.array(pts)
    loop = np.vstack([pts, pts[:1]])
    keep = rdp(np.arange(len(loop), dtype=float), loop, tol)
    return [tuple(loop[k]) for k in keep[:-1]]


def rdp(times, vals, tol):
    """Keep the fewest points such that straight lines between them stay within tol of every point (a closed loop,
    first point = last, is split at its middle first)."""
    mid = (len(times) - 1) // 2
    keep = {0, mid, len(times) - 1}
    stack = [(0, mid), (mid, len(times) - 1)]
    while stack:
        i0, i1 = stack.pop()
        if i1 - i0 < 2:
            continue
        p0, p1 = vals[i0], vals[i1]
        seg = p1 - p0
        rel = vals[i0 + 1:i1] - p0
        length = max(np.linalg.norm(seg), 1e-9)
        err = np.abs(rel[:, 0] * seg[1] - rel[:, 1] * seg[0]) / length
        k = int(np.argmax(err))
        if err[k] > tol:
            keep.add(i0 + 1 + k)
            stack += [(i0, i0 + 1 + k), (i0 + 1 + k, i1)]
    return sorted(keep)


def spiral_picture(eye, radius, seed):
    """A new spiral in the eye's two colours with a pencil grain, a circle of `radius` in the spin bone's units (the
    clip shows only what is inside the eye): two bands winding SPIRAL_TURNS times out to the ellipse's edge."""
    n = int(math.ceil(radius * 2))
    pitch = eye["a"] / SPIRAL_TURNS
    rng = np.random.default_rng(seed)
    acc = np.zeros((n, n))
    for sy in range(3):                                           # 3x3 samples a px, for smooth band edges
        for sx in range(3):
            j, i = np.mgrid[0:n, 0:n]
            u = i + (sx + 0.5) / 3 - n / 2
            v = n / 2 - (j + (sy + 0.5) / 3)
            s = np.hypot(u, v) / pitch + np.arctan2(v, u) / (2 * math.pi)
            acc += (np.mod(s, 1) < 0.5)
    band = acc / 9
    c1, c2 = eye["colours"]
    rgb = band[..., None] * c1 + (1 - band[..., None]) * c2
    # the pencil's grain: fine noise and faint diagonal strokes, as in the drawing
    noise = np.asarray(Image.fromarray(((rng.random((n, n)) * 255)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)),
                       float) / 255 - 0.5
    j, i = np.mgrid[0:n, 0:n]
    strokes = np.sin((i + j) * 0.9 + rng.random() * 6) * 0.5
    rgb = np.clip(rgb * (1 + 0.22 * noise[..., None] - 0.04 * strokes[..., None]), 0, 1)
    u, v = i + 0.5 - n / 2, n / 2 - (j + 0.5)
    alpha = np.clip(radius + 0.5 - np.hypot(u, v), 0, 1)
    return np.dstack([rgb, alpha]), n


def bleed(rgba, steps=8):
    """Colour under the see-through px from the nearest picture, so the edges don't darken when filtered."""
    out = rgba.copy()
    known = out[..., 3] > 0.01
    for _ in range(steps):
        acc = np.zeros(out.shape[:2] + (3,))
        cnt = np.zeros(out.shape[:2])
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = np.roll(np.roll(known, dy, 0), dx, 1)
            acc += np.roll(np.roll(out[..., :3], dy, 0), dx, 1) * k[..., None]
            cnt += k
        new = ~known & (cnt > 0)
        out[new, :3] = acc[new] / cnt[new, None]
        known |= new
    return out


def blur(a, r):
    """a softened over ~r px (three box blurs, ~ a Gaussian), with nothing (0) beyond its edges."""
    r = max(1, int(round(r)))
    for axis in (0, 1):
        for _ in range(3):
            pad = [(0, 0), (0, 0)]
            pad[axis] = (r + 1, r)
            c = np.cumsum(np.pad(a, pad), axis=axis)
            hi = np.take(c, np.arange(2 * r + 1, c.shape[axis]), axis=axis)
            lo = np.take(c, np.arange(0, c.shape[axis] - 2 * r - 1), axis=axis)
            a = (hi - lo) / (2 * r + 1)
    return a


def opened(m, r):
    """m without what is thinner than ~2*r px."""
    return dilate(erode(m, r), r) & m


def drawn_in(polygon, size):
    """The px inside the polygon."""
    img = Image.new("L", size, 0)
    ImageDraw.Draw(img).polygon(polygon, fill=255)
    return np.asarray(img) > 0


def halved(m):
    """m at half its size, on where all of its 2 x 2 px are."""
    m = np.pad(m, [(0, n % 2) for n in m.shape], mode="edge")
    return m[::2, ::2] & m[1::2, ::2] & m[::2, 1::2] & m[1::2, 1::2]


def doubled(a, shape):
    out = np.kron(a, np.ones((2, 2)))[:shape[0], :shape[1]]
    return np.pad(out, [(0, shape[k] - out.shape[k]) for k in (0, 1)], mode="edge")


def swollen(mask, levels=5, sweeps=60):
    """Each patch of mask swollen up like a balloon held down at its edges, with no creases: each px's normal (x right,
    y down, z at the viewer). The height squared is the even solution of laplacian = -1 (a tube comes out as a round
    one), worked out at half size, from coarse to fine."""
    masks = [halved(mask)]
    while len(masks) < levels:
        masks.append(halved(masks[-1]))
    u = np.zeros(masks[-1].shape)
    for k in range(levels - 1, -1, -1):
        m = masks[k]
        u = (u if u.shape == m.shape else doubled(u, m.shape)) * m
        yy, xx = np.indices(m.shape)
        turns = [((yy + xx) % 2 == odd) & m for odd in (0, 1)]
        for _ in range(sweeps * (6 if k == levels - 1 else 1)):
            for turn in turns:
                p = np.pad(u, 1)
                near = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 4.0 ** k) / 4
                u = np.where(turn, u + 1.8 * (near - u), u)
    u = blur(doubled(u * 4, mask.shape), 2)
    gy, gx = np.gradient(u)
    n = np.dstack([-gx, -gy, np.sqrt(np.maximum(2 * u, 0)) + 1e-3])
    return n / np.linalg.norm(n, axis=2, keepdims=True)


def reach(wall, way, far):
    """How many px it is from each px, going the way `way`, to the first wall (far + 1 if there is none that near)."""
    way = np.array(way, float) / math.hypot(*way)
    out = np.full(wall.shape, far + 1.0)
    H, W = wall.shape
    for k in range(far, -1, -1):
        dx, dy = (int(round(c * k)) for c in way)
        there = np.zeros_like(wall)
        there[max(0, -dy):min(H, H - dy), max(0, -dx):min(W, W - dx)] = wall[max(0, dy):min(H, H + dy),
                                                                              max(0, dx):min(W, W + dx)]
        out[there] = k
    return out


def lit(rgba):
    """The drawing in the room's light (see LAMP...)."""
    def mix(p, q, k):
        return p + (q - p) * k[..., None]

    alpha, solid = rgba[..., 3], rgba[..., 3] > 0.5
    H, W = alpha.shape
    flip = -1.0 if MIRRORED else 1.0          # screen x -> the drawing's x
    lum = rgba[..., :3] @ np.array([0.3, 0.59, 0.11])
    colour = rgba[..., :3].max(2) - rgba[..., :3].min(2)
    pink = smooth(0.14, 0.24, blur(colour, 3))
    # the ink: the drawing's dark greys (its dark reds, in the mouth and the ears, aren't), its pencil grain smoothed
    grey = blur((lum + 2 * np.maximum(colour - 0.08, 0)) * alpha, 2) / np.maximum(blur(alpha, 2), 1e-3)
    lines = opened((grey < 0.5) & (alpha > 0.35), 2)
    inside = opened(solid & ~lines, 3)
    slivers = blur((solid & ~lines & ~inside).astype(float), 1)          # between two lines: ink too
    ink = np.maximum(smooth(0.54, 0.34, grey), 0.85 * slivers)

    # its forms, and how much each px of them faces the lamp
    chin = Image.new("L", (W, H), 0)
    ImageDraw.Draw(chin).line(CHIN, fill=255, width=8)
    n = swollen(opened(solid & ~(lines & ~drawn_in(FACE, (W, H))) & (np.asarray(chin) == 0), 3))
    tongue = dilate(opened(drawn_in(TONGUE_FORM, (W, H)) & inside & (pink > 0.5), 2), 3)
    (x0, y0), (x1, y1) = np.min(TONGUE_FORM, axis=0) - 20, np.max(TONGUE_FORM, axis=0) + 20
    box = np.s_[y0:y1, x0:x1]
    n[box] = np.where(tongue[box][..., None], swollen((tongue & inside)[box]), n[box])
    lamp = np.array([LAMP[0] * flip, LAMP[1], LAMP[2]])
    key = n @ (lamp / np.linalg.norm(lamp))

    # lit or in shade, by its forms and by the shade painted on its fur
    fur = Image.fromarray((lum * alpha * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(13))
    painted = blur(smooth(PAINTED[1], PAINTED[0], blur(np.asarray(fur, float) / 255, 2)) * inside * (1 - pink), 1)
    on = np.minimum(smooth(LIT_FROM[0] - LIT_FROM[1], LIT_FROM[0] + LIT_FROM[1], key), 1 - PAINTED_SHADE * painted)
    deep = smooth(DEEP_FROM[0] + DEEP_FROM[1], DEEP_FROM[0] - DEEP_FROM[1], key)
    ys, xs = np.nonzero(solid)
    yy, xx = np.mgrid[0:H, 0:W]
    across = (xx - xs.min()) / (xs.max() - xs.min())
    away = np.clip(0.45 * (1 - across if lamp[0] > 0 else across) + 0.55 * (yy - ys.min()) / (ys.max() - ys.min()), 0, 1)
    c = {name: np.array(v) for name, v in LIGHT.items()}
    light = mix(mix(c["shade"], c["deep"], deep), mix(c["lit"], c["warm"], smooth(*WARM_FROM, key) * (1 - away)), on)
    rgb = rgba[..., :3] * light * (1 - FAR_DARK * smooth(0.25, 1, away))[..., None]
    rgb = mix(rgb, np.array(INK) + (lum[..., None] - 0.23) * 0.35 * c["shade"], ink)

    # the window's light on the edges facing it, thinning out to a point where the outline goes in behind another part
    window = (WINDOW[0] * flip, WINDOW[1])
    outer = blur((reach(~fill_holes(solid), window, 4 * RIM_WIDTH) <= 4 * RIM_WIDTH).astype(float), 10)
    width = RIM_WIDTH * smooth(0.45, 1, outer)
    rim = np.clip(width - reach(~inside, window, RIM_WIDTH + 2) + 1, 0, 1) * inside * (width > 0.5)
    rgb = mix(rgb, np.array(RIM) * (0.55 + 0.45 * lum[..., None]), blur(rim, 1) * (1 - ink))
    return np.dstack([np.clip(rgb, 0, 1), alpha])


def resized(rgba, scale):
    img = Image.fromarray((np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
    size = (max(1, round(img.width * scale)), max(1, round(img.height * scale)))
    return img.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")


def over(under, top, m):
    """top over under where m (0..1), mixed with their colours weighted by their alphas."""
    a = under[..., 3] * (1 - m) + top[..., 3] * m
    pm = under[..., :3] * (under[..., 3] * (1 - m))[..., None] + top[..., :3] * (top[..., 3] * m)[..., None]
    rgb = np.where(a[..., None] > 1e-6, pm / np.maximum(a, 1e-6)[..., None], under[..., :3])
    return np.dstack([rgb, a])


def without_arm(rgba):
    """The drawing with its right arm taken out: inside PATCH_AREA, the user's redrawing without it (NO_ARM, PATCH_SHIFT
    px across) where the arm was (ARM_WAS) and where the redrawing's outline moved by more than a line's width, grown
    PATCH_GROW px and softened; the rest of it the drawing. Also the mask used, for checking."""
    H, W = rgba.shape[:2]
    src = np.asarray(Image.open(NO_ARM).convert("RGBA"), float) / 255
    new = np.zeros_like(rgba)
    h, w = min(H, src.shape[0]), min(W, src.shape[1])
    new[:h, :w] = src[:h, :w]
    lean = PATCH_SHIFT + PATCH_LEAN[0] * smooth(PATCH_LEAN[1], PATCH_LEAN[2], np.arange(H))[:, None]
    yy, xx = np.mgrid[0:H, 0:W]
    left = np.floor(xx - lean).astype(int)
    part = (xx - lean - left)[..., None]
    new = new[yy, np.clip(left, 0, W - 1)] * (1 - part) + new[yy, np.clip(left + 1, 0, W - 1)] * part
    was = drawn_in(ARM_WAS, (W, H))
    changed = np.abs(new[..., 3] - rgba[..., 3]) > 0.5
    x0, y0, x1, y1 = PATCH_AREA
    m = np.zeros((H, W), bool)
    m[y0:y1, x0:x1] = (was | dilate(erode(changed, 3), 3))[y0:y1, x0:x1]
    m = dilate(m, PATCH_GROW)
    m = np.clip(blur(m.astype(float), 3), 0, 1)
    return over(rgba, new, m), m


def stacked(under, top):
    """top over under, as painted."""
    a = top[..., 3] + under[..., 3] * (1 - top[..., 3])
    pm = top[..., :3] * top[..., 3:] + under[..., :3] * (under[..., 3] * (1 - top[..., 3]))[..., None]
    return np.dstack([np.where(a[..., None] > 1e-6, pm / np.maximum(a, 1e-6)[..., None], 0), a])


def mirrored(p):
    return 2 * ARM_MIRROR_X - p[0], p[1]


def cut_arm(rgba):
    """The drawing's left arm cut out (OTHER_ARM, softened ARM_FEATHER px) and mirrored onto the right, in place (a
    picture the drawing's size)."""
    H, W = rgba.shape[:2]
    img = Image.new("L", (W, H), 0)
    ImageDraw.Draw(img).polygon(OTHER_ARM, fill=255)
    mask = np.asarray(img.filter(ImageFilter.GaussianBlur(ARM_FEATHER)), float) / 255
    arm = rgba.copy()
    arm[..., 3] *= mask
    out = np.zeros_like(rgba)
    xs = np.arange(W)
    src = np.round(2 * ARM_MIRROR_X - xs).astype(int)
    ok = (src >= 0) & (src < W)
    out[:, xs[ok]] = arm[:, src[ok]]
    return out


def to_segment(px, py, a, b):
    """Each point's distance (px) from the segment a-b."""
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    t = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(px - ax - t * dx, py - ay - t * dy)


def grid_mesh(alpha, grid):
    """A mesh over the picture (alpha > 0.01): its bounding box in grid px cells, those with any picture within 3 px.
    Its points (px), triangles and box (x0, y0, x1, y1)."""
    H, W = alpha.shape
    ys, xs = np.nonzero(alpha > 0.01)
    x0, x1 = max(0, xs.min() - 2), min(W, xs.max() + 3)
    y0, y1 = max(0, ys.min() - 2), min(H, ys.max() + 3)
    gx = np.unique(np.append(np.arange(x0, x1, grid), x1))
    gy = np.unique(np.append(np.arange(y0, y1, grid), y1))
    filled = alpha > 0.01
    used, points, triangles = {}, [], []

    def point(i, j):
        if (i, j) not in used:
            used[(i, j)] = len(points)
            points.append((gx[i], gy[j]))
        return used[(i, j)]

    for j in range(len(gy) - 1):
        for i in range(len(gx) - 1):
            if not filled[max(0, gy[j] - 3):gy[j + 1] + 3, max(0, gx[i] - 3):gx[i + 1] + 3].any():
                continue
            tl, tr, bl, br = point(i, j), point(i + 1, j), point(i, j + 1), point(i + 1, j + 1)
            triangles += [tl, tr, bl, tr, br, bl]
    return np.array(points, float), triangles, (x0, y0, x1, y1)


def weighted(at, weights, bones_json, setup):
    """Spine's weighted vertices: each point (at: Spine units) on up to 4 bones, by its weights, in each bone's own
    frame in the setup pose (setup: from posed)."""
    vertices = []
    for k in range(len(at)):
        w = weights[k].copy()
        w[w < 0.01] = 0
        top = [t for t in np.argsort(-w)[:4] if w[t] > 0]
        total = sum(w[t] for t in top)
        vertices.append(len(top))
        for t in top:
            bx, by, rot = setup[bones_json[t]["name"]]
            c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
            dx, dy = at[k][0] - bx, at[k][1] - by
            vertices += [int(t), round(c * dx + s * dy, 2), round(-s * dx + c * dy, 2), round(w[t] / total, 4)]
    return vertices


EASE = {"lin": lambda u: u, "io": lambda u: u * u * (3 - 2 * u), "in": lambda u: u * u,
        "out": lambda u: 1 - (1 - u) * (1 - u)}


def eased(keys, t):
    """The value at t from keys [(time, value[, ease into it])], eased between them (default "io")."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0, *_), (t1, v1, *e) in zip(keys, keys[1:]):
        if t <= t1:
            u = EASE[e[0] if e else "io"]((t - t0) / (t1 - t0))
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def posed(bones_json, turns):
    """Each bone's place and turn on the skeleton (Spine units, degrees) with these turns (degrees, from the setup
    pose) added, not scaled."""
    out = {}
    for bone in bones_json:
        rot = bone.get("rotation", 0) + turns.get(bone["name"], 0)
        if "parent" not in bone:
            out[bone["name"]] = (0.0, 0.0, rot)
            continue
        px, py, pr = out[bone["parent"]]
        c, s = math.cos(math.radians(pr)), math.sin(math.radians(pr))
        x, y = bone.get("x", 0), bone.get("y", 0)
        out[bone["name"]] = (px + c * x - s * y, py + s * x + c * y, pr + rot)
    return out


def main():
    rgba = np.asarray(Image.open(SOURCE).convert("RGBA"), float) / 255
    rgba[..., 3] = np.clip(rgba[..., 3] / rgba[..., 3].max(), 0, 1)   # the drawing's alpha tops out at 254
    H, W = rgba.shape[:2]

    # --- the eyes
    eyes = {}
    for name, guess in EYES.items():
        eye = eyes[name] = measure_eye(rgba, guess)
        eye["outline"] = eye_outline(eye)
        # the spiral's circle reaches every px that shows of the eye (in the spin bone's units), and a bit more
        ys, xs = np.nonzero(eye["mask"])
        eye["radius"] = max(math.hypot(*to_spin(eye, eye["corner"][0] + x + 0.5, eye["corner"][1] + y + 0.5))
                            for x, y in zip(xs, ys)) + 3
        print("%s: centre (%.1f, %.1f), semi-axes %.1f x %.1f, angle %.1f, clip %d points, spiral radius %.1f" % (
            name, eye["centre"][0], eye["centre"][1], eye["a"], eye["b"], eye["angle"], len(eye["outline"]),
            eye["radius"]))

    # --- the body without its throwing arm, and its other arm cut out and mirrored into its place
    body, patch = without_arm(rgba)
    arm = cut_arm(rgba)
    behind = blur(erode(body[..., 3] > 0.5, 4).astype(float), 1)
    arm[..., 3] *= 1 - behind * smooth(ARM_TUCKED + 20, ARM_TUCKED, np.arange(H))[:, None]
    joint = {k: mirrored(p) for k, p in ARM_JOINTS.items()}
    grip_in = [mirrored(p) for p in GRIP_IN_FIST]
    joint["grip"] = ((grip_in[0][0] + grip_in[1][0]) / 2, (grip_in[0][1] + grip_in[1][1]) / 2)

    def angle(a, b):
        """The way from a to b (source px) in Spine's degrees (y up)."""
        return math.degrees(math.atan2(a[1] - b[1], b[0] - a[0]))

    # --- the bones (none turned or scaled in the setup pose but the eyes' and the arm's, which are as drawn)
    where = {name: skel(p) for name, _, p in BONES}
    bones_json = []
    for name, parent, p in BONES:
        bone = {"name": name}
        if parent:
            bone["parent"] = parent
            bone["x"] = round(where[name][0] - where[parent][0], 2)
            bone["y"] = round(where[name][1] - where[parent][1], 2)
        bones_json.append(bone)
    for name, eye in eyes.items():
        at = skel(eye["centre"])
        bones_json.append({"name": name, "parent": "head", "x": round(at[0] - where["head"][0], 2),
                           "y": round(at[1] - where["head"][1], 2), "rotation": round(eye["angle"], 2),
                           "scaleY": round(eye["b"] / eye["a"], 4)})
        bones_json.append({"name": name + "_spin", "parent": name})
    turn = {"arm": angle(joint["shoulder"], joint["elbow"]), "forearm": angle(joint["elbow"], joint["wrist"]),
            "hand": angle(joint["wrist"], joint["fist"]), "grip": angle(*grip_in)}
    rest = {"arm": turn["arm"], "forearm": turn["forearm"] - turn["arm"], "hand": turn["hand"] - turn["forearm"]}
    for name, parent, j, up in (("arm", "hips", "shoulder", None), ("forearm", "arm", "elbow", "shoulder"),
                                ("hand", "forearm", "wrist", "elbow"), ("grip", "hand", "grip", "wrist")):
        at = skel(joint[j])
        base, up_turn = (where["hips"], 0.0) if up is None else (skel(joint[up]), turn[parent])
        c, s_ = math.cos(math.radians(up_turn)), math.sin(math.radians(up_turn))
        dx, dy = at[0] - base[0], at[1] - base[1]
        bones_json.append({"name": name, "parent": parent, "x": round(c * dx + s_ * dy, 2),
                           "y": round(-s_ * dx + c * dy, 2), "rotation": round(rest.get(name, turn[name] - turn["hand"]), 2)})
    bones_json.append({"name": "flight", "parent": "root"})
    index = {bone["name"]: i for i, bone in enumerate(bones_json)}
    setup = posed(bones_json, {})
    print("arm at rest: arm %.1f, forearm %.1f, hand %.1f degrees" % (rest["arm"], rest["forearm"], rest["hand"]))

    # --- the body's mesh and each point's weights
    pts, triangles, (x0, y0, x1, y1) = grid_mesh(body[..., 3], GRID)
    px, py = pts[:, 0], pts[:, 1]
    size = (W, H)
    ear_l = sample(soft_mask([EAR_L], size), px, py)
    ear_r = sample(soft_mask([EAR_R], size), px, py)
    tongue_all = sample(soft_mask([TONGUE, DROOL], size), px, py)
    drool = sample(soft_mask([DROOL], size), px, py)

    def along(base, tip):
        d = np.array(tip, float) - base
        d /= np.linalg.norm(d)
        return (px - base[0]) * d[0] + (py - base[1]) * d[1]

    hips = smooth(1330, 1170, py)                     # the torso (legs and feet stay on root)
    head = smooth(850, 775, py)                       # above the neck
    e_l = ear_l * smooth(20, 90, along(np.array(BONES[3][2], float), BONES[4][2]))
    e_r = ear_r * smooth(20, 90, along(np.array(BONES[5][2], float), BONES[6][2]))
    tip_l = smooth(380, 300, px)                      # the left ear's floppy end, left of its upright part
    tip_r = smooth(770, 850, px)                      # the right ear's, right of its fold

    weights = np.zeros((len(pts), len(bones_json)))
    others = 1 - tongue_all
    weights[:, index["tongue"]] = tongue_all * (1 - drool)
    weights[:, index["drool"]] = tongue_all * drool
    weights[:, index["root"]] = others * (1 - hips)
    on_head = others * hips * head
    weights[:, index["hips"]] = others * hips * (1 - head)
    weights[:, index["head"]] = on_head * (1 - e_l - e_r)
    weights[:, index["ear_L"]] = on_head * e_l * (1 - tip_l)
    weights[:, index["ear_L_tip"]] = on_head * e_l * tip_l
    weights[:, index["ear_R"]] = on_head * e_r * (1 - tip_r)
    weights[:, index["ear_R_tip"]] = on_head * e_r * tip_r
    vertices = weighted([skel(p) for p in pts], weights, bones_json, setup)
    cw, ch = x1 - x0, y1 - y0
    uvs = [round(v, 5) for k in range(len(pts)) for v in ((px[k] - x0) / cw, (py[k] - y0) / ch)]
    print("body mesh: %d points, %d triangles" % (len(pts), len(triangles) // 3))

    # --- the arm's mesh: each point on the part it is nearest (softly), the shoulder's top on the body too
    a_pts, a_triangles, (ax0, ay0, ax1, ay1) = grid_mesh(arm[..., 3], ARM_GRID)
    qx, qy = a_pts[:, 0], a_pts[:, 1]
    near = np.stack([to_segment(qx, qy, joint["shoulder"], joint["elbow"]),
                     to_segment(qx, qy, joint["elbow"], joint["wrist"]),
                     np.minimum(to_segment(qx, qy, joint["wrist"], joint["fist"]),
                                np.maximum(np.hypot(qx - joint["fist"][0], qy - joint["fist"][1]) - FIST_RADIUS, 0))])
    soft = np.exp(-(near - near.min(axis=0)) / JOINT_BLEND)
    soft /= soft.sum(axis=0)
    stay = SHOULDER_STAY * smooth(joint["shoulder"][1] + 10, joint["shoulder"][1] - 40, qy) * soft[0]
    a_weights = np.zeros((len(a_pts), len(bones_json)))
    a_weights[:, index["hips"]] = stay
    a_weights[:, index["arm"]] = soft[0] - stay
    a_weights[:, index["forearm"]] = soft[1]
    a_weights[:, index["hand"]] = soft[2]
    a_vertices = weighted([skel(p) for p in a_pts], a_weights, bones_json, setup)
    aw, ah = ax1 - ax0, ay1 - ay0
    a_uvs = [round(v, 5) for k in range(len(a_pts)) for v in ((qx[k] - ax0) / aw, (qy[k] - ay0) / ah)]
    print("arm mesh: %d points, %d triangles" % (len(a_pts), len(a_triangles) // 3))

    # --- the atlas: the body, the eyes and the arm
    pictures = {NAME: resized(bleed(lit(body)[y0:y1, x0:x1]), BODY_SCALE)}
    eye_size = {}
    for seed, (name, eye) in enumerate(eyes.items()):
        pic, n = spiral_picture(eye, eye["radius"], seed)
        pictures[name] = resized(bleed(pic), EYE_SCALE)
        eye_size[name] = n
    # the arm lit with the body, as it is at rest
    with_arm = lit(stacked(body, arm))
    pictures["arm"] = resized(bleed(np.dstack([with_arm[..., :3], arm[..., 3]])[ay0:ay1, ax0:ax1]), BODY_SCALE)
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
    os.makedirs(OUT_DIR, exist_ok=True)
    page.save(os.path.join(OUT_DIR, NAME + ".webp"), quality=92, alpha_quality=100, method=6)
    lines = [NAME + ".webp", "\tsize: %d, %d" % (PAGE_W, page_h), "\tfilter: MipMapLinearLinear, Linear"]
    for name, pic in pictures.items():
        lines += [name, "\tbounds: %d, %d, %d, %d" % (place[name][0], place[name][1], pic.width, pic.height)]
    with open(os.path.join(OUT_DIR, NAME + ".atlas"), "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")

    # --- idle
    times = np.round(np.arange(0, DURATION + 1e-9, 1 / FPS), 4)
    w = 2 * math.pi / DURATION

    def rotate(amplitude, phase=0.0, speed=1):
        return [{"time": float(t), "value": round(amplitude * math.sin(speed * w * t + phase), 3)} for t in times]

    def breathe(t):
        return 0.5 - 0.5 * math.cos(w * t)

    spin = [{"time": round(DURATION * k / (EYE_TURNS * 4), 4), "value": -90 * k} for k in range(EYE_TURNS * 4 + 1)]
    idle = {
        "hips": {
            "rotate": rotate(0.8),
            "scale": [{"time": float(t), "x": round(1 - 0.006 * breathe(t), 4), "y": round(1 + 0.012 * breathe(t), 4)}
                      for t in times],
        },
        "head": {"rotate": rotate(1.8, -0.5)},
        "ear_L": {"rotate": rotate(3.0, -1.0)},
        "ear_L_tip": {"rotate": rotate(5.0, -1.6)},
        "ear_R": {"rotate": rotate(3.0, -1.2)},
        "ear_R_tip": {"rotate": rotate(6.0, -1.9)},
        "tongue": {"rotate": rotate(4.0, 0.0, 2)},
        "drool": {"scale": [{"time": float(t), "x": round(1 - 0.05 * (0.5 - 0.5 * math.cos(2 * w * t - 0.8)), 4),
                             "y": round(1 + 0.15 * (0.5 - 0.5 * math.cos(2 * w * t - 0.8)), 4)} for t in times]},
        "eye_L_spin": {"rotate": spin},
        "eye_R_spin": {"rotate": spin},
        "arm": {"rotate": rotate(1.5, -1.4)},
        "forearm": {"rotate": rotate(-1.5, -1.4)},
        "hand": {"rotate": rotate(1.0, -2.0)},
    }

    # --- throw
    land = RELEASE + FLIGHT_SECONDS
    marks = {k[0] for keys in THROW_KEYS.values() for k in keys} | {RELEASE, land}
    tt = sorted({round(float(t), 4) for t in np.arange(0, THROW + 1e-9, 1 / FPS)} | marks)
    tt = [t for i, t in enumerate(tt) if i == 0 or t - tt[i - 1] > 0.004]
    keys_of = {name: [(k[0], rest[name] if k[1] == REST else rest[name] + k[1][1] if isinstance(k[1], tuple) else k[1],
                       *k[2:]) for k in keys] for name, keys in THROW_KEYS.items()}
    throw_bones = {name: {"rotate": [{"time": t, "value": round(eased(keys, t) - rest.get(name, 0), 3)} for t in tt]}
                   for name, keys in keys_of.items()}
    at_release = posed(bones_json, {n: eased(keys, RELEASE) - rest.get(n, 0) for n, keys in keys_of.items()})
    fx, fy, frot = at_release["grip"]

    def flight(t):
        u = min(1.0, max(0.0, (t - RELEASE) / FLIGHT_SECONDS))
        return u, fx + FLIGHT[0] * u, fy + FLIGHT[1] * u + ARC * 4 * u * (1 - u)

    fly_t = [t for t in tt if RELEASE <= t <= land + 1e-9]
    throw_bones["flight"] = {
        "translate": [{"time": t, "x": round(flight(t)[1], 2), "y": round(flight(t)[2], 2)} for t in fly_t],
        "rotate": [{"time": t, "value": round(frot - 540 * flight(t)[0], 2)} for t in fly_t],
        "scale": [{"time": RELEASE, "x": 1, "y": 1}, {"time": land, "x": FLIGHT_GROWS, "y": FLIGHT_GROWS}],
    }
    print("release: grip at (%.0f, %.0f) units, turned %.0f; lands at (%.0f, %.0f)" % (
        fx, fy, frot, flight(land)[1], flight(land)[2]))
    throw = {
        "bones": throw_bones,
        "slots": {
            "held": {"attachment": [{"time": HELD_FROM, "name": "held"}, {"time": RELEASE, "name": None}]},
            "thrown": {"attachment": [{"time": RELEASE, "name": "thrown"}, {"time": land, "name": None}],
                         "rgba": [{"time": land - 0.12, "color": "ffffffff"}, {"time": land, "color": "ffffff00"}]},
        },
        # what it holds and the arm behind the body while it is wound up behind its head
        "drawOrder": [{"time": BEHIND[0], "offsets": [{"slot": "held", "offset": -1}, {"slot": "arm", "offset": -1}]},
                      {"time": BEHIND[1]}],
        "events": [{"time": RELEASE, "name": "release"}],
    }

    skeleton = {
        "skeleton": {"spine": SPINE_VERSION, "x": float(x0 - ORIGIN[0]), "y": float(ORIGIN[1] - y1),
                     "width": float(cw), "height": float(ch), "fps": FPS, "images": "", "audio": ""},
        "bones": bones_json,
        # the body, what the hand holds (behind it), the arm, each eye (its clip, the shape of what shows of the
        # spiral, then its spiral), and what it threw, in flight, in front of all
        "slots": [{"name": NAME, "bone": "root", "attachment": NAME},
                  {"name": "held", "bone": "grip"},
                  {"name": "arm", "bone": "arm", "attachment": "arm"}]
        + [slot for name in eyes for slot in (
            {"name": name + "_clip", "bone": "head", "attachment": name + "_clip"},
            {"name": name, "bone": name + "_spin", "attachment": name})]
        + [{"name": "thrown", "bone": "flight"}],
        "skins": [{"name": "default", "attachments": {
            NAME: {NAME: {"type": "mesh", "uvs": uvs, "triangles": triangles, "vertices": vertices,
                          "hull": 0, "width": float(cw), "height": float(ch)}},
            "arm": {"arm": {"type": "mesh", "uvs": a_uvs, "triangles": a_triangles, "vertices": a_vertices,
                            "hull": 0, "width": float(aw), "height": float(ah)}},
            "held": {"held": {"type": "point"}},
            "thrown": {"thrown": {"type": "point"}},
            **{name: {name: {"width": float(eye_size[name]), "height": float(eye_size[name])}} for name in eyes},
            **{name + "_clip": {name + "_clip": {
                "type": "clipping", "end": name, "vertexCount": len(eye["outline"]),
                "vertices": [round(v, 2) for x, y in eye["outline"]
                             for v in (skel((x, y))[0] - where["head"][0], skel((x, y))[1] - where["head"][1])]}}
               for name, eye in eyes.items()},
        }}],
        "events": {"release": {}},
        "animations": {"idle": {"bones": idle}, "throw": throw},
    }
    with open(os.path.join(OUT_DIR, NAME + ".json"), "w", newline="\n") as f:
        json.dump(skeleton, f, separators=(",", ":"))
    print("atlas %dx%d; %s.json %d KB, %s.webp %d KB" % (
        PAGE_W, page_h, NAME, os.path.getsize(os.path.join(OUT_DIR, NAME + ".json")) // 1024,
        NAME, os.path.getsize(os.path.join(OUT_DIR, NAME + ".webp")) // 1024))

    # python bunny-spine.py --check DIR: also the body's patch (its edge drawn in red) and the keyed arm, to look at
    if "--check" in sys.argv:
        out = sys.argv[sys.argv.index("--check") + 1]
        def on_dark(pic, colour=(0.16, 0.11, 0.25)):
            return pic[..., :3] * pic[..., 3:] + np.array(colour) * (1 - pic[..., 3:])

        shown = on_dark(body)
        shown[(patch > 0.02) & (patch < 0.98)] = shown[(patch > 0.02) & (patch < 0.98)] * 0.6 + [0.4, 0, 0]
        Image.fromarray((shown * 255).astype(np.uint8)).crop((420, 700, 880, 1220)).save(
            os.path.join(out, "check-patch.png"))
        Image.fromarray((on_dark(arm) * 255).astype(np.uint8)).crop((520, 740, 820, 1140)).save(
            os.path.join(out, "check-arm.png"))
        Image.fromarray((on_dark(with_arm) * 255).astype(np.uint8)).crop((100, 700, 860, 1220)).save(
            os.path.join(out, "check-rest.png"))


if __name__ == "__main__":
    main()
