"""The mascot (Mascot.svelte): the user's grumpy pufferfish ('blender stuff': IDLE/pufferfish_idle.blend and
IDLE/pufferfish_bubbles.blend; 2026-12-25: "add these 2 animations for the mascot the bubbles one needs to be triggered randomly";
and, later that day, pufferfish_hook.blend: "trigger this animation when you get a bonus", and pufferfish_splash.blend: "trigger this
animation when the bonus starts and the pufferfish comes back"; 2026-12-26 his three moods, pufferfish_shocked.blend, pufferfish_sad.blend and
pufferfish_mad.blend: "shocked when a wilds merges and sad when the losing streak and bonus below 50x but how about the mad") as one Spine 4.2
skeleton:

  static/assets/spines/mascot/mascot.json    in his picture's px, round the middle of his body, y up
    idle           8 s, over and over: he floats, flaps his fins, breathes, blinks and looks aside
    bubbles        8 s, once: he puffs himself up and blows, and a hiccup later. From the idle's first frame and back to it
    bubbles_rise   the bubbles he blows then, for a track of its own, begun together with `bubbles`. In the .blend, a loop, the last
                   two are still on their way up as it starts again; here they go on over the idle that follows, till they burst
    hook           4 s, once: a hook sinks in, he eyes it, bites (2.7 s) and is ripped off the top of the screen (2.8 to 3.1 s), and
                   isn't there any more. From the idle's first frame. The .blend's frames end not far over him; here the hook comes
                   from further up, its line goes on up and he on after it (FAR), for screens he is small on
    splash         3 s, once: he falls back in through the water's surface, the top of the screen, in a burst of foam (0.1 s), plunges,
                   floats back up and settles. Into the idle's first frame. Drawn for a surface SURFACE px over the middle of his body
    splash_far     to be added to `splash` on a track of its own, begun together with it, for another surface: as if it were 1000 px
                   further up. How much of it (its alpha) is how much further up it is, in thousands of px
    shocked, sad,  3.3 s, 4.2 s and 3.3 s, once: from the idle's first frame and back to it. He changes colour in them (below)
    mad
  static/assets/spines/mascot/mascot.atlas   his pictures, SCALE of the .blends' size, mipmapped (he is drawn smaller than they are)
  static/assets/spines/mascot/mascot.webp, mascot_moods.webp (the pictures only his moods have)

How the .blends were made: blender stuff/folders/pufferfish_<idle|bubbles|hook|splash|shocked|sad|mad>/README.md. The empty `pf_float` carries the parts, each a
picture on a grid that shape keys bend; the lids and the blowing mouth are sheets of pictures, one shown at a time; the bubbles are
cards that fly by themselves, the pictures after their first one their burst; so do the hook and its glint, and the fishing line is a
strip bent by shape keys like his parts, but not carried by him. The splash's foam is two cards that stay where they are, one behind him and
one in front, a picture for every frame; they are kept as their separate pieces, packed close together. 1 unit = 100 px of the picture.

His colours in the moods: the .blends mix each part's picture with a recoloured one, more and more of it as the value `Heat` goes up, not
everywhere at the same time. The recoloured ones are sums over the pictures' own colours (the moods' draw.py), so the game does them as it draws him
(src/game/mascotColours.ts): the bones `pale`, `dull` and `red` say how far shocked, sad and mad are on (100 times Heat, their x), and each
part's slot in its dark colour how it changes: red 1 = all of it, green 1 = a mouth (the lips), blue 1 = an eye's ring (not the white in it).
The rest (eyes, teeth, bubbles) stays as it is, and so do the whites of the eyes, which are painted on his body: they lie on it once more.

It becomes a skeleton as the premiums do (premiums-spine.py, which tells how): a part is a mesh of as few of Blender's points as
keep it within TOL px, bent by a few bones `<part>_<n>` on `float` that only change their size. The .blends are opened only, never
saved. It checks every CHECK_EVERY-th frame against where Blender itself puts the parts.

Run in Blender after the .blends change (~1 min), from apps/bubble-trouble:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python-exit-code 1 --python art-source/mascot-spine.py
"""
import json
import math
import os
import sys

import bpy
import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from spine_mesh import crop_of, quadtree_mesh, showing_cells, skyline_pack  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "static", "assets", "spines", "mascot")
STUFF = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff")
BLENDS = {"idle": "IDLE/pufferfish_idle.blend", "bubbles": "IDLE/pufferfish_bubbles.blend", "hook": "pufferfish_hook.blend",
          "splash": "pufferfish_splash.blend", "shocked": "pufferfish_shocked.blend", "sad": "pufferfish_sad.blend", "mad": "pufferfish_mad.blend"}
# what the parts and the bubbles only these have are called, and the bone of a mood's colour
OWN = {"hook": ("hooked_", "wake_"), "splash": ("splashed_", "spray_"), "shocked": ("shocked_", "gasp_"), "sad": ("sad_", "sigh_"), "mad": ("mad_", "huff_")}
MOODS = {"shocked": "pale", "sad": "dull", "mad": "red"}
TURNS = {"ff0000": ("far_fin", "body", "hooked_skin", "brow_L", "brow_R", "lid_L", "lid_R", "near_fin"), "00ff00": ("shocked_mouth", "sad_mouth", "mad_mouth"),
         "0000ff": ("ring_L", "ring_R")}
PPU = 100            # px per Blender unit
# px of the picture (1426 wide; on a screen he is some 300 to 900 px), at any frame:
TOL = 1.0            # how far a mesh's point may be off Blender's
MOVE_TOL = 0.3       # ... all of a part's moves together,
POINT_TOL = 0.6      # ... and those a point is weighted to
KEY_TOL = 0.2        # how far a key left out may move any point,
MOVE_KEY_TOL = 0.3   # ... and one of a part's many moves
WEIGHT = 0.02        # of each move's bone
SAME = 0.5           # px: how near each other the two animations' first frames are
SCALE = (2, 3)       # the atlas's pictures, of the .blends'
PASSING = 0.68       # ... and of that, the pictures only the hook's four seconds and the splash's three have (his eyes' many above all)
ALIKE = 0.4          # two pictures of a sheet are the same if no px of them, as stored, is further apart (a fast tremble, less than a px)
FOAM = 0.42          # the foam's pictures, of its sheets' (which are half the size it has)
PAGE_W, PAGE_MOST = 2048, 4096
QUALITY = 92
CHECK_EVERY = 8
SWIFT = {"hook": range(85, 200), "splash": range(8)}     # the frames that don't make the meshes finer: he is ripped away, or falls
EYE_IN = {"L": (303.16, 414.78, 103.34, 96.98, -79.77), "R": (581.37, 400.21, 131.54, 124.53, 168.98)}     # his eyes' inside (rig.py), y down
SURFACE = 1002       # px: how far over the middle of his body the .blend's water ends (its motion.py)
# the hook, on screens that show more of the water over him than the .blend does:
FAR = dict(comes=13, by=22, leaves=92, line=6000)       # from frame 1 to `comes` it is further up, `by` px times the frames left squared;
#                                                         from frame `leaves` on he goes on as fast as then; the line is `line` px longer


# ---------------------------------------------------------------- reading a .blend
class Blend:
    """What a .blend holds: his parts and the bubbles, and what they do at every frame"""

    def __init__(self, path):
        bpy.ops.wm.open_mainfile(filepath=path)
        scene = bpy.context.scene
        self.fps = scene.render.fps / scene.render.fps_base
        assert scene.frame_start == 1
        self.frames = np.arange(1, scene.frame_end + 1)
        self.float = bpy.data.objects["pf_float"]
        assert self.float.rotation_mode == "XYZ" and np.allclose(self.float.scale, 1)
        meshes = sorted((ob for ob in bpy.data.objects if ob.type == "MESH"), key=lambda ob: -ob.location.y)     # (back to front)
        name = lambda ob: ob.name.removeprefix("pf_")
        flies = lambda ob: name(ob).startswith("bubble_") or name(ob) in ("hook", "glint", "foam_back", "foam_front")
        self.order = [name(ob) for ob in meshes]
        self.bubbles = {name(ob): ob for ob in meshes if flies(ob)}         # (and the hook and its glint, and the foam)
        self.line = next((ob for ob in meshes if name(ob) == "line"), None)
        self.parts = {name(ob): ob for ob in meshes if not flies(ob) and ob != self.line}
        for ob in self.parts.values():
            assert ob.parent == self.float and np.allclose(ob.matrix_parent_inverse, np.eye(4)) and not ob.modifiers
            assert np.allclose(np.delete(np.array(ob.matrix_basis)[:3, 3], 1), 0) and np.allclose(np.array(ob.matrix_basis)[:3, :3], np.eye(3))
        for ob in self.bubbles.values():
            assert ob.parent is None and not ob.modifiers and len(ob.data.vertices) == 4
        self.carried = self.flight(self.float)
        self.rest = {n: points_of(ob.data.shape_keys.reference_key.data) for n, ob in self.parts.items()}
        self.moved = {n: self.bends(ob) for n, ob in self.parts.items()}
        self.flights = {n: self.flight(ob) for n, ob in self.bubbles.items()}
        self.corners = {n: points_of(ob.data.vertices) for n, ob in self.bubbles.items()}
        if self.line:
            assert self.line.parent is None and not self.line.animation_data and np.allclose(np.array(self.line.matrix_basis)[:3, :3], np.eye(3))
            self.line_rest = points_of(self.line.data.shape_keys.reference_key.data)
            self.line_points = self.line_rest + np.array([self.line.location[0], self.line.location[2]]) * PPU + self.bends(self.line)
            self.line_picture = [picture_of(self.line)]
        self.pictures, self.shown = {}, {}
        for n, ob in {**self.parts, **self.bubbles}.items():
            sheet, tree = picture_of(ob), ob.active_material.node_tree
            hidden = self.track(ob, "hide_render", 0, float(ob.hide_render)) > 0.5
            if "Heat" in tree.nodes:
                self.heat = self.track(tree, 'nodes["Heat"].outputs[0].default_value', 0, 0.0)
            if "Cell X" not in tree.nodes:
                self.pictures[n], self.shown[n] = [sheet], np.where(hidden, -1, 0)
                continue
            columns, rows = sheet_of(ob)
            h, w = sheet.shape[0] // rows, sheet.shape[1] // columns
            assert (h * rows, w * columns) == sheet.shape[:2], n
            across = self.track(tree, 'nodes["Cell X"].outputs[0].default_value', 0, 0.0) * columns
            down = -self.track(tree, 'nodes["Cell Y"].outputs[0].default_value', 0, 0.0) * rows
            assert max(np.abs(across - across.round()).max(), np.abs(down - down.round()).max()) < 1e-3
            self.pictures[n] = [sheet[r * h : (r + 1) * h, c * w : (c + 1) * w] for r in range(rows) for c in range(columns)]
            self.shown[n] = np.where(hidden, -1, (down.round() * columns + across.round()).astype(int))     # (-1: none)

    def drop(self, name):
        for table in (self.parts, self.rest, self.moved, self.pictures, self.shown, *self.checked.values()):
            table.pop(name)
        self.order.remove(name)

    def rename(self, old, new):
        """Gives a part or a bubble another name"""
        for table in (self.parts, self.rest, self.moved, self.bubbles, self.flights, self.corners, self.pictures, self.shown, *self.checked.values()):
            if old in table:
                table[new] = table.pop(old)
        self.order[self.order.index(old)] = new

    def track(self, idb, path, index, default):
        """A value at every frame, from its keys"""
        data = idb.animation_data
        if data and data.action:
            for layer in data.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for curve in bag.fcurves:
                            if bag.slot_handle == data.action_slot_handle and curve.data_path == path and curve.array_index == index:
                                return np.array([curve.evaluate(f) for f in self.frames])
        return np.full(len(self.frames), float(default))

    def flight(self, ob):
        """(x, y, turn, wide, tall) a frame, px, y up, degrees anticlockwise"""
        x, y = (self.track(ob, "location", i, ob.location[i]) * PPU for i in (0, 2))
        turn = -np.degrees(self.track(ob, "rotation_euler", 1, ob.rotation_euler[1]))
        wide, tall = (self.track(ob, "scale", i, ob.scale[i]) for i in (0, 2))
        return np.column_stack([x, y, turn, wide, tall])

    def bends(self, ob):
        """How far each point is off its place at every frame, px, y up: (frames, points, 2)"""
        keys = ob.data.shape_keys
        out, base = np.zeros((len(self.frames), len(ob.data.vertices), 2)), points_of(keys.reference_key.data)
        for key in keys.key_blocks:
            if key != keys.reference_key:
                assert key.relative_key == keys.reference_key and not key.mute and not key.vertex_group
                value = self.track(keys, 'key_blocks["%s"].value' % key.name, 0, key.value)
                out += value[:, None, None] * (points_of(key.data) - base)[None]
        return out

    def seen(self):
        """Where Blender itself has the points of the parts (and the line, and what flies) at some of the frames, played: {frame index:
        {part: points}}"""
        everything = {**self.parts, **self.bubbles, **({"line": self.line} if self.line else {})}
        for ob in everything.values():                                       # (what is hidden isn't played: show it all)
            data = ob.animation_data
            for layer in data.action.layers if data and data.action else ():
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for curve in [c for c in bag.fcurves if c.data_path.startswith("hide")]:
                            bag.fcurves.remove(curve)
            ob.hide_viewport = ob.hide_render = False
        out = {}
        for i in range(0, len(self.frames), CHECK_EVERY):
            bpy.context.scene.frame_set(int(self.frames[i]))
            graph, out[i] = bpy.context.evaluated_depsgraph_get(), {}
            for name, ob in everything.items():
                ev = ob.evaluated_get(graph)
                mesh = ev.to_mesh()
                co = np.empty(len(mesh.vertices) * 3)
                mesh.vertices.foreach_get("co", co)
                ev.to_mesh_clear()
                world = np.array(ev.matrix_world)
                out[i][name] = (co.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3])[:, [0, 2]] * PPU
        return out


def points_of(data):
    """The points of a mesh or a shape key, px, y up"""
    co = np.empty(len(data) * 3)
    data.foreach_get("co", co)
    return co.reshape(-1, 3)[:, [0, 2]] * PPU


def picture_of(ob):
    """An object's picture (float RGBA, row 0 = top), not the recoloured one or the map of a mood"""
    images = [n.image for n in ob.active_material.node_tree.nodes if n.type == "TEX_IMAGE"]
    (image,) = [i for i in images if "_red" not in i.name and not i.name.startswith("flush")]
    width, height = image.size
    pixels = np.empty(width * height * 4, np.float32)
    image.pixels.foreach_get(pixels)
    return pixels.reshape(height, width, 4)[::-1].copy()


def sheet_of(ob):
    """How many columns and rows its sheet has (its uvs cover the first cell)"""
    uv = np.empty(len(ob.data.loops) * 2)
    ob.data.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    return round(1 / uv[:, 0].max()), round(1 / (1 - uv[:, 1].min()))


def carry(points, poses):
    """The points (frames, n, 2) where the float (poses: a frame each) has them"""
    turn = np.radians(poses[:, 2])[:, None]
    x, y = points[..., 0], points[..., 1]
    return np.stack([poses[:, :1] + np.cos(turn) * x - np.sin(turn) * y, poses[:, 1:2] + np.sin(turn) * x + np.cos(turn) * y], -1)


# ---------------------------------------------------------------- pictures
def smaller(pixels, passing=False):
    """A picture at SCALE (its edges with their own opacity), or `passing`, at PASSING of that; its sides are whole numbers of px there"""
    up, down = SCALE
    height, width = pixels.shape[:2]
    assert height % down == width % down == 0
    if passing:
        up *= PASSING
    return resized(pixels, round(width * up / down), round(height * up / down))


def resized(pixels, across, tall):
    height, width = pixels.shape[:2]
    pre = pixels.astype(np.float32).copy()
    pre[..., :3] *= pre[..., 3:]
    buf = oiio.ImageBuf(oiio.ImageSpec(width, height, 4, oiio.FLOAT))
    buf.set_pixels(oiio.ROI(0, width, 0, height, 0, 1, 0, 4), np.ascontiguousarray(pre))
    out = oiio.ImageBufAlgo.resize(buf, filtername="blackman-harris", roi=oiio.ROI(0, across, 0, tall, 0, 1, 0, 4))
    assert not out.has_error, out.geterror()
    pre = np.clip(out.get_pixels(oiio.FLOAT), 0, 1).reshape(tall, across, 4)
    return np.dstack([np.clip(pre[..., :3] / np.maximum(pre[..., 3:], 1e-6), 0, 1), pre[..., 3]])


def in_pieces(pixels):
    """A picture as its separate pieces, packed: the picture that holds them, and for each where it is in the first (x, y, w, h) and in
    that one (x, y)"""
    tile, (height, width) = 4, pixels.shape[:2]
    seen = pixels[..., 3] > 2 / 255
    left = {(j // tile, i // tile) for j, i in zip(*np.nonzero(seen))}
    boxes = []
    while left:
        stack = [left.pop()]
        piece = list(stack)
        while stack:
            j, i = stack.pop()
            near = {(j + dj, i + di) for dj in (-1, 0, 1) for di in (-1, 0, 1)} & left
            left -= near
            stack += near
            piece += near
        rows, columns = np.array(piece).T
        x, y = columns.min() * tile, rows.min() * tile
        ys, xs = np.nonzero(seen[y : (rows.max() + 1) * tile, x : (columns.max() + 1) * tile])
        boxes.append([max(0, x + xs.min() - 1), max(0, y + ys.min() - 1), min(width, x + xs.max() + 2), min(height, y + ys.max() + 2)])
    k = 0
    while k < len(boxes):                                                   # (two whose boxes meet are one)
        a = boxes[k]
        other = next((b for b in boxes[k + 1 :] if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]), None)
        if other is None:
            k += 1
            continue
        boxes.remove(other)
        boxes[k] = [min(a[0], other[0]), min(a[1], other[1]), max(a[2], other[2]), max(a[3], other[3])]
        k = 0
    items = sorted(((n, pixels[y0:y1, x0:x1]) for n, (x0, y0, x1, y1) in enumerate(boxes)), key=lambda item: (-item[1].shape[0], item[0]))
    widest = max(im.shape[1] for _, im in items)
    tries = [skyline_pack(items, w) for w in range(widest + 4, 2 * width, 8)]
    placed, _ = min(tries, key=lambda p: max(x + w for x, _, w, _ in p[0].values()) * max(y + h for _, y, _, h in p[0].values()))
    held = np.zeros((max(y + h for _, y, _, h in placed.values()), max(x + w for x, _, w, _ in placed.values()), 4), pixels.dtype)
    for n, im in items:
        x, y, w, h = placed[n]
        held[y : y + h, x : x + w] = im
    return held, [(*map(int, boxes[n][:2]), w, h, x, y) for n, (x, y, w, h) in sorted(placed.items())]


regions = {}


def region(name, pixels):
    """Puts a picture on the page; one that is there already is shared"""
    for other, there in regions.items():
        if there.shape == pixels.shape and np.array_equal(there, pixels):
            return other
    assert name not in regions, name
    regions[name] = pixels
    return name


def write_webp(path, pixels):
    height, width = pixels.shape[:2]
    spec = oiio.ImageSpec(width, height, 4, oiio.UINT8)
    spec.attribute("oiio:UnassociatedAlpha", 1)
    spec.attribute("compression", "webp:%d" % QUALITY)
    out = oiio.ImageOutput.create(path)
    assert out.open(path, spec), out.geterror()
    out.write_image(np.ascontiguousarray(pixels))
    out.close()


# ---------------------------------------------------------------- keys
def keep(times, values, tolerance):
    """The fewest of the frames such that straight lines between them stay within tolerance of all the others"""
    kept, stack = {0, len(times) - 1}, [(0, len(times) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        along = ((times[a + 1 : b] - times[a]) / (times[b] - times[a]))[:, None]
        off = np.abs(values[a + 1 : b] - (values[a] + (values[b] - values[a]) * along)).max(1)
        if off.max() > tolerance:
            middle = a + 1 + int(np.argmax(off))
            kept.add(middle)
            stack += [(a, middle), (middle, b)]
    return sorted(kept)


def at(time, **more):
    return ({"time": round(float(time), 4)} if time > 0 else {}) | more


def timeline(times, values, tolerance, names, digits=4):
    return [at(times[i], **{name: round(float(v), digits) or 0 for name, v in zip(names, values[i])}) for i in keep(times, values, tolerance)]


def changes(times, names):
    """An attachment timeline: the picture shown at each frame (None: none), where it changes"""
    return [at(times[i], name=n) for i, n in enumerate(names) if i == 0 or n != names[i - 1]]


# ---------------------------------------------------------------- a part's moves (premiums-spine.py's)
def moves_of(moved):
    """moved: (frames, points, 2). The fewest moves that put the points within MOVE_TOL: how far each is out at every frame,
    across and up (frames, moves, 2), within +-0.5, and how far each takes each point (moves, points, 2), 0 for those the point
    does without."""
    shares, reaches = [], []
    moved = np.round(moved, 6)                                              # (numbers next to nothing stop the svd from getting there)
    for axis in (0, 1):
        u, s, v = np.linalg.svd(moved[..., axis], full_matrices=False)
        count = next(c for c in range(len(s) + 1) if np.abs((u[:, :c] * s[:c]) @ v[:c] - moved[..., axis]).max() <= MOVE_TOL)
        shares.append(u[:, :count])
        reaches.append(v[:count] * s[:count, None])
    count = max(len(r) for r in reaches)
    share, reach = np.zeros((len(moved), count, 2)), np.zeros((count, moved.shape[1], 2))
    for axis in (0, 1):
        share[:, : len(reaches[axis]), axis], reach[: len(reaches[axis]), :, axis] = shares[axis], reaches[axis]
    for p in range(moved.shape[1]):                                         # (the moves that take it furthest first)
        off, on = moved[:, p].copy(), np.zeros(count, bool)
        for k in np.argsort(-(reach[:, p] ** 2).sum(1)):
            if np.abs(off).max() <= POINT_TOL:
                break
            off -= share[:, k] * reach[k, p]
            on[k] = True
        reach[~on, p] = 0
    size = np.maximum(2 * np.abs(share).max(0), 1e-9)
    return share / size, reach * size[:, None]


# ================================================================ the fish
runs = {}
for animation, file in BLENDS.items():
    blend = Blend(os.path.join(STUFF, file))
    blend.checked = blend.seen()
    if animation == "idle":                                                 # (its mouth, the lips as painted, is another picture)
        blend.rename("mouth", "lip")
    runs[animation] = blend
idle, blows, hooked, splashed, *moods = runs.values()
FPS, LOOP = idle.fps, len(idle.frames)
assert all(run.fps == FPS for run in runs.values()) and len(blows.frames) == LOOP and not idle.bubbles and list(blows.bubbles)


def same(a, part, b, other):
    """Whether a part of one is another's: the same points and pictures (the moods' body and rings: but for what a raised brow would uncover)"""
    if part not in a.parts or other not in b.parts:
        return False
    alike = a.rest[part].shape == b.rest[other].shape and np.allclose(a.rest[part], b.rest[other], atol=1e-3)
    off = 0.003 if part in ("body", "ring_L", "ring_R") else 0
    return alike and len(a.pictures[part]) == len(b.pictures[other]) and all(
        p.shape == q.shape and np.mean((p != q).any(-1)) <= off for p, q in zip(a.pictures[part], b.pictures[other]))


order = list(blows.parts)
order.insert(order.index("mouth"), "lip")
both = [p for p in order if p in idle.parts and p in blows.parts]
assert set(order) - set(both) == {"lip", "mouth"}
for part in both:
    assert same(idle, part, blows, part), "%s is another picture in the two" % part
    assert idle.shown[part][0] == blows.shown[part][0], part
for run in moods:                                                           # (the eyes a mood doesn't open)
    for part in [p for p in run.parts if (run.shown[p] < 0).all()]:
        run.drop(part)
for part in ("body", "ring_L", "ring_R"):                                   # (without that for all: it is behind his brows in the others)
    for run in runs.values():
        if run not in moods:
            assert same(run, part, moods[0], part) and all(np.array_equal(moods[0].pictures[part], run.pictures[part]) for run in moods), part
            run.pictures[part] = moods[0].pictures[part]
for run in moods:                                                           # (his eyes' whites on his body, once more)
    points, (picture,) = run.rest["body"] + [640.0, 1103.0 - 566.0], run.pictures["body"]
    (left, low), (right, high) = points.min(0), points.max(0)
    x = left + (np.arange(picture.shape[1]) + 0.5) * (right - left) / picture.shape[1]
    y = 1103 - high + (np.arange(picture.shape[0]) + 0.5) * (high - low) / picture.shape[0]
    white = np.clip((0.45 - np.ptp(picture[..., :3], -1)) / 0.2, 0, 1)      # (and the dark line round it, but not the lid)
    for side, (u, v, a, b, tilt) in EYE_IN.items():
        c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        dx, dy = x[None] - u, y[:, None] - v
        inside = -4 + (np.hypot((dx * c - dy * s) / a, (dx * s + dy * c) / b) - 1) * (a + b) / 2
        reach = max(a, b) + 6
        at_x, at_y = np.unique(np.round(points[:, 0], 2)), np.unique(np.round(points[:, 1], 2))
        x0, x1 = at_x[at_x < u - reach][-1], at_x[at_x > u + reach][0]
        y0, y1 = at_y[at_y < 1103 - v - reach][-1], at_y[at_y > 1103 - v + reach][0]
        own = (np.round(points[:, 0], 2) >= x0) & (np.round(points[:, 0], 2) <= x1) & (np.round(points[:, 1], 2) >= y0) & (np.round(points[:, 1], 2) <= y1)
        piece = picture.copy()
        piece[..., 3] *= white * np.clip(0.5 - inside, 0, 1)
        # (the px of the picture between those points, cut where they are: the points' box in it, in px, may end inside one)
        fit = lambda v, low, size, n: (v - low) * n / size
        cut = [fit(x0, left, right - left, picture.shape[1]), fit(x1, left, right - left, picture.shape[1]),
               fit(high, y1, high - low, picture.shape[0]), fit(high, y0, high - low, picture.shape[0])]
        name = "white_" + side
        run.parts[name], run.rest[name], run.moved[name], run.shown[name] = None, run.rest["body"][own], run.moved["body"][:, own], np.zeros(len(run.frames), int)
        run.pictures[name], run.cut = [piece], {**getattr(run, "cut", {}), name: cut}
        run.order.insert(run.order.index("body") + 1, name)
for run, (own, air) in ((run, OWN[a]) for a, run in runs.items() if a in OWN):
    for part in list(run.parts):                                            # (one with a picture of its own is one more part)
        if not part.startswith("white_") and not same(run, part, idle, part) and not same(run, part, blows, part):
            known = run is not hooked and same(run, part, hooked, "hooked_" + part)
            run.rename(part, ("hooked_" if known else own) + part)
    for bubble in [b for b in run.bubbles if b.startswith("bubble_")]:
        run.rename(bubble, bubble.replace("bubble_", air))
    after = 0
    for part in [p for p in run.order if p in run.parts]:                   # (those in their places)
        if part not in order:
            order.insert(after, part)
        after = order.index(part) + 1
    assert [p for p in order if p in run.parts] == [p for p in run.order if p in run.parts]
once = {a: run for a, run in runs.items() if a in OWN}
only = tuple(own for own, _ in OWN.values())
airs = tuple(air for _, air in OWN.values())
for own, run in ((OWN[a][0], runs[a]) for a in MOODS):                      # (the pictures of a mood's eyes and mouth that are as good as the same)
    for part in [p for p in run.parts if p.startswith(own) and len(run.pictures[p]) > 1]:
        first, kept = {}, []
        for c in dict.fromkeys(run.shown[part][run.shown[part] >= 0].tolist()):
            picture = run.pictures[part][c]
            across, tall = (round(size * SCALE[0] / SCALE[1] * PASSING) for size in picture.shape[1::-1])
            small = resized(picture, across, tall)
            small[..., :3] *= small[..., 3:]
            first[c] = next((other for other, there in reversed(kept) if np.abs(there - small).max() <= ALIKE), c)
            if first[c] == c:
                kept.append((c, small))
        print("MASCOT %s: %d pictures of %d" % (part, len(kept), len(first)))
        run.shown[part] = np.array([first.get(int(c), -1) for c in run.shown[part]])

ORIGIN = np.array([640.0, 1103.0 - 566.0])                                  # the middle of his body (the .blends' rig.py BODY), the picture's px, y up
for blend in runs.values():
    blend.carried[:, :2] -= ORIGIN
    for flight in blend.flights.values():
        flight[:, :2] -= ORIGIN
    for points in blend.checked.values():
        for part in points:
            points[part] = points[part] - ORIGIN
hooked.line_points -= ORIGIN

# the hook from further up, and he and it further on (FAR), and where Blender has them moved as much
index = np.arange(len(hooked.frames))
comes, leaves = np.maximum(FAR["comes"] - 1 - index, 0) ** 2 * FAR["by"], FAR["leaves"] - 1
speed = hooked.carried[leaves, 1] - hooked.carried[leaves - 1, 1]
on_from = lambda y: np.where(index > leaves, y[leaves] + speed * (index - leaves) - y, 0)
fish_on, hook_on = on_from(hooked.carried[:, 1]), on_from(hooked.flights["hook"][:, 1]) + comes
hooked.carried[:, 1] += fish_on
hooked.flights["hook"][:, 1] += hook_on
hooked.line_points[..., 1] += hook_on[:, None]
for i, points in hooked.checked.items():
    for part in points:
        points[part] = points[part] + [0, fish_on[i] if part in hooked.parts else hook_on[i] if part in ("hook", "line") else 0]

pose = lambda run, i: {p: carry(run.moved[p][[i]] + run.rest[p], run.carried[[i]]) for p in run.parts}
gap = max(np.abs(pose(idle, i)[p] - pose(run, i)[p]).max() for run, i in ((blows, 0), (hooked, 0), (splashed, -1), *((run, i) for run in moods for i in (0, -1))) for p in both if p in run.parts)
assert gap < SAME, "they don't start (or end) in the same pose: %.2f px" % gap

# the splash with the surface 1000 px further up: he starts as much further up, and is where he was by the time he has plunged to his
# place; the foam is at the surface, and a bubble where he was when it came
fall = splashed.carried[:, 1] / splashed.carried[SWIFT["splash"].stop // 2 - 1, 1]
fall = np.where(np.minimum.accumulate(fall) > 0, np.maximum(fall, 0) ** 1.25, 0)
further = {card: 1.0 if card.startswith("foam") else float(fall[np.argmax(splashed.shown[card] >= 0)]) for card in splashed.flights}

# ------------------------------------------------ the parts' meshes, the same in all
up, down = SCALE
split = lambda values, has: dict(zip([a for a, run in runs.items() if run in has], np.split(values, np.cumsum([len(run.frames) for run in has])[:-1])))
parts = {}
for part in order:
    has = [run for run in runs.values() if part in run.parts]
    rest, pictures = has[0].rest[part], has[0].pictures[part]
    used = sorted({c for run in has for c in run.shown[part]} - {-1})
    gx, gy = np.unique(np.round(rest[:, 0], 2)), np.unique(np.round(rest[:, 1], 2))[::-1]
    assert len(gx) * len(gy) == len(rest), "%s isn't a grid" % part
    grid = np.empty((len(gy), len(gx)), int)
    grid[np.searchsorted(-gy, -np.round(rest[:, 1], 2)), np.searchsorted(gx, np.round(rest[:, 0], 2))] = np.arange(len(rest))
    opacity = np.max([pictures[c][..., 3] for c in used], 0)
    opacity = opacity * (opacity > 0.5 / 255)
    height, width = opacity.shape
    left, right, top, bottom = has[0].cut[part] if part.startswith("white_") else (0, width, 0, height)     # (the points' box in the picture)
    X, Y = left + (gx - gx[0]) * (right - left) / (gx[-1] - gx[0]), top + (gy[0] - gy) * (bottom - top) / (gy[0] - gy[-1])
    # the piece of the picture that shows and a margin, a whole number of px once it is smaller (clear px added where it ends)
    ys, xs = np.nonzero(opacity)
    margin = 2 * down
    x0, y0 = ((v - margin) // down * down for v in (xs.min(), ys.min()))
    x1, y1 = (-(-(v + 1 + margin) // down) * down for v in (xs.max(), ys.max()))
    around = [(max(0, -y0), max(0, y1 - height)), (max(0, -x0), max(0, x1 - width)), (0, 0)]
    # (those of the hook, the splash and the moods alone smaller, but the ones he goes over into them and into his idle with)
    seams = {run.shown[part][i] for run in has if run in once.values() and run is not hooked for i in ((-1,) if run is splashed else (0, -1))}
    passes = lambda c: part.startswith("white_") or (part.startswith(only) and c not in seams)
    crop = lambda c: smaller(np.pad(pictures[c][max(0, y0) : y1, max(0, x0) : x1], around), passes(c))
    small = {part + ("_%02d" % c if len(pictures) > 1 else ""): crop(c) for c in used}
    box = crop_of(opacity, X, Y, margin)
    # (only the frames it is seen in, and not the SWIFT ones: too fast to see a point a few px off)
    sees = lambda a, run: (run.shown[part] >= 0) & ~np.isin(np.arange(len(run.frames)), SWIFT.get(a, []))
    frames = np.concatenate([run.moved[part][sees(a, run)] for a, run in runs.items() if part in run.parts]) + rest
    places, triangles, worst, _ = quadtree_mesh(frames[::2][:, grid], box, showing_cells(opacity, X, Y, box, 2 * margin), TOL)
    kept = np.array([grid[j, i] for j, i in places])
    share, reach = moves_of(np.concatenate([run.moved[part][:, kept] for run in has]))
    parts[part] = dict(
        kept=kept, triangles=triangles, worst=worst, small=small, names={c: part + ("_%02d" % c if len(pictures) > 1 else "") for c in used},
        uvs=[round(float(c), 5) for j, i in places for c in ((X[i] - x0) / (x1 - x0), (Y[j] - y0) / (y1 - y0))],
        size=(int(x1 - x0) * up // down, int(y1 - y0) * up // down), rest=rest[kept], reach=reach, furthest=np.abs(reach).max((1, 2)),
        share=split(share, has), bones=["%s_%d" % (part, k + 1) for k in range(len(reach))], on=1)

# the fishing line: as few of Blender's rows of points down it as keep it within TOL px, only their two ends, and one more far up
(rest, points), (picture,) = (hooked.line_rest, hooked.line_points), hooked.line_picture
across, along = np.unique(np.round(rest[:, 0], 2)), np.unique(np.round(rest[:, 1], 2))[::-1]
assert len(across) * len(along) == len(rest)
ends = np.array([[np.flatnonzero(np.isclose(rest[:, 0], x, atol=0.02) & np.isclose(rest[:, 1], y, atol=0.02))[0] for x in across[[0, -1]]] for y in along])
rows = keep(np.arange(len(along), dtype=float), points[:, ends].transpose(1, 0, 2, 3).reshape(len(along), -1), TOL)
strip = points[:, ends[rows]]                                               # (frames, rows, 2, 2)
strip = np.concatenate([strip, strip[:, -1:] + [0, FAR["line"]]], 1).reshape(len(points), -1, 2)
share, reach = moves_of(strip - strip[0])
height, width = picture.shape[:2]
picture = np.pad(picture, [(0, -height % down), (0, -width % down), (0, 0)])
parts["line"] = dict(
    kept=ends[rows].ravel(), triangles=[2 * r + c for r in range(len(rows)) for c in (0, 1, 2, 1, 3, 2)], small={"line": smaller(picture)}, names={0: "line"},
    uvs=[round(float(c), 5) for _ in range(len(rows) + 1) for x in (0, width) for c in (x / picture.shape[1], height / 2 / picture.shape[0])],
    size=(picture.shape[1] * up // down, picture.shape[0] * up // down), rest=strip[0], reach=reach, furthest=np.abs(reach).max((1, 2)),
    share={"hook": share}, bones=["line_%d" % (k + 1) for k in range(len(reach))], on=0)
hooked.shown["line"] = np.zeros(len(points), int)

# ------------------------------------------------ the bubbles he blows, each from when he blows it till it has burst, also past the loop's end
rising = {}
for bubble, flight in blows.flights.items():
    on = blows.shown[bubble] >= 0
    births = [i for i in range(LOOP) if on[i] and not on[i - 1]]
    assert len(births) == 1, "%s comes more than once" % bubble
    lasts = next(n for n in range(1, LOOP) if not on[(births[0] + n) % LOOP])
    frames = np.arange(births[0], births[0] + lasts)
    assert np.allclose(flight[:, 2], 0)
    rising[bubble] = dict(times=frames / FPS, flight=flight[frames % LOOP], cells=blows.shown[bubble][frames % LOOP], ends=(births[0] + lasts) / FPS)

# ------------------------------------------------ the skeleton: bones, slots, pictures
bones = [{"name": "root"}, {"name": "float", "parent": "root", "x": round(idle.carried[0, 0], 3), "y": round(idle.carried[0, 1], 3), "rotation": round(idle.carried[0, 2], 4)}]
bones += [{"name": b, "parent": bones[d["on"]]["name"]} for d in parts.values() for b in d["bones"]]
index = {b["name"]: i for i, b in enumerate(bones)}
bones += [{"name": b, "parent": "root"} for b in rising]
# (the hook's things begin where they are in its first frame, so they are there while he goes over into it)
starts = {b: np.round(f[max(0, int(np.argmax(run.shown[b] >= 0))), :3], 3) for run in once.values() for b, f in run.flights.items()}
bones += [{"name": b, "parent": "root", "x": float(x), "y": float(y), "rotation": float(turn)} for b, (x, y, turn) in starts.items()]
bones += [{"name": b, "parent": "root"} for b in MOODS.values()]
behind = [b for run in once.values() for b in run.order[: run.order.index(next(p for p in run.order if p in run.parts))]]
in_front = [b for run in once.values() for b in run.order if b in run.flights and b not in behind]
for run in once.values():
    cards = [b for b in run.order if b in in_front]
    assert not cards or not {p for p in run.order[run.order.index(cards[0]) :] if p in run.parts}, "something flies between his parts"
slots = [{"name": b, "bone": b} for b in behind]
turns = {part: how for how, those in TURNS.items() for part in those}
assert set(turns) <= set(parts), set(turns) - set(parts)
slots += [{"name": p, "bone": "root", **({"dark": turns[p]} if p in turns else {}), **({"attachment": d["names"][idle.shown[p][0]]} if p in idle.parts and idle.shown[p][0] >= 0 else {})} for p, d in parts.items()]
slots += [{"name": b, "bone": b} for b in [*in_front, *rising]]
skin, written = {}, {}
for part, d in parts.items():
    vertices, written[part] = [], []
    for p, place in enumerate(d["rest"]):
        on = [k for k in range(len(d["bones"])) if d["reach"][k, p].any()]
        left_over = round(1 - WEIGHT * len(on), 4)
        far = np.round(d["reach"][on, p] / WEIGHT, 1)
        here = np.round((place - WEIGHT * far.sum(0)) / left_over, 2)
        vertices += [len(on) + 1, d["on"], *(float(v) for v in here), left_over]
        for k, (x, y) in zip(on, far):
            vertices += [index[d["bones"][k]], float(x), float(y), WEIGHT]
        written[part].append((here, left_over, on, far))
    vertices = [int(v) if v == int(v) else v for v in vertices]
    size, whole, skin[part] = {"width": d["size"][0], "height": d["size"][1]}, None, {}
    for name, small in d["small"].items():
        assert small.shape[1::-1] == d["size"] or part.startswith((*only, "white_"))
        path = {} if region(name, small) == name else {"path": region(name, small)}
        if whole is None:
            whole = name
            skin[part][name] = {"type": "mesh", **path, "uvs": d["uvs"], "triangles": d["triangles"], "vertices": vertices, **size}
        else:
            skin[part][name] = {"type": "linkedmesh", **path, "parent": whole, **size}
for run in (blows, *once.values()):
    for card in run.flights:
        skin[card], corners = {}, run.corners[card]
        middle = np.round((corners.min(0) + corners.max(0)) / 2, 2)
        for cell in sorted({*run.shown[card]} - {-1}):
            picture = run.pictures[card][cell]
            height, width = picture.shape[:2]
            name = "%s_%d" % (card, cell)
            if card.startswith("foam"):
                small = resized(picture, round(width * FOAM), round(height * FOAM))
                held, pieces = in_pieces(small)
                px = np.ptp(corners, 0) / small.shape[1::-1]
                quads = np.array([[(x + i * w, y + j * h, u + i * w, v + j * h) for j in (0, 1) for i in (0, 1)] for x, y, w, h, u, v in pieces], float).reshape(-1, 4)
                points = np.column_stack([corners[:, 0].min() + quads[:, 0] * px[0], corners[:, 1].max() - quads[:, 1] * px[1]])
                there = region(name, held)
                skin[card][name] = {"type": "mesh", **({} if there == name else {"path": there}), "uvs": np.round(quads[:, 2:] / held.shape[1::-1], 5).ravel().tolist(),
                                    "triangles": [4 * n + c for n in range(len(pieces)) for c in (0, 1, 2, 1, 3, 2)], "vertices": np.round(points, 1).ravel().tolist(),
                                    "width": held.shape[1], "height": held.shape[0]}
                continue
            assert np.allclose(np.ptp(corners, 0), (width, height), atol=0.1), card
            more = [-size % down for size in (height, width)]               # (clear px on both sides, the picture still in the middle)
            more = [m + down * (m % 2) for m in more]
            picture = np.pad(picture, [(more[0] // 2,) * 2, (more[1] // 2,) * 2, (0, 0)])
            there = region(name, smaller(picture, card.startswith(airs)))
            skin[card][name] = {**({} if there == name else {"path": there}), **{n: float(v) for n, v in zip("xy", middle) if v}, "width": picture.shape[1], "height": picture.shape[0]}

# ------------------------------------------------ the animations
rest_pose = np.array([bones[1]["x"], bones[1]["y"], bones[1]["rotation"]])
reaches = max(np.hypot(*(run.moved[p] + run.rest[p]).reshape(-1, 2).T).max() for run in runs.values() for p in run.parts)
animations = {}
for animation, run in runs.items():
    # (`bubbles`, the splash and the moods end on the idle's first frame, which follows them, and the idle on its own; the hook on its last)
    loops = run is not hooked
    times = np.arange(len(run.frames) + loops) / FPS
    carried = (np.vstack([run.carried, idle.carried[:1]]) if loops else run.carried)[:, :3] - rest_pose
    bone_keys = {"float": {"rotate": timeline(times, carried[:, 2:], math.degrees(KEY_TOL / reaches), ["value"]),
                           "translate": timeline(times, carried[:, :2], KEY_TOL, ["x", "y"], 3)}}
    slot_keys = {}
    for part, d in parts.items():
        if animation not in d["share"]:
            slot_keys[part] = {"attachment": [{"name": None}]}
            continue
        share = d["share"][animation]
        share = np.concatenate([share, d["share"].get("idle", share[-1:] if run in once.values() else share)[:1]]) if loops else share
        for k, (bone, furthest) in enumerate(zip(d["bones"], d["furthest"])):
            if np.abs(share[:, k]).max() * furthest > MOVE_KEY_TOL / 2:
                bone_keys[bone] = {"scale": timeline(times, 1 + share[:, k], MOVE_KEY_TOL / furthest, ["x", "y"], 4)}
        if len(d["names"]) > 1 or part not in both or (run.shown[part] < 0).any():
            slot_keys[part] = {"attachment": changes(times[: len(run.frames)], [d["names"].get(c) for c in run.shown[part]])}
    for other in once.values():
        if other is not run:
            slot_keys |= {card: {"attachment": [{"name": None}]} for card in other.flights}
    for card, flight in run.flights.items() if run in once.values() else ():
        seen = np.flatnonzero(run.shown[card] >= 0)
        when = slice(seen[0], seen[-1] + 1)
        slot_keys[card] = {"attachment": changes(times, ["%s_%d" % (card, c) if c >= 0 else None for c in run.shown[card]])}
        half = np.abs(run.corners[card]).max()
        bone_keys[card] = {"translate": timeline(times[when], flight[when, :2] - starts[card][:2], KEY_TOL, ["x", "y"], 3)}
        if np.ptp(flight[when, 2]) > 0:
            bone_keys[card]["rotate"] = timeline(times[when], flight[when, 2:3] - starts[card][2], math.degrees(KEY_TOL / half), ["value"])
        if not np.allclose(flight[when, 3:], 1):
            bone_keys[card]["scale"] = timeline(times[when], flight[when, 3:], KEY_TOL / half, ["x", "y"], 4)
    if animation in MOODS:
        assert run.heat[0] == run.heat[-1] == 0
        bone_keys[MOODS[animation]] = {"translatex": timeline(times, 100 * np.append(run.heat, 0)[:, None], 1, ["value"], 1)}
    animations[animation] = {"slots": slot_keys, "bones": bone_keys}
bone_keys, slot_keys = {}, {}
for bubble, d in rising.items():
    slot_keys[bubble] = {"attachment": ([{"name": None}] if d["times"][0] > 0 else []) + changes(d["times"], ["%s_%d" % (bubble, c) for c in d["cells"]]) + [at(d["ends"], name=None)]}
    half = blows.pictures[bubble][0].shape[0] / 2
    bone_keys[bubble] = {"translate": timeline(d["times"], d["flight"][:, :2], KEY_TOL, ["x", "y"], 3),
                         "scale": timeline(d["times"], d["flight"][:, 3:], KEY_TOL / half, ["x", "y"], 4)}
animations["bubbles_rise"] = {"slots": slot_keys, "bones": bone_keys}
times = np.arange(len(splashed.frames)) / FPS
animations["splash_far"] = {"bones": {"float": {"translatey": timeline(times, 1000 * fall[:, None], KEY_TOL, ["value"], 2)},
                                      **{card: {"translatey": [{"value": round(1000 * f, 2)}]} for card, f in further.items() if f > 0}}}

# (how far he reaches from the origin as he idles, blows and has his moods, and the bubbles he blows)
fish = np.concatenate([carry(run.moved[p][:, parts[p]["kept"]] + parts[p]["rest"], run.carried).reshape(-1, 2) for run in (idle, blows, *moods) for p in run.parts])
air = np.concatenate([d["flight"][:, :2] + s * d["flight"][:, 3:] * blows.pictures[b][0].shape[0] / 2 for b, d in rising.items() for s in (-1, 1)])
low, high = np.minimum(fish.min(0), air.min(0)), np.maximum(fish.max(0), air.max(0))
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "mascot.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump({
        "skeleton": {"spine": "4.2.40", "x": round(low[0]), "y": round(low[1]), "width": round(high[0] - low[0]), "height": round(high[1] - low[1]), "fps": FPS},
        "bones": bones, "slots": slots, "skins": [{"name": "default", "attachments": skin}], "animations": animations}, f, separators=(",", ":"))

# ------------------------------------------------ against Blender's own
worst = {}
for animation, run in runs.items():
    keys = animations[animation]["bones"]

    def value(bone, kind, time, names, default):
        """A bone's timeline at a time, as Spine reads it (straight lines)"""
        line = keys.get(bone, {}).get(kind)
        return np.array([np.interp(time, [k.get("time", 0) for k in line], [k[n] for k in line]) for n in names]) if line else np.array(default, float)

    for i, points in run.checked.items():
        pose = (rest_pose + np.concatenate([value("float", "translate", i / FPS, "xy", (0, 0)), value("float", "rotate", i / FPS, ["value"], [0])]))[None]
        for part, there in points.items():
            if part in run.flights:
                if run in once.values() and run.shown[part][i] >= 0:
                    turned = np.concatenate([value(part, "translate", i / FPS, "xy", (0, 0)), value(part, "rotate", i / FPS, ["value"], [0])]) + starts[part]
                    here = carry((run.corners[part] * value(part, "scale", i / FPS, "xy", (1, 1)))[None], turned[None])[0]
                    worst[animation] = max(worst.get(animation, 0), np.hypot(*(here - there).T).max())
                continue
            if run.shown[part][i] < 0:
                continue
            d = parts[part]
            sizes = np.array([value(b, "scale", i / FPS, "xy", (1, 1)) for b in d["bones"]]).reshape(-1, 2)
            local = np.array([here * w + WEIGHT * (far * sizes[on]).sum(0) for here, w, on, far in written[part]])
            ours = carry(local[None], pose)[0] if d["on"] else local[: len(d["kept"])]
            worst[animation] = max(worst.get(animation, 0), np.hypot(*(ours - there[d["kept"]]).T).max())
assert max(worst.values()) < 2, worst

# ------------------------------------------------ the pages: his moods' own pictures on the second
moody = tuple(name for a in MOODS for name in OWN[a]) + ("white_",)
pages = {"mascot.webp": [n for n in regions if not n.startswith(moody)], "mascot_moods.webp": [n for n in regions if n.startswith(moody)]}
blocks, tall = [], []
for file, names in pages.items():
    orders = [sorted(names, key=key) for key in (
        lambda n: (-regions[n].shape[0], n), lambda n: (-regions[n].shape[1], n), lambda n: (-regions[n].shape[0] * regions[n].shape[1], n))]
    placed, height = min((skyline_pack([(n, regions[n]) for n in o], PAGE_W) for o in orders), key=lambda p: p[1])
    print("MASCOT %s: %d high" % (file, height))
    assert height <= PAGE_MOST, "the pictures don't fit the page: %d" % height
    tall.append(-(-height // 4) * 4)
    page = np.zeros((tall[-1], PAGE_W, 4), np.uint8)
    for picture, (x, y, w, h) in placed.items():
        page[y : y + h, x : x + w] = np.clip(np.round(regions[picture] * 255), 0, 255)
    write_webp(os.path.join(OUT, file), page)
    blocks.append("%s\n\tsize: %d, %d\n\tfilter: MipMapLinearLinear, Linear\n" % (file, PAGE_W, tall[-1])
                  + "".join("%s\n\tbounds: %d, %d, %d, %d\n" % ((picture,) + placed[picture]) for picture in sorted(placed)))
with open(os.path.join(OUT, "mascot.atlas"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(blocks))

print("MASCOT %d bones, %d points, %d weights, %s px off Blender's (%.2f between their first frames), pages %d x %s, %d pictures" % (
    len(bones), sum(len(d["kept"]) for d in parts.values()), sum(len(o[2]) + 1 for w in written.values() for o in w),
    ", ".join("%s %.2f" % w for w in worst.items()), gap, PAGE_W, " and ".join(map(str, tall)), len(regions)))
print("MASCOT parts (bones, points): " + ", ".join("%s %d %d" % (p, len(d["bones"]), len(d["kept"])) for p, d in parts.items()))
print("MASCOT keys " + ", ".join("%s %d" % (a, sum(len(k) for t in v.values() for s in t.values() for k in s.values())) for a, v in animations.items()))
print("MASCOT foam: %.1f pieces a picture; splash_far %s" % (np.mean([len(a["uvs"]) / 8 for card in ("foam_back", "foam_front") for a in skin[card].values()]),
                                                             " ".join("%d:%.2f" % (i + 1, f) for i, f in enumerate(fall[:20]))))
print("MASCOT bubbles (s): " + ", ".join("%.2f-%.2f" % (d["times"][0], d["ends"]) for d in rising.values()))
print("MASCOT reach (x, y up): the fish %s to %s, the bubbles %s to %s" % tuple(np.round(v).astype(int).tolist() for v in (fish.min(0), fish.max(0), air.min(0), air.max(0))))
print("MASCOT " + ", ".join("%s %.0f KB" % (file, os.path.getsize(os.path.join(OUT, file)) / 1024) for file in sorted(os.listdir(OUT))))
