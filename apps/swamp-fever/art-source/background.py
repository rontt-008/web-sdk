"""Swamp Fever's background: the user's moving swamp, IDLE/swamp_idle.blend in 'blender stuff' (its scripts and layers
in folders/swamp_idle; the user, 2026-12-22: "add this bg"). The game draws its loop live (src/game/swamp.ts,
Swamp.svelte), as the .blend does. This takes everything from the .blend itself (its packed pictures, the meshes of its
cut pieces and their shape keys), and the water's, rings' and clouds' settings from scripts/rig.py and
layers/clouds.json, which the .blend was built from. It writes:

  static/assets/background.webp    the sky without its clouds above the shore, the still water below it
  static/assets/swamp-pieces.webp  the cut pieces (far trees, trees, mosses, reeds, grass, pads), packed
  static/assets/swamp-clouds.webp  the clouds, packed: what each adds to the sky, as (byte - zero) x step
  src/game/swampRig.ts             the settings, each part's grid of cells and place in the packed picture, and its
                                   motion: a few shapes a part (whole numbers -127 .. 127), each with its waves

The big lily pad (padR) isn't where the .blend has it: moved by PAD_MOVE, with its shadow, painted ripples, reflection,
ring and calm water, to where the board and the UI bar leave it in sight (the user, 2026-12-22: "the lily pad needs to be
more seen because of the mascot thats gonna be sitting there"); its box is RIG.pad.

Only reads the user's files. After the .blend changes, run it again, from apps/swamp-fever (the .blend first):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup \
      "<Downloads>/blender stuff/IDLE/swamp_idle.blend" --python art-source/background.py
"""
import base64, json, math, os, sys

import bpy
import numpy as np
import OpenImageIO as oiio

SRC = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff", "folders", "swamp_idle")
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(APP, "static", "assets")
RIG_TS = os.path.join(APP, "src", "game", "swampRig.ts")

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(SRC, "scripts"))
import rig  # noqa: E402  (no Blender in it: settings only)

PX = 0.01                 # build_scene.py's: one picture px in the scene
OFF = 0.2                 # the furthest a point may be from the .blend's motion at any frame, px
PAD_MOVE = (40, -105)     # the big lily pad: px to the right, px down
PAD = 2                   # px kept round every packed part (read by the linear sampling at its edges)
MAX_SIDE = 2048
QUALITY = {"background.webp": 95, "swamp-pieces.webp": 92, "swamp-clouds.webp": 95}


def picture(name):
    """A packed picture as stored, row 0 = top."""
    im = bpy.data.images[name]
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[::-1]


def write(name, a):
    a = np.ascontiguousarray(np.round(np.clip(a, 0, 1) * 255), np.uint8)
    spec = oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], oiio.UINT8)
    spec.attribute("compression", "webp:%d" % QUALITY[name])
    spec.attribute("oiio:UnassociatedAlpha", 1)
    path = os.path.join(OUT, name)
    out = oiio.ImageOutput.create(path)
    assert out and out.open(path, spec) and out.write_image(a) and out.close(), oiio.geterror()
    print("WROTE", name, a.shape[1], "x", a.shape[0], os.path.getsize(path) // 1024, "kB")


def pack(sizes):
    """Places for (w, h) boxes in the smallest picture found: a skyline, the tallest box first."""
    best = None
    for width in range(max(w for w, _ in sizes), MAX_SIDE + 1, 8):
        tops, places = np.zeros(width, int), {}
        for i in sorted(range(len(sizes)), key=lambda i: (-sizes[i][1], -sizes[i][0])):
            w, h = sizes[i]
            at = np.lib.stride_tricks.sliding_window_view(tops, w).max(1)
            x = int(at.argmin())
            places[i] = (x, int(at[x]))
            tops[x:x + w] = at[x] + h
        size = (width, int(tops.max()))
        if size[1] <= MAX_SIDE and (best is None or size[0] * size[1] < best[0][0] * best[0][1]):
            best = size, places
    assert best, "the parts don't fit %d px" % MAX_SIDE
    return best


W, H = bpy.data.images["base.png"].size
SHORE = rig.SHORE

# ---------------------------------------------------------------- the sky and the still water
still = picture("base.png")[..., :3].copy()
FOOT = 16                                                  # (rows above the shore, never seen behind the far trees' foot:
assert (picture("far.png")[SHORE - FOOT:SHORE, :, 3] == 1).all()      # the water's picture runs on, so no yellow bleeds in)
still[:SHORE - FOOT] = picture("sky.png")[:SHORE - FOOT, :, :3]

# the big lily pad's water moves with it: what the pad adds to the water round it (its shadow, painted ripples and
# reflection) is the painting against the same water without them, filled in smoothly from round about
yy, xx = np.mgrid[0:H, 0:W]
around = ((xx - 1368) / 278) ** 2 + ((yy - 768) / 82) ** 2 < 1
streaks = (still[..., 0] - still[..., 2] > -0.04) & (abs(xx - 1292) < 100) & (yy > 820) & (yy < 926)    # (its reflection)
for _ in range(7):                                         # (with their soft edges)
    streaks[1:-1, 1:-1] |= streaks[:-2, 1:-1] | streaks[2:, 1:-1] | streaks[1:-1, :-2] | streaks[1:-1, 2:]
around |= streaks
top, bottom, left, right = 670, 935, 1080, 1660
inside = around[top:bottom, left:right]
water = still[top:bottom, left:right].astype(np.float64)
clear = water.copy()
for row, r in zip(clear, inside):                          # (a first guess: straight across each row)
    if r.any():
        x = np.arange(len(r))
        for k in range(3):
            row[r, k] = np.interp(x[r], x[~r], row[~r, k])
for _ in range(2500):                                      # (then as smooth as it gets)
    mean = (clear[:-2, 1:-1] + clear[2:, 1:-1] + clear[1:-1, :-2] + clear[1:-1, 2:]) / 4
    clear[1:-1, 1:-1][inside[1:-1, 1:-1]] = mean[inside[1:-1, 1:-1]]
adds = np.ones_like(still)
adds[top:bottom, left:right] = water / np.maximum(clear, 1 / 255)
still[top:bottom, left:right] = clear
dx, dy = PAD_MOVE
moved = np.ones_like(still)
moved[top + dy:bottom + dy, left + dx:min(right + dx, W)] = adds[top:bottom, left:min(right, W - dx)]
still = np.clip(still * moved, 0, 1)
write("background.webp", still)

# ---------------------------------------------------------------- the clouds
drifts = {name: (px, start) for name, _, px, start in rig.CLOUDS}
boxes = json.load(open(os.path.join(SRC, "layers", "clouds.json")))
pics = [picture("cloud_%s.exr" % c["name"])[..., :3] for c in boxes]
low, high = min(p.min() for p in pics), max(p.max() for p in pics)
step = float(high - low) / 252                             # (nothing added = a whole number: exactly nothing)
zero = math.ceil(-low / step)
(cw, ch), places = pack([(c["w"] + 2 * PAD, c["h"] + 2 * PAD) for c in boxes])
sheet = np.full((ch, cw, 3), zero / 255)
clouds = []
for i, (c, p) in enumerate(zip(boxes, pics)):
    assert p.shape[:2] == (c["h"], c["w"])
    x, y = places[i][0] + PAD, places[i][1] + PAD
    sheet[y:y + c["h"], x:x + c["w"]] = (np.round(p / step) + zero) / 255
    clouds.append(dict(box=[c["x"], c["y"], c["w"], c["h"]], at=[x, y], drift=drifts[c["name"]][0], start=drifts[c["name"]][1]))
write("swamp-clouds.webp", sheet)

# ---------------------------------------------------------------- the pieces, each cut into the parts that hang together
TURN = np.arange(rig.LOOP) / rig.LOOP


def waves(keys):
    """Each shape key's value at every frame, as its driver has it, and where it goes in a part's row of waves."""
    rows, slots = [], []
    for k in keys:
        if k == "middle":
            rows.append(np.ones(rig.LOOP)); slots.append(0)
        else:
            fn, n = k.split()
            rows.append(getattr(np, fn)(2 * np.pi * int(n) * TURN)); slots.append(2 * int(n) - (fn == "cos"))
    return np.array(rows).reshape(len(rows), rig.LOOP), slots


def components(on):
    left, found = on.copy(), []
    for seed in zip(*np.nonzero(on)):
        if not left[seed]:
            continue
        part, todo = np.zeros_like(on), [seed]
        left[seed] = False
        while todo:
            j, i = todo.pop()
            part[j, i] = True
            for b in range(max(j - 1, 0), min(j + 2, on.shape[0])):
                for a in range(max(i - 1, 0), min(i + 2, on.shape[1])):
                    if left[b, a]:
                        left[b, a] = False
                        todo.append((b, a))
        found.append(part)
    return found


parts, crops, worst = [], [], 0.0
objects = [o for o in bpy.data.objects if o.type == "MESH" and len(o.data.vertices) > 4]
for ob in sorted(objects, key=lambda o: o.location.z):
    me = ob.data
    n = len(me.vertices)
    pic = picture(ob.name + ".png")
    blocks = me.shape_keys.key_blocks if me.shape_keys else []

    def points(data):
        a = np.empty(n * 3, np.float32)
        data.foreach_get("co", a)
        return a.reshape(-1, 3)[:, :2].astype(float) / PX

    rest = points(blocks[0].data if blocks else me.vertices)
    keys = [k.name for k in blocks[1:]]
    moves = np.array([points(k.data) - rest for k in blocks[1:]]).reshape(len(keys), n, 2) * [1, -1]    # (y down)
    x, y = np.round(rest[:, 0] + W / 2).astype(int), np.round(H / 2 - rest[:, 1]).astype(int)
    right, bottom = W, SHORE if ob.name == "far" else H

    # its grid (build_scene.py's grid): points every `cell` px, the last ones on the picture's edge
    cell = int(np.bincount(np.diff(np.unique(x))).argmax())
    col, row = -(-x // cell), -(-y // cell)
    assert (np.minimum(col * cell, right) == x).all() and (np.minimum(row * cell, bottom) == y).all(), ob.name
    where = np.full((row.max() + 1, col.max() + 1), -1)
    where[row, col] = np.arange(n)
    on = np.zeros((row.max(), col.max()), bool)
    for f in me.polygons:
        on[min(row[v] for v in f.vertices), min(col[v] for v in f.vertices)] = True
    assert on.sum() == len(me.polygons), ob.name

    if ob.name == "padR":                                     # moved: its grid made anew where it goes
        assert not keys, "the big lily pad moves now"
        dx, dy = PAD_MOVE
        pic = np.roll(pic, (dy, dx), (0, 1))
        solid = np.pad(pic[..., 3] > 0, ((0, -H % cell), (0, -W % cell)))
        ys, xs = np.nonzero(solid)
        pad = dict(x=int(xs.min()), y=int(ys.min()), width=int(np.ptp(xs)) + 1, height=int(np.ptp(ys)) + 1)
        on = solid.reshape(solid.shape[0] // cell, cell, -1, cell).any((1, 3))
        near = np.pad(on, 1)
        on |= near[2:, 1:-1] | near[:-2, 1:-1] | near[1:-1, 2:] | near[1:-1, :-2]
        where = np.zeros((on.shape[0] + 1, on.shape[1] + 1), int)
    for part in components(on):
        js, is_ = np.nonzero(part)
        j0, j1, i0, i1 = js.min(), js.max() + 1, is_.min(), is_.max() + 1
        part = part[j0:j1, i0:i1]
        used = np.zeros((j1 - j0 + 1, i1 - i0 + 1), bool)
        for dj, di in ((0, 0), (0, 1), (1, 0), (1, 1)):
            used[dj:dj + part.shape[0], di:di + part.shape[1]] |= part
        at = where[j0:j1 + 1, i0:i1 + 1][used]                # (its points, a row at a time: as swamp.ts makes them)
        assert (at >= 0).all()

        # its motion as few shapes as keep it within OFF px, each in whole numbers
        rank, shapes, turns = 0, np.zeros((0, 2 * len(at)), int), np.zeros((0, 1 + 2 * rig.HARMONICS))
        if keys:
            M = moves[:, at].transpose(0, 2, 1).reshape(len(keys), -1)          # (keys, all dx then all dy)
            T, slots = waves(keys)
            exact = T.T @ M
            u, s, v = np.linalg.svd(M, full_matrices=False)
            for rank in range(1, len(s) + 1):
                peak = np.abs(v[:rank]).max(1, keepdims=True)
                shapes = np.round(v[:rank] / peak * 127).astype(int)
                some = np.linalg.lstsq(shapes.T.astype(float), M.T, rcond=None)[0]      # (rank, keys)
                off = np.abs(T.T @ some.T @ shapes - exact).max()
                if off < OFF:
                    break
            assert off < OFF, "%s is %.2f px off" % (ob.name, off)
            worst = max(worst, off)
            turns = np.zeros((rank, 1 + 2 * rig.HARMONICS))
            turns[:, slots] = some
        x0, y0, x1, y1 = i0 * cell, j0 * cell, min(i1 * cell, right), min(j1 * cell, bottom)
        yy, xx = np.clip(np.arange(y0 - PAD, y1 + PAD), 0, H - 1), np.clip(np.arange(x0 - PAD, x1 + PAD), 0, W - 1)
        crops.append(pic[np.ix_(yy, xx)])
        parts.append(dict(name=ob.name, cell=cell, grid=[int(i0), int(j0), int(i1 - i0), int(j1 - j0)], end=[right, bottom],
                          cells=base64.b64encode(np.packbits(part.ravel()).tobytes()).decode(),
                          waves=[[float("%.4g" % t) for t in r] for r in turns],
                          shapes=base64.b64encode(shapes.astype(np.int8).tobytes()).decode(), points=len(at)))

(aw, ah), places = pack([c.shape[1::-1] for c in crops])
atlas = np.zeros((ah, aw, 4), np.float32)
for i, (p, c) in enumerate(zip(parts, crops)):
    x, y = places[i]
    atlas[y:y + c.shape[0], x:x + c.shape[1]] = c
    p["at"] = [x + PAD, y + PAD]
write("swamp-pieces.webp", atlas)

# ---------------------------------------------------------------- the rig
def move(at):
    return [at[0] + PAD_MOVE[0], at[1] + PAD_MOVE[1]]


calm = (move(rig.CALM[0]), *rig.CALM[1:])
rings = [(move(at), *more) if math.dist(at, rig.CALM[0]) < 20 else (at, *more) for at, *more in rig.RINGS]
assert sum(math.dist(r[0], rig.CALM[0]) < 20 for r in rig.RINGS) == 1, "the big lily pad's own ring"
settings = dict(
    picture=dict(width=W, height=H), fps=rig.FPS, frames=rig.LOOP, shore=SHORE, pad=pad,
    water=dict(horizon=rig.HORIZON_ROW, near=rig.NEAR_ROW, slant=rig.SLANT, farPower=rig.FAR_POWER, shade=rig.SHADE,
               glow=rig.GLOW, crest=rig.CREST, crestColour=rig.CREST_COLOUR[:3], calm=calm, ripples=rig.RIPPLES),
    rings=dict(each=rings, perLoop=rig.RINGS_PER_LOOP, width=rig.RING_WIDTH, strength=rig.RING_STRENGTH,
               colour=rig.RING_COLOUR[:3]),
    clouds=dict(sheet=[cw, ch], zero=zero, step=float("%.6g" % step), fade=rig.CLOUD_FADE, each=clouds),
    harmonics=rig.HARMONICS, pieces=dict(sheet=[aw, ah], points=sum(p.pop("points") for p in parts)))
lines = ["// Generated by art-source/background.py from the user's swamp_idle.blend: don't edit, run it again.",
         "// prettier-ignore", "export const RIG = {"]
lines += ["\t%s: %s," % (k, json.dumps(v)) for k, v in settings.items()]
lines += ["\tparts: ["] + ["\t\t%s," % json.dumps(p) for p in parts] + ["\t],", "};", ""]
open(RIG_TS, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("RIG", len(parts), "parts", settings["pieces"], os.path.getsize(RIG_TS) // 1024, "kB, at most %.3f px off" % worst)
print("PARTS", " ".join("%s:%d" % (p["name"], len(p["waves"])) for p in parts))
