"""The FS symbol, S (the scatter: 3 or more start free spins): the user's gold F and S on a stone circle with red
mushrooms (2026-12-18: "add the fs drop and hit its the bonus symbol": blender stuff/fs_drop.blend and fs_hit.blend; how
each is cut, rigged and moved: blender stuff/folders/<name>/README.md), as one Spine skeleton with its `land` (the drop:
the same fall and bounces as the premiums' lands, the stone thumping a little and the letters squashing like jelly) and
its `hit` (the letters burst out of the circle to 1.5x, wobble like jelly and snap back, the circle reacting a little).
It has no idle: at rest it is its setup pose, the still symbol, which the drop ends on and the hit starts and ends on.

  static/assets/spines/fs/fs.json + fs.atlas + fs.webp   the skeleton and its one mipmapped page
  static/assets/symbols/fs.webp                          the still, for the rules (the hit's export/fs_hit_still.png)

The .blends (the same cut, pictures and cards, only the moves differ: checked):
- `circle`: one card filling the cell, keyed every frame (place, tilt, squash; in the drop its fall and thump about its
  foot).
- `ctrl_F`, `ctrl_S`: each letter's handle, an empty keyed every frame (place, tip, squash and stretch).
- On each handle that letter's four pictures (_real, _joint, _back, _fill: README's cut) on grid cards, all bent alike by
  a Simple Deform (Bend about the handle, keyed: the hit's jelly; 0 in the drop). The joint's and the fill's fades are
  each material's keyed `Fade` value (the picture's alpha times it).

How it becomes a skeleton (1 unit = 1 px of the 256 px symbol, y up, the root in the cell's middle):
- Bones: `circle` and `ctrl_F`, `ctrl_S` on the root, each keyed with its object's place, turn and scale. The bend moves
  every row across a card rigidly (checked), so each letter has a bone per row of its mesh (F_row0.. from the top, on
  its handle), keyed with that row's turn and place in the bend, and every mesh point rides its row's bone alone.
  Between the rows the bend's arc is straight lines: every ROW_STEP-th row of Blender's grid keeps every one of its
  points within TOL px (checked, at every frame).
- Slots back to front by depth: the circle (its picture as a region), then F_fill, S_fill, F_back, S_back, F_joint,
  S_joint, F_real, S_real (meshes: a coarse grid of Blender's, every ROW_STEP-th row and COL_STEP-th column, only the
  cells that show). The fades are the slots' alphas (setup: the joints 1, the fills 0).
- Keys: every frame (60 fps, as the .blends), thinned where the motion is a straight line (spine_common's rdp).
- The land's `impact` event where the drop first hits (frame 7, 0.1 s: constants LAND_IMPACT_MS).
- Pictures: the circle and the letters at CIRCLE_ATLAS and LETTER_ATLAS atlas px per symbol px (as the premiums), one
  1024 px page. Mipmapped: the symbol is always drawn as its skeleton (Symbol.svelte), never handed over to a
  still.

Run from apps/new-game (~15 s):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python art-source/fs-spine.py
  ... -- <check.json>   also writes Blender's own place for every mesh point and the circle's corners, and every slot's
                        colour, at every frame of the land and the hit, for a spine-core comparison
"""
import bpy, os, sys, json, math
import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from spine_common import SPINE_VERSION, EDGE, shrink, decompose, rdp, write_atlas, showing_cells

APP = os.path.dirname(HERE)
BLENDER_STUFF = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff")
DROP, HIT = "fs_drop", "fs_hit"
OUT = os.path.join(APP, "static", "assets", "spines", "fs")
STILL = os.path.join(APP, "static", "assets", "symbols", "fs.webp")
NAME = "fs"
SYMBOL_PX = 256        # the symbol's size (the .blends' cell)
PX = 100.0             # symbol px per Blender unit
LETTERS = ("F", "S")
PARTS = ("real", "joint", "back", "fill")
CIRCLE_ATLAS = 2.0     # atlas px per symbol px: the circle (512 px across the cell, as the premiums' pictures)
LETTER_ATLAS = 2.0     # ... the letters (at the hit's 1.5x still 1.33: about 1 a screen px on a 4K screen; at 3 the
                       # joints' and fills' bits, spread round the letters, no longer fit a 1024 px page)
ROW_STEP = 6           # the meshes: every this many rows of Blender's grid (and a bone for each)...
COL_STEP = 4           # ... and columns
TOL = 0.25             # px of the symbol any point of Blender's grid may be off the mesh, at any frame
LAND_IMPACT = 0.1      # s: where the drop first hits the board (constants.ts LAND_IMPACT_MS)
TOLS = {"rotate": 0.02, "translate": 0.02, "scale": 0.0002}     # how far a key may be off the frames between its kept keys
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CHECK = argv[0] if argv else None


def read_png(path):
    """Straight-alpha float RGBA (row 0 = top)."""
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    px = oiio.ImageBuf(path, 0, 0, config).get_pixels(oiio.FLOAT)
    assert px.shape[2] == 4, "%s: no alpha" % path
    return px


def write_webp(px, path, quality=95):
    pre = px.copy()
    pre[..., :3] *= pre[..., 3:4]                                           # premultiplied, as OIIO writes
    buf = oiio.ImageBuf(oiio.ImageSpec(px.shape[1], px.shape[0], 4, oiio.FLOAT))
    buf.set_pixels(oiio.ROI(), np.ascontiguousarray(pre))
    buf.set_write_format(oiio.UINT8)
    buf.specmod().attribute("compression", "webp:%d" % quality)
    assert buf.write(path), buf.geterror()


def same_picture(a, b):
    """Two straight-alpha pictures alike to 1.5/255 (premultiplied: the colour of clear px doesn't show)."""
    pre = lambda p: p[..., :3] * p[..., 3:4]
    return a.shape == b.shape and np.abs(pre(a) - pre(b)).max() < 1.5 / 255 and np.abs(a - b)[..., 3].max() < 1.5 / 255


def picture_of(o):
    """o's material's picture (float RGBA, straight, row 0 = top) and its `Fade` node, if any."""
    nt = o.data.materials[0].node_tree
    img, = [n.image for n in nt.nodes if n.type == "TEX_IMAGE"]
    assert nt.nodes["Coverage"].outputs[0].default_value == 0.0, "%s: Coverage on (a render pass)" % o.name
    iw, ih = img.size
    px = np.empty(iw * ih * 4, np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(ih, iw, 4)[::-1].copy(), nt.nodes.get("Fade")


def grid_of(o):
    """o's regular grid: its vertex indices by (row from the top, column), and where its rows and columns are in its
    picture (px)."""
    me = o.data
    img, = [n.image for n in me.materials[0].node_tree.nodes if n.type == "TEX_IMAGE"]
    iw, ih = img.size
    uv = np.zeros((len(me.loops), 2)); vid = np.zeros(len(me.loops), int)
    me.uv_layers.active.data.foreach_get("uv", uv.ravel()); me.loops.foreach_get("vertex_index", vid)
    vuv = np.zeros((len(me.vertices), 2)); vuv[vid] = uv
    gu, gv = np.unique(np.round(vuv[:, 0], 5)), np.unique(np.round(vuv[:, 1], 5))
    assert len(gu) * len(gv) == len(me.vertices), "%s is not a regular grid" % o.name
    iu, iv = np.searchsorted(gu, np.round(vuv[:, 0], 5)), np.searchsorted(gv, np.round(vuv[:, 1], 5))
    grid = np.full((len(gv), len(gu)), -1)
    grid[len(gv) - 1 - iv, iu] = np.arange(len(vuv))
    assert (grid >= 0).all()
    return grid, gu * iw, (1 - gv[::-1]) * ih


def rest_co(o):
    co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def evaluated_co(o):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = o.evaluated_get(dg).to_mesh()
    co = np.empty(len(ev.vertices) * 3); ev.vertices.foreach_get("co", co)
    o.evaluated_get(dg).to_mesh_clear()
    return co.reshape(-1, 3)


def affine(M, O):
    """A Blender world matrix that only turns about the view's axis (y) and scales, as the px map p -> A p + t (y up,
    from the cell's middle O)."""
    M = np.array(M)
    assert np.allclose(M[1, [0, 2]], 0, atol=1e-6) and np.allclose(M[[0, 2], 1], 0, atol=1e-6), "a move out of the picture"
    return M[np.ix_([0, 2], [0, 2])], (M[[0, 2], 3] - O) * PX


def xz(co):
    return co[:, [0, 2]] * PX


def key(t):
    return {"time": round(float(t), 4)} if t > 0 else {}


def transform_keys(arr, s0, times):
    """One bone's Spine timelines of its locals arr (samples x (x, y, rotation, scaleX, scaleY, shearY)) at times, from
    its setup s0, each channel thinned where its motion is a straight line (rdp)."""
    arr = np.asarray(arr, float)
    assert np.abs(arr[:, 5]).max() < 1e-3, "a sheared bone"
    rot = np.degrees(np.unwrap(np.radians(arr[:, 2] - s0[2])))
    chans = {
        "rotate": (rot[:, None], 0.0, lambda v: {"value": round(float(v[0]), 3)}),
        "translate": (arr[:, 0:2] - np.array(s0[:2]), 0.0, lambda v: {"x": round(float(v[0]), 3), "y": round(float(v[1]), 3)}),
        "scale": (np.column_stack([arr[:, 3] / s0[3], arr[:, 4] / s0[4]]), 1.0,
                  lambda v: {"x": round(float(v[0]), 5), "y": round(float(v[1]), 5)}),
    }
    bt = {}
    for ch, (vals, neutral, fmt) in chans.items():
        if np.abs(vals - neutral).max() > TOLS[ch]:
            bt[ch] = [key(times[i]) | fmt(vals[i]) for i in rdp(times, vals, TOLS[ch])]
    return bt


def local_of(o):
    """o's own place on its parent (as stored, not from the world matrices of whatever frame the file was saved on)."""
    return np.array(o.matrix_parent_inverse) @ np.array(o.matrix_basis)


def blend_scene(name):
    """Open a .blend and check it is the FS rig: {circle, ctrl, cards, bends}."""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(BLENDER_STUFF, name + ".blend"))
    sc = bpy.context.scene
    objs = bpy.data.objects
    want = {"Camera", "circle"} | {"%s_%s" % (p, k) for p in ("ctrl", "bend") for k in LETTERS} | \
        {"%s_%s" % (k, p) for k in LETTERS for p in PARTS}
    assert {o.name for o in objs} == want, "%s: unknown objects %s" % (name, sorted({o.name for o in objs} ^ want))
    assert sc.render.fps == 60 and sc.render.fps_base == 1 and sc.frame_start == 1, "%s: not 60 fps from 1" % name
    rig = {"circle": objs["circle"], "ctrl": {k: objs["ctrl_" + k] for k in LETTERS},
           "cards": {k: {p: objs["%s_%s" % (k, p)] for p in PARTS} for k in LETTERS}}
    assert rig["circle"].parent is None and not rig["circle"].modifiers and len(rig["circle"].data.vertices) == 4
    for k in LETTERS:
        ctrl, bend = rig["ctrl"][k], objs["bend_" + k]
        assert ctrl.parent is None and bend.parent == ctrl and np.allclose(local_of(bend), np.eye(4), atol=1e-6), \
            "%s: bend_%s isn't on its handle" % (name, k)
        for p, o in rig["cards"][k].items():
            L = local_of(o)
            assert o.parent == ctrl and np.allclose(L[:3, :3], np.eye(3), atol=1e-6) and np.allclose(L[[0, 2], 3], 0, atol=1e-6), \
                "%s: %s isn't flat on its handle" % (name, o.name)
            m, = o.modifiers
            assert m.type == "SIMPLE_DEFORM" and m.deform_method == "BEND" and m.deform_axis == "Y" and \
                m.origin == bend and tuple(m.limits) == (0.0, 1.0) and not m.vertex_group, "%s: %s's bend" % (name, o.name)
    return sc, rig


def sample(name):
    """Every frame of a .blend: the circle's and the handles' px maps, each letter's bent rows (its cards' points in
    their handle's px, the same for all four: checked), the fades, the bend's angle; and what it is at rest (its
    pictures, grids, rest points, depths)."""
    sc, rig = blend_scene(name)
    sc.frame_set(1)
    circle = rig["circle"]
    out = {"n": sc.frame_end, "markers": {m.name: m.frame for m in sc.timeline_markers}, "circle": [],
       "ctrl": {k: [] for k in LETTERS}, "bent": {k: [] for k in LETTERS},
           "angle": {k: [] for k in LETTERS}, "fade": {(k, p): [] for k in LETTERS for p in ("joint", "fill")},
           "circle_world": []}
    out["circle_rest"] = rest_co(circle)
    out["circle_picture"] = picture_of(circle)[0]
    out["pictures"] = {(k, p): picture_of(o)[0] for k in LETTERS for p, o in rig["cards"][k].items()}
    out["grids"] = {k: grid_of(rig["cards"][k]["real"]) for k in LETTERS}
    out["rest"] = {k: xz(rest_co(rig["cards"][k]["real"])) for k in LETTERS}
    for k in LETTERS:
        for p, o in rig["cards"][k].items():
            g, X, Y = grid_of(o)
            assert np.array_equal(g, out["grids"][k][0]) and np.allclose(X, out["grids"][k][1]) and \
                np.allclose(Y, out["grids"][k][2]) and np.allclose(xz(rest_co(o)), out["rest"][k]), "%s: %s's grid" % (name, o.name)
    out["depth"] = {o.name: o.matrix_world.translation.y for o in [circle] + [o for k in LETTERS for o in rig["cards"][k].values()]}
    fades = {(k, p): picture_of(rig["cards"][k][p])[1] for k in LETTERS for p in ("joint", "fill")}
    assert all(v is not None for v in fades.values()) and \
        all(picture_of(rig["cards"][k][p])[1] is None for k in LETTERS for p in ("real", "back")), "%s: the fades" % name
    for f in range(1, sc.frame_end + 1):
        sc.frame_set(f)
        O = None
        for k in LETTERS:
            cards = rig["cards"][k]
            bent = [xz(evaluated_co(o)) for o in cards.values()]
            assert all(np.abs(b - bent[0]).max() < 1e-3 for b in bent), "%s: %s's cards bend apart at %d" % (name, k, f)
            out["bent"][k].append(bent[0])
            angles = {o.modifiers[0].angle for o in cards.values()}
            assert len(angles) == 1, "%s: %s's cards' bends at %d" % (name, k, f)
            out["angle"][k].append(angles.pop())
        for key_, node in fades.items():
            out["fade"][key_].append(float(node.outputs[0].default_value))
        out["circle_world"].append(np.array(circle.matrix_world))
        for k in LETTERS:
            out["ctrl"][k].append(np.array(rig["ctrl"][k].matrix_world))
    # the cell's middle: the circle card's middle at rest (the drop's last frame, the hit's first)
    rest_f = out["n"] - 1 if name == DROP else 0
    M = out["circle_world"][rest_f]
    corners = out["circle_rest"] @ M[:3, :3].T + M[:3, 3]
    out["O"] = corners[:, [0, 2]].mean(0)
    size = (corners[:, [0, 2]].max(0) - corners[:, [0, 2]].min(0)) * PX
    assert np.allclose(size, SYMBOL_PX, atol=1e-3), "%s: the circle card is %s px" % (name, size)
    return out


def row_fit(P, Q):
    """The rigid move (turn in degrees, then shift) taking the rest row P (points along x) to Q, and how far off."""
    d = Q[-1] - Q[0]
    assert np.allclose(P[:, 1], P[0, 1]) and P[-1, 0] > P[0, 0]
    th = math.atan2(d[1], d[0])
    R = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
    t = (Q - P @ R.T).mean(0)
    return math.degrees(th), t, np.abs(P @ R.T + t - Q).max()


drop, hit = sample(DROP), sample(HIT)

# ---------------------------------------------------------------- the two .blends are the same symbol
for k in LETTERS:
    assert all(np.array_equal(a, b) for a, b in zip(drop["grids"][k], hit["grids"][k])) and \
        np.allclose(drop["rest"][k], hit["rest"][k]), "%s's cards differ" % k
for key_ in drop["pictures"]:
    assert same_picture(drop["pictures"][key_], hit["pictures"][key_]), "%s_%s's pictures differ" % key_
assert same_picture(drop["circle_picture"], hit["circle_picture"]) and np.allclose(drop["circle_rest"], hit["circle_rest"])
assert drop["depth"] == hit["depth"], "the depths differ"
assert np.allclose(drop["O"], hit["O"], atol=1e-6), "the cells differ: %s %s" % (drop["O"], hit["O"])
O = hit["O"]
folder = os.path.join(BLENDER_STUFF, "folders", HIT)
circle_px = read_png(os.path.join(folder, "source", "circle.webp"))
assert same_picture(circle_px, hit["circle_picture"]), "the circle isn't source/circle.webp"
layout = json.load(open(os.path.join(folder, "layers", "layout.json")))
for d in layout["letters"]:
    for p in PARTS:
        px = read_png(os.path.join(folder, "layers", "%s.png" % d["layer" if p == "real" else p]))
        assert same_picture(px, hit["pictures"][d["name"], p]), "%s_%s isn't its layer" % (d["name"], p)

# ---------------------------------------------------------------- the bones a frame
def locals_of(s):
    """Every bone's locals (x, y, rotation, scaleX, scaleY, shearY) at every frame of a sample, the rows' from the bent
    cards; and each letter's rows' worst misfit (px)."""
    n = s["n"]
    out = {"circle": []}
    for M in s["circle_world"]:
        A, t = affine(M, O)
        out["circle"].append(tuple(t) + decompose(A))
    misfit = 0.0
    for k in LETTERS:
        out["ctrl_" + k] = []
        for M in s["ctrl"][k]:
            A, t = affine(M, O)
            out["ctrl_" + k].append(tuple(t) + decompose(A))
        grid = s["grids"][k][0]
        rest = s["rest"][k]
        for r, j in enumerate(rows[k]):
            P = rest[grid[j]]
            zj = P[0, 1]
            vals = []
            for f in range(n):
                th, t, err = row_fit(P, s["bent"][k][f][grid[j]])
                misfit = max(misfit, err)
                c, sn = math.cos(math.radians(th)), math.sin(math.radians(th))
                pos = np.array([-sn * zj, c * zj]) + t                         # R (0, zj) + t
                vals.append((pos[0], pos[1], th, 1.0, 1.0, 0.0))
            out["%s_row%d" % (k, r)] = vals
    return out, misfit


rows = {}
for k in LETTERS:
    nr, nc = hit["grids"][k][0].shape
    assert (nr - 1) % ROW_STEP == 0 and (nc - 1) % COL_STEP == 0, "%s: a %dx%d grid" % (k, nr, nc)
    rows[k] = list(range(0, nr, ROW_STEP))
cols = {k: list(range(0, hit["grids"][k][0].shape[1], COL_STEP)) for k in LETTERS}
drop_locals, drop_misfit = locals_of(drop)
hit_locals, hit_misfit = locals_of(hit)
assert max(drop_misfit, hit_misfit) < 1e-3, "a bent row isn't rigid (%.4f px)" % max(drop_misfit, hit_misfit)
assert all(abs(a) < 1e-9 for k in LETTERS for a in drop["angle"][k]), "the drop bends"

# the setup pose: the drop's last frame = the hit's first and last
setup = {b: v[0] for b, v in hit_locals.items()}
for b in setup:
    for where, v in (("the drop's end", drop_locals[b][-1]), ("the hit's end", hit_locals[b][-1])):
        assert np.abs(np.array(v) - np.array(setup[b])).max() < 1e-4, "%s: %s isn't the hit's start" % (b, where)
for key_ in hit["fade"]:
    for where, v in (("drop", drop["fade"][key_]), ("hit", hit["fade"][key_])):
        rest = 1.0 if key_[1] == "joint" else 0.0
        assert v[-1] == rest and (where == "drop" or v[0] == rest), "%s_%s's fade at rest" % key_
    assert all(v == drop["fade"][key_][0] for v in drop["fade"][key_]), "%s_%s fades in the drop" % key_
for b, (x, y, rot, sx, sy, shy) in setup.items():
    if b == "circle" or b.startswith("ctrl"):
        assert abs(rot) < 1e-4 and abs(sx - 1) < 1e-5 and abs(sy - 1) < 1e-5, "%s is turned or scaled at rest" % b
    else:
        assert abs(x) < 1e-4 and abs(rot) < 1e-4, "%s is bent at rest" % b
assert np.allclose(setup["circle"][:2], 0, atol=1e-6), "the circle isn't in the cell's middle at rest"

# the drop's first landing: where the circle's foot (the cell's bottom, about which it thumps) first gets down
drop_times = np.arange(drop["n"]) / 60.0
hit_times = np.arange(hit["n"]) / 60.0
impact = (drop["markers"]["lands"] - 1) / 60.0
assert abs(impact - LAND_IMPACT) < 1e-6, "the drop lands at %.3f s, not constants LAND_IMPACT_MS" % impact
foot = np.array([v[1] - SYMBOL_PX / 2 * v[4] for v in drop_locals["circle"]]) + SYMBOL_PX / 2     # px over the cell's bottom
assert foot[0] > 0 and np.argmax(np.abs(foot) < 1e-3) == drop["markers"]["lands"] - 1, "the fall doesn't end at the impact"

# ---------------------------------------------------------------- bones json
bone_names = ["root", "circle"] + ["ctrl_" + k for k in LETTERS] + \
    ["%s_row%d" % (k, r) for k in LETTERS for r in range(len(rows[k]))]
bones_json = [{"name": "root"}]
for b in bone_names[1:]:
    x, y, rot, sx, sy, shy = setup[b]
    parent = "ctrl_" + b[0] if "_row" in b else "root"
    bones_json.append({"name": b, "parent": parent, "x": round(float(x), 3), "y": round(float(y), 3)})
bone_index = {b: i for i, b in enumerate(bone_names)}

# ---------------------------------------------------------------- attachments
regions, skin, meshes = {}, {}, {}
CK = SYMBOL_PX / circle_px.shape[1]                                         # symbol px per circle px
ys, xs = np.nonzero(circle_px[..., 3] > 0)
m = math.ceil(EDGE / (CIRCLE_ATLAS * CK))
cx0, cy0 = max(0, xs.min() - m), max(0, ys.min() - m)
cx1, cy1 = min(circle_px.shape[1], xs.max() + 1 + m), min(circle_px.shape[0], ys.max() + 1 + m)
regions["circle"] = shrink(circle_px[cy0:cy1, cx0:cx1], CIRCLE_ATLAS * CK)
half = circle_px.shape[1] / 2
circle_box = (((cx0 + cx1) / 2 - half) * CK, (half - (cy0 + cy1) / 2) * CK, (cx1 - cx0) * CK, (cy1 - cy0) * CK)
skin["circle"] = {"circle": {"x": round(circle_box[0], 3), "y": round(circle_box[1], 3),
                             "width": round(circle_box[2], 3), "height": round(circle_box[3], 3)}}
sizes = ["circle %dx%d" % regions["circle"].shape[1::-1]]

worst_inside = 0.0
for k in LETTERS:
    grid, X, Y = hit["grids"][k]
    # every point of Blender's grid against the mesh's straight lines between its corners (the coarse cell's two
    # triangles), at every frame, on screen (after the handle's own scale: up to 1.5x)
    gj, gi = np.meshgrid(np.arange(grid.shape[0]), np.arange(grid.shape[1]), indexing="ij")
    jA = np.minimum(gj // ROW_STEP, (grid.shape[0] - 1) // ROW_STEP - 1) * ROW_STEP
    iA = np.minimum(gi // COL_STEP, (grid.shape[1] - 1) // COL_STEP - 1) * COL_STEP
    jB, iB = jA + ROW_STEP, iA + COL_STEP
    v, u = ((gj - jA) / ROW_STEP)[..., None], ((gi - iA) / COL_STEP)[..., None]
    for s in (drop, hit):
        for f in range(s["n"]):
            W = s["bent"][k][f][grid]                                       # (rows, columns, 2)
            a, b, c, d = W[jA, iA], W[jA, iB], W[jB, iB], W[jB, iA]
            q = np.where(u >= v, a + u * (b - a) + v * (c - b), a + v * (d - a) + u * (c - d))
            A, _ = affine(s["ctrl"][k][f], O)
            worst_inside = max(worst_inside, float(np.linalg.norm((W - q) @ A.T, axis=-1).max()))
    rest = hit["rest"][k]
    J, I = rows[k], cols[k]
    Xc, Yc = X[I], Y[J]
    for p in PARTS:
        img = hit["pictures"][k, p]
        ys, xs = np.nonzero(img[..., 3] > 0)
        assert xs.min() >= X[0] and xs.max() + 1 <= X[-1] and ys.min() >= Y[0] and ys.max() + 1 <= Y[-1], \
            "%s_%s reaches off its card" % (k, p)
        density = LETTER_ATLAS * np.ptp(rest[grid[0], 0]) / np.ptp(X)     # atlas px per picture px
        margin = math.ceil(EDGE / density)
        j0 = max(0, int(np.searchsorted(Yc, ys.min() - margin, side="right")) - 1)
        j1 = min(len(Yc) - 1, int(np.searchsorted(Yc, ys.max() + 1 + margin, side="left")))
        i0 = max(0, int(np.searchsorted(Xc, xs.min() - margin, side="right")) - 1)
        i1 = min(len(Xc) - 1, int(np.searchsorted(Xc, xs.max() + 1 + margin, side="left")))
        px0, px1, py0, py1 = math.floor(Xc[i0]), math.ceil(Xc[i1]), math.floor(Yc[j0]), math.ceil(Yc[j1])
        region = shrink(img[py0:py1, px0:px1], density)
        show = showing_cells(region, Xc, Yc, (j0, j1, i0, i1), px0, py0)
        used, tris, cells = {}, [], []
        for jj in range(j0, j1):
            for ii in range(i0, i1):
                if not show[jj - j0, ii - i0]:
                    continue
                cells.append((jj, ii))
                a, b, c, d = [used.setdefault(q, len(used)) for q in ((jj, ii), (jj, ii + 1), (jj + 1, ii + 1), (jj + 1, ii))]
                tris += [a, b, c, a, c, d]
        pts = sorted(used, key=used.get)
        verts = []
        for jj, ii in pts:
            x, z = rest[grid[J[jj], I[ii]]]
            zj = rest[grid[J[jj], 0], 1]
            verts += [1, bone_index["%s_row%d" % (k, jj)], round(float(x), 3), round(float(z - zj), 3), 1]
        uvs = [((Xc[ii] - px0) / (px1 - px0), (Yc[jj] - py0) / (py1 - py0)) for jj, ii in pts]
        rname = "%s_%s" % (k, p)
        regions[rname] = region
        skin[rname] = {rname: {"type": "mesh", "uvs": [round(float(c), 5) for uv in uvs for c in uv], "triangles": tris,
                               "vertices": verts, "width": px1 - px0, "height": py1 - py0}}
        meshes[rname] = (k, pts)
        sizes.append("%s %dx%d (%d points, %d cells)" % (rname, region.shape[1], region.shape[0], len(pts), len(cells)))
assert worst_inside < TOL, "the meshes' rows are too far apart: %.3f px" % worst_inside

# ---------------------------------------------------------------- slots, back to front (Blender: the farthest first)
slot_names = sorted(["circle"] + ["%s_%s" % (k, p) for k in LETTERS for p in PARTS], key=lambda n: -hit["depth"][n])
assert slot_names == ["circle", "F_fill", "S_fill", "F_back", "S_back", "F_joint", "S_joint", "F_real", "S_real"], slot_names
slots_json = []
for n in slot_names:
    d = {"name": n, "bone": "circle" if n == "circle" else "ctrl_" + n[0], "attachment": n}
    if n.endswith("_fill"):
        d["color"] = "ffffff00"
    slots_json.append(d)


# ---------------------------------------------------------------- animations
def animation(s, locals_, times):
    bone_tl = {}
    for b in bone_names[1:]:
        bt = transform_keys(locals_[b], setup[b], times)
        if bt:
            bone_tl[b] = bt
    slot_tl = {}
    for (k, p), vals in s["fade"].items():
        v = np.array(vals)[:, None]
        if np.abs(v - (1.0 if p == "joint" else 0.0)).max() > 0:
            slot_tl["%s_%s" % (k, p)] = {"alpha": [key(times[i]) | {"value": round(float(v[i, 0]), 4)}
                                                   for i in rdp(times, v, 0.5 / 255)]}
    out = {"bones": bone_tl}
    if slot_tl:
        out["slots"] = slot_tl
    return out


land_json = animation(drop, drop_locals, drop_times) | {"events": [{"time": round(impact, 4), "name": "impact"}]}
hit_json = animation(hit, hit_locals, hit_times)
data = {
    "skeleton": {"spine": SPINE_VERSION, "x": -SYMBOL_PX / 2, "y": -SYMBOL_PX / 2, "width": SYMBOL_PX,
                 "height": SYMBOL_PX, "fps": 60, "images": "./images/", "audio": ""},
    "bones": bones_json,
    "slots": slots_json,
    "skins": [{"name": "default", "attachments": skin}],
    "events": {"impact": {}},
    "animations": {"land": land_json, "hit": hit_json},
}
os.makedirs(OUT, exist_ok=True)
path = os.path.join(OUT, NAME + ".json")
with open(path, "w", newline="\n") as fh:
    json.dump(data, fh, separators=(",", ":"))
write_atlas(regions, OUT, NAME, mipmaps=True)

# the still, for the rules: the hit's own (the drop's is the same picture)
still = read_png(os.path.join(folder, "export", "fs_hit_still.png"))
assert still.shape[:2] == (SYMBOL_PX, SYMBOL_PX) and \
    same_picture(still, read_png(os.path.join(BLENDER_STUFF, "folders", DROP, "export", "fs_drop_still.png")))
write_webp(still, STILL)

count = lambda tl: sum(len(k) for t in tl["bones"].values() for k in t.values())
print("fs: land %.3f s (%d bone keys, impact %.3f s), hit %.3f s (%d bone keys, %d alpha keys); %d bones" % (
    drop_times[-1], count(land_json), impact, hit_times[-1], count(hit_json),
    sum(len(t["alpha"]) for t in hit_json.get("slots", {}).values()), len(bone_names)))
print("   bend: %s deg at most; rows rigid to %.5f px; grid points within %.3f px of the meshes" % (
    {k: round(max(abs(math.degrees(a)) for a in hit["angle"][k]), 2) for k in LETTERS}, max(drop_misfit, hit_misfit),
    worst_inside))
print("   " + "; ".join(sizes))
print("   %s %d KB, still %s" % (os.path.basename(path), os.path.getsize(path) // 1024, os.path.relpath(STILL, APP)))

if CHECK:              # Blender's places of every mesh point and the circle's corners, every slot's colour
    r3 = lambda ps: [[round(float(c), 3) for c in p] for p in ps]
    x, y, w, h = circle_box
    corners = np.array([[x - w / 2, y - h / 2], [x - w / 2, y + h / 2], [x + w / 2, y + h / 2], [x + w / 2, y - h / 2]])
    check = {NAME: {}}
    for anim, s in (("land", drop), ("hit", hit)):
        check[NAME][anim] = {}
        for f in range(s["n"]):
            M = s["circle_world"][f]
            world = (s["circle_rest"] @ M[:3, :3].T + M[:3, 3])[:, [0, 2]]
            A, t = affine(M, O)
            card = xz(s["circle_rest"]) @ A.T + t
            assert np.abs(card - (world - O) * PX).max() < 1e-3
            points = {"circle/circle": r3(corners @ A.T + t)}
            colours = {"circle": [1, 1, 1, 1]}
            for rname, (k, pts) in meshes.items():
                grid = s["grids"][k][0]
                A, t = affine(s["ctrl"][k][f], O)
                W = s["bent"][k][f] @ A.T + t
                points["%s/%s" % (rname, rname)] = r3(W[grid[rows[k][jj], cols[k][ii]]] for jj, ii in pts)
                p = rname.split("_")[1]
                colours[rname] = [1, 1, 1, round(s["fade"][k, p][f], 4) if p in ("joint", "fill") else 1]
            check[NAME][anim][round(f / 60, 4)] = {"points": points, "colours": colours}
    with open(CHECK, "w") as fh:
        json.dump(check, fh)
    print("check data:", CHECK)
