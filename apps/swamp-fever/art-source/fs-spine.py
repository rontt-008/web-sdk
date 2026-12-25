"""The FS symbol, S (the scatter: 3 or more start free spins): the user's gold F and S on a lily pad with a lotus
(2026-12-23: "add these", blender stuff/swamp_fs_land.blend and swamp_fs_hit.blend; how they are cut, rigged and moved:
blender stuff/folders/swamp_fs_<animation>/README.md), as one Spine 4.2 skeleton:

  static/assets/spines/fs/S.json    its `land` and `hit`; at rest it is the still, in the middle of its 256 px cell. No idle.
    land   drops in as the others do (hits the board at IMPACT), then more: the letters spring out like jelly, the lotus
           bursts open, rings and a splash run out over the water, a soft gold light, and a shine over the gold
    hit    (free spins start) the letters jump up at you and land back, as the wooden letters' hits; the pad stays
  static/assets/spines/fs/fs.atlas, fs.webp    its pictures. No mipmaps, as the still has none: they look the same
  static/assets/symbols/S.webp      the still: its parts at rest, laid over one another. (Not the folders'
                                    export/swamp_fs_still.png, the flat picture they were cut from: the pad's rim, painted on
                                    where it was hidden, is up to 2 px off it here and there, and would tick as the land ends.)

The .blends (the same objects, pictures and rest pose in both: checked) have no armature, but objects on handles:
- `pad_ctrl`, with the pad and the letters' shadows on it (`shade`; both ripple: the shape keys Rim A and B), the lotus
  (`flower`: Open, Flutter A and B) and two water drops;
- `ctrl_F`, `ctrl_S`, each letter's, with its four pictures (README: _real, _joint, _back, _fill), bent alike by a Simple
  Deform, and in the land the shine (`Shine` in _real's material);
- only in the land, flat cards: the glow, two rings, 16 drops of the splash.
A material's `Fade` is its opacity. 1 unit = 100 px of the symbol, whose middle is at 0.

How it becomes a skeleton (the .blends are opened only, never saved):
- Bones: the handles, the lotus and the drops, moved, turned and sized as Blender has them.
- A shape key is a bone too, on what it bends, that only grows: 1 + the key's value times. A point takes its share of the
  shift from that bone (its place on it: the shift by the bone's weight), and the rest from the part's own, so it is
  exactly where Blender's has it, whatever the value.
- The bend moves each row across a letter rigidly (checked), so a letter has a bone for every few of its rows, and a point
  rides its row's.
- Meshes: as few of Blender's points as keep them within TOL px of it at every frame (spine_mesh.py; the letters: ROWS).
- The shine, a soft slanting band of light over the gold: the gold's own shape in the light's colour, SHINE_STEPS times
  over, each clipped to a narrower band than the one before, which adds up to the band's softness.
- Keys: every Blender frame, thinned to those a straight line can't do without (KEY_TOL). What can't be seen has no picture
  in its slot, so it costs nothing.

Run in Blender after the .blends change (~10 s), from apps/swamp-fever:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python-exit-code 1 --python art-source/fs-spine.py
  ... -- <check.json>    also writes where Blender has every point and how opaque every slot is, at every frame, to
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

ASSETS = os.path.join(os.path.dirname(HERE), "static", "assets")
OUT = os.path.join(ASSETS, "spines", "fs")
BLENDER_STUFF = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff")
SYMBOL, NAME = "S", "fs"
ANIMATIONS = ("land", "hit")
CELL = 256           # px: the still, the cell (constants' SYMBOL_SIZE)
PPU = 100            # px per Blender unit
IMPACT = 0.1         # s into the land it first hits the board: constants' LAND_IMPACT_MS
TOL = 0.2            # px a mesh's point may be off Blender's, at any frame
KEY_TOL = 0.04       # px a key left out may move any point
ALPHA_TOL = 0.5 / 255
STILL = 0.02         # px: this near its place it is at rest
UNSEEN = 1 / 255     # an opacity (or a size) under this isn't drawn
PAGE_W, PAGE_MOST = 1024, 1024
QUALITY = 95         # as symbols.py's
# how many times smaller than in Blender the pictures are in the atlas: the parts (6 x the symbol's px there) then 2 x,
# as the premiums'; the soft light and the rings, which have no edges, less
SHRINK = {"glow": 4, "ring": 3}
SHRINK_PART = 3
LETTERS = ("F", "S")
CARDS = ("fill", "back", "joint", "real")
ROWS = 8             # a letter's rows with a bone of their own
COLUMNS = 9          # and its meshes' columns
RIPPLES = {"pad": ("Rim A", "Rim B"), "flower": ("Open", "Flutter A", "Flutter B")}
RIPPLE_BONES = {"Rim A": "rim_a", "Rim B": "rim_b", "Open": "petals_open", "Flutter A": "petals_a", "Flutter B": "petals_b"}
# the shine, as build_scene.py's material has it: `Shine` 0 .. 1 is where its middle is, the picture's width being 1 (at
# 0.02 + 1.5 x that along its bottom edge), how far it leans, half its width, how strong it is and its colour
SHINE = {"from": 0.02, "across": 1.5, "lean": 0.42, "half": 0.085, "strong": 0.8, "color": (1.0, 0.985, 0.86)}
SHINE_STEPS = 5       # (each is clipped again every frame, which costs)

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []


# ---------------------------------------------------------------- reading a .blend
def image_of(ob):
    return next(n.image for n in ob.active_material.node_tree.nodes if n.type == "TEX_IMAGE")


def pixels_of(ob):
    """An object's picture (float RGBA, straight, row 0 = top)"""
    image = image_of(ob)
    width, height = image.size
    pixels = np.empty(width * height * 4, np.float32)
    image.pixels.foreach_get(pixels)
    return pixels.reshape(height, width, 4)[::-1].copy()


def value_of(ob, name):
    """What a material's value is now (None: it has none)"""
    node = ob.active_material.node_tree.nodes.get(name)
    return node and node.outputs[0].default_value


def points_of(coords):
    co = np.empty(len(coords) * 3)
    coords.foreach_get("co", co)
    return co.reshape(-1, 3)[:, [0, 2]] * PPU


def evaluated(ob):
    """Where Blender itself has an object's points now: on the object, and on the symbol, px"""
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = ev.to_mesh()
    co = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", co)
    ev.to_mesh_clear()
    co = co.reshape(-1, 3)
    world = np.array(ob.matrix_world)
    return co[:, [0, 2]] * PPU, (co @ world[:3, :3].T + world[:3, 3])[:, [0, 2]] * PPU


def pose_of(ob):
    """An object's (x, y, turn, wide, tall) on its parent"""
    assert ob.rotation_mode == "XYZ" and np.allclose(ob.matrix_parent_inverse, np.eye(4)), ob.name
    assert abs(ob.rotation_euler.x) + abs(ob.rotation_euler.z) < 1e-6, ob.name
    return (ob.location.x * PPU, ob.location.z * PPU, -math.degrees(ob.rotation_euler.y), ob.scale.x, ob.scale.z)


def grid_of(ob):
    """A card's points by row (from the top) and column, and where its rows and columns are in its picture, px"""
    mesh = ob.data
    width, height = image_of(ob).size
    uv, at = np.empty(len(mesh.loops) * 2), np.empty(len(mesh.loops), int)
    mesh.uv_layers.active.data.foreach_get("uv", uv)
    mesh.loops.foreach_get("vertex_index", at)
    of_point = np.zeros((len(mesh.vertices), 2))
    of_point[at] = uv.reshape(-1, 2)
    us, vs = (np.unique(np.round(of_point[:, i], 5)) for i in (0, 1))
    assert len(us) * len(vs) == len(of_point), "%s isn't a grid" % ob.name
    grid = np.empty((len(vs), len(us)), int)
    grid[len(vs) - 1 - np.searchsorted(vs, np.round(of_point[:, 1], 5)), np.searchsorted(us, np.round(of_point[:, 0], 5))] = np.arange(len(of_point))
    return grid, us * width, (1 - vs[::-1]) * height


HANDLED = {"pad": "pad_ctrl", "shade": "pad_ctrl", "flower": "pad_ctrl", "drop_1": "pad_ctrl", "drop_2": "pad_ctrl"} | {
    "%s_%s" % (k, card): "ctrl_" + k for k in LETTERS for card in CARDS}


def read(animation):
    """What a .blend holds: its cards (picture, grid, rest, order) and what everything does at every frame"""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(BLENDER_STUFF, "swamp_%s_%s.blend" % (NAME, animation)))
    scene = bpy.context.scene
    fps = scene.render.fps / scene.render.fps_base
    obs = {ob.name: ob for ob in bpy.data.objects if ob.type == "MESH"}
    flying = [name for name in obs if name not in HANDLED]
    assert set(HANDLED) <= set(obs) and all(n == "glow" or n.startswith(("ring_", "splash_")) for n in flying), flying
    assert animation == "land" or not flying
    for name, ob in obs.items():
        assert (ob.parent.name if ob.parent else None) == HANDLED.get(name), "%s is on %s" % (name, ob.parent)
        assert value_of(ob, "Coverage") == 0 and [m.type for m in ob.modifiers] == ["SIMPLE_DEFORM"] * (name[0] in LETTERS), name
        keys = [k.name for k in ob.data.shape_keys.key_blocks[1:]] if ob.data.shape_keys else []
        assert keys == list(RIPPLES.get({"shade": "pad"}.get(name, name), ())), "%s: %s" % (name, keys)
    movers = {"pad": bpy.data.objects["pad_ctrl"]} | {n: obs[n] for n in ("flower", "drop_1", "drop_2")} | {
        "letter_" + k: bpy.data.objects["ctrl_" + k] for k in LETTERS} | {n: obs[n] for n in flying}
    scene.frame_set(scene.frame_end)
    out = dict(animation=animation, fps=fps, flying=flying, poses={m: [] for m in movers}, ripples={r: [] for r in RIPPLE_BONES},
               fades={n: [] for n in obs}, shine={k: [] for k in LETTERS}, bent={k: [] for k in LETTERS}, seen={n: [] for n in obs})
    out["order"] = sorted(obs, key=lambda n: -obs[n].matrix_world.translation.y)              # (back to front)
    out["cards"] = {}
    for name, ob in obs.items():
        basis = ob.data.shape_keys.key_blocks if ob.data.shape_keys else None
        rest = points_of(basis[0].data if basis else ob.data.vertices)
        out["cards"][name] = dict(image=image_of(ob).name, pixels=pixels_of(ob), grid=grid_of(ob), rest=rest,
                                  shifts={k.name: points_of(k.data) - rest for k in basis[1:]} if basis else {})
    for frame in range(scene.frame_start, scene.frame_end + 1):
        scene.frame_set(frame)
        for name, ob in movers.items():
            out["poses"][name].append(pose_of(ob))
        for part, names in RIPPLES.items():
            for r in names:
                out["ripples"][r].append(obs[part].data.shape_keys.key_blocks[r].value)
                assert part != "pad" or obs["shade"].data.shape_keys.key_blocks[r].value == out["ripples"][r][-1]
        for name, ob in obs.items():
            fade = value_of(ob, "Fade")
            out["fades"][name].append(1.0 if fade is None else min(1.0, max(0.0, fade)))
            on_it, there = evaluated(ob)
            out["seen"][name].append(there)
            if name[-5:] == "_real":
                out["bent"][name[0]].append(on_it)
                out["shine"][name[0]].append(value_of(ob, "Shine") or 0.0)
        for k in LETTERS:                                                   # (its four cards bent alike)
            one = out["seen"][k + "_real"][-1]
            assert all(np.abs(out["seen"]["%s_%s" % (k, card)][-1] - one).max() < 1e-3 for card in CARDS), "%s bends apart" % k
    for table in ("poses", "ripples", "fades", "shine", "bent", "seen"):
        out[table] = {name: np.array(v) for name, v in out[table].items()}
    out["times"] = np.arange(scene.frame_end - scene.frame_start + 1) / fps
    return out


runs = {animation: read(animation) for animation in ANIMATIONS}
land, hit = runs["land"], runs["hit"]
cards = land["cards"]

# ---------------------------------------------------------------- the same symbol in both, at rest at their ends
assert [n for n in land["order"] if n in HANDLED] == hit["order"], "drawn in another order"
for name in HANDLED:
    a, b = cards[name], hit["cards"][name]
    assert np.array_equal(a["pixels"], b["pixels"]) and all(np.array_equal(x, y) for x, y in zip(a["grid"], b["grid"])), name
    assert np.allclose(a["rest"], b["rest"], atol=1e-3), name
    assert all(np.allclose(a["shifts"][r], b["shifts"][r], atol=1e-3) for r in a["shifts"]), name
    rest = hit["seen"][name][0]
    for where, run, frame in (("the land's end", land, -1), ("the hit's end", hit, -1)):
        off = np.abs(run["seen"][name][frame] - rest).max()
        assert off < STILL, "%s isn't at rest at %s (%.3f px)" % (name, where, off)
        assert run["fades"][name][frame] == hit["fades"][name][0] in (0, 1), name
setup = {bone: poses[0] for bone, poses in hit["poses"].items()}
for bone, (x, y, turn, wide, tall) in setup.items():
    assert abs(turn) < 1e-3 and abs(wide - 1) + abs(tall - 1) < 1e-5, "%s is turned or sized at rest" % bone
assert all(abs(v[0]) < 1e-6 for v in hit["ripples"].values())
foot = land["poses"]["pad"][:, 1] - CELL / 2 * land["poses"]["pad"][:, 4] + CELL / 2         # px over the board
impact = land["times"][np.nonzero(np.abs(foot) < STILL)[0][0]]
assert foot[0] > 1 and abs(impact - IMPACT) < 1e-4, "it lands at %.4f s: change LAND_IMPACT_MS" % impact


# ---------------------------------------------------------------- pictures
def smaller(pixels, times):
    """A picture averaged down (its edges with their own opacity)"""
    height, width = pixels.shape[:2]
    assert height % times == 0 and width % times == 0
    pre = pixels.astype(np.float64)
    pre[..., :3] *= pre[..., 3:]
    pre = pre.reshape(height // times, times, width // times, times, 4).mean((1, 3))
    return np.dstack([pre[..., :3] / np.maximum(pre[..., 3:], 1e-6), pre[..., 3]])


def cut(pixels, times):
    """The piece of a picture that shows and 2 px of the atlas round it, on whole ones: (x0, y0, x1, y1)"""
    height, width = pixels.shape[:2]
    ys, xs = np.nonzero(pixels[..., 3] > 0.5 / 255)
    margin = 2 * times
    x0, y0 = (max(0, v - margin) // times * times for v in (xs.min(), ys.min()))
    x1, y1 = (min(size, -(-(v + 1 + margin) // times) * times) for v, size in ((xs.max(), width), (ys.max(), height)))
    return x0, y0, x1, y1


def places_of(card):
    """The picture's px to the card's own (its handle in the middle, y up)"""
    grid, X, Y = card["grid"]
    rest = card["rest"]
    (ax, ay), (bx, by) = rest[grid[0, 0]], rest[grid[-1, -1]]
    return lambda x, y: (ax + (x - X[0]) * (bx - ax) / (X[-1] - X[0]), ay + (y - Y[0]) * (by - ay) / (Y[-1] - Y[0]))


regions, skin, points = {}, {}, {}      # points: slot -> where Blender has what it draws, from a run and a frame


def plain(slot, name, path, times):
    """A picture on one bone, as it is"""
    card = cards[name]
    x0, y0, x1, y1 = cut(card["pixels"], times)
    if path not in regions:
        regions[path] = smaller(card["pixels"][y0:y1, x0:x1], times)
    (left, top), (right, bottom) = (places_of(card)(*p) for p in ((x0, y0), (x1, y1)))
    skin[slot] = {path: {"path": path, "x": round((left + right) / 2, 3), "y": round((top + bottom) / 2, 3),
                         "width": round(right - left, 3), "height": round(top - bottom, 3)}}
    # (its corners, from where its card's are)
    grid = card["grid"][0]
    a, b, c = card["rest"][[grid[-1, 0], grid[-1, -1], grid[0, 0]]]
    share = [((x - a[0]) / (b[0] - a[0]), (y - a[1]) / (c[1] - a[1])) for x, y in ((left, bottom), (left, top), (right, top), (right, bottom))]

    def where(run, frame):
        A, B, C = run["seen"][name][frame][[grid[-1, 0], grid[-1, -1], grid[0, 0]]]
        return np.array([A + (B - A) * u + (C - A) * v for u, v in share])
    points[slot] = where
    return path


def mesh(slot, name, pixels, corners, triangles, x_y, on_bones):
    """A bent picture: its corners (points of Blender's grid), where each is on which bones and how much: on_bones"""
    x0, y0, x1, y1 = cut(pixels, SHRINK_PART)
    regions[slot] = smaller(pixels[y0:y1, x0:x1], SHRINK_PART)
    vertices = []
    for p in corners:
        on = on_bones(p)
        vertices.append(len(on))
        for bone, (x, y), weight in on:
            vertices += [bone_index[bone], round(float(x), 3), round(float(y), 3), weight]
    uvs = [round(float(v), 5) for x, y in x_y for v in ((x - x0) / (x1 - x0), (y - y0) / (y1 - y0))]
    assert min(uvs) >= -1e-6 and max(uvs) <= 1 + 1e-6, "%s reaches out of its picture" % slot
    skin[slot] = {slot: {"type": "mesh", "path": slot, "uvs": uvs, "triangles": triangles, "vertices": vertices,
                         "width": int(x1 - x0), "height": int(y1 - y0)}}
    points[slot] = lambda run, frame: run["seen"][name][frame][corners]


# ---------------------------------------------------------------- bones
bones = [{"name": "root"}]
bone_index = {"root": 0}


def bone(name, parent="root", x=0.0, y=0.0):
    bone_index[name] = len(bones)
    bones.append({"name": name, "parent": parent} | {k: round(float(v), 3) for k, v in (("x", x), ("y", y)) if abs(v) > 5e-4})


bone("pad", "root", *setup["pad"][:2])
for name in ("flower", "drop_1", "drop_2"):
    bone(name, "pad", *setup[name][:2])
for part, names in RIPPLES.items():
    for r in names:
        bone(RIPPLE_BONES[r], part)
rows = {}
for k in LETTERS:
    bone("letter_" + k, "root", *setup["letter_" + k][:2])
    grid = cards[k + "_real"]["grid"][0]
    rows[k] = [int(round(j)) for j in np.linspace(0, len(grid) - 1, ROWS)]
    for n, j in enumerate(rows[k]):
        bone("%s_row%d" % (k, n), "letter_" + k, 0, cards[k + "_real"]["rest"][grid[j, 0], 1])
    bone("shine_" + k, "letter_" + k)
for name in land["flying"]:
    bone(name)

# ---------------------------------------------------------------- the pad, its shadows and the lotus: meshes that ripple
notes = []
for name in ("pad", "shade", "flower"):
    card = cards[name]
    part = "flower" if name == "flower" else "pad"
    grid, X, Y = card["grid"]
    moved = np.concatenate([run["seen"][name] for run in runs.values()])[:, grid]
    box = crop_of(card["pixels"][..., 3] * (card["pixels"][..., 3] > 0.5 / 255), X, Y, 0)
    show = showing_cells(card["pixels"][..., 3], X, Y, box, 0)
    places, triangles, worst, _ = quadtree_mesh(moved, box, show, TOL)
    corners = [grid[j, i] for j, i in places]
    x0, y0, x1, y1 = cut(card["pixels"], SHRINK_PART)
    # (the outermost lines of the grid can be a little further out than the picture's piece: in to its edge)
    x_y = np.array([(X[i], Y[j]) for j, i in places])
    held = np.clip(x_y, (x0, y0), (x1, y1))
    to_card = places_of(card)
    pulled = np.array([to_card(*p) for p in held]) - card["rest"][corners]
    share = {3: 0.25, 2: 0.25}[len(RIPPLES[part])]                          # (a ripple bone's weight, the part's own: the rest)
    own = 1 - share * len(RIPPLES[part])
    at = {p: n for n, p in enumerate(corners)}

    def on_bones(p, card=card, part=part, share=share, own=own, pulled=pulled, at=at):
        shifts = card["shifts"]
        rest = card["rest"][p] + pulled[at[p]] - sum(shifts[r][p] for r in shifts)
        return [(part, rest / own, own)] + [(RIPPLE_BONES[r], shifts[r][p] / share, share) for r in shifts]
    mesh(name, name, card["pixels"], corners, triangles, held, on_bones)
    seen = points[name]
    points[name] = lambda run, frame, seen=seen, pulled=pulled: seen(run, frame) + pulled
    notes.append("%s %d points, %.2f px off, held in %.2f px" % (name, len(corners), worst, np.abs(pulled).max()))
for name in ("drop_1", "drop_2"):
    plain(name, name, name, SHRINK_PART)

# ---------------------------------------------------------------- the letters: meshes whose rows are rigid
row_poses = {}
worst = 0.0
for k in LETTERS:
    real = cards[k + "_real"]
    grid, X, Y = real["grid"]
    J = rows[k]
    I = [int(round(i)) for i in np.linspace(0, len(X) - 1, COLUMNS)]
    for card in CARDS:
        assert all(np.array_equal(a, b) for a, b in zip(cards["%s_%s" % (k, card)]["grid"], real["grid"]))
    for animation, run in runs.items():
        bent = run["bent"][k]
        for n, j in enumerate(J):
            rest, there = real["rest"][grid[j]], bent[:, grid[j]]
            d = there[:, -1] - there[:, 0]
            turn = np.arctan2(d[:, 1], d[:, 0])
            c, s = np.cos(turn), np.sin(turn)
            turned = np.stack([c[:, None] * rest[:, 0], s[:, None] * rest[:, 0]], -1)          # (about the row's middle bone)
            place = (there - turned).mean(1)
            off = np.abs(there - turned - place[:, None]).max()
            assert off < 2e-3, "%s's row %d isn't rigid (%.4f px)" % (k, j, off)
            row_poses[animation, "%s_row%d" % (k, n)] = np.column_stack([place, np.degrees(turn), np.ones((len(turn), 2))])
        # every point of Blender's grid against the mesh's straight lines, on the symbol
        W = run["seen"][k + "_real"][:, grid]
        for a, b in zip(J, J[1:]):
            for c, d in zip(I, I[1:]):
                v, u = np.mgrid[0 : b - a + 1, 0 : d - c + 1]
                v, u = (v / (b - a))[None, ..., None], (u / (d - c))[None, ..., None]
                A, B, C, D = (W[:, j, i][:, None, None] for j, i in ((a, c), (a, d), (b, d), (b, c)))
                q = np.where(u >= v, A + (B - A) * u + (C - B) * v, A + (C - D) * u + (D - A) * v)
                worst = max(worst, np.hypot(*np.moveaxis(q - W[:, a : b + 1, c : d + 1], -1, 0)).max())
    # the gold in the light's colour, for the shine: as opaque as the material has it (by the picture's red)
    pixels = real["pixels"]
    gold = np.clip(pixels[..., 0] * 3 - 1.6, 0, 1) * pixels[..., 3]
    lit = np.dstack([np.broadcast_to(np.array(SHINE["color"]), (*gold.shape, 3)), gold]).astype(np.float32)
    for card in CARDS + ("shine",):
        slot = "%s_%s" % (k, card)
        pixels = lit if card == "shine" else cards[slot]["pixels"]
        x0, y0, x1, y1 = cut(pixels, SHRINK_PART)
        # the cells that show, each cut to the picture's piece: Blender's rows, and columns anywhere (a row is rigid)
        ys, xs = np.nonzero(pixels[..., 3] > 0.5 / 255)
        assert Y[0] <= ys.min() and ys.max() < Y[-1] and X[0] <= xs.min() and xs.max() < X[-1], "%s reaches off its card" % slot
        x0, y0, x1, y1 = max(x0, X[0]), max(y0, Y[0]), min(x1, X[-1]), min(y1, Y[-1])
        # (the shine's, drawn SHINE_STEPS times and hardly bent by then, coarser)
        cols = [x0] + [X[i] for i in (I[::4] if card == "shine" else I) if x0 < X[i] < x1] + [x1]
        used, triangles = {}, []
        for n in range(len(J) - 1):
            top, bottom = max(y0, Y[J[n]]), min(y1, Y[J[n + 1]])
            for left, right in zip(cols, cols[1:]):
                if top >= bottom or not (pixels[math.floor(top) : math.ceil(bottom), math.floor(left) : math.ceil(right), 3] > 0.5 / 255).any():
                    continue
                a, b, c, d = (used.setdefault((n, y, x), len(used)) for y, x in ((top, left), (top, right), (bottom, right), (bottom, left)))
                triangles += [a, b, c, a, c, d]
        to_card = places_of(real)

        # a point between two of the rows rides both, by how near it is (exact on a row)
        def between(n, y, Y=Y, J=J):
            t = (y - Y[J[n]]) / (Y[J[n + 1]] - Y[J[n]])
            return [(m, w) for m, w in ((n, 1 - t), (n + 1, t)) if w > 1e-9]
        # (the same corner from the rows above and below it is one)
        merged, order = {}, []
        for n, y, x in used:
            on = between(n, y)
            key = (round(float(x), 3), round(float(y), 3))
            if key not in merged:
                merged[key] = len(order)
                order.append((x, y, on))
        index = {used[u]: merged[round(float(u[2]), 3), round(float(u[1]), 3)] for u in used}
        triangles = [index[t] for t in triangles]

        def on_bones(p, k=k, to_card=to_card, order=order, real=real, grid=grid, J=J):
            x, y, on = order[p]
            px, py = to_card(x, y)
            return [("%s_row%d" % (k, m), (px, py - real["rest"][grid[J[m], 0], 1]), round(float(w), 4)) for m, w in on]
        mesh(slot, slot, pixels, list(range(len(order))), triangles, [(x, y) for x, y, _ in order], on_bones)

        # where Blender has it: between the points of its grid round it
        def where(run, frame, k=k, order=order, X=X, Y=Y, grid=grid):
            W = run["seen"][k + "_real"][frame]
            out = []
            for x, y, _ in order:
                i, j = min(int(np.searchsorted(X, x, "right")) - 1, len(X) - 2), min(int(np.searchsorted(Y, y, "right")) - 1, len(Y) - 2)
                u, v = (x - X[i]) / (X[i + 1] - X[i]), (y - Y[j]) / (Y[j + 1] - Y[j])
                out.append((1 - v) * ((1 - u) * W[grid[j, i]] + u * W[grid[j, i + 1]]) + v * ((1 - u) * W[grid[j + 1, i]] + u * W[grid[j + 1, i + 1]]))
            return np.array(out)
        points[slot] = where
        notes.append("%s %d points" % (slot, len(order)))
assert worst < TOL, "the letters' rows are too far apart: %.3f px" % worst
notes.append("the letters' rows %.2f px off" % worst)

# ---------------------------------------------------------------- the flying cards
picture_on = {}
for name in land["flying"]:
    kind = "glow" if name == "glow" else "ring" if name.startswith("ring_") else "drop_2"
    assert kind != "drop_2" or cards[name]["image"] == cards["drop_2"]["image"]
    picture_on[name] = plain(name, name, kind, SHRINK.get(kind, SHRINK_PART))

# ---------------------------------------------------------------- slots, back to front, the shine's over each letter
# how far from its middle each step of the shine reaches (narrower and narrower), and how opaque it is: together, over one
# another, the material's soft band (a smoothstep), its strength in even steps
levels = [SHINE["strong"] * n / SHINE_STEPS for n in range(SHINE_STEPS + 1)]
opaque = [1 - (1 - b) / (1 - a) for a, b in zip(levels, levels[1:])]
fine = np.linspace(0, 1, 4001)
reaches = [SHINE["half"] * (1 - np.interp((n + 0.5) / SHINE_STEPS, fine * fine * (3 - 2 * fine), fine)) for n in range(SHINE_STEPS)]
slots = []
for name in land["order"]:
    of = "root" if name in ("pad", "shade", "flower") or name[0] in LETTERS else name
    slots.append({"name": name, "bone": of})
    if name in HANDLED and hit["fades"][name][0] == 1:
        slots[-1]["attachment"] = name
    if name[-5:] != "_real":
        continue
    k = name[0]
    lit = skin.pop(k + "_shine")[k + "_shine"]
    where = points.pop(k + "_shine")
    mx, my = setup["letter_" + k][:2]
    for n in range(SHINE_STEPS):
        band, light = "%s_band%d" % (k, n), "%s_shine%d" % (k, n)
        slots += [{"name": band, "bone": "shine_" + k}, {"name": light, "bone": "root"}]
        # (its edges, on the bone that takes it across: at 0 its middle is on the picture's bottom left corner)
        corner = lambda side, y: (side * reaches[n] * CELL - SHINE["lean"] * (y + CELL / 2) - CELL / 2 - mx, y - my)
        far = CELL / 2 + 8
        edges = [corner(-1, -far), corner(-1, far), corner(1, far), corner(1, -far)]
        skin[band] = {"band": {"type": "clipping", "end": light, "vertexCount": 4, "vertices": [round(float(v), 3) for p in edges for v in p]}}
        skin[light] = {"shine": lit | {"color": "ffffff%02x" % round(opaque[n] * 255)}}
        points[light] = where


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


def at_time(time, **more):
    return ({"time": round(float(time), 4)} if time > 0 else {}) | more


def timeline(times, values, tolerance, names, digits=4):
    return [at_time(times[i], **{n: round(float(v), digits) or 0 for n, v in zip(names, values[i])}) for i in keep(times, values, tolerance)]


def bone_keys_of(times, poses, rest, reach):
    """A bone's keys from its (x, y, turn, wide, tall) a frame; reach: how far from it the furthest thing it moves is"""
    out = {}
    turns = np.degrees(np.unwrap(np.radians(poses[:, 2:3]), axis=0))
    if np.abs(turns).max() > math.degrees(KEY_TOL / reach) / 2:
        out["rotate"] = timeline(times, turns, math.degrees(KEY_TOL / reach), ["value"])
    moves = poses[:, :2] - np.asarray(rest)
    if np.abs(moves).max() > KEY_TOL / 2:
        out["translate"] = timeline(times, moves, KEY_TOL, ["x", "y"], 3)
    if np.abs(poses[:, 3:] - 1).max() > KEY_TOL / reach / 2:
        out["scale"] = timeline(times, poses[:, 3:], KEY_TOL / reach, ["x", "y"], 5)
    return out


def showing(seen):
    """The stretches of frames something shows in: (first, the first after it)"""
    edges = np.nonzero(np.diff(np.concatenate([[False], seen, [False]]).astype(int)))[0]
    return [(int(a), int(b)) for a, b in zip(edges[::2], edges[1::2])]


reach = {"pad": 135, "flower": 70, "drop_1": 12, "drop_2": 8} | {"letter_" + k: 100 for k in LETTERS}
of_row = {"%s_row%d" % (k, n): 65 for k in LETTERS for n in range(ROWS)}
animations = {}
for animation, run in runs.items():
    # until it is still
    busy = np.any([np.abs(run["seen"][n] - run["seen"][n][-1]).max((1, 2)) > STILL for n in HANDLED] +
                  [v != v[-1] for n, v in run["fades"].items()], 0)
    last = int(np.nonzero(busy)[0][-1]) + 2
    times = run["times"][:last]
    run["length"] = last
    bone_keys, slot_keys = {}, {}
    for name, far in reach.items():
        bone_keys[name] = bone_keys_of(times, run["poses"][name][:last], setup[name][:2], far)
    for part, names in RIPPLES.items():
        for r in names:
            size = 1 + run["ripples"][r][:last]
            far = np.abs(cards[part]["shifts"][r]).max()
            if np.abs(size - 1).max() * far > KEY_TOL / 2:
                bone_keys[RIPPLE_BONES[r]] = {"scale": timeline(times, np.column_stack([size, size]), KEY_TOL / far, ["x", "y"], 5)}
    for name, far in of_row.items():
        poses = row_poses[animation, name][:last]
        k, n = name[0], int(name[5:])
        rest = (0, cards[k + "_real"]["rest"][cards[k + "_real"]["grid"][0][rows[k][n], 0], 1])
        bone_keys[name] = bone_keys_of(times, poses, rest, far)
    run["on"] = {}
    for name in HANDLED:
        v = run["fades"][name][:last]
        at_rest = hit["fades"][name][0]
        keys = {}
        if v.min() <= UNSEEN:
            on = showing(v > UNSEEN)
            swaps = [] if not (at_rest and on and on[0][0] == 0) else [None]
            for a, b in on:
                if not (a == 0 and at_rest):
                    swaps.append(at_time(times[max(a - 1, 0)], name=name))
                if b < last:
                    swaps.append(at_time(times[b], name=None))
            swaps = [s for s in swaps if s]
            if swaps:
                keys["attachment"] = swaps
        if np.abs(v - 1).max() > ALPHA_TOL and v.max() > UNSEEN:
            keys["alpha"] = timeline(times, v[:, None], ALPHA_TOL, ["value"])
        if keys:
            slot_keys[name] = keys
    for name in run["flying"]:                                              # (from when it shows, on to where it was going, gone by then)
        poses, v = run["poses"][name], run["fades"][name]
        ((a, b),) = showing((v > UNSEEN) & (poses[:, 3] * CELL > UNSEEN * CELL))
        assert b < last, "%s still flies when it is still" % name
        flight = np.vstack([poses[a:b], 2 * poses[b - 1] - poses[b - 2]])
        flight[-1, 3:] = np.maximum(flight[-1, 3:], 0)
        v = np.append(v[a:b], 0.0 if v[b - 1] < 1 else 1.0)
        t = times[a : b + 1]
        kind = picture_on[name]
        half = skin[name][kind]["width"] / 2 * flight[:, 3].max()
        bone_keys[name] = {"translate": timeline(t, flight[:, :2], KEY_TOL, ["x", "y"], 3),
                           "scale": timeline(t, flight[:, 3:], 2 * KEY_TOL * flight[:, 3].max() / max(half, 1), ["x", "y"], 5)}
        if np.abs(flight[:, :2]).max() < KEY_TOL / 2:
            del bone_keys[name]["translate"]
        slot_keys[name] = {"attachment": [at_time(t[0], name=kind), at_time(t[-1], name=None)]}
        if v.min() < 1:
            slot_keys[name]["alpha"] = timeline(t, v[:, None], ALPHA_TOL, ["value"])
        run["on"][name] = (a, b)
    for k in LETTERS:                                                       # (the shine on its way over the letter)
        v = run["shine"][k]
        going = np.nonzero((v > 0) & (v < 1))[0]
        if not len(going):
            continue
        a, b = going[0] - 1, going[-1] + 1
        t = times[a : b + 1]
        at = (SHINE["from"] + SHINE["across"] * v[a : b + 1]) * CELL
        bone_keys["shine_" + k] = {"translate": timeline(t, np.column_stack([at, 0 * at]), KEY_TOL, ["x", "y"], 3)}
        for n in range(SHINE_STEPS):
            for slot, what in (("%s_band%d" % (k, n), "band"), ("%s_shine%d" % (k, n), "shine")):
                slot_keys[slot] = {"attachment": [at_time(t[0], name=what), at_time(t[-1], name=None)]}
                run["on"][slot] = (a, b)
    bone_keys = {b: keys for b, keys in bone_keys.items() if keys}
    animations[animation] = {"slots": slot_keys, "bones": bone_keys}
    notes.append("%s %.3f s, %d keys" % (animation, times[-1], sum(len(k) for s in (*bone_keys.values(), *slot_keys.values()) for k in s.values())))

skeleton = {
    "skeleton": {"spine": "4.2.40", "x": -CELL / 2, "y": -CELL / 2, "width": CELL, "height": CELL, "fps": 60},
    "bones": bones,
    "slots": slots,
    "skins": [{"name": "default", "attachments": skin}],
    "animations": animations,
}
os.makedirs(OUT, exist_ok=True)
path = os.path.join(OUT, SYMBOL + ".json")
with open(path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(skeleton, f, separators=(",", ":"))
print("SYMBOL %s: %d bones, %d slots, %d KB; %s" % (SYMBOL, len(bones), len(slots), os.path.getsize(path) // 1024, "; ".join(notes)))

# ---------------------------------------------------------------- the page
orders = [sorted(regions, key=key) for key in (lambda n: (-regions[n].shape[0], n), lambda n: (-regions[n].shape[1], n),
                                               lambda n: (-regions[n].shape[0] * regions[n].shape[1], n))]
placed, height = min((skyline_pack([(n, regions[n]) for n in order], PAGE_W) for order in orders), key=lambda p: p[1])
print("PAGE %d x %d: %s" % (PAGE_W, height, ", ".join("%s %dx%d" % (n, r.shape[1], r.shape[0]) for n, r in regions.items())))
assert height <= PAGE_MOST, "the pictures don't fit the page"
page_h = -(-height // 4) * 4
page = np.zeros((page_h, PAGE_W, 4), np.uint8)
for picture, (x, y, w, h) in placed.items():
    page[y : y + h, x : x + w] = np.clip(np.round(regions[picture] * 255), 0, 255)


def write_webp(path, pixels):
    spec = oiio.ImageSpec(pixels.shape[1], pixels.shape[0], 4, oiio.UINT8)
    spec.attribute("oiio:UnassociatedAlpha", 1)
    spec.attribute("compression", "webp:%d" % QUALITY)
    out = oiio.ImageOutput.create(path)
    assert out.open(path, spec), out.geterror()
    out.write_image(pixels)
    out.close()


write_webp(os.path.join(OUT, NAME + ".webp"), page)
with open(os.path.join(OUT, NAME + ".atlas"), "w", encoding="utf-8", newline="\n") as f:
    f.write("%s.webp\n\tsize: %d, %d\n\tfilter: Linear, Linear\n" % (NAME, PAGE_W, page_h))
    for picture in sorted(placed):
        f.write("%s\n\tbounds: %d, %d, %d, %d\n" % ((picture,) + placed[picture]))
print(", ".join("%s %.0f KB" % (file, os.path.getsize(os.path.join(OUT, file)) / 1024) for file in sorted(os.listdir(OUT))))

# ---------------------------------------------------------------- the still: the parts at rest, where their pictures have them
still = 0
for name in hit["order"]:
    card = cards[name]
    grid, X, Y = card["grid"]
    height, width = card["pixels"].shape[:2]
    there = np.array([(X[0] / width - 0.5, 0.5 - Y[0] / height), (X[-1] / width - 0.5, 0.5 - Y[-1] / height)]) * CELL
    assert np.abs(hit["seen"][name][0][[grid[0, 0], grid[-1, -1]]] - there).max() < STILL, "%s isn't where its picture has it" % name
    alpha = card["pixels"][..., 3:].astype(np.float64) * hit["fades"][name][0]
    still = np.dstack([card["pixels"][..., :3] * alpha, alpha]) + still * (1 - alpha)
times_ = still.shape[0] // CELL
still = still.reshape(CELL, times_, CELL, times_, 4).mean((1, 3))
still = np.dstack([still[..., :3] / np.maximum(still[..., 3:], 1e-6), still[..., 3]])
write_webp(os.path.join(ASSETS, "symbols", SYMBOL + ".webp"), np.clip(np.round(still * 255), 0, 255).astype(np.uint8))

if args:                                                                    # Blender's own places and opacities
    check = {SYMBOL: {}}
    for animation, run in runs.items():
        table = check[SYMBOL][animation] = {}
        for frame in range(run["length"]):
            now = table[round(float(run["times"][frame]), 5)] = {}
            for slot in points:
                if slot in HANDLED:
                    alpha = run["fades"][slot][frame]
                elif slot in run["on"]:
                    a, b = run["on"][slot]
                    if not a <= frame < b:
                        continue
                    alpha = run["fades"][slot][frame] if slot in run["fades"] else 1.0
                else:
                    continue
                now[slot] = [round(float(alpha), 4), np.round(points[slot](run, frame), 3).ravel().tolist()]
    with open(args[0], "w", encoding="utf-8") as f:
        json.dump(check, f)
