"""The MUSHROOM MANIACS logo (Logo.svelte, and the start screen, LoadingScreen), from the user's
IDLE/mushroom_maniacs_idle.blend in blender stuff (2026-12-18; how it is built: blender stuff/folders/
mushroom_maniacs_idle/README.md, the letters made the same way as Snow Blind's logo): the two big red mushrooms behind
it, each bent by its own three bones (foot, stem, cap: leaning out and back from the foot, peeking up, the cap
squashing), the still `plaque` (the dark between the letters) and its 15 letters, each floating on its own (bobbing,
swaying, tilting and breathing round its middle), a seamless 4 s loop. As a Spine 4.2 skeleton, so the game draws the
pieces and moves them rather than holding 120 frames (the folder's sprite sheets, 3 pages of 2000 x 2120, would take
~50 MB of graphics memory: Snow Blind's ran an iPhone 12 out of it, Stake 2026-12-14).

  static/assets/spines/logo/logo.json            the skeleton: 1 unit = 1 px of the 2063 x 873 frames, the logo's middle
                                                 at 0, 0; `idle`, the loop
  static/assets/spines/logo/logo.atlas + .webp   one mipmapped page: the pieces at SCALE of their size

In the .blend (1 Blender unit = 100 px, seen by an orthographic camera over the logo):
- each letter and the plaque is a flat card (a quad of its full-size picture); the letters are keyed every frame on
  location, rotation (round the camera's axis) and scale. A card's bone is its object; its picture is the part of the
  image its UVs show, trimmed to what isn't see-through. The plaque doesn't move: it is on the root.
- each mushroom is a grid mesh over its picture, weighted to its armature's bones (rig_mushroom_L / _R: foot -> stem ->
  cap), keyed every frame (the foot turning and sliding along itself, the stem and the cap turning, the cap scaled).
  Here those bones are mushroom_<L|R>_<bone>, each bone's x axis along its length as in Blender; the mesh is weighted
  as in Blender (Spine's skinning is Blender's), keeping only the points it needs (spine_common.quadtree_mesh: within
  1 px of Blender's at every frame), and none where the picture is see-through.
The setup pose: the letters as at the first frame, the mushrooms at rest (as drawn). The keys (every frame, thinned
where a straight line stays within TOL of them) are offsets from it, and the loop ends with the first frame again one
frame after the last, as Blender loops it. Drawn back to front as in the .blend: the mushrooms, the plaque, the
MUSHROOM row, the MANIACS row.

Run from apps/new-game (~20 s), then check it with spine-core (scratchpad verify-logo.mjs reads CHECK):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python art-source/logo-spine.py -- [CHECK.json]
"""
import bpy, os, sys, json, math, types
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spine_common import (SPINE_VERSION, PPU, EDGE, image_px, rdp, shrink, decompose, write_atlas, grid_of, positions,
                          crop_of, showing_cells, quadtree_mesh, weights_of)

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLEND = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff", "IDLE", "mushroom_maniacs_idle.blend")
OUT = os.path.join(APP, "static", "assets", "spines", "logo")
NAME = "logo"
SCALE = 0.7          # the atlas's density: the start screen draws the logo ~1100 main units wide (~1500 px on a 1920 x
                     # 1080 screen, ~0.73 of its 2063 px); in the game it is much smaller (mipmaps)
PAGE_W = 2048
LETTERS = 15         # M U S H R O O M  M A N I A C S
MUSHROOMS = ("mushroom_L", "mushroom_R")
BONES = ("foot", "stem", "cap")
TOL = {"translate": 0.15, "rotate": 0.02, "scale": 0.0003}   # px, degrees, scale: how far a thinned key line may stray
CHECK_EVERY = 3      # frames between the poses written for the check

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CHECK = argv[0] if argv else None

bpy.ops.wm.open_mainfile(filepath=BLEND)          # (read only: never saved)
sc = bpy.context.scene
cam = sc.camera
W, H = sc.render.resolution_x, sc.render.resolution_y
assert cam.data.type == "ORTHO" and abs(cam.data.ortho_scale * PPU - max(W, H)) < 0.5, \
    "expected an orthographic camera 1 unit = 100 px"
CX, CZ = cam.location.x, cam.location.z                                    # the logo's middle (Blender units)
FPS, F0, F1 = sc.render.fps / sc.render.fps_base, sc.frame_start, sc.frame_end
frames = list(range(F0, F1 + 1))
times = np.array([(f - F0) / FPS for f in frames] + [(F1 + 1 - F0) / FPS])   # (+ the loop's end: the first again)
r = types.SimpleNamespace(sc=sc, f0=F0, f1=F1, OX=CX, OZ=CZ)               # (for spine_common.positions)


def px(p):
    """A Blender point as px from the logo's middle, y up."""
    return np.array([(p[0] - CX) * PPU, (p[2] - CZ) * PPU])


def frame2d(x_axis, y_axis, t):
    return np.array([[x_axis[0], y_axis[0], t[0]], [x_axis[1], y_axis[1], t[1]], [0, 0, 1.0]])


def locals_of(world, parent):
    """Each bone's (x, y, rotation, scaleX, scaleY, shearY) in its parent's space."""
    out = {}
    for n, w in world.items():
        L = np.linalg.inv(world[parent[n]]) @ w if parent[n] else w
        out[n] = (L[0, 2], L[1, 2]) + decompose(L[:2, :2])
    return out


# ---------------------------------------------------------------- the pieces
pieces = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
plaque = pieces.pop("plaque")
mushrooms = [pieces.pop(n) for n in MUSHROOMS]
letters = sorted(pieces.values(), key=lambda o: -o.location.y)            # back to front (the camera looks along +y)
assert len(letters) == LETTERS and all(o.name.startswith("letter_") for o in letters), "unknown objects"
assert all(not o.modifiers and len(o.data.vertices) == 4 and o.parent is None for o in letters + [plaque])
assert np.allclose(np.array(plaque.matrix_world), np.array(plaque.matrix_world.Translation(plaque.location))) and \
    np.allclose(px(plaque.location), 0, atol=0.5), "expected the plaque in the middle, unturned"
rigs = {}
for o in mushrooms:
    arm, = [m for m in o.modifiers if m.type == "ARMATURE"]               # plain linear blend skinning, as Spine's
    assert arm.use_vertex_groups and not arm.use_bone_envelopes and not arm.use_deform_preserve_volume \
        and not arm.use_multi_modifier and not arm.vertex_group, o.name
    rig = arm.object
    assert o.parent == rig and np.allclose(np.array(o.matrix_world), np.eye(4)) \
        and np.allclose(np.array(rig.matrix_world), np.eye(4)), "%s: expected it and its rig unmoved" % o.name
    assert [b.name for b in rig.data.bones] == list(BONES) and rig.data.bones["foot"].parent is None
    rigs[o.name] = rig
depth = lambda o: max(v.co.y for v in o.data.vertices) + o.matrix_world.translation.y
assert min(depth(o) for o in mushrooms) > depth(plaque) > max(depth(o) for o in letters), \
    "expected the mushrooms behind the plaque, the letters in front"

# the mushrooms' bones: names here, parents, and which of Blender's local axes is Spine's y (90 deg anticlockwise from
# the bone's length, its own y)
bone_names, parent, axis = [], {}, {}
for o in mushrooms:
    side = o.name.split("_")[1]
    for b in rigs[o.name].data.bones:
        n = "mushroom_%s_%s" % (side, b.name)
        bone_names.append(n)
        parent[n] = "mushroom_%s_%s" % (side, b.parent.name) if b.parent else None
        m = b.matrix_local
        want = np.array([-m.col[1].z, m.col[1].x])
        best = min(((np.linalg.norm(s * np.array([m.col[k].x, m.col[k].z]) - want), k, s) for k in (0, 2) for s in (1, -1)))
        assert best[0] < 1e-3, "bone %s is not flat in the picture" % n
        axis[n] = (o.name, b.name, best[1], best[2])


def bone_worlds(rest=False):
    out = {}
    for n, (oname, bname, k, s) in axis.items():
        rig = rigs[oname]
        m = rig.data.bones[bname].matrix_local if rest else rig.pose.bones[bname].matrix
        out[n] = frame2d((m.col[1].x, m.col[1].z), (s * m.col[k].x, s * m.col[k].z), px(m.col[3]))
    return out


def letter_pose(o):
    """A letter's place (px from the logo's middle), turn (degrees, anticlockwise on screen) and scale."""
    assert abs(o.rotation_euler.x) < 1e-9 and abs(o.rotation_euler.z) < 1e-9 and abs(o.scale.y - 1) < 1e-6
    x, y = px(o.location)
    return [x, y, -math.degrees(o.rotation_euler.y), o.scale.x, o.scale.z]


# ---------------------------------------------------------------- sample every frame
rest_world = bone_worlds(rest=True)
setup_bones = locals_of(rest_world, parent)
bone_samples, letter_samples = [], {o.name: [] for o in letters}
check = {}
for f in frames:
    sc.frame_set(f)
    bone_samples.append(locals_of(bone_worlds(), parent))
    for o in letters:
        letter_samples[o.name].append(letter_pose(o))
bone_samples.append(bone_samples[0])
for o in letters:
    letter_samples[o.name].append(letter_samples[o.name][0])
for s in bone_samples:
    assert all(abs(v[5]) < 1e-3 for v in s.values()), "a bone is sheared"


# ---------------------------------------------------------------- the pictures and attachments
def trimmed(img, margin):
    """The rows and columns of img holding any picture, plus margin px (within it): r0, r1, c0, c1."""
    ys, xs = np.nonzero(img[..., 3] > 0)
    h, w = img.shape[:2]
    return max(0, ys.min() - margin), min(h, ys.max() + 1 + margin), max(0, xs.min() - margin), min(w, xs.max() + 1 + margin)


def card(o):
    """A card's picture (what its UVs show of its image, trimmed) and its box in its object's own space (px, y up)."""
    vs = np.array([(v.co.x, v.co.z) for v in o.data.vertices]) * PPU
    uvs = np.array([d.uv[:] for d in o.data.uv_layers.active.data])
    img, iw, ih = image_px(o)
    u0, u1, v0, v1 = uvs[:, 0].min(), uvs[:, 0].max(), uvs[:, 1].min(), uvs[:, 1].max()
    lo, hi = vs.min(axis=0), vs.max(axis=0)
    assert np.allclose(hi - lo, ((u1 - u0) * iw, (v1 - v0) * ih), atol=0.01), "%s: not 1 px a px" % o.name
    top, left = int(round((1 - v1) * ih)), int(round(u0 * iw))
    crop = img[top:int(round((1 - v0) * ih)), left:int(round(u1 * iw))]
    r0, r1, c0, c1 = trimmed(crop, math.ceil(EDGE / SCALE))
    x0, x1, y_top = lo[0] + c0, lo[0] + c1, hi[1] - r0                      # (the crop's row 0 is the card's top)
    box = {"x": float((x0 + x1) / 2), "y": float(y_top - (r1 - r0) / 2), "width": float(c1 - c0), "height": float(r1 - r0)}
    return crop[r0:r1, c0:c1], box


def corners(o, box):
    """The card's (trimmed) corners where Blender puts them now, px from the logo's middle: BL, BR, TR, TL."""
    x0, x1 = box["x"] - box["width"] / 2, box["x"] + box["width"] / 2
    y0, y1 = box["y"] - box["height"] / 2, box["y"] + box["height"] / 2
    M = o.matrix_world
    return [px(M @ Vector((x / PPU, 0, y / PPU))) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]


regions, skin, slots, mesh_check = {}, {}, [], {}
bone_index = {n: i + 1 for i, n in enumerate(bone_names)}                  # (0 = root)
sizes = []
for o in mushrooms:                                                       # the weighted meshes
    side = o.name.split("_")[1]
    img, iw, ih = image_px(o)
    grid, X, Y = grid_of(o, iw, ih)
    P = positions(r, o)[:, grid]                                           # (frames, rows, columns, 2)
    box = crop_of(img, X, Y, math.ceil(EDGE / SCALE))
    j0, j1, i0, i1 = box
    px0, px1, py0, py1 = math.floor(X[i0]), math.ceil(X[i1]), math.floor(Y[j0]), math.ceil(Y[j1])
    region = shrink(img[py0:py1, px0:px1], SCALE)
    show = showing_cells(region, X, Y, box, px0, py0)
    pts, tris, worst, cells = quadtree_mesh(P, box, show)
    rname = "%s/%s" % (NAME, o.name)
    regions[rname] = region
    verts = []
    for j, i in pts:
        s = int(grid[j, i])
        p = np.append(px(o.data.vertices[s].co), 1.0)
        top = weights_of(o, s)
        verts.append(len(top))
        for bname, wv in top:
            n = "mushroom_%s_%s" % (side, bname)
            bx, by, _ = np.linalg.inv(rest_world[n]) @ p
            verts += [bone_index[n], round(float(bx), 2), round(float(by), 2), round(wv, 4)]
    skin[o.name] = {o.name: {"type": "mesh", "path": rname,
                             "uvs": [round(float(c), 5) for j, i in pts
                                     for c in ((X[i] - px0) / (px1 - px0), (Y[j] - py0) / (py1 - py0))],
                             "triangles": tris, "vertices": verts, "width": px1 - px0, "height": py1 - py0}}
    slots.append({"name": o.name, "bone": "root", "attachment": o.name})
    mesh_check[o.name] = (P, pts)
    sizes.append("%s %dx%d: %d of Blender's %d points, worst %.2f px" % (
        o.name, region.shape[1], region.shape[0], len(pts), grid.size, worst))

sc.frame_set(F0)
card_boxes = {}
for o in [plaque] + letters:                                              # the cards
    crop, box = card(o)
    rname = "%s/%s" % (NAME, o.name)
    regions[rname] = shrink(crop, SCALE)
    skin[o.name] = {o.name: {"path": rname, **{k: round(v, 3) for k, v in box.items()}}}
    slots.append({"name": o.name, "bone": "root" if o is plaque else o.name, "attachment": o.name})
    card_boxes[o.name] = box
    sizes.append("%s %dx%d" % (o.name, regions[rname].shape[1], regions[rname].shape[0]))

# ---------------------------------------------------------------- bones and the loop
bones = [{"name": "root"}]
anim = {}


def keys_of(channel, vals):
    out = []
    for i in rdp(times, vals, TOL[channel]):
        k = {} if i == 0 else {"time": round(float(times[i]), 4)}
        if channel == "rotate":
            k["value"] = round(float(vals[i, 0]), 4)
        else:
            nd = 4 if channel == "translate" else 6
            k["x"], k["y"] = round(float(vals[i, 0]), nd), round(float(vals[i, 1]), nd)
        out.append(k)
    return out


neutral = {"translate": 0.0, "rotate": 0.0, "scale": 1.0}
for n in bone_names:
    x, y, rot, sx, sy, _ = setup_bones[n]
    oname, bname, _, _ = axis[n]
    bones.append({"name": n, "parent": parent[n] or "root", "length": round(rigs[oname].data.bones[bname].length * PPU, 2),
                  "x": round(x, 3), "y": round(y, 3), "rotation": round(rot, 4)})
    s = np.array([b[n] for b in bone_samples])
    rel = {"translate": s[:, 0:2] - (x, y),
           "rotate": np.degrees(np.unwrap(np.radians(s[:, 2] - rot)))[:, None],
           "scale": s[:, 3:5] / (sx, sy)}
    tl = {ch: keys_of(ch, v) for ch, v in rel.items() if np.abs(v - neutral[ch]).max() > TOL[ch]}
    if tl:
        anim[n] = tl
for o in letters:
    s = np.array(letter_samples[o.name])
    x, y, rot, sx, sy = s[0]
    bones.append({"name": o.name, "parent": "root", "x": round(x, 3), "y": round(y, 3), "rotation": round(rot, 4),
                  "scaleX": round(sx, 5), "scaleY": round(sy, 5)})
    rel = {"translate": s[:, 0:2] - s[0, 0:2], "rotate": s[:, 2:3] - rot, "scale": s[:, 3:5] / s[0, 3:5]}
    anim[o.name] = {ch: keys_of(ch, v) for ch, v in rel.items()}

data = {
    "skeleton": {"spine": SPINE_VERSION, "x": -W / 2, "y": -H / 2, "width": W, "height": H, "fps": FPS,
                 "images": "./images/", "audio": ""},
    "bones": bones,
    "slots": slots,
    "skins": [{"name": "default", "attachments": skin}],
    "animations": {"idle": {"bones": anim}},
}
os.makedirs(OUT, exist_ok=True)
path = os.path.join(OUT, NAME + ".json")
with open(path, "w", newline="\n") as fh:
    json.dump(data, fh, separators=(",", ":"))
for line in sizes:
    print(line)
nkeys = sum(len(k) for t in anim.values() for k in t.values())
print("idle: %.2f s loop (%d frames at %g fps), %d keys; %s %d KB" % (
    times[-1], len(frames), FPS, nkeys, os.path.basename(path), os.path.getsize(path) // 1024))
write_atlas(regions, OUT, NAME, page_w=PAGE_W)

# ---------------------------------------------------------------- the check: where Blender puts every point
if CHECK:
    out = {}
    for k, f in enumerate(frames):
        if (f - F0) % CHECK_EVERY and f != F1:
            continue
        sc.frame_set(f)
        pose = {}
        for o in [plaque] + letters:
            pose["%s/%s" % (o.name, o.name)] = [[round(float(c), 3) for c in p] for p in corners(o, card_boxes[o.name])]
        for name, (P, pts) in mesh_check.items():
            pose["%s/%s" % (name, name)] = [[round(float(c), 3) for c in P[k, j, i]] for j, i in pts]
        out[round(float(times[k]), 4)] = pose
    with open(CHECK, "w") as fh:
        json.dump({"loop": float(times[-1]), "frames": out}, fh)
    print("check: %d frames -> %s" % (len(out), CHECK))
