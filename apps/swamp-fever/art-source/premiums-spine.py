"""The four premium symbols' animations (SymbolSpine.svelte): the user's heron, lotus, fireflies and cattails ('blender
stuff': swamp_<name>_land.blend, swamp_<name>_hit.blend, IDLE/swamp_<name>_idle.blend; 2026-12-22: "add the 4 premium
symbols with their hit, land, idle animations"), as one Spine 4.2 skeleton each:

  static/assets/spines/premiums/<H1..H4>.json    its `land`, `idle` and `hit`; at rest it is the still (symbols.py's),
                                                 in the middle of its 256 px cell
    land   drops in as the letters do (hits the board at IMPACT), its soft parts swinging after it
    idle   a 4 s loop from the still
    hit    (a win) crouches, jumps up at you to 1.3 x its size and lands back in its place, with a gold light behind it
           and sparks. It stays.
  static/assets/spines/premiums/premiums.atlas   every picture of all four on one page. No mipmaps, as the stills have
  static/assets/spines/premiums/premiums.webp    none: they look the same as each other

and the bonus's fly's ('blender stuff': swamp_fly_land.blend, IDLE/swamp_fly_idle.blend; 2026-12-22: "these are the fly
animation only drop these in a bonus"), in the same way on a page of its own: static/assets/spines/fly/F.json, fly.atlas,
fly.webp, with a `land` and an `idle` (it wins nothing, so it has no hit). And the golden fly's (swamp_gold_fly_land.blend,
IDLE/swamp_gold_fly_idle.blend; 2026-12-23: "add this golden fly to the game that is rare"): static/assets/spines/gold-fly/.

Each .blend is a cut-out rig (how it was made: blender stuff/folders/swamp_<name>_<animation>/README.md): the armature
`Rig` bending a fine grid mesh for each part of the symbol, drawn 4 x bigger than its 256 px; `aura_...`, the gold light
behind each part (the hit's only); and `fx ...`, flat cards that fly about (glow, pollen, drops, fluff, sparks, rings
on the water). 1 unit = 100 px of the symbol; a material's `Fade` is its opacity. A symbol's three .blends have the
same rig (checked).

How it becomes a skeleton (the .blends are opened only, never saved):
- Bones: Spine's `root` in the middle of the cell, then the armature's, its own `root` renamed `foot`. They rest upright
  (checked), so Blender's move, turn and size of a bone are Spine's.
- A part one bone moves is a plain picture; one that bends is a weighted mesh (Blender's weights), of as few of
  Blender's points as keep it within TOL px of Blender's, at every frame (spine_mesh.py).
- The flying cards share a few bones and slots, `fx_<n>`, one for each that flies at once in an animation, at its depth
  among the parts. What can't be seen (a light that is out, a card before and after its flight) has no picture in its
  slot, so it costs nothing.
- The golden fly's gleam, a band of light its material runs over the parts from tail to head (its outlines stay dark), is a
  slot over each part, `gleam_<part>`: the light alone, a picture for each place of the band (GLEAM_STEP apart).
- Keys: every Blender frame, thinned to those a straight line can't do without (KEY_TOL).

Run in Blender after the .blends change (~20 s), from apps/swamp-fever:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python-exit-code 1 --python art-source/premiums-spine.py
  ... -- gold-fly        only that page (premiums, fly, gold-fly)
  ... -- <check.json>    also writes where Blender has every point and how opaque every slot is, every few frames, to
                         compare with Spine's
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
from spine_mesh import crop_of, quadtree_mesh, showing_cells, skyline_pack  # noqa: E402

SPINES = os.path.join(os.path.dirname(HERE), "static", "assets", "spines")
BLENDER_STUFF = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff")
# what goes on one page (its folder, and its files' name): its symbols (symbols.py's), their animations, and how wide the
# page is, px
SETS = {
    "premiums": ({"H1": "bird", "H2": "lotus", "H3": "fireflies", "H4": "cattails"}, ("land", "idle", "hit"), 2048),
    "fly": ({"F": "fly"}, ("land", "idle"), 512),
    "gold-fly": ({"G": "gold_fly"}, ("land", "idle"), 1024),
}
CELL = 256           # px: the still, the cell (constants' SYMBOL_SIZE)
PPU = 100            # px per Blender unit
IMPACT = 0.1         # s into the land it first hits the board: constants' LAND_IMPACT_MS
TOL = 0.2            # px a mesh's point may be off Blender's, at any frame (the auras, a soft light: AURA_TOL)
AURA_TOL = 1.0
KEY_TOL = 0.04       # px a key left out may move any point
ALPHA_TOL = 0.5 / 255
STILL = 0.02         # px: this near its place it is at rest
UNSEEN = 1 / 255     # an opacity under this isn't drawn
PAGE_MOST = 1024     # px: as tall as the page may get
QUALITY = 95         # as symbols.py's
CHECK_EVERY = 3
GLEAM_STEP = 3 / 22  # x 100 px: how far the golden fly's gleam goes in a frame of its idle
GLEAM_SHRINK = 4     # its pictures: a soft light, at the symbol's 256 px
# how many times smaller than in Blender the pictures are in the atlas: the parts then 2 x their 256 px, so their cut
# edges stay crisp; the soft lights less
SHRINK = {"part": 2, "halo": 4, "aura": 2, "fx": {"glint": 1, "ring": 1}, "fx_other": 2}

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []


# ---------------------------------------------------------------- reading a .blend
def picture_of(ob):
    """An object's picture: its name, its pixels (float RGBA, row 0 = top)"""
    image = next(n.image for n in ob.active_material.node_tree.nodes if n.type == "TEX_IMAGE")
    width, height = image.size
    pixels = np.empty(width * height * 4, np.float32)
    image.pixels.foreach_get(pixels)
    return os.path.splitext(os.path.basename(image.filepath))[0], pixels.reshape(height, width, 4)[::-1].copy()


def fade_of(ob):
    return ob.active_material.node_tree.nodes["Fade"].outputs[0]


def gleam_of(ob):
    """The light that runs over a part, if its material has one: the node that says how far it has come, and light(how far
    each pixel is along the body, the pixels) -> how much of each is its colour; its colour"""
    nodes = ob.active_material.node_tree.nodes
    if "Gleam" not in nodes:
        return None
    from_ = lambda socket: socket.links[0].from_node
    ramps = [n for n in nodes if n.type == "MAP_RANGE"]
    bands = []                                                              # (its middle, its half width, how bright)
    for n in (n for n in ramps if n.interpolation_type == "SMOOTHERSTEP"):
        off = from_(from_(n.inputs["Value"]).inputs[0])
        assert off.operation == "SUBTRACT" and from_(from_(off.inputs[0]).inputs[1]) == nodes["Gleam"]
        assert n.inputs["From Min"].default_value == 0 and n.inputs["To Max"].default_value == 0
        bands.append((off.inputs[1].default_value, n.inputs["From Max"].default_value, n.inputs["To Min"].default_value))
    (shiny,) = [n for n in ramps if n.interpolation_type == "SMOOTHSTEP"]
    dark, bright = (shiny.inputs[k].default_value for k in ("From Min", "From Max"))
    (lit,) = [n for n in nodes if n.type == "MIX" and n.inputs["Factor"].links and from_(n.inputs["Factor"]).type == "MATH"]

    def light(along, pixels):
        t = np.clip((pixels[..., 0] - dark) / (bright - dark), 0, 1)
        most = 0
        for middle, half, high in bands:
            u = np.clip(np.abs(along - middle) / half, 0, 1)
            most = np.maximum(most, high * (1 - u ** 3 * (u * (u * 6 - 15) + 10)))
        return most * t * t * (3 - 2 * t)

    return nodes["Gleam"].outputs[0], light, tuple(lit.inputs[7].default_value)[:3]


def flat(matrix):
    """A 4 x 4 matrix's part in the picture's plane (Blender's x and z; y goes into the picture)"""
    m = np.array(matrix)
    assert np.abs(m[[0, 0, 2, 2], [1, 1, 1, 1]]).max() < 1e-5
    return m[np.ix_([0, 2, 3], [0, 2, 3])]


def to_cell(points):
    """Blender's x and z (the picture's bottom left corner is its origin) to px from the middle of the cell, y up"""
    return points * PPU - CELL / 2


class Blend:
    """What an open .blend holds: its bones, parts and cards, and what they do at every frame"""

    def __init__(self, path):
        bpy.ops.wm.open_mainfile(filepath=path)
        self.scene = scene = bpy.context.scene
        self.fps = scene.render.fps / scene.render.fps_base
        self.frames = range(scene.frame_start, scene.frame_end + 1)
        (self.rig,) = [ob for ob in bpy.data.objects if ob.type == "ARMATURE"]
        assert np.allclose(self.rig.matrix_world, np.eye(4)) and not any(b.constraints for b in self.rig.pose.bones)
        self.bones = []

        def visit(bone):
            self.bones.append(bone.name)
            for child in bone.children:
                visit(child)

        (top,) = [bone for bone in self.rig.data.bones if bone.parent is None]
        visit(top)
        assert top.name == "root"
        self.parent = {b: (lambda p: p and p.name)(self.rig.data.bones[b].parent) for b in self.bones}
        self.head = {}
        for b in self.bones:
            bone = self.rig.data.bones[b]
            assert bone.use_deform and bone.inherit_scale == "FULL" and bone.use_inherit_rotation
            axes = np.array(bone.matrix_local.to_3x3())                     # (upright: x right, y up, z to the viewer)
            assert np.allclose(axes, [[1, 0, 0], [0, 0, -1], [0, 1, 0]], atol=1e-5), "%s doesn't rest upright" % b
            self.head[b] = to_cell(np.array([bone.head_local.x, bone.head_local.z]))
        meshes = sorted((ob for ob in bpy.data.objects if ob.type == "MESH"), key=lambda ob: -ob.location.y)
        self.cards = [ob for ob in meshes if ob.name.startswith("fx ")]
        self.parts = [ob for ob in meshes if ob not in self.cards]           # (back to front)
        for ob in self.parts:
            (mod,) = ob.modifiers
            assert mod.type == "ARMATURE" and mod.object == self.rig and mod.use_vertex_groups
            assert not (mod.use_bone_envelopes or mod.use_deform_preserve_volume or mod.vertex_group)
        for ob in self.cards:
            assert not ob.modifiers and ob.parent is None and len(ob.data.vertices) == 4 and ob.rotation_mode == "XYZ"
            corners = sorted((round(v.co.x, 4), round(v.co.z, 4)) for v in ob.data.vertices)
            assert corners == [(-0.5, -0.5), (-0.5, 0.5), (0.5, -0.5), (0.5, 0.5)], ob.name
        for ob in meshes:
            assert ob.active_material.node_tree.nodes["Coverage"].outputs[0].default_value == 0

    def rest(self, ob):
        """Where a part's points rest, px from the cell's middle"""
        co = np.empty(len(ob.data.vertices) * 3)
        ob.data.vertices.foreach_get("co", co)
        return to_cell(co.reshape(-1, 3)[:, [0, 2]])

    def weights(self, ob):
        """How much each bone moves each point: {bone: weights}"""
        names = {g.index: g.name for g in ob.vertex_groups}
        out = {name: np.zeros(len(ob.data.vertices)) for name in names.values()}
        for v in ob.data.vertices:
            for g in v.groups:
                out[names[g.group]][v.index] = g.weight
        total = sum(out.values())
        assert np.allclose(total, 1, atol=2e-3), ob.name
        return {b: w / total for b, w in out.items() if w.max() > 0}

    def evaluated(self, ob):
        """Where Blender itself has a part's points now"""
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = ev.to_mesh()
        co = np.empty(len(mesh.vertices) * 3)
        mesh.vertices.foreach_get("co", co)
        ev.to_mesh_clear()
        world = np.array(ob.matrix_world)
        return to_cell((co.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3])[:, [0, 2]])

    def read(self, check):
        """Goes through the frames: poses {bone: (x, y, turn, wide, tall) a frame}, moves {bone: 3 x 3 a frame} (how it
        moves what rests on it, px from the cell's middle), fades {part or card: opacity a frame}, flights {card: (x,
        y, turn, wide, tall) a frame}, seen {frame index: {part: its points}} (Blender's own, if check)"""
        obs = self.parts + self.cards
        self.poses = {b: [] for b in self.bones}
        self.moves = {b: [] for b in self.bones}
        self.fades = {ob.name: [] for ob in obs}
        self.flights = {ob.name: [] for ob in self.cards}
        self.seen = {}
        gleams = [g for g in map(gleam_of, self.parts) if g]
        self.gleam = [] if gleams else None                                 # (how far the gleam has come a frame)
        to = np.array([[PPU, 0, -CELL / 2], [0, PPU, -CELL / 2], [0, 0, 1]])
        back = np.linalg.inv(to)
        rest = {b: np.linalg.inv(np.array(self.rig.data.bones[b].matrix_local)) for b in self.bones}
        for i, frame in enumerate(self.frames):
            self.scene.frame_set(frame)
            for b in self.bones:
                bone = self.rig.pose.bones[b]
                (x, y, z), (rx, ry, rz), (wide, tall, _) = bone.location, bone.rotation_euler, bone.scale
                assert abs(z) + abs(rx) + abs(ry) < 1e-6 and bone.rotation_mode == "XYZ"
                self.poses[b].append((x * PPU, y * PPU, math.degrees(rz), wide, tall))
                self.moves[b].append(to @ flat(np.array(bone.matrix) @ rest[b]) @ back)
            for ob in obs:
                self.fades[ob.name].append(min(1.0, max(0.0, fade_of(ob).default_value)))
            if gleams:
                (at_,) = {g[0].default_value for g in gleams}
                self.gleam.append(at_)
            for ob in self.cards:
                x, y = to_cell(np.array([ob.location.x, ob.location.z]))
                turn = -math.degrees(ob.rotation_euler.y)
                self.flights[ob.name].append((x, y, turn, ob.scale.x, ob.scale.z))
            if check and (i % CHECK_EVERY == 0 or i == len(self.frames) - 1):
                self.seen[i] = {ob.name: self.evaluated(ob) for ob in self.parts}
        for table in (self.poses, self.moves, self.fades, self.flights):
            for name in table:
                table[name] = np.array(table[name])


def bent(points, weights, moves):
    """Where the points are at every frame, moved by the bones' moves as Blender and Spine do: (frames, points, 2)"""
    out = 0
    one = np.column_stack([points, np.ones(len(points))])
    for b, w in weights.items():
        out = out + np.einsum("fij,pj->fpi", moves[b][:, :2], one) * w[None, :, None]
    return out


# ---------------------------------------------------------------- pictures
def smaller(pixels, times):
    """A picture averaged down (its edges with their own opacity)"""
    if times == 1:
        return pixels
    height, width = pixels.shape[:2]
    pre = np.zeros((math.ceil(height / times) * times, math.ceil(width / times) * times, 4))
    pre[:height, :width] = pixels
    pre[..., :3] *= pre[..., 3:]
    pre = pre.reshape(pre.shape[0] // times, times, pre.shape[1] // times, times, 4).mean((1, 3))
    return np.dstack([pre[..., :3] / np.maximum(pre[..., 3:], 1e-6), pre[..., 3]])


regions = {}


def region(name, pixels):
    """Puts a picture on the set's page; one that is there already (the cards', mostly the same for all four) is shared"""
    for other, there in regions.items():
        if there.shape == pixels.shape and np.array_equal(there, pixels):
            return other
    assert name not in regions
    regions[name] = pixels
    return name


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
    return [
        at(times[i], **{name: round(float(v), digits) or 0 for name, v in zip(names, values[i])})
        for i in keep(times, values, tolerance)
    ]


def bone_timelines(times, poses, reach):
    """A bone's keys from its (x, y, turn, wide, tall) a frame; reach: how far from its foot the furthest thing it moves is"""
    out = {}
    turns = np.degrees(np.unwrap(np.radians(poses[:, 2:3]), axis=0))
    if np.abs(turns).max() > math.degrees(KEY_TOL / reach) / 2:
        out["rotate"] = timeline(times, turns, math.degrees(KEY_TOL / reach), ["value"])
    if np.abs(poses[:, :2]).max() > KEY_TOL / 2:
        out["translate"] = timeline(times, poses[:, :2], KEY_TOL, ["x", "y"], 3)
    if np.abs(poses[:, 3:] - 1).max() > KEY_TOL / reach / 2:
        out["scale"] = timeline(times, poses[:, 3:], KEY_TOL / reach, ["x", "y"], 5)
    return out


def showing(fades):
    """The stretches of frames an opacity shows in: (first, the first after it)"""
    on = np.concatenate([[False], fades > UNSEEN, [False]])
    edges = np.nonzero(on[1:] != on[:-1])[0]
    return [(int(a), int(b)) for a, b in zip(edges[::2], edges[1::2])]


# ---------------------------------------------------------------- a symbol
def export(symbol, name, animations_of, folder, check):
    first, runs = None, {}
    for animation in animations_of:
        file = "swamp_%s_%s.blend" % (name, animation)
        blend = Blend(os.path.join(BLENDER_STUFF, "IDLE", file) if animation == "idle" else os.path.join(BLENDER_STUFF, file))
        parts = {ob.name: ob for ob in blend.parts}
        info = {}
        for part, ob in parts.items():
            _, pixels = picture_of(ob)
            info[part] = dict(pixels=pixels, rest=blend.rest(ob), weights=blend.weights(ob), gleam=gleam_of(ob) and gleam_of(ob)[1:])
        cards = {ob.name: dict(zip(("picture", "pixels"), picture_of(ob))) for ob in blend.cards}
        for ob in blend.cards:                                              # (how many of the parts are behind it)
            cards[ob.name]["over"] = sum(p.location.y > ob.location.y for p in blend.parts if not p.name.startswith("aura_"))
        blend.read(check is not None)
        times = (np.arange(len(blend.frames))) / blend.fps
        runs[animation] = dict(blend=blend, times=times, info=info, cards=cards)
        if first is None:
            first = blend
        else:                                                               # (the same rig in all of them)
            assert blend.bones == first.bones and blend.parent == first.parent
            assert all(np.allclose(blend.head[b], first.head[b], atol=1e-3) for b in blend.bones)
        base = runs[animations_of[0]]["info"]
        for part in base:
            a, b = base[part], info[part]
            assert np.array_equal(a["pixels"], b["pixels"]) and np.allclose(a["rest"], b["rest"], atol=1e-3), part
            assert a["weights"].keys() == b["weights"].keys(), part
            assert all(np.allclose(a["weights"][w], b["weights"][w], atol=1e-5) for w in a["weights"]), part

    parts = runs[animations_of[-1]]["info"]                                 # (every part; the auras are only in a hit, and
                                                                            # the golden fly always has them)
    body = [p for p in parts if not p.startswith("aura_")]
    auras = [p for p in parts if p.startswith("aura_")]
    assert list(parts) == auras + body
    assert all(body == [p for p in runs[a]["info"] if not p.startswith("aura_")] for a in ("land", "idle"))

    # where every point is at every frame, and that they start and end at rest
    for animation, run in runs.items():
        run["points"] = {p: bent(d["rest"], d["weights"], run["blend"].moves) for p, d in run["info"].items()}
        off = np.max([np.hypot(*(run["points"][p] - parts[p]["rest"]).transpose(2, 0, 1)).max(1) for p in body], 0)
        run["off"] = off
        assert animation == "idle" or off[-1] < STILL, "%s's %s doesn't end on the still" % (name, animation)
        assert animation == "land" or off[0] < STILL, "%s's %s doesn't start on the still" % (name, animation)
        fades = run["blend"].fades
        for f in [0] * (animation != "land") + [-1] * (animation != "idle"):
            for p, v in fades.items():
                want = 0 if p.startswith(("aura_", "fx ")) or p.endswith("_dim") else 1
                assert abs(v[f] - want) < 1e-6, "%s's %s: %s is at %.3f at rest" % (name, animation, p, v[f])
    lift = runs["land"]["blend"].poses["root"][:, 1]
    impact = runs["land"]["times"][np.nonzero(np.abs(lift) < STILL)[0][0]]
    assert abs(impact - IMPACT) < 1e-4, "%s lands at %.4f s: change LAND_IMPACT_MS" % (name, impact)

    # ------------------------------------------------ the parts: pictures and meshes
    bone_name = {b: {"root": "foot"}.get(b, b) for b in first.bones}
    index = {b: i + 1 for i, b in enumerate(first.bones)}                   # (Spine's own root is 0)
    skin, slots, drawn = {}, [], {}
    points_kept = 0
    gleams = {}                                                             # part -> the places of the gleam it is lit at
    places_lit = sorted({round(v / GLEAM_STEP) for run in runs.values() for v in run["blend"].gleam or [] if v > -9})
    for part in auras + body:
        d = parts[part]
        aura = part in auras
        pixels, rest, weights = d["pixels"], d["rest"], d["weights"]
        height, width = pixels.shape[:2]
        left, bottom = rest.min(0)
        right, top = rest.max(0)
        scale = width / (right - left)                                      # the picture's px a px of the symbol
        assert abs(scale - height / (top - bottom)) < 0.02 * scale, part
        times_ = SHRINK["aura"] if aura else SHRINK["halo"] if part.endswith("_halo") else SHRINK["part"]
        # Blender's grid: which point is where, and where its lines are in the picture
        gx, gy = np.unique(np.round(rest[:, 0], 3)), np.unique(np.round(rest[:, 1], 3))[::-1]
        assert len(gx) * len(gy) == len(rest), "%s isn't a grid" % part
        grid = np.empty((len(gy), len(gx)), int)
        grid[np.searchsorted(-gy, -np.round(rest[:, 1], 3)), np.searchsorted(gx, np.round(rest[:, 0], 3))] = np.arange(len(rest))
        X, Y = (gx - left) * width / (right - left), (top - gy) * height / (top - bottom)
        # the piece of the picture that shows, whole px once made smaller
        ys, xs = np.nonzero(pixels[..., 3] > 0.5 / 255)
        margin = 2 * times_
        x0, y0 = (max(0, v - margin) // times_ * times_ for v in (xs.min(), ys.min()))
        x1, y1 = (min(size, -(-(v + 1 + margin) // times_) * times_) for v, size in ((xs.max(), width), (ys.max(), height)))
        small = smaller(pixels[y0:y1, x0:x1], times_)
        x1, y1 = x0 + small.shape[1] * times_, y0 + small.shape[0] * times_
        path = region("%s/%s" % (name, part), small)
        to_px = lambda x, y: (left + x * (right - left) / width, top - y * (top - bottom) / height)

        if len(weights) == 1:                                               # one bone moves it all: a plain picture
            (bone,) = weights
            (ax, ay), (bx, by) = to_px(x0, y0), to_px(x1, y1)
            corners = np.array([[ax, by], [ax, ay], [bx, ay], [bx, by]])    # (Spine's order)
            skin[part] = {part: {"path": path, "x": round((ax + bx) / 2 - first.head[bone][0], 3),
                                 "y": round((ay + by) / 2 - first.head[bone][1], 3),
                                 "width": round(bx - ax, 3), "height": round(ay - by, 3)}}
            drawn[part] = dict(rest=corners, weights={bone: np.ones(4)})
            slots.append({"name": part, "bone": bone_name[bone]})
            points_kept += 4
        else:
            box = crop_of(pixels[..., 3] * (pixels[..., 3] > 0.5 / 255), X, Y, margin)
            show = showing_cells(pixels[..., 3], X, Y, box, 2 * times_)
            frames = np.concatenate([run["points"][part] for run in runs.values() if part in run["points"]])
            moved = frames[np.unique(np.concatenate([np.arange(0, len(frames), 2), [len(frames) - 1]]))]
            places, triangles, worst, _ = quadtree_mesh(moved[:, grid], box, show, AURA_TOL if aura else TOL)
            kept = np.array([grid[j, i] for j, i in places])
            uvs = [((X[i] - x0) / (x1 - x0), (Y[j] - y0) / (y1 - y0)) for j, i in places]
            vertices = []
            for p in kept:
                on = [(b, w[p]) for b, w in weights.items() if w[p] > 0]
                vertices.append(len(on))
                for b, w in on:
                    vertices += [index[b], *(round(float(v), 2) for v in rest[p] - first.head[b]), round(float(w), 4)]
            skin[part] = {part: {"type": "mesh", "path": path, "uvs": [round(float(c), 5) for uv in uvs for c in uv],
                                 "triangles": triangles, "vertices": vertices,
                                 "width": int(x1 - x0), "height": int(y1 - y0)}}
            drawn[part] = dict(rest=rest[kept], weights={b: w[kept] for b, w in weights.items()}, kept=kept, worst=worst)
            slots.append({"name": part, "bone": "root"})
            points_kept += len(kept)
        if not aura and not part.endswith("_dim"):                          # (seen at rest)
            slots[-1]["attachment"] = part

        if d["gleam"]:                                                      # its gleam: the light alone, over it
            light, color = d["gleam"]
            slot = "gleam_" + part
            skin[slot], gleams[part] = {}, []
            of = pixels[y0:y1, x0:x1]
            px, py = np.meshgrid(x0 + np.arange(of.shape[1]) + 0.5, y0 + np.arange(of.shape[0]) + 0.5)
            along = 0.7 * np.add(*to_px(px, py)) / 100                      # (from the middle, tail to head: motion.along)
            for place in places_lit:
                lit = light(along - place * GLEAM_STEP, of) * of[..., 3]
                if lit.max() < 0.02:
                    continue
                gleams[part].append(place)
                attachment = skin[part][part]
                if attachment.get("type") != "mesh":                        # (no more of the picture than is lit)
                    ys, xs = np.nonzero(lit > 0.5 / 255)
                    u0, v0 = (max(0, v.min() - GLEAM_SHRINK) // GLEAM_SHRINK * GLEAM_SHRINK for v in (xs, ys))
                    u1, v1 = (v.max() + 1 + GLEAM_SHRINK for v in (xs, ys))
                    lit = lit[v0:v1, u0:u1]
                small = smaller(np.dstack([np.broadcast_to(color, lit.shape + (3,)), lit]), GLEAM_SHRINK)
                path_ = region("%s/gleam_%s_%02d" % (name, part, place - places_lit[0]), small)
                if attachment.get("type") == "mesh":
                    # (the part's own mesh; its uvs are of the whole crop, which made smaller may have grown a little)
                    grown = (small.shape[1] * GLEAM_SHRINK / (x1 - x0), small.shape[0] * GLEAM_SHRINK / (y1 - y0))
                    skin[slot][str(place)] = {**attachment, "path": path_, "uvs": [
                        round(float(c / grown[i % 2]), 5) for i, c in enumerate(attachment["uvs"])]}
                else:
                    (bone,) = weights
                    (ax, ay), (bx, by) = to_px(x0 + u0, y0 + v0), to_px(
                        x0 + u0 + small.shape[1] * GLEAM_SHRINK, y0 + v0 + small.shape[0] * GLEAM_SHRINK)
                    skin[slot][str(place)] = {"path": path_, "x": round((ax + bx) / 2 - first.head[bone][0], 3),
                                              "y": round((ay + by) / 2 - first.head[bone][1], 3),
                                              "width": round(bx - ax, 3), "height": round(ay - by, 3)}
            slots[-1]["gleam"] = {"name": slot, "bone": slots[-1]["bone"]}

    # ------------------------------------------------ the cards: a few bones and slots they take turns on, by depth
    places = {}                                                             # how many parts are behind -> most at once
    for run in runs.values():
        lives = {}
        for card, d in run["cards"].items():
            stretches = showing(run["blend"].fades[card])
            d["life"] = (stretches[0][0], stretches[-1][1]) if stretches else None
            if d["life"]:
                lives.setdefault(d["over"], []).append(card)
        run["lanes"] = {}
        for over, names in lives.items():
            lanes = []                                                      # each: the cards on it, one after another
            for card in names:                                              # (back to front: a later one never goes under)
                lanes.append([card])
            run["lanes"][over] = lanes
            places[over] = max(places.get(over, 0), len(lanes))
    fx_slots = {over: ["fx_%d_%02d" % (over, i) for i in range(n)] for over, n in sorted(places.items())}
    in_order = [s for s in slots if s["name"] in auras]
    solid = [s for s in slots if s["name"] in body]
    for i in range(len(solid) + 1):
        in_order += [{"name": s, "bone": s} for s in fx_slots.get(i, [])]
        for s in solid[i : i + 1]:
            gleam = s.pop("gleam", None)
            in_order += [s] + ([gleam] if gleam else [])
    for names in fx_slots.values():
        for s in names:
            skin[s] = {}

    # ------------------------------------------------ the bones
    bones = [{"name": "root"}]
    for b in first.bones:
        x, y = first.head[b] - (first.head[first.parent[b]] if first.parent[b] else 0)
        bones.append({"name": bone_name[b], "parent": bone_name.get(first.parent[b], "root")} |
                     {k: round(float(v), 3) for k, v in (("x", x), ("y", y)) if abs(v) > 5e-4})
    bones += [{"name": s, "parent": "root"} for names in fx_slots.values() for s in names]
    children = {b: {c for c in first.bones if c == b or first.parent[c] == b} for b in first.bones}
    for _ in first.bones:                                                   # (down to the last grandchild)
        children = {b: set().union(*(children[c] for c in cs)) for b, cs in children.items()}
    reach = {}
    for b in first.bones:
        far = [np.hypot(*(d["rest"][d["weights"][c] > 0] - first.head[b]).T).max() for d in drawn.values()
               for c in d["weights"] if c in children[b] and d["weights"][c].max() > 0]
        reach[b] = max(far, default=1.0)

    # ------------------------------------------------ the animations
    animations, notes = {}, []
    for animation in animations_of:
        run = runs[animation]
        blend, times = run["blend"], run["times"]
        poses, fades = blend.poses, dict(blend.fades)
        if animation == "idle":                                             # (back at its first frame after its last)
            again = lambda v: np.concatenate([v, v[:1]])
            poses = {b: again(v) for b, v in poses.items()}
            fades = {p: again(v) for p, v in fades.items()}
            times = np.append(times, len(times) / blend.fps)
        else:                                                               # (still from here on)
            busy = np.max([run["off"] > STILL] + [v != v[-1] for v in fades.values()], 0)
            last = int(np.nonzero(busy)[0][-1]) + 2
            times = times[:last]
            poses = {b: v[:last] for b, v in poses.items()}
            fades = {p: v[:last] for p, v in fades.items()}
        run["length"] = float(times[-1])
        bone_keys = {bone_name[b]: keys for b in first.bones if (keys := bone_timelines(times, poses[b], reach[b]))}
        slot_keys = {}
        for part in run["info"]:
            v = fades[part]
            keys = {}
            seen_at_rest = part in body and not part.endswith("_dim")
            if seen_at_rest:
                assert v.min() > UNSEEN
            else:
                turns = [k for a, b in showing(v) for k in (at(times[max(a - 1, 0)], name=part),) +
                         ((at(times[b], name=None),) if b < len(times) else ())]
                if turns:
                    keys["attachment"] = turns
            if np.abs(v - (1 if seen_at_rest else v[0])).max() > ALPHA_TOL:
                keys["alpha"] = timeline(times, v[:, None], ALPHA_TOL, ["value"])
            if keys:
                slot_keys[part] = keys
        for part, lit_at in gleams.items():
            steps = [round(v / GLEAM_STEP) if v > -9 else None for v in blend.gleam[: len(times)]]
            names = [str(p) if p in lit_at else None for p in steps]
            turns = [at(times[i], name=n) for i, n in enumerate(names) if n != ([None] + names)[i]]
            if turns:
                slot_keys["gleam_" + part] = {"attachment": turns}
        run["on"] = {}
        for over, lanes in run["lanes"].items():
            for slot, lane in zip(fx_slots[over], lanes):
                (card,) = lane
                a, b = run["cards"][card]["life"]
                b = min(b, len(times) - 1)
                run["on"][slot] = card
                kind = run["cards"][card]["picture"][3:]                    # (fx_mote -> mote)
                shrunk = smaller(run["cards"][card]["pixels"], SHRINK["fx"].get(kind, SHRINK["fx_other"]))
                path = region("fx/%s" % kind if "fx/%s" % kind not in regions or np.array_equal(
                    regions["fx/%s" % kind], shrunk) else "fx/%s_%s" % (kind, name), shrunk)
                skin[slot][kind] = {"path": path, "width": PPU, "height": PPU}
                flight = blend.flights[card][a:b]
                v = fades[card][a:b]
                if len(flight) > 1:                                         # on to where it was going, gone by then
                    flight, v = np.vstack([flight, 2 * flight[-1] - flight[-2]]), np.append(v, 0.0)
                t = times[a : a + len(flight)]
                far = max(1.0, flight[:, 3:].max() * PPU * 0.71)
                turns = np.degrees(np.unwrap(np.radians(flight[:, 2:3]), axis=0))
                keys = {"translate": timeline(t, flight[:, :2], KEY_TOL, ["x", "y"], 3),
                        "scale": timeline(t, flight[:, 3:], 2 * KEY_TOL / PPU, ["x", "y"], 5)}
                if np.abs(turns).max() > 0.01:
                    keys["rotate"] = timeline(t, turns, math.degrees(KEY_TOL / far), ["value"], 3)
                bone_keys[slot] = keys
                slot_keys[slot] = {"attachment": [at(t[0], name=kind), at(t[-1], name=None)],
                                   "alpha": timeline(t, v[:, None], ALPHA_TOL, ["value"])}
        animations[animation] = {"slots": slot_keys, "bones": bone_keys}
        notes.append("%s %.3f s, %d keys, %d cards" % (
            animation, run["length"], sum(len(k) for s in (*bone_keys.values(), *slot_keys.values()) for k in s.values()),
            len(run["on"])))

    skeleton = {
        "skeleton": {"spine": "4.2.40", "x": -CELL / 2, "y": -CELL / 2, "width": CELL, "height": CELL, "fps": 60},
        "bones": bones,
        "slots": in_order,
        "skins": [{"name": "default", "attachments": skin}],
        "animations": animations,
    }
    path = os.path.join(folder, symbol + ".json")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(skeleton, f, separators=(",", ":"))
    print("SYMBOL %s = %-9s %d bones, %d slots, %d points of Blender's %d, worst %.2f px off, %d KB; %s" % (
        symbol, name, len(bones), len(in_order), points_kept, sum(len(d["rest"]) for d in parts.values()),
        max([d.get("worst", 0) for p, d in drawn.items() if p in body] + [0]), os.path.getsize(path) // 1024, "; ".join(notes)))

    if check is None:
        return
    # Blender's own: every point's place and every slot's opacity (and picture's name) at some of the frames
    check[symbol] = {}
    for animation, run in runs.items():
        blend = run["blend"]
        out = check[symbol][animation] = {}
        for i, seen in blend.seen.items():
            if i / blend.fps > run["length"] + 1e-6:
                continue
            slots_now = {}
            for part, points in seen.items():
                alpha = float(blend.fades[part][i])
                d = drawn[part]
                if "kept" in d:
                    where = points[d["kept"]]
                else:                                                       # (its picture's corners, from Blender's move)
                    where = bent(d["rest"], d["weights"], {b: m[i : i + 1] for b, m in blend.moves.items()})[0]
                    grid_off = np.abs(bent(parts[part]["rest"], parts[part]["weights"],
                                           {b: m[i : i + 1] for b, m in blend.moves.items()})[0] - points).max()
                    assert grid_off < 0.01, "%s: not where its bone has it (%.3f px)" % (part, grid_off)
                slots_now[part] = [round(alpha, 4), np.round(where, 3).ravel().tolist()]
            for slot, card in run["on"].items():
                alpha = float(blend.fades[card][i])
                x, y, turn, wide, tall = blend.flights[card][i]
                c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
                square = np.array([[-1, -1], [-1, 1], [1, 1], [1, -1]]) * PPU / 2 * [wide, tall]
                slots_now[slot] = [round(alpha, 4), np.round(square @ np.array([[c, s], [-s, c]]) + [x, y], 3).ravel().tolist()]
            out[round(i / blend.fps, 5)] = slots_now


def write_page(name, folder, page_w):
    """The pictures of a set on one page: <name>.webp and <name>.atlas"""
    # tallest first, or widest, whichever packs lower
    orders = [sorted(regions, key=key) for key in (
        lambda n: (-regions[n].shape[0], n), lambda n: (-regions[n].shape[1], n), lambda n: (-regions[n].shape[0] * regions[n].shape[1], n))]
    placed, height = min((skyline_pack([(n, regions[n]) for n in order], page_w) for order in orders), key=lambda p: p[1])
    print("PAGE %d x %d needed, %d pictures, %.2f of it used" % (
        page_w, height, len(regions), sum(r.shape[0] * r.shape[1] for r in regions.values()) / page_w / height))
    assert height <= PAGE_MOST, "the pictures don't fit the page"
    page_h = -(-height // 4) * 4
    page = np.zeros((page_h, page_w, 4), np.uint8)
    for picture, (x, y, w, h) in placed.items():
        page[y : y + h, x : x + w] = np.clip(np.round(regions[picture] * 255), 0, 255)
    webp = os.path.join(folder, name + ".webp")
    spec = oiio.ImageSpec(page_w, page_h, 4, oiio.UINT8)
    spec.attribute("oiio:UnassociatedAlpha", 1)
    spec.attribute("compression", "webp:%d" % QUALITY)
    out = oiio.ImageOutput.create(webp)
    assert out.open(webp, spec), out.geterror()
    out.write_image(page)
    out.close()
    with open(os.path.join(folder, name + ".atlas"), "w", encoding="utf-8", newline="\n") as f:
        f.write("%s.webp\n\tsize: %d, %d\n\tfilter: Linear, Linear\n" % (name, page_w, page_h))
        for picture in sorted(placed):
            f.write("%s\n\tbounds: %d, %d, %d, %d\n" % ((picture,) + placed[picture]))
    print("%s: " % name + ", ".join("%s %.0f KB" % (file, os.path.getsize(os.path.join(folder, file)) / 1024)
                                    for file in sorted(os.listdir(folder))))


only = [name for name in SETS if name in args]
args = [arg for arg in args if arg not in SETS]
check = {} if args else None
for name, (symbols, animations_of, page_w) in SETS.items():
    if only and name not in only:
        continue
    folder = os.path.join(SPINES, name)
    os.makedirs(folder, exist_ok=True)
    regions.clear()
    for symbol, art in symbols.items():
        export(symbol, art, animations_of, folder, check)
    write_page(name, folder, page_w)
if args:
    with open(args[0], "w", encoding="utf-8") as f:
        json.dump(check, f)
