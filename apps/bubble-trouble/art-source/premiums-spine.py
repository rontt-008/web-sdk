"""The four premium symbols' animations (SymbolSpine.svelte): the user's reef fish ('blender stuff': reef_<fish>_land.blend,
reef_<fish>_hit.blend, IDLE/reef_<fish>_idle.blend; 2026-12-25: "add these 4 premiums they are the only for the game bubble
trouble also the idle animations"), as one Spine 4.2 skeleton each, and their still pictures:

  static/assets/symbols/<H1..H4>.webp            the still (Symbol, the rules, the bonus menu's cards), 256 x 256: the user's
                                                 folders/reef_<fish>_hit/export/reef_<fish>_still.png
  static/assets/spines/premiums/<H1..H4>.json    its `land`, `idle` and `hit`, round the middle of its 256 px cell
    land   drops in (hits the board at IMPACT), a ring and bubbles go out from under it, and it ends on the still
    idle   a 4 s loop from the still
    hit    (a win) crouches, jumps up at you, bites, and lands back in its place, with a gold light and rays behind it. It stays.
  static/assets/spines/premiums/premiums.atlas   every picture of all four on one page. No mipmaps, as the stills have
  static/assets/spines/premiums/premiums.webp    none: they look the same as each other

Each .blend is a cut-out (how it was made: blender stuff/folders/reef_<fish>_<animation>/README.md): the empty `whole`, at the
symbol's foot, carries the parts, each a picture on a fine grid that shape keys bend; `eye_...`, sheets of small pictures of the
eye (lids and glances), one shown at a time or none; `aura`, the gold light (the hit's only); and `fx ...`, flat cards that fly about
(bubbles, glints, the ring, the rays, the anglerfish's glow), some of them sheets too. 1 unit = 100 px of the symbol; a material's
`Fade` is its opacity.

How it becomes a skeleton (the .blends are opened only, never saved; their keys are read as they are, no frame is played):
- A part becomes a mesh of as few of Blender's points as keep it within TOL px of Blender's at every frame of all three animations
  (spine_mesh.py).
- Its bends: how its points move, in all three animations, is boiled down to a few moves they share (the shape keys' own idea,
  for all three at once: a singular value decomposition, MOVE_TOL). Each is a bone `<part>_<n>` on `whole` that only changes its
  size: a point is weighted to as few of the moves as keep it within POINT_TOL (every weight costs time in every frame), WEIGHT
  each, and lies as far out on each bone as it goes with that move, so the bone growing by a share c takes it c times that far. The weights add up to 1 with `whole`'s, which has what the
  moves add at size 1 taken off, so at rest it is all in its place. (Sizes stay between 0.5 and 1.5: Spine mixes sizes right
  only while they don't change sign.)
- The eyes' and the bubbles' sheets are cut into their pictures, which their slots change through.
- A card has a bone and a slot of its own, `fx_<card>`, the same one in all three animations. What can't be seen (a bubble before
  and after its life) has no picture in its slot. The anglerfish's glow (GLOWS) keeps its picture and only fades, so it goes over
  smoothly from the idle to the hit.
- Keys: every Blender frame, thinned to those a straight line can't do without (KEY_TOL).

It checks what it wrote against Blender's own: every point at every CHECK_EVERY-th frame, played by Blender, to where the
skeleton's numbers put it.

Run in Blender after the .blends change (~1 min), from apps/bubble-trouble:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python-exit-code 1 --python art-source/premiums-spine.py
  ... -- <check.json>    also writes where Blender has every point and which pictures show how opaque, to compare with Spine's
"""
import json
import math
import os
import re
import sys

import bpy
import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from spine_mesh import crop_of, moves_of, quadtree_mesh, showing_cells, skyline_pack  # noqa: E402

ASSETS = os.path.join(os.path.dirname(HERE), "static", "assets")
SPINES = os.path.join(ASSETS, "spines", "premiums")
BLENDER_STUFF = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff")
# the best paying first (the user hasn't said yet which pays what: the order their folders name them in)
SYMBOLS = {"H1": "shark", "H2": "anglerfish", "H3": "piranha", "H4": "eel"}
ANIMATIONS = ("land", "idle", "hit")
CELL = 256           # px: the still, the cell (constants' SYMBOL_SIZE)
PPU = 100            # px per Blender unit
IMPACT = 0.1         # s into the land it first hits the board: constants' LAND_IMPACT_MS
# px of the 256 at any frame, the worst point of the worst frame (a cell is some 160 to 200 px on a screen):
TOL = {"mouth": 1.0, "aura": 2.5}  # how far a mesh's point may be off Blender's: the mouth is behind the teeth, the aura a soft light;
TOL_OTHERS = 0.6                   # the other parts
MOVE_TOL = {"aura": 1.0}           # how far the moves may be off, all of them together,
MOVE_TOL_OTHERS = 0.2
POINT_TOL = {"aura": 1.2}          # and those a point is weighted to
POINT_TOL_OTHERS = 0.35
KEY_TOL = 0.05       # px a key left out may move any point (one of the many moves of a part: MOVE_KEY_TOL)
MOVE_KEY_TOL = 0.12
WEIGHT = 0.02        # of each move's bone
ALPHA_TOL = 0.5 / 255
STILL = 0.02         # px: this near its place it is at rest
UNSEEN = 1 / 255     # an opacity under this isn't drawn
PAGE_W, PAGE_MOST = 2048, 2048
QUALITY = 95
CHECK_EVERY = 5
GLOWS = ("halo", "spark")
# how many times smaller than in Blender the pictures are in the atlas: the parts then 2 x their 256 px, so their cut edges
# stay crisp; the soft lights less
SHRINK = {"part": 2, "aura": 2, "bubble": 2, "glint": 1, "ring": 2, "rays": 2, "halo": 2}

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []


# ---------------------------------------------------------------- reading a .blend
def picture_of(ob):
    """An object's picture: its name, its pixels (float RGBA, row 0 = top)"""
    (image,) = [n.image for n in ob.active_material.node_tree.nodes if n.type == "TEX_IMAGE"]
    width, height = image.size
    pixels = np.empty(width * height * 4, np.float32)
    image.pixels.foreach_get(pixels)
    return os.path.splitext(image.name)[0], pixels.reshape(height, width, 4)[::-1].copy()


class Blend:
    """What a .blend holds: its parts and cards, and what they do at every frame"""

    def __init__(self, path):
        bpy.ops.wm.open_mainfile(filepath=path)
        scene = bpy.context.scene
        self.fps = scene.render.fps / scene.render.fps_base
        assert scene.frame_start == 1
        self.frames = np.arange(1, scene.frame_end + 1)
        self.whole = bpy.data.objects["whole"]
        meshes = sorted((ob for ob in bpy.data.objects if ob.type == "MESH"), key=lambda ob: -ob.location.y)
        self.cards = {ob.name[3:]: ob for ob in meshes if ob.name.startswith("fx ")}
        self.parts = {ob.name: ob for ob in meshes if not ob.name.startswith("fx ")}    # (back to front)
        for ob in self.parts.values():
            assert ob.parent == self.whole and np.allclose(ob.matrix_parent_inverse, np.eye(4)) and not ob.modifiers
            assert np.allclose(np.delete(np.array(ob.matrix_basis)[:3, 3], 1), 0) and np.allclose(np.array(ob.matrix_basis)[:3, :3], np.eye(3))
        for ob in self.cards.values():
            assert ob.parent is None and not ob.modifiers and len(ob.data.vertices) == 4 and ob.rotation_mode == "XYZ"
            corners = sorted((round(v.co.x, 4), round(v.co.z, 4)) for v in ob.data.vertices)
            assert corners == [(-0.5, -0.5), (-0.5, 0.5), (0.5, -0.5), (0.5, 0.5)], ob.name

        assert self.whole.rotation_mode == "XYZ"
        self.carried = self.flight(self.whole)
        self.moved, self.fades, self.shown = {}, {}, {}
        for name, ob in self.parts.items():
            self.moved[name] = self.bends(ob)
        self.flights = {name: self.flight(ob) for name, ob in self.cards.items()}
        for name, ob in {**self.parts, **self.cards}.items():
            tree = ob.active_material.node_tree
            fade = self.track(tree, 'nodes["Fade"].outputs[0].default_value', 0, 1.0) if "Fade" in tree.nodes else np.ones(len(self.frames))
            hidden = self.track(ob, "hide_render", 0, 0.0) > 0.5
            self.fades[name] = np.where(hidden, 0, np.clip(fade, 0, 1))
            if "Cell X" in tree.nodes:                                       # (which of its sheet's pictures)
                columns, rows = self.sheet(ob)
                across = self.track(tree, 'nodes["Cell X"].outputs[0].default_value', 0, 0.0) * columns
                down = -self.track(tree, 'nodes["Cell Y"].outputs[0].default_value', 0, 0.0) * rows
                assert max(np.abs(across - across.round()).max(), np.abs(down - down.round()).max()) < 1e-3
                self.shown[name] = (down.round() * columns + across.round()).astype(int)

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
        """(x, y, turn, wide, tall) a frame, px from the middle of the cell, y up, degrees anticlockwise"""
        x, y = (self.track(ob, "location", i, ob.location[i]) * PPU - CELL / 2 for i in (0, 2))
        turn = -np.degrees(self.track(ob, "rotation_euler", 1, ob.rotation_euler[1]))
        wide, tall = (self.track(ob, "scale", i, ob.scale[i]) for i in (0, 2))
        return np.column_stack([x, y, turn, wide, tall])

    def bends(self, ob):
        """How far each point is off its place at every frame, px from `whole`, y up: (frames, points, 2)"""
        keys = ob.data.shape_keys
        out = np.zeros((len(self.frames), len(ob.data.vertices), 2))
        if keys is None:
            return out
        base = points_of(keys.reference_key.data)
        for key in keys.key_blocks:
            if key != keys.reference_key:
                assert key.relative_key == keys.reference_key and not key.mute and not key.vertex_group
                value = self.track(keys, 'key_blocks["%s"].value' % key.name, 0, key.value)
                out += value[:, None, None] * (points_of(key.data) - base)[None]
        return out

    def sheet(self, ob):
        """How many columns and rows its sheet has (its uvs cover the first cell)"""
        uv = np.empty(len(ob.data.loops) * 2)
        ob.data.uv_layers[0].data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        return round(1 / uv[:, 0].max()), round(1 / (1 - uv[:, 1].min()))

    def seen(self, every):
        """Where Blender itself has the parts' points at some of the frames, played: {frame index: {part: points}}"""
        scene = bpy.context.scene
        for ob in self.parts.values():                                       # (what is hidden isn't played: show it all)
            data = ob.animation_data
            for layer in data.action.layers if data and data.action else ():
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for curve in [c for c in bag.fcurves if c.data_path.startswith("hide")]:
                            bag.fcurves.remove(curve)
            ob.hide_viewport = ob.hide_render = False
        out = {}
        for i in sorted({*range(0, len(self.frames), every), len(self.frames) - 1}):
            scene.frame_set(int(self.frames[i]))
            graph = bpy.context.evaluated_depsgraph_get()
            out[i] = {}
            for name, ob in self.parts.items():
                ev = ob.evaluated_get(graph)
                mesh = ev.to_mesh()
                co = np.empty(len(mesh.vertices) * 3)
                mesh.vertices.foreach_get("co", co)
                ev.to_mesh_clear()
                world = np.array(ev.matrix_world)
                out[i][name] = ((co.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3]) * PPU - CELL / 2)[:, [0, 2]]
        return out


def points_of(data):
    """The points of a mesh or a shape key, px from `whole`, y up"""
    co = np.empty(len(data) * 3)
    data.foreach_get("co", co)
    return co.reshape(-1, 3)[:, [0, 2]] * PPU


def carry(points, poses):
    """The points (frames, n, 2), px from `whole`, where `whole` has them at every frame"""
    turn = np.radians(poses[:, 2])[:, None]
    x, y = points[..., 0] * poses[:, 3:4], points[..., 1] * poses[:, 4:5]
    return np.stack([poses[:, :1] + np.cos(turn) * x - np.sin(turn) * y, poses[:, 1:2] + np.sin(turn) * x + np.cos(turn) * y], -1)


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
    """Puts a picture on the page; one that is there already (the cards', the same for all four) is shared"""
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
    return [
        at(times[i], **{name: round(float(v), digits) or 0 for name, v in zip(names, values[i])})
        for i in keep(times, values, tolerance)
    ]


def pose_timelines(times, poses, reach):
    """A bone's keys from its (x, y, turn, wide, tall) a frame, off its place at rest; reach: how far from it the furthest thing
    it carries is"""
    out = {}
    turns = np.degrees(np.unwrap(np.radians(poses[:, 2:3]), axis=0))
    if np.abs(turns).max() > math.degrees(KEY_TOL / reach) / 2:
        out["rotate"] = timeline(times, turns, math.degrees(KEY_TOL / reach), ["value"])
    if np.abs(poses[:, :2]).max() > KEY_TOL / 2:
        out["translate"] = timeline(times, poses[:, :2], KEY_TOL, ["x", "y"], 3)
    if np.abs(poses[:, 3:] - 1).max() > KEY_TOL / reach / 2:
        out["scale"] = timeline(times, poses[:, 3:], KEY_TOL / reach, ["x", "y"], 5)
    return out


def changes(times, names):
    """An attachment timeline: the picture shown at each frame (None: none), where it changes"""
    return [at(times[i], name=n) for i, n in enumerate(names) if i == 0 and n or i and n != names[i - 1]]


# ---------------------------------------------------------------- a symbol
def rank(card):
    """Cards from the back to the front: (behind the fish?, its kind, its number)"""
    kind, number = re.fullmatch(r"([a-z]+)_?(\d*)", card).groups()
    return ["rays", "ring", "halo", "bubble", "glint", "star", "spark"].index(kind), int(number or 0)


BEHIND = lambda card: rank(card)[0] <= 2


def export(symbol, fish, check):
    runs = {}
    for animation in ANIMATIONS:
        file = "reef_%s_%s.blend" % (fish, animation)
        blend = Blend(os.path.join(BLENDER_STUFF, *(["IDLE"] if animation == "idle" else []), file))
        run = runs[animation] = dict(
            blend=blend, times=(blend.frames - 1) / blend.fps,
            rest={n: points_of(ob.data.shape_keys.reference_key.data if ob.data.shape_keys else ob.data.vertices) for n, ob in blend.parts.items()},
            pictures={n: picture_of(ob) for n, ob in {**blend.parts, **blend.cards}.items()},
            sheets={n: blend.sheet(ob) for n, ob in {**blend.parts, **blend.cards}.items()})
        assert sorted(blend.cards, key=rank) == list(blend.cards), "%s: the cards aren't in their usual order: %s" % (file, list(blend.cards))
        assert all((ob.location.y > 0) == BEHIND(card) for card, ob in blend.cards.items())
        run["seen"] = blend.seen(CHECK_EVERY)
        # it starts and ends on the still
        for f in [0] * (animation != "land") + [-1] * (animation != "idle"):
            assert max(np.abs(m[f]).max() for m in blend.moved.values()) < STILL, "%s isn't at rest at frame %d" % (file, f)
            assert all(blend.fades[n][f] < UNSEEN for n in blend.fades if n in blend.cards or n == "aura" or n.startswith("eye_")), file
    foot = runs["hit"]["blend"].carried[0]
    for animation, run in runs.items():
        carried = run["blend"].carried
        for f in [0] * (animation != "land") + [-1] * (animation != "idle"):
            assert np.abs(carried[f] - [foot[0], foot[1], 0, 1, 1]).max() < 1e-4, animation
    lift = runs["land"]["blend"].carried[:, 1] - foot[1]
    impact = runs["land"]["times"][np.nonzero(np.abs(lift) < STILL)[0][0]]
    assert abs(impact - IMPACT) < 1e-4, "%s lands at %.4f s: change LAND_IMPACT_MS" % (fish, impact)

    # ------------------------------------------------ the parts: the same in all three (the aura is only in the hit)
    order = list(runs["hit"]["blend"].parts)
    for animation, run in runs.items():
        assert list(run["rest"]) == [p for p in order if p in run["rest"]]
        assert set(order) - set(run["rest"]) <= {"aura"} | {p for p in order if p.startswith("eye_")}
        for part, rest in run["rest"].items():
            assert np.allclose(rest, runs["hit"]["rest"][part], atol=1e-3), part
            if not part.startswith("eye_"):
                assert np.array_equal(run["pictures"][part][1], runs["hit"]["pictures"][part][1]), "%s's %s is another picture in its %s" % (fish, part, animation)

    # their meshes
    parts, slots, skin = {}, {}, {}
    for part in order:
        rest = runs["hit"]["rest"][part]
        eye, aura = part.startswith("eye_"), part == "aura"
        times_ = SHRINK["aura" if aura else "part"]
        gx, gy = np.unique(np.round(rest[:, 0], 3)), np.unique(np.round(rest[:, 1], 3))[::-1]
        assert len(gx) * len(gy) == len(rest), "%s isn't a grid" % part
        grid = np.empty((len(gy), len(gx)), int)
        grid[np.searchsorted(-gy, -np.round(rest[:, 1], 3)), np.searchsorted(gx, np.round(rest[:, 0], 3))] = np.arange(len(rest))
        # its pictures: an eye's are its sheets' cells that show, in any of the animations
        if eye:
            cells = {}
            for animation, run in runs.items():
                if part not in run["pictures"]:
                    continue
                sheet, (columns, rows) = run["pictures"][part][1], run["sheets"][part]
                h, w = sheet.shape[0] // rows, sheet.shape[1] // columns
                assert (h * rows, w * columns) == sheet.shape[:2]
                shows = run["blend"].shown[part]
                assert np.array_equal(shows > 0, run["blend"].fades[part] > 0), "%s's %s: cell 0 is the eye as drawn" % (fish, part)
                names = run.setdefault("cells", {})[part] = {}
                for cell in sorted({*shows} - {0}):
                    picture = sheet[(r := cell // columns) * h : (r + 1) * h, (c := cell % columns) * w : (c + 1) * w]
                    names[cell] = next((n for n, p in cells.items() if np.array_equal(p, picture)), None) or "%s_%02d" % (part, len(cells) + 1)
                    cells[names[cell]] = picture
            opacity = np.max([p[..., 3] for p in cells.values()], 0)
        else:
            cells = {part: runs["hit"]["pictures"][part][1]}
            opacity = cells[part][..., 3]
        height, width = opacity.shape
        left, right, bottom, top = gx[0], gx[-1], gy[-1], gy[0]
        X, Y = (gx - left) * width / (right - left), (top - gy) * height / (top - bottom)
        # the piece of the picture that shows, whole px once made smaller
        ys, xs = np.nonzero(opacity > 0.5 / 255)
        margin = 2 * times_
        x0, y0 = (max(0, v - margin) // times_ * times_ for v in (xs.min(), ys.min()))
        x1, y1 = (min(size, -(-(v + 1 + margin) // times_) * times_) for v, size in ((xs.max(), width), (ys.max(), height)))
        small = {n: smaller(p[y0:y1, x0:x1], times_) for n, p in cells.items()}
        x1, y1 = (v + n * times_ for v, n in zip((x0, y0), next(iter(small.values())).shape[1::-1]))
        box = crop_of(opacity * (opacity > 0.5 / 255), X, Y, margin)
        show = showing_cells(opacity, X, Y, box, 2 * times_)
        # (all of it, also while an eye is as drawn: it mixes)
        frames = np.concatenate([run["blend"].moved[part] for run in runs.values() if part in run["rest"]]) + rest
        some = np.unique(np.concatenate([np.arange(0, len(frames), 2), [len(frames) - 1]]))
        places, triangles, worst, _ = quadtree_mesh(frames[some][:, grid], box, show, TOL.get(part, TOL_OTHERS))
        # (row by row from the top, as Blender draws them: where a mouth shuts, it folds over itself, the tongue on top)
        triangles = np.reshape(triangles, (-1, 3))
        triangles = triangles[np.argsort(np.array(places)[triangles, 0].mean(1), kind="stable")].ravel().tolist()
        parts[part] = dict(kept=np.array([grid[j, i] for j, i in places]), triangles=triangles, worst=worst, small=small, eye=eye, aura=aura,
                           uvs=[round(float(c), 5) for j, i in places for c in ((X[i] - x0) / (x1 - x0), (Y[j] - y0) / (y1 - y0))],
                           size=(int(x1 - x0) // times_, int(y1 - y0) // times_), all=len(rest))

    # ------------------------------------------------ their moves, over all the animations they are in
    for part, d in parts.items():
        in_ = [run for run in runs.values() if part in run["rest"]]
        share, d["reach"] = moves_of(np.concatenate([run["blend"].moved[part][:, d["kept"]] for run in in_]), MOVE_TOL.get(part, MOVE_TOL_OTHERS),
                                     POINT_TOL.get(part, POINT_TOL_OTHERS))
        d["furthest"] = np.abs(d["reach"]).max((1, 2))
        for run in in_:
            run.setdefault("share", {})[part], share = np.split(share, [len(run["times"])])
        d["bones"] = ["%s_%d" % (part, k + 1) for k in range(len(d["reach"]))]

    # ------------------------------------------------ the skeleton: bones, slots, pictures
    bones = [{"name": "root"}, {"name": "whole", "parent": "root", "x": round(foot[0], 3) or 0, "y": round(foot[1], 3)}]
    bones += [{"name": b, "parent": "whole"} for d in parts.values() for b in d["bones"]]
    index = {b["name"]: i for i, b in enumerate(bones)}
    cards = sorted({c for run in runs.values() for c in run["blend"].cards}, key=rank)
    bones += [{"name": "fx_" + c, "parent": "root"} for c in cards]
    in_order = [("fx_" + c, "fx_" + c) for c in cards if BEHIND(c)] + [(p, "root") for p in order] + [("fx_" + c, "fx_" + c) for c in cards if not BEHIND(c)]
    slots = [{"name": s, "bone": b} for s, b in in_order]
    for slot in slots:
        name = slot["name"]
        if name in parts and not parts[name]["eye"] and not parts[name]["aura"]:
            slot["attachment"] = name
        if name[3:] in GLOWS:
            slot.update(attachment=name[3:], color="ffffff00")
        skin[name] = {}
    written = {}                                                            # (its points as the file has them, to check)
    for part, d in parts.items():
        rest = runs["hit"]["rest"][part][d["kept"]]
        vertices, own = [], []
        for p in range(len(rest)):
            on = [k for k in range(len(d["bones"])) if d["reach"][k, p].any()]
            left_over = round(1 - WEIGHT * len(on), 4)
            far = np.round(d["reach"][on, p] / WEIGHT, 1)
            here = np.round((rest[p] - WEIGHT * far.sum(0)) / left_over, 2)
            vertices += [len(on) + 1, 1, *(float(v) for v in here), left_over]
            for k, (x, y) in zip(on, far):
                vertices += [index[d["bones"][k]], float(x), float(y), WEIGHT]
            own.append((here, left_over, on, far))
        written[part] = own
        vertices = [int(v) if v == int(v) else v for v in vertices]
        for name, small in d["small"].items():
            path = region("%s/%s" % (fish, name), small)
            assert small.shape[1::-1] == d["size"]
            size = {"width": d["size"][0], "height": d["size"][1]}
            if not skin[part]:
                first = name
                skin[part][name] = {"type": "mesh", "path": path, "uvs": d["uvs"], "triangles": d["triangles"], "vertices": vertices, **size}
            else:
                skin[part][name] = {"type": "linkedmesh", "path": path, "parent": first, **size}

    # ------------------------------------------------ the animations
    corners = max(np.hypot(*(run["blend"].moved[p][:, d["kept"]] + run["rest"][p][d["kept"]]).reshape(-1, 2).T).max()
                  for run in runs.values() for p, d in parts.items() if p in run["rest"])
    animations, notes = {}, []
    for animation, run in runs.items():
        blend, times = run["blend"], run["times"]
        n = len(times)
        carried = blend.carried - [foot[0], foot[1], 0, 0, 0]
        if animation == "idle":                                             # (back at its first frame after its last)
            loop = lambda v: np.concatenate([v, v[:1]])
            times = np.append(times, n / blend.fps)
            carried, shares = loop(carried), {p: loop(v) for p, v in run["share"].items()}
            fades = {p: loop(v) for p, v in blend.fades.items()}
            shown = {p: loop(v) for p, v in blend.shown.items()}
        else:                                                               # (still from here on)
            busy = np.max([np.abs(m).max((1, 2)) > STILL for m in blend.moved.values()] + [np.abs(carried - [0, 0, 0, 1, 1]).max(1) > 1e-4]
                          + [v > 0 for p, v in blend.fades.items() if p in blend.cards or p == "aura" or p.startswith("eye_")], 0)
            n = int(np.nonzero(busy)[0][-1]) + 2
            times, carried, shares = times[:n], carried[:n], {p: v[:n] for p, v in run["share"].items()}
            fades, shown = ({p: v[:n] for p, v in table.items()} for table in (blend.fades, blend.shown))
        run["length"] = float(times[-1])
        bone_keys, slot_keys = {}, {}
        if keys := pose_timelines(times, carried, corners):
            bone_keys["whole"] = keys
        for part, share in shares.items():
            for k, (bone, furthest) in enumerate(zip(parts[part]["bones"], parts[part]["furthest"])):
                if np.abs(share[:, k]).max() * furthest > MOVE_KEY_TOL / 2:
                    bone_keys[bone] = {"scale": timeline(times, 1 + share[:, k], MOVE_KEY_TOL / furthest, ["x", "y"], 4)}
        for part, d in parts.items():
            if part not in fades:
                continue
            if d["eye"]:
                turns = changes(times, [run["cells"][part].get(c) for c in shown[part]])
                if turns:
                    slot_keys[part] = {"attachment": turns}
            elif d["aura"]:
                slot_keys[part] = {"attachment": changes(times, [part if v > UNSEEN or i + 1 < len(times) and fades[part][i + 1] > UNSEEN or i and fades[part][i - 1] > UNSEEN
                                                                else None for i, v in enumerate(fades[part])]),
                                   "alpha": timeline(times, fades[part][:, None], ALPHA_TOL, ["value"])}
            else:
                assert (fades[part] == 1).all()
        for card in blend.cards:
            slot, v, flight = "fx_" + card, fades[card], blend.flights[card]
            if animation == "idle":
                flight = loop(flight)
            flight = flight[: len(times)]
            picture, sheet = run["pictures"][card]
            kind = picture[3:]                                              # (fx_bubble -> bubble)
            columns, rows = run["sheets"][card]
            h, w = sheet.shape[0] // rows, sheet.shape[1] // columns
            look = shown.get(card, np.zeros(len(times), int))
            names = {}
            on = np.nonzero(v > UNSEEN)[0]
            for cell in sorted({*look[on]}):
                names[cell] = card if card in GLOWS else kind + ("_%d" % cell if columns * rows > 1 else "")
                pixels = smaller(sheet[(r := cell // columns) * h : (r + 1) * h, (c := cell % columns) * w : (c + 1) * w], SHRINK[kind])
                path = region("fx/" + kind + ("_%d" % cell if columns * rows > 1 else ""), pixels)
                skin[slot][names[cell]] = {"path": path, "width": PPU, "height": PPU}
            if card in GLOWS:                                               # (always there, it only fades)
                a, b = 0, len(times)
            else:
                a, b = int(on[0]), int(on[-1]) + 1
                assert len(on) == b - a, "%s's %s goes out and comes back" % (fish, card)
                slot_keys[slot] = {"attachment": changes(times, [names[look[i]] if a <= i < b else None for i in range(len(times))])}
                assert b < len(times)
            t, flight, v = times[a:b], flight[a:b], v[a:b]
            if card not in GLOWS and len(flight) > 1:                       # on to where it was going, gone by then
                t, flight = times[a : b + 1], np.vstack([flight, 2 * flight[-1] - flight[-2]])
                v = np.append(v, v[-1] if v[-1] > 0.5 else 0.0)
            far = max(1.0, flight[:, 3:].max() * PPU * 0.71)
            turns = np.degrees(np.unwrap(np.radians(flight[:, 2:3]), axis=0))
            keys = {"translate": timeline(t, flight[:, :2], KEY_TOL, ["x", "y"], 3),
                    "scale": timeline(t, flight[:, 3:], 2 * KEY_TOL / PPU, ["x", "y"], 5)}
            if np.abs(turns).max() > 0.01:
                keys["rotate"] = timeline(t, turns, math.degrees(KEY_TOL / far), ["value"], 3)
            bone_keys[slot] = keys
            if card in GLOWS or np.abs(v - 1).max() > ALPHA_TOL:
                slot_keys.setdefault(slot, {})["alpha"] = timeline(t, v[:, None], ALPHA_TOL, ["value"])
        animations[animation] = {"slots": slot_keys, "bones": bone_keys}
        notes.append("%s %.3f s, %d keys, %d cards" % (
            animation, run["length"], sum(len(k) for s in (*bone_keys.values(), *slot_keys.values()) for k in s.values()), len(blend.cards)))

    skeleton = {
        "skeleton": {"spine": "4.2.40", "x": -CELL / 2, "y": -CELL / 2, "width": CELL, "height": CELL, "fps": 60},
        "bones": bones,
        "slots": slots,
        "skins": [{"name": "default", "attachments": {s: a for s, a in skin.items() if a}}],
        "animations": animations,
    }
    path = os.path.join(SPINES, symbol + ".json")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(skeleton, f, separators=(",", ":"))

    # ------------------------------------------------ against Blender's own
    def value(keys, time, names, default):
        """A bone's timeline at a time, as Spine reads it (straight lines)"""
        if not keys:
            return np.array(default, float)
        t = [k.get("time", 0) for k in keys]
        return np.array([np.interp(time, t, [k[n] for k in keys]) for n in names])

    off = {}
    for animation, run in runs.items():
        out = check.setdefault(symbol, {}).setdefault(animation, {}) if check is not None else {}
        blend, keys = run["blend"], animations[animation]["bones"]
        for i, seen in run["seen"].items():
            time = round(i / blend.fps, 5)
            if time > run["length"] + 1e-6:
                continue
            whole = keys.get("whole", {})
            pose = np.concatenate([foot[:2] + value(whole.get("translate"), time, "xy", (0, 0)), value(whole.get("rotate"), time, ["value"], [0]),
                                   value(whole.get("scale"), time, "xy", (1, 1))])[None]
            now = {}
            for part, points in seen.items():
                d = parts[part]
                sizes = np.array([value(keys.get(b, {}).get("scale"), time, "xy", (1, 1)) for b in d["bones"]]).reshape(-1, 2)
                local = np.array([here * w + WEIGHT * (far * sizes[on]).sum(0) for here, w, on, far in written[part]])
                points = points[d["kept"]]
                if not d["aura"] or blend.fades[part][i] > UNSEEN:
                    gap = np.hypot(*(carry(local[None], pose)[0] - points).T).max()
                    off["aura" if d["aura"] else "parts"] = max(off.get("aura" if d["aura"] else "parts", 0), gap)
                name = part if not d["eye"] else run["cells"][part].get(blend.shown[part][i])
                now[part] = [name if blend.fades[part][i] > UNSEEN else None, round(float(blend.fades[part][i]), 4), np.round(points, 3).ravel().tolist()]
            for card in blend.cards:
                x, y, turn, wide, tall = blend.flights[card][i]
                c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
                square = np.array([[-1, -1], [-1, 1], [1, 1], [1, -1]]) * PPU / 2 * [wide, tall]
                alpha = float(blend.fades[card][i])
                now["fx_" + card] = [True if alpha > UNSEEN else None, round(alpha, 4), np.round(square @ np.array([[c, s], [-s, c]]) + [x, y], 3).ravel().tolist()]
            out[time] = now
    assert off["parts"] < 0.8 and off.get("aura", 0) < 2, off

    high = max((carry(run["blend"].moved[p] + run["rest"][p], run["blend"].carried)[..., 1].max(), a) for a, run in runs.items() for p in run["rest"] if p != "aura")
    print("SYMBOL %s = %-10s %d bones (%d moves), %d slots, %d points of Blender's %d, %d weights, %.2f px off Blender's (the aura %.2f), up to %.0f px "
          "over its cell in its %s, %d KB; %s" % (
              symbol, fish, len(bones), sum(len(d["bones"]) for d in parts.values()), len(slots), sum(len(d["kept"]) for d in parts.values()), sum(d["all"] for d in parts.values()), sum(len(o[2]) + 1 for w in written.values() for o in w),
              off["parts"], off.get("aura", 0), high[0] - CELL / 2, high[1], os.path.getsize(path) // 1024, "; ".join(notes)))

    # ------------------------------------------------ the still
    source = os.path.join(BLENDER_STUFF, "folders", "reef_%s_hit" % fish, "export", "reef_%s_still.png" % fish)
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    picture = oiio.ImageInput.open(source, config)
    assert (picture.spec().width, picture.spec().height, picture.spec().nchannels) == (CELL, CELL, 4), source
    write_webp(os.path.join(ASSETS, "symbols", symbol + ".webp"), picture.read_image(format="uint8"))
    picture.close()


def write_page():
    """The pictures of all four on one page: premiums.webp and premiums.atlas"""
    # tallest first, or widest, whichever packs lower
    orders = [sorted(regions, key=key) for key in (
        lambda n: (-regions[n].shape[0], n), lambda n: (-regions[n].shape[1], n), lambda n: (-regions[n].shape[0] * regions[n].shape[1], n))]
    placed, height = min((skyline_pack([(n, regions[n]) for n in order], PAGE_W) for order in orders), key=lambda p: p[1])
    print("PAGE %d x %d needed, %d pictures, %.2f of it used" % (
        PAGE_W, height, len(regions), sum(r.shape[0] * r.shape[1] for r in regions.values()) / PAGE_W / height))
    assert height <= PAGE_MOST, "the pictures don't fit the page"
    page_h = -(-height // 4) * 4
    page = np.zeros((page_h, PAGE_W, 4), np.uint8)
    for picture, (x, y, w, h) in placed.items():
        page[y : y + h, x : x + w] = np.clip(np.round(regions[picture] * 255), 0, 255)
    write_webp(os.path.join(SPINES, "premiums.webp"), page)
    with open(os.path.join(SPINES, "premiums.atlas"), "w", encoding="utf-8", newline="\n") as f:
        f.write("premiums.webp\n\tsize: %d, %d\n\tfilter: Linear, Linear\n" % (PAGE_W, page_h))
        for picture in sorted(placed):
            f.write("%s\n\tbounds: %d, %d, %d, %d\n" % ((picture,) + placed[picture]))
    print("WROTE " + ", ".join("%s %.0f KB" % (file, os.path.getsize(os.path.join(SPINES, file)) / 1024) for file in sorted(os.listdir(SPINES))))


os.makedirs(SPINES, exist_ok=True)
check = {} if args else None
for symbol, fish in SYMBOLS.items():
    export(symbol, fish, check)
write_page()
if args:
    with open(args[0], "w", encoding="utf-8") as f:
        json.dump(check, f)
