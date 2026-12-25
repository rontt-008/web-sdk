"""Bubble Trouble's two moving backgrounds, both the user's own scenes in 'blender stuff' (IDLE/<name>.blend, their scripts and
layers in folders/<name>):
  underwater_idle    the sea floor: the start screen and the base game (the user, 2026-12-24: "add this background")
  sunken_ship_idle   inside the sunken ship: every bonus (the user, 2026-12-25: "this background is for the bonuses")
The game draws their loops live (src/game/liveScene.ts, LiveScene.svelte), as the .blends do. This takes everything from the
.blend that is open (its packed pictures, the meshes of its cut pieces and their shape keys), and the settings of its water,
rays, light and bubbles from the scripts/rig.py and layers/layout.json it was built from. It writes, <files> being
underwater or ship:

  static/assets/background.webp      the painting without its moving parts (the ship's: ship.webp)
  static/assets/<files>-pieces.webp  the cut pieces (wreck or ropes and moss, corals, seaweed, tubes, rocks) and the bubbles, packed
  static/assets/<files>-maps.webp    where the picture may move: red the sun's rays, green the far corals (x FLEX px), blue the
                                     light on the sand or the floor; half size
  static/assets/<files>-rays.webp    what the sun's rays add to the water, as (byte - zero) x step; half size
  static/assets/ship-water.webp      the ship's: the sea seen through its holes and portholes, running on past their edges
  static/assets/ship-holes.webp      and where it shows (white)
  static/assets/ship-net.webp        and what the net of light adds to its floor
  src/game/<files>Rig.ts             the settings, which ray each place lies on (a coarse grid), each piece's grid of cells and
                                     place in the packed picture, and its motion: a few shapes a piece (whole numbers
                                     -127 .. 127), each with its waves

Only reads the user's files. After a .blend changes, run it again, from apps/bubble-trouble (that .blend first):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup \
      "<Downloads>/blender stuff/IDLE/sunken_ship_idle.blend" --python art-source/background.py
"""
import base64, json, math, os, sys

import bpy
import numpy as np
import OpenImageIO as oiio

NAME = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
SHIP = NAME == "sunken_ship_idle"
FILES = {"underwater_idle": "underwater", "sunken_ship_idle": "ship"}[NAME]
SRC = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff", "folders", NAME)
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(APP, "static", "assets")
RIG_TS = os.path.join(APP, "src", "game", FILES + "Rig.ts")

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(SRC, "scripts"))
import rig  # noqa: E402  (no Blender in it: settings only)

PX = 0.01                 # build_scene.py's: one picture px in the scene
OFF = 0.2                 # the furthest a point may be from the .blend's motion at any frame, px
PAD = 2                   # px kept round every packed piece (read by the linear sampling at its edges)
MAX_SIDE = 2048
RAY_GRID = (44, 30) if SHIP else (40, 30)      # px between the places whose ray is written down
COMPRESSION = {"": "webp:97", "pieces": "webp:92", "maps": "lossless", "rays": "webp:98", "water": "webp:95", "holes": "lossless",
               "net": "lossless"}


def picture(name):
    """A packed picture as stored, row 0 = top."""
    im = bpy.data.images[name]
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[::-1]


def write(what, a):
    """One of the scene's pictures ("" = the painting)."""
    name = "%s-%s.webp" % (FILES, what) if what else "ship.webp" if SHIP else "background.webp"
    a = np.ascontiguousarray(np.round(np.clip(a, 0, 1) * 255), np.uint8)
    spec = oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], oiio.UINT8)
    spec.attribute("compression", COMPRESSION[what])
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
    assert best, "the pieces don't fit %d px" % MAX_SIDE
    return best


def points_of(ob):
    """A mesh's points in the picture's px, y down."""
    a = np.empty(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get("co", a)
    a = a.reshape(-1, 3).astype(float) / PX
    return a[:, 0] + W / 2, H / 2 - a[:, 1]


layout = json.load(open(os.path.join(SRC, "layers", "layout.json")))
W, H = bpy.data.images["plate.png"].size
assert [W, H] == layout["size"] == list(rig.SIZE)
write("", picture("plate.png")[..., :3])

# ---------------------------------------------------------------- where the picture moves, and the rays
maps = picture("maps.exr")
flex = math.ceil(maps[..., 2].max())
write("maps", np.dstack([maps[..., 0], maps[..., 2] / flex, maps[..., 3]]))

half_h, half_w = maps.shape[:2]
rays = picture("rays.exr")[..., :3]
rays = rays[:min(len(rays), np.nonzero(maps[..., 0].any(1))[0].max() + 3)]         # (none are used further down)
step = (rays.max((0, 1)) - rays.min((0, 1))) / 252        # (nothing added = a whole number: exactly nothing)
zero = np.ceil(-rays.min((0, 1)) / step)
write("rays", (np.round(rays / step) + zero) / 255)

# what else moves in the ship: the sea behind its holes, and the net of light on its floor
if SHIP:
    water, net = picture("water.png"), picture("net.png")[..., :3]
    sea_to = np.nonzero(water[..., 3].any(1))[0].max() + 25                           # (px: as far down as the ripples may reach)
    net_from = np.nonzero(net.any((1, 2)))[0].min() - 25
    write("water", water[:sea_to, :, :3])
    write("holes", np.repeat(water[:sea_to, :, 3:], 3, 2))
    write("net", net[net_from:])

# which ray a place lies on (its x at the surface, px), at the corners of a coarse grid; it is as good as straight between
gx, gy = (np.minimum(np.arange(-(-side // cell) + 1) * cell, side) for side, cell in zip((W, H), RAY_GRID))


def read(a, x, y):
    """The map at picture px, straight on past its rim."""
    fx, fy = x * half_w / W - 0.5, y * half_h / H - 0.5
    i, j = np.clip(np.floor(fx).astype(int), 0, half_w - 2), np.clip(np.floor(fy).astype(int), 0, half_h - 2)
    tx, ty = fx - i, fy - j
    return (a[j, i] * (1 - tx) + a[j, i + 1] * tx) * (1 - ty) + (a[j + 1, i] * (1 - tx) + a[j + 1, i + 1] * tx) * ty


which = maps[..., 1].astype(float) * 1000
ray_at = np.round(read(which, *np.meshgrid(gx, gy)), 1)
px, py = np.meshgrid((np.arange(half_w) + 0.5) * W / half_w, (np.arange(half_h) + 0.5) * H / half_h)
ci, cj = (px // RAY_GRID[0]).astype(int), (py // RAY_GRID[1]).astype(int)
tx, ty = px / RAY_GRID[0] - ci, py / RAY_GRID[1] - cj
straight = (ray_at[cj, ci] * (1 - tx) + ray_at[cj, ci + 1] * tx) * (1 - ty) + (ray_at[cj + 1, ci] * (1 - tx) + ray_at[cj + 1, ci + 1] * tx) * ty
print("RAY GRID %.2f px off at most" % np.abs(straight - which)[maps[..., 0] > 0].max())

# ---------------------------------------------------------------- the pieces
TURN = np.arange(rig.LOOP) / rig.LOOP


def waves(keys):
    """Each shape key's value at every frame, as its driver has it, and where it goes in a piece's row of waves."""
    rows, slots = [], []
    for k in keys:
        if k == "middle":
            rows.append(np.ones(rig.LOOP)); slots.append(0)
        else:
            fn, n = k.split()
            rows.append(getattr(np, fn)(2 * np.pi * int(n) * TURN)); slots.append(2 * int(n) - (fn == "cos"))
    return np.array(rows).reshape(len(rows), rig.LOOP), slots


pieces, crops, worst = [], [], 0.0
names = [o for o in bpy.data.objects if o.type == "MESH" and len(o.data.vertices) > 4 or o.name in layout["order"]]
for ob in sorted(names, key=lambda o: o.location.z):
    me = ob.data
    n = len(me.vertices)
    pic = picture(ob.name + ".png")
    ox, oy, w, h = layout["at"][ob.name]
    assert pic.shape[:2] == (h, w), ob.name
    blocks = me.shape_keys.key_blocks if me.shape_keys else []

    def points(data):
        a = np.empty(n * 3, np.float32)
        data.foreach_get("co", a)
        return a.reshape(-1, 3)[:, :2].astype(float) / PX

    rest = points(blocks[0].data if blocks else me.vertices)
    keys = [k.name for k in blocks[1:]]
    moves = np.array([points(k.data) - rest for k in blocks[1:]]).reshape(len(keys), n, 2) * [1, -1]    # (y down)
    x, y = np.round(rest[:, 0] + W / 2).astype(int) - ox, np.round(H / 2 - rest[:, 1]).astype(int) - oy

    # its grid (build_scene.py's grid): points every `cell` px, the last ones on the piece's edge
    cell = int(np.bincount(np.diff(np.unique(x))).argmax())
    col, row = -(-x // cell), -(-y // cell)
    assert (np.minimum(col * cell, w) == x).all() and (np.minimum(row * cell, h) == y).all(), ob.name
    where = np.full((row.max() + 1, col.max() + 1), -1)
    where[row, col] = np.arange(n)
    on = np.zeros((row.max(), col.max()), bool)
    for f in me.polygons:
        on[min(row[v] for v in f.vertices), min(col[v] for v in f.vertices)] = True
    assert on.sum() == len(me.polygons), ob.name
    at = where[where >= 0]                                    # (its points, a row at a time: as liveScene.ts makes them)
    assert len(at) == n

    # its motion as few shapes as keep it within OFF px, each in whole numbers
    rank, shapes, turns = 0, np.zeros((0, 2 * n), int), np.zeros((0, 1 + 2 * rig.HARMONICS))
    if keys:
        M = moves[:, at].transpose(0, 2, 1).reshape(len(keys), -1)              # (keys, all dx then all dy)
        T, slots = waves(keys)
        exact = T.T @ M
        u, s, v = np.linalg.svd(M, full_matrices=False)
        for rank in range(1, len(s) + 1):
            peak = np.abs(v[:rank]).max(1, keepdims=True)
            shapes = np.round(v[:rank] / peak * 127).astype(int)
            some = np.linalg.lstsq(shapes.T.astype(float), M.T, rcond=None)[0]          # (rank, keys)
            off = np.abs(T.T @ some.T @ shapes - exact).max()
            if off < OFF:
                break
        assert off < OFF, "%s is %.2f px off" % (ob.name, off)
        worst = max(worst, off)
        turns = np.zeros((rank, 1 + 2 * rig.HARMONICS))
        turns[:, slots] = some
    crops.append(np.pad(pic, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="edge"))
    pieces.append(dict(name=ob.name, cell=cell, box=[ox, oy, w, h], grid=[on.shape[1], on.shape[0]],
                       cells=base64.b64encode(np.packbits(on.ravel()).tobytes()).decode(),
                       waves=[[float("%.4g" % t) for t in r] for r in turns],
                       shapes=base64.b64encode(shapes.astype(np.int8).tobytes()).decode(), points=n))
assert [p["name"] for p in pieces] == layout["order"]

# ---------------------------------------------------------------- the bubbles
# the painted ones rise in their columns (the ship's left ones and faint ones look like others), and the ship has a few more:
# (looks like, x, radius, from row, to row, times a loop, how far up it is at first)
rising = []
for i, (bx, by, size) in enumerate(layout["bubbles"]):
    low, top = rig.COLUMNS["left" if bx < W / 2 else "right"] if getattr(rig, "BUBBLES_RISE", True) else (by, by)
    times = (rig.BIG_TIMES if size > rig.BIG else rig.SMALL_TIMES) if low != top else 0
    rising.append((getattr(rig, "LIKE", {}).get(i, i), bx, size, low, top, times, (low - by) / (low - top) if times else 0))
bubbles, pictures = [], []                                    # (some are the same picture: packed once)
for i, (like, bx, size, low, top, times, start) in enumerate(rising + getattr(rig, "MORE", [])):
    x0, y0, w, h = layout["at"]["bubble_%02d" % like]
    cx, cy, radius = layout["bubbles"][like]
    k = size / radius if SHIP else 1
    # its box where it starts from (at the bottom of its column), how far it rises, how often a loop, how far up it is at first
    # (what is painted, to the px: the sea floor's have the rows they are painted at)
    box = [bx + (x0 - cx) * k, low + (y0 - cy) * k, w * k, h * k]
    x, y = points_of(bpy.data.objects["bubble_%02d" % i])
    there = np.array([x.min(), y.min() + (0 if SHIP else low - cy), np.ptp(x), np.ptp(y)])
    assert np.abs(there - box).max() < 0.01, (i, there, box)
    pic = picture("bubble_%02d.png" % like)
    same = next((j for j, p in enumerate(pictures) if p.shape == pic.shape and (p == pic).all()), len(pictures))
    if same == len(pictures):
        pictures.append(pic)
    bubbles.append(dict(picture=same, box=[float("%.3f" % v) for v in box], rise=low - top, times=times, start=float("%.5f" % start),
                        sway=float("%.3f" % (0.37 * i % 1)), wobble=float("%.3f" % (min(rig.WOBBLE, 1.2 * size + 1.5) if SHIP else rig.WOBBLE))))
crops += [np.pad(p, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="edge") for p in pictures]

(aw, ah), places = pack([c.shape[1::-1] for c in crops])
atlas = np.zeros((ah, aw, 4), np.float32)
for i, c in enumerate(crops):
    x, y = places[i]
    atlas[y:y + c.shape[0], x:x + c.shape[1]] = c
at = [[places[i][0] + PAD, places[i][1] + PAD] for i in range(len(crops))]
for p, a in zip(pieces, at):
    p["at"] = a
for b in bubbles:
    i = b.pop("picture")
    b["at"] = at[len(pieces) + i] + list(pictures[i].shape[1::-1])
write("pieces", atlas)

# ---------------------------------------------------------------- the rig
def whole(v):
    return int(v) if v == int(v) else float("%.6g" % v)


water_light = dict(far=rig.SURFACE_FAR, slant=rig.SLANT, farPower=rig.FAR_POWER, shade=rig.SHADE, glow=rig.GLOW, net=rig.NET, ripples=rig.SURFACE)
if SHIP:
    lights = dict(surface=water_light, portholes=dict(ripples=rig.PORT), waterHeight=int(sea_to), netFrom=int(net_from),
                  floor=dict(far=rig.FLOOR_FAR, near=rig.FLOOR_NEAR, slant=rig.FLOOR_SLANT, farPower=rig.FAR_POWER, drift=rig.FLOOR_DRIFT,
                             glow=rig.FLOOR_GLOW, ripples=rig.FLOOR))
else:
    lights = dict(surface=dict(water_light, fade=rig.SURFACE_FADE),
                  sand=dict(far=rig.SAND_FAR, near=rig.SAND_NEAR, slant=rig.SAND_SLANT, farPower=rig.FAR_POWER, shade=rig.SAND_SHADE,
                            glow=rig.SAND_GLOW, ripples=rig.SAND))
settings = dict(
    picture=dict(width=W, height=H), fps=rig.FPS, frames=rig.LOOP,
    current=dict(waves=rig.CURRENT, lag=rig.LAG), **lights,
    rays=dict(origin=rig.RAYS_FROM, **({} if SHIP else dict(start=rig.RAYS_START)), swing=rig.RAY_SWING, lag=rig.RAY_LAG,
              light=rig.RAY_LIGHT, beams=rig.BEAMS, beamLight=rig.BEAM_LIGHT, beamColour=rig.BEAM_COLOUR,
              height=whole(rays.shape[0] * H / half_h), zero=[int(z) for z in zero], step=[float("%.6g" % s) for s in step]),
    rayGrid=dict(cell=RAY_GRID, at=[float(v) for v in ray_at.ravel()]),
    flex=flex, harmonics=rig.HARMONICS, sheet=[aw, ah], points=sum(p.pop("points") for p in pieces))
lines = ["// Generated by art-source/background.py from the user's %s.blend: don't edit, run it again." % NAME,
         "// prettier-ignore", "export const RIG = {"]
lines += ["\t%s: %s," % (k, json.dumps(v)) for k, v in settings.items()]
for k, each in (("bubbles", bubbles), ("pieces", pieces)):
    lines += ["\t%s: [" % k] + ["\t\t%s," % json.dumps(p) for p in each] + ["\t],"]
lines += ["};", ""]
open(RIG_TS, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("RIG", len(pieces), "pieces", settings["points"], "points", len(bubbles), "bubbles,", os.path.getsize(RIG_TS) // 1024,
      "kB, at most %.3f px off" % worst)
print("PIECES", " ".join("%s:%d" % (p["name"], len(p["waves"])) for p in pieces))
