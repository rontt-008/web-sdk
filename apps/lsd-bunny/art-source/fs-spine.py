"""LSD Bunny's free spins symbol (S) as a Spine 4.2 skeleton, from the user's picture of its parts (fs.png: a portal in a
ring of stones, and the letters FS beside it). Writes static/assets/spines/fs/fs.json, .atlas and .webp, and
static/assets/symbols/fs.webp: the skeleton at rest as a picture, which is what spins by on a reel, what is thrown about
and what the buy menu shows.

The rig (places in the picture's px, 1774x887, y down; Spine's units are fs.webp's px, y up, from its middle):
- Ten stones (STONES), each cut out with its own ink outline all round it, lying over each other as drawn, on bones of
  their own round `ring`.
- Behind them the portal's swirl turns on `spin`. It is the user's own out to the stones; what they hid of it goes on in
  copies of its own arcs (ARCS), so all of it can turn (swirl()). It is clipped to a polygon whose corners are on the
  stones, so it is never seen outside them however they move. All it clips are single big triangles round that polygon:
  so what is left of them always has the same corners (else the game's whole scene is put together again every frame).
- `lit`, the swirl once more in hot colours, comes in over it as it lights up; `depth` is the stones' shade on it, `bloom`
  its light on the stones; and `aura`, behind it all, sets the symbol off from the others on the reels.
- The letters in front, LETTERS times as big as drawn, so they read at the smallest a symbol gets, with a soft shadow
  under them: F and S cut apart, each on a mesh on two bones, so they bend. A shine goes over them: a slanting window
  (`shine`, a clip) through which their bright copies show.

Animations (keyed as symbols-spine.py's):
- `idle` (IDLE s, looping): the swirl turns, the stones float in a wave round the ring, the letters hover, the light
  swells, and once a loop the shine goes over the letters.
- `land` (LAND s): it comes down heavily: it squashes, the stones are knocked apart from the bottom up and fall back, the
  letters sink and spring up after it, and the portal flares up and whirls. It ends as the idle starts.
- `hit` (HIT s: constants SYMBOL_MOTION.scatter): the free spins are won. It draws in, bursts open, the ring of stones
  goes once round, wide open, with the letters big in front, and slams shut.
- `tease` (TEASE s, looping): two are down and the reels still to come could bring the third (bait.svelte.ts): on each
  beat of the light behind it (bait-spine.py BEAT) it shakes, this way, then that, the letters against the stones. It is
  on bones of its own (`rattle`, `ring_rattle`, `letters_rattle`), over whatever else it plays, and never swells (the
  user, of Cold Snap's: "no popping animation for the fs symbols during it").

Run with math-sdk's env python (numpy, Pillow): python fs-spine.py (~25 s)
"""
import importlib.util, json, math, os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "fs.png")
NAME = "fs"
ASSETS = os.path.join(HERE, "..", "static", "assets")
OUT_DIR = os.path.join(ASSETS, "spines", NAME)
STILL = os.path.join(ASSETS, "symbols", NAME + ".webp")


def load(file):
    """A script beside this one (their names aren't Python's)."""
    spec = importlib.util.spec_from_file_location(file.replace("-", "_"), os.path.join(HERE, file + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


symbols = load("symbols-spine")
rig = symbols.rig
smooth, dilate, erode, blur = rig.smooth, rig.dilate, rig.erode, rig.blur
breath, keyed, merge = symbols.breath, symbols.keyed, symbols.merge

HEIGHT = 394            # fs.webp's height (the other symbols are about as big: board-art.py)
PAD = 2                 # px of nothing round it
ATLAS_SCALE = 1.0       # its size in the atlas
PAGE_W = 1024

HAZE = 6 / 255          # alpha this low is haze round the drawing: cleared
SPLIT = 1000            # the portal is left of this x, the letters right of it
INK = 0.40              # darker than this (its brightest channel) is the portal's ink
INK_REACH = 22          # how far the outlines reach from what they go round (px): the stones', the letters'
LETTER_REACH = 26
INK_COLOUR = (0.21, 0.07, 0.29)

# a place on each stone, clockwise from the top one, and how they lie over each other, the lowest first
STONES = {1: (470, 140), 2: (670, 170), 3: (805, 340), 4: (820, 500), 5: (750, 670), 6: (575, 745), 7: (400, 710),
          8: (260, 590), 9: (255, 450), 10: (305, 300)}
LYING = (9, 8, 7, 3, 4, 5, 6, 1, 2, 10)
OPENING = (540, 480)    # a place in the portal
RING = (540, 458)       # the middle of the ring
CLIP = 283              # how far from it, on each stone, the swirl is clipped
EYE = (540, 533)        # the middle of the swirl
DISC = 385              # how far out from there it goes
LETTERS = 1.03          # the letters' size, of what is drawn, and where their middle goes
LETTERS_AT = (541, 466)
LETTER = {"F": (1140, 400), "S": (1360, 400)}
ROWS = 11               # the letters' meshes: so many rows, one cell wide (they bend by their height alone)

GROUND = (0.44, 0.02, 0.775)    # the swirl's violet
DEPTH_COLOUR, DEPTH = (0.09, 0.0, 0.20), 0.44
SHADOW_COLOUR, SHADOW = (0.22, 0.0, 0.36), 0.52
SHADOW_AT = (4, 13)     # where the letters' shadow falls (px), and how soft it is
SHADOW_SOFT = 7
SHINE_COLOUR, SHINE = (1.0, 1.0, 0.84), 0.68
LIT = ((1.0, 0.86, 0.97), (0.80, 0.05, 1.0))    # the swirl's arcs, and its violet, when it is lit up
BLOOM_COLOURS = ((1.0, 0.62, 0.45), (0.95, 0.25, 0.95))     # by the opening, further out
AURA_COLOURS = ((1.0, 0.28, 0.88), (0.46, 0.10, 0.98))
AURA = 25               # how softly the aura fades out from the stones (px)

# The swirl as a map: its way round (0 to 360 degrees clockwise from the right, ROUND px) and out (1 px a row). The arcs
# in it that are whole, or whole at one end, traced on that map at MAP's size, and where copies of them go (moved x, y)
MAP = (1536, 690)
ROUND, OUT = 2048, 345
ARCS = {
    "arc": [(780, 385), (850, 372), (960, 360), (1060, 362), (1160, 382), (1260, 425), (1350, 490), (1325, 508),
            (1230, 498), (1100, 474), (960, 456), (860, 430), (785, 408)],
    "wisp": [(1020, 497), (1070, 503), (1150, 522), (1265, 555), (1245, 580), (1150, 585), (1080, 565), (1040, 530)],
    "start": [(1110, 300), (1160, 312), (1260, 350), (1350, 390), (1450, 410), (1470, 440), (1440, 520), (1390, 500),
              (1330, 455), (1230, 395), (1140, 335)],
}
# (the `tail` is the end of `arc`: it goes on where one runs in behind the stones)
TAIL_FROM = (1010, 1100)
COPIES = [("wisp", -640, 34), ("wisp", -890, 40), ("wisp", 130, 55), ("wisp", -330, 70), ("wisp", 420, 30),
          ("arc", -815, 28), ("tail", -500, 68), ("start", -850, 30), ("tail", -440, -62), ("tail", 350, 62)]

FPS = 60
IDLE = 4.0
LAND = 0.9
HIT = 1.7
TEASE = 1.2             # two beats of the bait's light


# ---------------------------------------------------------------- the pictures

def drawing():
    rgba = np.asarray(Image.open(SOURCE).convert("RGBA"), float) / 255
    rgba[..., 3] = np.clip((rgba[..., 3] - HAZE) / (0.97 - HAZE), 0, 1)
    return rgba


def joined(m, place):
    """The part of the mask round a place (x, y), its holes filled."""
    return rig.fill_holes(rig.component(m, place[::-1]))


def outlined(rgba, inside, ink, reach):
    """A part with its own outline: what is inside it, and the ink within `reach` px of that. Where the outline is shared
    with what lies beside it, it ends as cleanly as it does outside."""
    ys, xs = np.nonzero(inside)
    more = reach + 8
    box = np.s_[max(0, ys.min() - more):ys.max() + more, max(0, xs.min() - more):xs.max() + more]
    whole = np.zeros_like(rgba)
    rgba, inside, ink = rgba[box], inside[box], ink[box]
    part = inside | ink & dilate(inside, reach)
    # (the drawing's own soft edge where there is nothing beside it)
    grown = part | dilate(part, 3) & (rgba[..., 3] <= 0.5)
    alpha = np.clip(blur(grown.astype(float), 1), 0, 1) * rgba[..., 3]
    # what the outline's edge has in it of the colours beside it is ink
    stray = dilate(part, 2) & ~dilate(inside, 2) & (rgba[..., :3].max(2) > INK - 0.06)
    out = np.dstack([np.where(stray[..., None], np.array(INK_COLOUR), rgba[..., :3]), alpha])
    whole[box] = np.where((alpha > 0.004)[..., None], out, 0)
    return whole


def cut_portal(rgba):
    """The stones (pictures the drawing's size) and the opening between them (a mask)."""
    solid = rgba[..., 3] > 0.5
    solid[:, SPLIT:] = False
    ink = solid & (rgba[..., :3].max(2) < INK)
    free = solid & ~ink
    insides = {k: joined(free, at) for k, at in STONES.items()}
    for m in insides.values():                                  # (dark specks on a stone aren't outline)
        ink &= ~m
    return {k: outlined(rgba, m, ink, INK_REACH) for k, m in insides.items()}, joined(free, OPENING)


def cut_letters(rgba):
    """Each letter (a picture the drawing's size), and its bright copy: only its gold."""
    solid = rgba[..., 3] > 0.5
    solid[:, :SPLIT] = False
    gold = solid & (rgba[..., 0] > 0.6) & (rgba[..., 1] > 0.25)
    golds = {k: rig.component(gold, at[::-1]) for k, at in LETTER.items()}
    ink = solid & ~golds["F"] & ~golds["S"]
    letters, bright = {}, {}
    for k, m in golds.items():
        letters[k] = outlined(rgba, m, ink, LETTER_REACH)
        colour = rgba[..., :3] + (np.array(SHINE_COLOUR) - rgba[..., :3]) * SHINE
        # (only its face: the orange side under it stays as it is)
        face = m & (rgba[..., 1] > 0.58)
        alpha = np.clip(blur(erode(rig.fill_holes(dilate(face, 1)), 1).astype(float), 1), 0, 1)
        bright[k] = np.dstack([colour, alpha])
    return letters, bright


def sampled(img, x, y):
    """The picture at places between its px."""
    x0 = np.clip(np.floor(x).astype(int), 0, img.shape[1] - 2)
    y0 = np.clip(np.floor(y).astype(int), 0, img.shape[0] - 2)
    fx, fy = np.clip(x - x0, 0, 1), np.clip(y - y0, 0, 1)
    if img.ndim == 3:
        fx, fy = fx[..., None], fy[..., None]
    return ((img[y0, x0] * (1 - fx) + img[y0, x0 + 1] * fx) * (1 - fy)
            + (img[y0 + 1, x0] * (1 - fx) + img[y0 + 1, x0 + 1] * fx) * fy)


def grain(rgba, opening, size):
    """The drawing's own grain, `size` px square: patches of it from between the swirl's arcs, faded over each other."""
    rgb = rgba[..., :3]
    even = np.dstack([blur(rgb[..., i], 3) for i in range(3)])
    n = 26
    plain = erode(opening, 8) & (even[..., 0] < 0.6)
    count = np.pad(np.cumsum(np.cumsum(plain, 0), 1), ((1, 0), (1, 0)))
    ys, xs = np.nonzero(count[n:, n:] - count[:-n, n:] - count[n:, :-n] + count[:-n, :-n] == n * n)
    fine = rgb - even
    window = np.outer(*[np.sin(np.pi * (np.arange(n) + 0.5) / n)] * 2)
    total, share = np.zeros((size + n, size + n, 3)), np.zeros((size + n, size + n))
    rng = np.random.default_rng(5)
    for y in range(0, size, n // 2):
        for x in range(0, size, n // 2):
            k = rng.integers(len(ys))
            total[y:y + n, x:x + n] += fine[ys[k]:ys[k] + n, xs[k]:xs[k] + n] * window[..., None]
            share[y:y + n, x:x + n] += window ** 2
    return (total / np.sqrt(np.maximum(share, 1e-6))[..., None])[:size, :size]


def swirl(rgba, opening):
    """All of the swirl, DISC px out from its eye: the user's as far as it is seen, then violet with copies of its own arcs
    on it (COPIES), in the drawing's grain."""
    ways, outs = np.meshgrid(np.arange(ROUND) / ROUND * 2 * np.pi, np.arange(OUT))
    x, y = EYE[0] + outs * np.cos(ways), EYE[1] + outs * np.sin(ways)
    seen, deep = erode(opening, 4), np.zeros(opening.shape)
    left = seen
    for k in range(1, 17):                                      # how far in from the stones each px is, up to 16
        deep[left] = k
        left = erode(left, 1)
    known = sampled(rgba[..., :3], x, y)
    there = smooth(0, 16, sampled(deep, x, y)) * (sampled(seen.astype(float), x, y) > 0.98)
    ground = np.array(GROUND)
    light = smooth(0.52, 0.90, known[..., 0])                   # how much of a px is an arc's, not the violet's

    def layer(region, much=1.0, ramp=None):
        w, h = MAP
        img = Image.new("L", (2 * w, h), 0)
        ImageDraw.Draw(img).polygon(region, fill=255)
        img = img.filter(ImageFilter.GaussianBlur(3)).resize((2 * ROUND, OUT), Image.BILINEAR)
        a = np.asarray(img, float) / 255
        if ramp:
            a = a * smooth(*ramp, np.arange(2 * ROUND) / ROUND * w)
        m = light * much
        colour = np.clip((known - (1 - m)[..., None] * ground) / np.maximum(m, 0.05)[..., None], 0, 1)
        return colour, np.maximum(a[:, :ROUND], a[:, ROUND:]) * m

    layers = {"arc": layer(ARCS["arc"]), "tail": layer(ARCS["arc"], 1.0, TAIL_FROM), "wisp": layer(ARCS["wisp"]),
              "start": layer(ARCS["start"], there)}
    paint = np.zeros((OUT, ROUND, 3)) + ground
    for name, dx, dy in COPIES:
        turn = int(round(dx / MAP[0] * ROUND))
        rows = np.arange(OUT) - dy * OUT / MAP[1]
        r0 = np.clip(np.floor(rows).astype(int), 0, OUT - 2)
        f = (rows - r0)[:, None, None]
        on = ((rows >= 0) & (rows < OUT - 1))[:, None, None]
        colour, a = (np.roll(v, turn, 1) for v in layers[name])
        a = (a[r0][..., None] * (1 - f) + a[r0 + 1][..., None] * f) * on
        paint += (colour[r0] * (1 - f) + colour[r0 + 1] * f - paint) * a

    # the shade drawn along its top edge is the stones', which doesn't turn with it: taken off (`depth` has it)
    dark = smooth(0.215, 0.165, blur(known @ np.array([0.3, 0.59, 0.11]), 5)) * smooth(150, 190, outs)
    known = known + (ground - known) * dark[..., None]
    whole = paint + (known - paint) * there[..., None]

    # and from the map back to a round picture
    size = 2 * DISC
    v, u = np.mgrid[0:size, 0:size] + 0.5 - DISC
    far, way = np.hypot(u, v), np.mod(np.arctan2(v, u), 2 * np.pi) / (2 * np.pi) * ROUND
    unrolled = lambda a: sampled(np.concatenate([a, a[:, :1]], 1), way, np.minimum(far, OUT - 1.001))
    rgb = unrolled(whole) + 0.75 * grain(rgba, opening, size) * (1 - unrolled(there * (1 - dark)))[..., None]
    return np.dstack([np.clip(rgb, 0, 1), np.ones((size, size))])


def radii(size, middle):
    """Each px's distance from `middle` in a picture `size` px square, and how far down from it."""
    y, x = np.mgrid[0:size, 0:size] + 0.5
    return np.hypot(x - middle, y - middle), y - middle


def shaded(opening):
    """The stones' shade on the swirl (DISC px round RING's middle): from their edge in, deepest under the upper ones."""
    size = 2 * DISC
    x0, y0 = RING[0] - DISC, RING[1] - DISC
    hole = np.zeros((size, size), bool)
    part = opening[max(0, y0):y0 + size, max(0, x0):x0 + size]
    hole[max(0, -y0):max(0, -y0) + part.shape[0], max(0, -x0):max(0, -x0) + part.shape[1]] = part
    # (blurred, the hole's edge is half dark; the light comes from above, so the shade falls down into it)
    wall = np.roll(~hole, 14, 0) | ~hole
    soft = np.clip(2.0 * blur(wall.astype(float), 13) - 0.35, 0, 1)
    down = radii(size, DISC)[1]
    alpha = DEPTH * np.maximum(soft, ~hole) * (1 - 0.35 * smooth(0, 220, down))
    return np.dstack([np.zeros((size, size, 3)) + DEPTH_COLOUR, alpha])


def light_on_stones():
    """The portal's light on the stones round it: from the opening's edge, fading out over them."""
    size = 2 * 350
    r = radii(size, 350)[0]
    near, far = (np.array(c) for c in BLOOM_COLOURS)
    rgb = near + (far - near) * smooth(235, 320, r)[..., None]
    return np.dstack([rgb, smooth(150, 238, r) * smooth(345, 238, r)])


def lit_up(disc):
    """The swirl lit up: its arcs all but white, its violet hot, with its grain."""
    arc = smooth(0.46, 0.90, disc[..., 0])
    hot, cool = (np.array(c) for c in LIT)
    return np.dstack([cool + (hot - cool) * arc[..., None], np.ones(arc.shape)])


def glow(ring):
    """The aura: a soft light all round the ring (its alpha), as wide everywhere, pink by the stones and violet further out.
    A quarter of its size will do."""
    more = 4 * AURA
    shape = np.pad(ring, more)
    h, w = (4 * (n // 4) for n in shape.shape)
    shape = shape[:h, :w].reshape(h // 4, 4, w // 4, 4).mean((1, 3))
    out = np.clip(2.1 * blur(shape, AURA / 4), 0, 1)
    inner, outer = (np.array(c) for c in AURA_COLOURS)
    return np.dstack([outer + (inner - outer) * smooth(0.25, 0.95, out)[..., None], out ** 1.15]), more


def at_rest(disc, shade, stones, letters, soft, own):
    """The skeleton at rest as one picture, the drawing's size: what the reels show till it moves, so just what its slots
    draw then (build), back to front."""
    h, w = letters["F"].shape[:2]
    premultiplied = lambda pic: Image.fromarray((np.clip(pic, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").convert("RGBa")
    whole = Image.new("RGBa", (w, h))
    inside = Image.new("L", (w, h), 0)
    ImageDraw.Draw(inside).polygon([(RING[0] + x * CLIP, RING[1] - y * CLIP) for x, y, _ in map(ring_way, STONES)], fill=255)
    nothing = Image.new("RGBa", (w, h))
    for pic, (x, y) in ((disc, EYE), (shade, RING)):
        layer = Image.new("RGBa", (w, h))
        layer.paste(premultiplied(pic), (x - DISC, y - DISC))
        whole = Image.alpha_composite(whole.convert("RGBA"), Image.composite(layer, nothing, inside).convert("RGBA"))
    for k in LYING:
        whole = Image.alpha_composite(whole, premultiplied(stones[k]).convert("RGBA"))
    shadow = np.dstack([np.zeros((h, w, 3)) + SHADOW_COLOUR, SHADOW * soft])
    for pic, (dx, dy) in ((shadow, SHADOW_AT), (letters["F"], (0, 0)), (letters["S"], (0, 0))):
        # (moved to LETTERS_AT, LETTERS as big)
        back = (1 / LETTERS, 0, own[0] - dx - LETTERS_AT[0] / LETTERS, 0, 1 / LETTERS, own[1] - dy - LETTERS_AT[1] / LETTERS)
        whole = Image.alpha_composite(whole, premultiplied(pic).transform((w, h), Image.AFFINE, back, Image.BICUBIC).convert("RGBA"))
    return whole


# ---------------------------------------------------------------- the motion

def ring_way(k):
    """Which way a stone is from the ring's middle (Spine's x, y; 1 long), and how far round (0 to 1, from the top)."""
    x, y = MIDDLES[k]
    dx, dy = x - RING[0], RING[1] - y
    far = math.hypot(dx, dy)
    return dx / far, dy / far, (math.atan2(dx, dy) / (2 * math.pi)) % 1


def wave(much, t, cycles=1, phase=0.0):
    """A sine `cycles` times a loop of the idle (it needn't start at 0: what comes before the idle ends as it starts)."""
    return much * math.sin(2 * math.pi * cycles * t / IDLE + phase)


def spring(t, hz, dies, late=0.0):
    """Knocked at `late`: 0 before it, then swinging past 0 and back, dying away (its first swing about 1 high)."""
    t = t - late
    if t <= 0:
        return 0.0
    return math.exp(-dies * t) * math.sin(2 * math.pi * hz * t) * math.exp(dies / (4 * hz))


def ending(t, duration, last=0.25):
    """1, going to 0 over the last `last` s."""
    return float(smooth(0, last, duration - t))


def flare(t, up, down):
    """A light that comes on in `up` s and dies away over about `down`."""
    return float(smooth(0, up, t)) * math.exp(-max(0.0, t - up) / (0.45 * down))


def into_idle(t, duration, start):
    """The idle's pose and light coming in from `start` on to the animation's end, where the idle goes on from them (but
    not the swirl's turn and the shine, which each animation does its own way): (pose, light, how much of them)."""
    k = float(smooth(start, duration, t))
    at = (t - duration) % IDLE
    pose = {bone: {channel: v * k if channel == "rotate" else tuple(1 + (c - 1) * k if channel == "scale" else c * k for c in v)
                   for channel, v in channels.items()} for bone, channels in idle(at).items() if bone not in ("spin", "shine")}
    return pose, {slot: v * k for slot, v in idle_light(at).items()}, k


# where the shine starts and ends (units), and when it goes over the letters in each animation: from, how long (s)
SHINE_WAY = (-205, 205)
SHINES = {"idle": [(2.30, 0.75)], "land": [(0.36, 0.5)], "hit": [(0.50, 0.5), (1.24, 0.44)]}


def shine_pose(name, t):
    a, b = SHINE_WAY
    x = a
    for start, long in SHINES[name]:
        if t >= start - 0.02:
            u = min(1.0, max(0.0, (t - start) / long))
            x = a + (b - a) * (0.4 * u + 0.6 * u * u * (3 - 2 * u))
    return {"shine": {"translate": (x, 0.0)}}


def stones_pose(out, turn=lambda k: 0.0, more=lambda k: (0.0, 0.0), size=lambda k: 1.0):
    """The stones each out(k) units further from the middle, and turned, moved on and scaled."""
    pose = {}
    for k in STONES:
        x, y, _ = ring_way(k)
        d, (mx, my), s = out(k), more(k), size(k)
        pose["stone_%d" % k] = {"translate": (x * d + mx, y * d + my), "rotate": turn(k), "scale": (s, s)}
    return pose


def even(s):
    return (s, s)


# a letter's hop, as the shine comes by it: how high (of HOP) and how much it is squashed (s from its start)
HOP = 11
HOP_UP = [(0, 0), (0.10, 0), (0.25, 1, "out"), (0.40, 0, "in"), (0.50, 0.12, "out"), (0.60, 0, "in")]
HOP_FLAT = [(0, 0), (0.10, 0.07), (0.20, -0.06), (0.33, -0.02), (0.44, 0.08), (0.56, -0.025), (0.70, 0)]


def idle(t):
    slow, beat = breath(t, 1), breath(t, 2)
    pose = stones_pose(lambda k: wave(5.0, t, 1, 4 * math.pi * ring_way(k)[2]),
                       lambda k: wave(2.4 if k % 2 else -2.4, t, 1, 4 * math.pi * ring_way(k)[2] + 0.9))
    pose.update({
        "ring": {"rotate": wave(2.0, t, 1, 0.4)},
        "portal": {"scale": even(1 + 0.03 * slow)},
        "spin": {"rotate": -360 * t / IDLE},
        "letters": {"translate": (0.0, wave(4.0, t)), "rotate": wave(1.2, t, 1, 1.2), "scale": even(1 + 0.03 * beat)},
        "shadow": {"translate": (0.0, -1.5 * beat), "scale": even(1 + 0.015 * beat)},
        "aura": {"scale": even(1 + 0.03 * beat)},
    })
    for letter, way, start in (("F", 1, 2.28), ("S", -1, 2.50)):
        up, flat = keyed(HOP_UP, t - start), keyed(HOP_FLAT, t - start)
        pose[letter] = {"rotate": way * (wave(1.3, t, 2, 0.4) + 2.5 * up), "translate": (0.0, HOP * up),
                        "scale": (1 + 0.6 * flat, 1 - flat)}
        pose[letter + "_top"] = {"rotate": way * (wave(1.8, t, 2, -0.4) + 3.0 * keyed(HOP_UP, t - start - 0.05))}
    return merge(pose, shine_pose("idle", t))


def idle_light(t):
    beat = breath(t, 2)
    return {"aura": 0.50 + 0.30 * beat, "bloom": 0.08 + 0.24 * beat, "lit": 0.10 + 0.40 * beat, "depth": 1.0,
            "shadow": 1.0 - 0.1 * beat}


def land(t):
    after, _, _ = into_idle(t, LAND, 0.3)
    end = ending(t, LAND, 0.35)
    s = 0.17 * spring(t, 3.1, 6.5) * end                        # how much it is squashed
    # the stones: knocked apart, from the bottom up
    late = lambda k: 0.05 * (1 + ring_way(k)[1])
    out = lambda k: (17 + 5 * (k % 3)) * spring(t, 2.5, 5.0, 0.01 + late(k)) * end
    turn = lambda k: (9 if k % 2 else -9) * spring(t, 2.7, 4.6, 0.02 + late(k)) * end
    drop = lambda k: (0.0, -7 * spring(t, 2.5, 6.0, late(k)) * end * (1 + ring_way(k)[1]) / 2)
    pose = stones_pose(out, turn, drop)
    sink = spring(t, 2.3, 5.0, 0.015) * end                     # the letters go on down, then spring up
    pop = float(smooth(0.06, 0.21, t) * smooth(0.62, 0.26, t))
    pose.update({
        "base": {"scale": (1 + 0.6 * s, 1 - s)},
        "ring": {"rotate": -5 * spring(t, 2.0, 5.0) * end},
        "portal": {"scale": even(1 + 0.10 * sink)},
        # (once round, slowing down to the idle's pace)
        "spin": {"rotate": -360 * t / IDLE - 360 * (1 - LAND / IDLE) * (1 - (1 - t / LAND) ** 3)},
        "letters": {"translate": (0.0, -20 * sink), "scale": (1 + 0.17 * pop + 0.07 * sink, 1 + 0.17 * pop - 0.09 * sink)},
        "F": {"rotate": 6.5 * spring(t, 2.6, 4.4, 0.05) * end, "translate": (-5 * pop, 0.0)},
        "F_top": {"rotate": 7 * spring(t, 2.6, 4.2, 0.09) * end},
        "S": {"rotate": -6.5 * spring(t, 2.6, 4.4, 0.085) * end, "translate": (5 * pop, 0.0)},
        "S_top": {"rotate": -7 * spring(t, 2.6, 4.2, 0.125) * end},
        "shadow": {"translate": (0.0, -5 * pop), "scale": even(1 + 0.08 * pop)},
        "aura": {"scale": even(1 + 0.09 * flare(t, 0.10, 0.45) * end)},
    })
    return merge(pose, after, shine_pose("land", t))


def land_light(t):
    _, after, _ = into_idle(t, LAND, 0.0)
    f = flare(t, 0.07, 0.55) * ending(t, LAND, 0.4)
    light = {slot: v + (1 - v) * much * f for (slot, v), much in zip(after.items(), (0.95, 0.85, 1.0, 0, 0))}
    pop = float(smooth(0.06, 0.2, t) * smooth(0.6, 0.3, t))
    # (the letters throw no shadow on what is a light itself)
    return {**light, "depth": 1 - 0.75 * f, "shadow": (1 - 0.35 * pop) * (1 - 0.7 * f)}


# the hit (times in s): how far apart the stones are (units), how big the letters are, how much the whole is squashed and
# how high it goes (units), and how bright the portal is
OPEN = [(0, 0), (0.20, -11), (0.36, 46, "out"), (0.50, 35), (0.80, 40), (1.06, 36), (1.20, -7, "in"), (1.29, 6), (1.39, -2),
        (1.5, 0)]
BIG = [(0, 1), (0.18, 0.90), (0.38, 1.36, "out"), (0.52, 1.24), (0.70, 1.33), (0.88, 1.24), (1.04, 1.30), (1.21, 0.95, "in"),
       (1.33, 1.05), (1.46, 0.985), (1.6, 1)]
FLAT = [(0, 0), (0.18, 0.13), (0.34, -0.11, "out"), (0.50, 0.02), (1.08, 0), (1.21, 0.0), (1.27, 0.12, "out"), (1.38, -0.045),
        (1.50, 0.015), (1.62, 0)]
HIGH = [(0, 0), (0.18, -4), (0.40, 15, "out"), (1.04, 11), (1.20, 0, "in"), (1.32, 4, "out"), (1.42, 0, "in")]
BRIGHT = [(0, 0), (0.18, 0.05), (0.34, 1, "out"), (0.52, 0.72), (0.70, 0.95), (0.88, 0.7), (1.05, 0.85), (1.22, 1.0),
          (1.40, 0.35), (1.65, 0)]
WHEEL = (0.20, 1.20)        # the ring goes once round between these
SWIRL_TURNS = 4             # and the swirl so many times in all of it


def wheel(t):
    """How far round the ring has gone (of a turn, clockwise under 0): drawn back a little, then fast, once round."""
    a, b = WHEEL
    if t <= a:
        return 0.03 * float(smooth(0, a, t))
    u = min(1.0, (t - a) / (b - a))
    # (it stops dead as the stones slam shut, a little past its place, and slips back)
    past = 0.012 * float(smooth(0.0, 0.14, b + 0.14 - t)) if t > b else 0.012
    return 0.03 - (1.03 + past) * u ** 1.35 * (1 + 1.35 * (1 - u))


def hit(t):
    after, _, _ = into_idle(t, HIT, 1.35)
    end = ending(t, HIT, 0.2)
    apart, big, flat, bright = (keyed(k, t) for k in (OPEN, BIG, FLAT, BRIGHT))
    wide = max(0.0, apart) / 40
    pose = stones_pose(lambda k: apart + 5 * wide * math.sin(2 * math.pi * (1.6 * t + 0.3 * k)),
                       lambda k: (13 if k % 2 else -13) * wide * math.sin(2 * math.pi * (1.3 * t + 0.17 * k)),
                       size=lambda k: 1 + 0.10 * min(1.0, wide))
    sway = float(smooth(0.18, 0.4, t) * smooth(1.22, 1.0, t))
    swing = lambda late: sway * math.sin(2 * math.pi * 1.55 * (t - 0.24 - late))
    thud = lambda late: spring(t, 3.0, 6.0, late) * end
    more = max(0.0, big - 1)
    pose.update({
        "base": {"translate": (0.0, keyed(HIGH, t)), "scale": (1 + 0.55 * flat, 1 - flat)},
        "ring": {"rotate": 360 * wheel(t)},
        # (as much wider as the stones leave it: its clip goes with them)
        "portal": {"scale": even(1 + apart / 150 + 0.02 * wide)},
        "spin": {"rotate": -360 * t / IDLE - 360 * (SWIRL_TURNS - HIT / IDLE) * (1 - (1 - t / HIT) ** 2.4)},
        "letters": {"translate": (0.0, 9 * (big - 1) / 0.3), "rotate": 3.2 * swing(0.1), "scale": even(big)},
        "F": {"rotate": 6.5 * swing(0.0) + 4 * thud(1.21), "translate": (-7 * sway, 0.0)},
        "F_top": {"rotate": 7.5 * swing(0.09) + 5 * thud(1.24)},
        "S": {"rotate": -6.5 * swing(0.05) - 4 * thud(1.21), "translate": (7 * sway, 0.0)},
        "S_top": {"rotate": -7.5 * swing(0.14) - 5 * thud(1.24)},
        "shadow": {"translate": (0.0, -30 * more), "scale": even(1 + 0.15 * more)},
        "aura": {"scale": even(1 + max(0.0, apart) / 210 + 0.05 * bright)},
    })
    return merge(pose, after, shine_pose("hit", t))


def hit_light(t):
    # (a hit comes from the idle: its light is there all along, and is drawn in before the burst)
    drawn = 1 - 0.55 * float(smooth(0.0, 0.14, t) * smooth(0.28, 0.18, t))
    bright = keyed(BRIGHT, t)
    light = {slot: v * drawn + (1 - v * drawn) * much * bright
             for (slot, v), much in zip(idle_light((t - HIT) % IDLE).items(), (0.85, 0.7, 1.0, 0, 0))}
    return {**light, "depth": 1 - 0.8 * bright, "shadow": 1 - 0.8 * bright}


def tease(t):
    """The bait's shake: on each beat this way, then that; the stones and the letters against each other."""
    beat = TEASE / 2
    way = 1 if t % TEASE < beat else -1

    def shake(late):
        u = t % beat - late
        if u <= 0:
            return 0.0
        return way * (1 - math.exp(-u / 0.03)) * math.exp(-u / 0.17) * (1 - (u + late) / beat) * math.sin(2 * math.pi * 5.5 * u)
    return {"rattle": {"rotate": 10 * shake(0.0)}, "ring_rattle": {"rotate": 9 * shake(0.03)},
            "letters_rattle": {"rotate": -13 * shake(0.045)}}


# ---------------------------------------------------------------- the skeleton

MIDDLES = {}                # each stone's middle (px), once they are cut out


def alphas(at, duration, slots):
    """The slots' alpha timelines from at(t) -> {slot: alpha}."""
    times = np.round(np.linspace(0, duration, round(duration * FPS) + 1), 4)
    poses = [at(float(t)) for t in times]
    out = {}
    for slot in slots:
        vals = np.array([[min(1.0, max(0.0, p[slot]))] for p in poses])
        out[slot] = {"alpha": [{"time": float(times[k]), "value": round(float(vals[k][0]), 3)}
                               for k in symbols.thin(times, vals, 0.006)]}
    return out


def boxed(pic):
    """What there is of a picture, cropped, and its box (px)."""
    ys, xs = np.nonzero(pic[..., 3] > 0.01)
    x0, y0 = max(0, xs.min() - 2), max(0, ys.min() - 2)
    x1, y1 = min(pic.shape[1], xs.max() + 3), min(pic.shape[0], ys.max() + 3)
    return pic[y0:y1, x0:x1], (x0, y0, x1, y1)


def build():
    rgba = drawing()
    stones, opening = cut_portal(rgba)
    letters, bright = cut_letters(rgba)
    for k, pic in stones.items():
        ys, xs = np.nonzero(pic[..., 3] > 0.5)
        MIDDLES[k] = (float(xs.mean()), float(ys.mean()))

    # --- px of the drawing -> the skeleton's units: the ring as high as fs.webp, in its middle
    ys, xs = np.nonzero((rgba[..., 3] > 0.02)[:, :SPLIT])
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    unit = (HEIGHT - 2 * PAD) / (y1 - y0)
    width = int(math.ceil((x1 - x0) * unit)) + 2 * PAD
    middle = (x0 + x1) / 2, (y0 + y1) / 2
    sk = lambda p: ((p[0] - middle[0]) * unit, (middle[1] - p[1]) * unit)

    # the letters', put where they go on it
    lifted = np.nonzero((rgba[..., 3] > 0.5)[:, SPLIT:])
    own = (SPLIT + (lifted[1].min() + lifted[1].max() + 1) / 2, (lifted[0].min() + lifted[0].max() + 1) / 2)
    put = lambda p: sk((LETTERS_AT[0] + (p[0] - own[0]) * LETTERS, LETTERS_AT[1] + (p[1] - own[1]) * LETTERS))

    bones, where = [{"name": "root"}], {"root": (0.0, 0.0)}

    def bone(name, parent, at):
        where[name] = at
        bones.append({"name": name, "parent": parent, "x": round(at[0] - where[parent][0], 2),
                      "y": round(at[1] - where[parent][1], 2)})

    foot = (0.0, -HEIGHT / 2 + PAD)
    bone("rattle", "root", foot)
    bone("base", "rattle", foot)
    bone("portal", "base", sk(EYE))
    bone("spin", "portal", sk(EYE))
    bone("ring_rattle", "base", sk(RING))
    bone("ring", "ring_rattle", sk(RING))
    bone("aura", "ring", sk(RING))                              # (it is the ring's shape)
    for k in STONES:
        bone("stone_%d" % k, "ring", sk(MIDDLES[k]))
    bone("letters_rattle", "base", sk(LETTERS_AT))
    bone("letters", "letters_rattle", sk(LETTERS_AT))
    bone("shadow", "letters_rattle", sk(LETTERS_AT))
    boxes = {}
    for k, pic in letters.items():
        _, (a, b, c, d) = boxed(pic)
        boxes[k] = (a, b, c, d)
        bone(k, "letters", put(((a + c) / 2, d - 20)))
        bone(k + "_top", k, put(((a + c) / 2, (b + d) / 2)))
    bone("shine", "letters", sk(LETTERS_AT))
    index = {b["name"]: i for i, b in enumerate(bones)}
    setup = rig.posed(bones, {})

    pictures, shown = {}, {}

    def region(slot, name, pic, box, on, scale=unit, place=sk):
        """A picture (px of the drawing in `box`) on a bone."""
        a, b, c, d = box
        x, y = place(((a + c) / 2, (b + d) / 2))
        pictures[name] = rig.resized(rig.bleed(pic), scale * ATLAS_SCALE)
        shown[slot] = {name: {"x": round(x - where[on][0], 2), "y": round(y - where[on][1], 2),
                              "width": round((c - a) * scale, 2), "height": round((d - b) * scale, 2)}}

    # --- the portal: the swirl and the shade on it, each a big triangle on its bone, clipped to the stones
    def triangle(name, reach):
        r = reach * unit
        points = [(2.2 * r * math.cos(math.radians(a)), 2.2 * r * math.sin(math.radians(a))) for a in (90, 210, 330)]
        return {"type": "mesh", "path": name, "uvs": [round(v, 5) for x, y in points for v in (0.5 + x / (2 * r), 0.5 - y / (2 * r))],
                "triangles": [0, 1, 2], "vertices": [round(v, 2) for p in points for v in p], "hull": 3,
                "width": round(2 * r, 2), "height": round(2 * r, 2)}

    disc = swirl(rgba, opening)
    pictures["swirl"] = rig.resized(disc, unit * ATLAS_SCALE)
    pictures["lit"] = rig.resized(lit_up(disc), unit * ATLAS_SCALE / 1.6)
    shade = shaded(opening)
    pictures["depth"] = rig.resized(shade, unit * ATLAS_SCALE / 2)
    shown["swirl"] = {"swirl": triangle("swirl", DISC)}
    shown["lit"] = {"lit": triangle("lit", DISC)}
    shown["depth"] = {"depth": triangle("depth", DISC)}
    corners = []
    for k in STONES:
        x, y, _ = ring_way(k)
        cx, cy = where["ring"][0] + x * CLIP * unit, where["ring"][1] + y * CLIP * unit
        at = where["stone_%d" % k]
        corners += [1, index["stone_%d" % k], round(cx - at[0], 2), round(cy - at[1], 2), 1]
    shown["portal_clip"] = {"portal_clip": {"type": "clipping", "end": "depth", "vertexCount": len(STONES), "vertices": corners}}

    # --- the stones, and the light on and behind them
    for k, pic in stones.items():
        cut, box = boxed(pic)
        region("stone_%d" % k, "stone_%d" % k, cut, box, "stone_%d" % k)
    bloom = light_on_stones()
    half = len(bloom) / 2
    pictures["bloom"] = rig.resized(bloom, unit * ATLAS_SCALE / 3)
    shown["bloom"] = {"bloom": {"width": round(2 * half * unit, 2), "height": round(2 * half * unit, 2)}}
    aura, more = glow(rgba[y0:y1, x0:x1, 3])
    pictures["aura"] = rig.resized(aura, 1.0)
    shown["aura"] = {"aura": {"x": round(-where["aura"][0], 2), "y": round(-where["aura"][1], 2),
                              "width": round((x1 - x0 + 2 * more) * unit, 2), "height": round((y1 - y0 + 2 * more) * unit, 2)}}

    # --- the letters: a mesh each, on two bones; their bright copies the same; and their shadow
    size = unit * LETTERS
    for k in letters:
        a, b, c, d = boxes[k]
        pts = np.array([(x, b + (d - b) * row / ROWS) for row in range(ROWS + 1) for x in (a, c)], float)
        triangles = [i for row in range(ROWS) for i in (2 * row, 2 * row + 1, 2 * row + 2, 2 * row + 1, 2 * row + 3, 2 * row + 2)]
        up = (d - pts[:, 1]) / (d - b)
        weights = np.zeros((len(pts), len(bones)))
        weights[:, index[k + "_top"]] = smooth(0.2, 0.85, up)
        weights[:, index[k]] = 1 - weights[:, index[k + "_top"]]
        mesh = {"type": "mesh", "uvs": [round(v, 5) for x, y in pts for v in ((x - a) / (c - a), (y - b) / (d - b))],
                "triangles": triangles, "vertices": rig.weighted([put(p) for p in pts], weights, bones, setup), "hull": 0,
                "width": round((c - a) * size, 2), "height": round((d - b) * size, 2)}
        pictures[k] = rig.resized(rig.bleed(letters[k][b:d, a:c]), size * ATLAS_SCALE)
        pictures[k + "_bright"] = rig.resized(rig.bleed(bright[k][b:d, a:c]), size * ATLAS_SCALE)
        shown[k] = {k: mesh}
        for band in ("a", "b"):
            shown["%s_shine_%s" % (k, band)] = {k + "_bright": {**mesh, "path": k + "_bright"}}
    all_soft = np.clip(blur(np.maximum(letters["F"][..., 3], letters["S"][..., 3]), SHADOW_SOFT), 0, 1)
    more = 4 * SHADOW_SOFT
    a, b, c, d = min(v[0] for v in boxes.values()) - more, min(v[1] for v in boxes.values()) - more, \
        max(v[2] for v in boxes.values()) + more, max(v[3] for v in boxes.values()) + more
    soft = all_soft[b:d, a:c]
    region("shadow", "shadow", np.dstack([np.zeros(soft.shape + (3,)) + SHADOW_COLOUR, SHADOW * soft]), (a, b, c, d), "shadow",
           size, lambda p: put((p[0] + SHADOW_AT[0], p[1] + SHADOW_AT[1])))

    # the shine's windows: a wide one and a thin one after it, slanting as the F's arms do not (units, round `shine`)
    def window(left, right):
        lean, tall = 62, 190
        return [left - lean, -tall, right - lean, -tall, right + lean, tall, left + lean, tall]
    for band, (left, right) in (("a", (-14, 16)), ("b", (-31, -23))):
        shown["shine_clip_" + band] = {"shine_clip_" + band: {"type": "clipping", "end": "S_shine_" + band, "vertexCount": 4,
                                                              "vertices": window(left, right)}}

    # --- back to front
    slots = [{"name": "aura", "bone": "aura", "color": "ffffff00"}, {"name": "portal_clip", "bone": "ring"},
             {"name": "swirl", "bone": "spin"}, {"name": "lit", "bone": "spin", "color": "ffffff00"},
             {"name": "depth", "bone": "ring"}]
    slots += [{"name": "stone_%d" % k, "bone": "stone_%d" % k} for k in LYING]
    slots += [{"name": "bloom", "bone": "ring", "blend": "additive", "color": "ffffff00"}, {"name": "shadow", "bone": "shadow"},
              {"name": "F", "bone": "F"}, {"name": "S", "bone": "S"}]
    shines = []
    for band in ("a", "b"):
        for slot, on in (("shine_clip_" + band, "shine"), ("F_shine_" + band, "F"), ("S_shine_" + band, "S")):
            slots.append({"name": slot, "bone": on})
            shines.append(slot)
    for slot in slots:
        if slot["name"] not in shines:
            slot["attachment"] = next(iter(shown[slot["name"]]))

    # --- the animations
    def animation(name, pose, light, duration):
        keys = {slot: {"attachment": [{"time": 0, "name": None}]} for slot in shines}
        for start, long in SHINES[name]:
            for slot in shines:
                keys[slot]["attachment"] += [{"time": start, "name": next(iter(shown[slot]))},
                                             {"time": round(start + long, 4), "name": None}]
        return {"bones": symbols.timelines(pose, duration),
                "slots": {**alphas(light, duration, ("aura", "bloom", "lit", "depth", "shadow")), **keys}}

    animations = {"idle": animation("idle", idle, idle_light, IDLE), "land": animation("land", land, land_light, LAND),
                  "hit": animation("hit", hit, hit_light, HIT), "tease": {"bones": symbols.timelines(tease, TEASE)}}

    rig.NAME, rig.OUT_DIR, rig.PAGE_W = NAME, OUT_DIR, PAGE_W
    rig.write_atlas(pictures)
    skeleton = {
        "skeleton": {"spine": symbols.SPINE_VERSION, "x": -width / 2, "y": -HEIGHT / 2, "width": float(width),
                     "height": float(HEIGHT), "fps": FPS, "images": "", "audio": ""},
        "bones": bones, "slots": slots, "skins": [{"name": "default", "attachments": shown}], "animations": animations,
    }
    with open(os.path.join(OUT_DIR, NAME + ".json"), "w", newline="\n") as f:
        json.dump(skeleton, f, separators=(",", ":"))
    # --- and the picture of it at rest, `width` x HEIGHT round its middle
    rest = at_rest(disc, shade, stones, letters, all_soft, own)
    edge = 64
    room = Image.new("RGBA", (rest.width + 2 * edge, rest.height + 2 * edge))
    room.paste(rest, (edge, edge))
    a, b = middle[0] + edge - width / 2 / unit, middle[1] + edge - HEIGHT / 2 / unit
    still = room.convert("RGBa").resize((width, HEIGHT), Image.LANCZOS, box=(a, b, a + width / unit, b + HEIGHT / unit))
    still.convert("RGBA").save(STILL, quality=92, alpha_quality=100, method=6)

    keys = {name: sum(len(v) for b in a["bones"].values() for v in b.values()) for name, a in animations.items()}
    print("fs.json %d KB, %d bones, %d slots, keys %s" % (rig.size_of(".json"), len(bones), len(slots), keys))
    print("SYMBOL_ART S: width %d, height %d" % (width, HEIGHT))
    return dict(rgba=rgba, stones=stones, opening=opening, letters=letters, skeleton=skeleton, width=width)


if __name__ == "__main__":
    build()
