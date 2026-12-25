"""The premium symbols: the user's framed mushrooms (2026-12-17: "these are the 3 best premium symbol idle animations, ill
make land and hit animation too", then the lands: "add these land animation for them", 2026-12-18 the hits: "add these
hit animations, they dissapear"), each a cut-out rig in its own .blend (how each one is cut, rigged and moved: blender
stuff/folders/<blend name>/README.md), as Spine skeletons that land, loop their idle and hit (ending gone).

  H1 mascot        IDLE/mushroom_mascot_frame_idle   the grumpy smoking mascot in a sand stone frame (6 s)
                   mushroom_mascot_frame_land        (0.9 s)
                   mushroom_mascot_frame_hit         (1.8 s)
  H2 chanterelle   IDLE/chanterelle_idle             the chilling chanterelle in a yellow stone frame (4 s)
                   chanterelle_land                  (0.9 s)
                   chanterelle_hit                   (1.8 s)
  H3 oyster        IDLE/blue_oyster_idle             the grumpy blue oyster leaning on his stick (4 s)
                   blue_oyster_land                  (0.9 s)
                   blue_oyster_hit                   (1.8 s)

  static/assets/spines/premiums/<name>.json             each one's skeleton, its `land`, its `idle` and its `hit`
  static/assets/spines/premiums/premiums.atlas + .webp   one mipmapped page for all of them
  static/assets/symbols/<name>.webp                     the still for the rules' pay table: frame 1 of the user's own
                                                        256 px sheet (folders/<blend name>/export/<blend name>_sheet)

The land (its README): the whole symbol drops onto the board (19.4 px of a 256 px symbol up, already falling, hits at
0.1 s, bounces twice) while its stone frame thumps a little (its height, about its foot) and he reacts inside it; its last
frame is his idle's first. His reaction is the land .blend (the idle's cut and rig, same pictures, weights and rest
places: checked, and that its last frame is the idle's frame 1); the drop and the thump are not in it (the user's
land_compose.py adds them to the rendered frames, from land_common.py's LIFT and THUMP): here they are the `root`
bone's translate and scale, from that same land_common.py, about the symbol's foot (the bottom of what shows at rest
in the land's own last frame). An `impact` event where the drop first hits, which must be constants LAND_IMPACT_MS
(stateGame's landLead starts a land that long before its reel hits the bottom of its slide).

The hit (its README; the timing is the user's hit_common.py): he reacts to the win in his frame (the hit .blend: the
idle's cut and rig again, checked the same way, its frame 1 the idle's frame 1; since the user's hits of 2026-12-18 19:40
("replace current hit animations with these new ones") he is shocked: wide eyes with tiny pupils and a blink with his
brows up are pictures only the hit has, kept from its .blend as numbers (Stored) and sharing the eyes' slot; a piece the
hit never shows (the chanterelle's old lids there) may differ in it), then comes closer (grows 21% round his
middle), pops to nothing with a 12 deg twist and fades out, while the frame (still all through) fades away with him; a
burst flashes over it all, and the last frame is empty. In the .blend his moves as a whole are the empty `hit_mid`
(his rig and smoke hang on it): here a bone `hit` at its place (between Spine's `root` and the rig; the smoke's slot
is on it too), keyed with its scale and turn. The fades are each card's material `hit_fade` (the picture's alpha
times it): the slots' alphas (the ember's times its own glow). The burst is a picture sequence on a card in the .blend
(layers/burst, drawn by the user's hit_fx.py): here it is that burst's own pieces (hit_fx.pieces with the hit's seed,
chips' colours and centre: flash, ring, puffs, spores, chips and glints), each a card fx_<kind>_<n> (a region fx/<kind>
of hit_fx's own pictures, on its own bone under `root`), keyed every frame it shows (place, size, turn, colour) and
thinned like the bones. An event `burst` where the burst flashes (constants PREMIUM_HIT_BURST_MS: the pop's sound).

Each .blend: an armature bending a picture on a grid mesh (the body) and small pictures on 4-point meshes (grass, stick,
rock, eyes, lids, the ember), each weighted to its bones; the frame, a still picture behind them filling the camera's
square view; the mascot's smoke, a mesh moved by a shape key a frame (keyed eval_time). The lids are shown and hidden by
keys (hide_render). The camera is orthographic and square: its view is the symbol's square (its 256 px frames).

How it becomes a skeleton:
- Bones: Spine's `root` in the middle of the camera's view; `hit` on it, where the hit's `hit_mid` is (still but in the
  hit); then the armature's (same names and parents; its `root` is `rig`, on `hit`), 1 unit = 1 px of the art (PPU per
  Blender unit), y up; then the burst's cards' bones, on `root`. The setup pose is frame 1 (the artwork at rest, as each
  README says), the meshes bound to the bones' rest places, so they bend exactly as Blender's armature does them.
- Slots, back to front by depth: the frame (a picture on `root`, the user's 256 px frame as drawn, not the .blend's
  scaled-up copy), the pieces (weighted meshes: each point on up to 4 bones, Blender's weights), the smoke (a mesh on
  `hit`), then the burst's cards (in hit_fx's drawing order, no picture but in the hit). Pieces shown and hidden by keys
  that are never shown at the same time share a slot (`eyes`: the open eyes, the squint and the blink as one slot's
  pictures), drawn where the one shown at frame 1 is.
- The body's mesh: spine_common's quadtree over Blender's grid (points kept where the picture shows, refined until every
  point is within TOL px of a 256 px symbol of where Blender puts it, at every frame of the idle, the land and the hit);
  the 4-point pieces as they are.
- The idle: bones sampled SAMPLES times a Blender frame, thinned where the motion is a straight line (spine_common's
  rdp); which picture each shared slot shows and the ember's glow (its material's keyed Alpha) every frame; the smoke's
  shape (deform keys, thinned the same way to DEFORM_TOL). It loops: the frame after the last is checked to be the first
  again.
- The land: the same, at its 60 fps (LAND_SAMPLES a frame), not looping, plus the root's drop and thump.
- The hit: the same, at its 60 fps (HIT_SAMPLES a frame), not looping, plus `hit`'s keys, the alphas and the burst.
- Pictures are cropped to what shows and shrunk to ATLAS px across the symbol's square (never more than the art's own
  px: the oyster's art is only 288 px across its square). The page is mipmapped: the symbols are always drawn as their
  skeletons (Symbol.svelte), never handed over to a still, so the mip levels make no jump.

Run from apps/new-game (~1 min):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python art-source/premiums-spine.py
  ... -- <check.json>   also writes Blender's own place for every mesh point every CHECK_EVERY-th frame there, of the
                        idle, the land (with its drop and thump) and the hit (with the burst's cards' corners and every
                        slot's colour), for a spine-core comparison
"""
import bpy, os, sys, json, math, importlib.util
import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spine_common
from spine_common import PPU, EDGE, SPINE_VERSION, COLOR_TOL, shrink, decompose, rdp, write_atlas, crop_of, \
    showing_cells, quadtree_mesh, color_keys

APP = os.path.dirname(HERE)
BLENDER_STUFF = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff")
# symbol: (name, its idle .blend in IDLE, its land and hit .blends (top level), the frame as the user drew it, in the
# idle's folder)
PREMIUMS = {
    # (H1 the chanterelle, H2 the mascot since the real math, 2026-12-18: kept in this order, the atlas's)
    "H2": ("mascot", "mushroom_mascot_frame_idle", "mushroom_mascot_frame_land", "mushroom_mascot_frame_hit",
           "source/sand_stone_frame_256.png"),
    "H1": ("chanterelle", "chanterelle_idle", "chanterelle_land", "chanterelle_hit", "source/yellow_stone_frame_256.png"),
    "H3": ("oyster", "blue_oyster_idle", "blue_oyster_land", "blue_oyster_hit", "source/stone_frame_blue_256.png"),
}
OUT = os.path.join(APP, "static", "assets", "spines", "premiums")
STILLS = os.path.join(APP, "static", "assets", "symbols")
NAME = "premiums"
SYMBOL_PX = 256        # the user's symbols' size (their frames' pictures)
ATLAS = 512            # atlas px across a symbol's square: twice its 256 px, for sharp symbols on big screens
TOL = 0.25             # px of a 256 px symbol a mesh point may be off Blender's, at any frame
SAMPLES = 2            # bone samples a Blender frame (30 fps: 60 a second, the game's rate)
DEFORM_TOL = 0.2       # px of a 256 px symbol the smoke may be off its shape between its kept keys (the mascot's),
                       # its offsets kept to whole art px (0.17 of a symbol px): it is a faint wisp, and a key a frame is ~0.8 MB
LAND_SAMPLES = 1       # bone samples a frame of the land (60 fps already)
LAND_IMPACT = 0.1      # s: where the land's drop first hits the board (constants.ts LAND_IMPACT_MS)
LAND_TOP_PX = 24       # px of room over the symbol in the land's rendered frames (land_compose.py TOP_PX)
HIT_SAMPLES = 1        # bone samples a frame of the hit (60 fps already)
HIT_BURST = 1.3833     # s: where the hit's burst flashes, hit_common FX["frame"] (constants.ts PREMIUM_HIT_BURST_MS)
FX_UNIT = 100          # px of a 256 px symbol across a burst card at scale 1 (its bone's scale: hit_fx's size / this)
FX_TOL = (0.1, 0.3, 0.1)     # how far a burst card may be off its frames between its kept keys: place and size (px of a
                             # 256 px symbol), turn (deg); its colour: spine_common.COLOR_TOL
PAGE_W = 1024
CHECK_EVERY = 3
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CHECK = argv[0] if argv else None
KNOWN_NODES = {"TEX_IMAGE", "VALUE", "MIX", "EMISSION", "MIX_SHADER", "BSDF_TRANSPARENT", "OUTPUT_MATERIAL", "MATH"}


def read_png(path):
    """Straight-alpha float RGBA (row 0 = top). (UnassociatedAlpha must be the read's config: set with specmod() after
    opening, OIIO has already premultiplied the colours.)"""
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


def material_of(o):
    """o's picture (float RGBA, straight, row 0 = top) and its material's keyed Alpha node, if any (the ember: the
    picture's alpha times it). Only the plain picture materials these .blends use (the hit's fade aside: fade_of)."""
    if isinstance(o, Stored):
        return o.img, None
    nt = o.data.materials[0].node_tree
    nodes = [n for n in nt.nodes if n.name not in ("hit_fade", "hit_fade_x")]
    types = {n.type for n in nodes}
    assert types <= KNOWN_NODES, "%s: material nodes %s" % (o.name, sorted(types - KNOWN_NODES))
    cov = nt.nodes.get("Coverage")
    assert cov is None or cov.outputs[0].default_value == 0.0, "%s: Coverage on (a render pass)" % o.name
    alpha = None
    if "MATH" in types:
        math_node, = [n for n in nodes if n.type == "MATH"]
        assert math_node.operation == "MULTIPLY" and "Alpha" in nt.nodes, "%s: an unknown alpha" % o.name
        alpha = nt.nodes["Alpha"]
    img = next(n.image for n in nodes if n.type == "TEX_IMAGE")
    iw, ih = img.size
    px = np.empty(iw * ih * 4, np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(ih, iw, 4)[::-1].copy(), alpha


def fade_of(o):
    """The hit's fade of o (hit_scene.py's): its material's value node hit_fade, multiplying what the mix shader's
    factor was (the picture's alpha, or the ember's alpha times its glow) as hit_fade_x."""
    nt = o.data.materials[0].node_tree
    v, x = nt.nodes["hit_fade"], nt.nodes["hit_fade_x"]
    assert v.type == "VALUE" and x.type == "MATH" and x.operation == "MULTIPLY", "%s: an unknown hit fade" % o.name
    assert [(l.to_node, l.to_socket) for l in v.outputs[0].links] == [(x, x.inputs[1])], "%s: hit_fade's links" % o.name
    to, = x.outputs[0].links
    assert to.to_node.type == "MIX_SHADER" and to.to_socket == to.to_node.inputs[0], "%s: hit_fade_x's link" % o.name
    return v


def grid_of(o, iw, ih):
    """o's regular grid: its vertex indices by (row from the top, column), where its rows and columns are in the
    picture (px), and the check that it lies flat on its picture (its rest place an affine map of the picture)."""
    if isinstance(o, Stored):
        return o.grid
    me = o.data
    uv = np.zeros((len(me.loops), 2)); vid = np.zeros(len(me.loops), int)
    me.uv_layers.active.data.foreach_get("uv", uv.ravel()); me.loops.foreach_get("vertex_index", vid)
    vuv = np.zeros((len(me.vertices), 2)); vuv[vid] = uv
    gu, gv = np.unique(np.round(vuv[:, 0], 5)), np.unique(np.round(vuv[:, 1], 5))
    assert len(gu) * len(gv) == len(me.vertices), "%s is not a regular grid" % o.name
    iu, iv = np.searchsorted(gu, np.round(vuv[:, 0], 5)), np.searchsorted(gv, np.round(vuv[:, 1], 5))
    grid = np.full((len(gv), len(gu)), -1)
    grid[len(gv) - 1 - iv, iu] = np.arange(len(vuv))
    assert (grid >= 0).all()
    X, Y = gu * iw, (1 - gv[::-1]) * ih
    rest = rest_px(o)
    A = np.column_stack([X[np.arange(grid.shape[1])][None, :].repeat(grid.shape[0], 0).ravel(),
                         Y[:, None].repeat(grid.shape[1], 1).ravel(), np.ones(grid.size)])
    fit, *_ = np.linalg.lstsq(A, rest[grid.ravel()], rcond=None)
    err = np.abs(A @ fit - rest[grid.ravel()]).max()
    assert err < 0.05, "%s: not flat on its picture (%.3f px)" % (o.name, err)
    return grid, X, Y


def to_px(co):
    return np.column_stack([co[:, 0] * PPU - OX, co[:, 2] * PPU - OZ])


def rest_px(o):
    if isinstance(o, Stored):
        return o.rest
    co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    M = np.array(o.matrix_world)
    return to_px(co @ M[:3, :3].T + M[:3, 3])


def evaluated_px(o):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = o.evaluated_get(dg).to_mesh()
    co = np.empty(len(ev.vertices) * 3); ev.vertices.foreach_get("co", co)
    o.evaluated_get(dg).to_mesh_clear()
    M = np.array(o.matrix_world)
    return to_px(co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])


class Bones:
    """The armature's bones in Spine's terms: 2D frames (px from the origin, y up, in the armature's own space: the
    hit's moves as a whole are `hit`'s), parents first, after Spine's root and `hit`."""

    def __init__(self, rig):
        assert np.allclose(np.array(rig.matrix_world), np.eye(4), atol=1e-6), "the armature is moved"
        self.rig, self.bones = rig, []

        def visit(b):
            self.bones.append(b)
            for ch in b.children:
                visit(ch)

        for b in rig.data.bones:
            if b.parent is None:
                visit(b)
        self.spine = {b.name: ("rig" if b.name == "root" else b.name) for b in self.bones}
        self.names = ["root", "hit"] + [self.spine[b.name] for b in self.bones]
        assert len(set(self.names)) == len(self.names)
        self.index = {b.name: i + 2 for i, b in enumerate(self.bones)}
        self.axis = {}                                                       # the other local axis in the picture
        for b in self.bones:                                                 # plane (Y is the bone's length)
            m = b.matrix_local
            want = np.array([-m.col[1].z, m.col[1].x])
            best = None
            for k in (0, 2):
                v = np.array([m.col[k].x, m.col[k].z])
                if np.linalg.norm(v) < 0.5:
                    continue
                for s in (1, -1):
                    err = np.linalg.norm(s * v / np.linalg.norm(v) - want / np.linalg.norm(want))
                    if best is None or err < best[0]:
                        best = (err, k, s)
            assert best[0] < 0.05, "bone %s is not flat in the picture plane" % b.name
            self.axis[b.name] = best[1:]

    def worlds(self, rest=False):
        out = {}
        for b in self.bones:
            m = b.matrix_local if rest else self.rig.pose.bones[b.name].matrix
            k, s = self.axis[b.name]
            out[b.name] = np.array([[m.col[1].x, s * m.col[k].x, m.col[3].x * PPU - OX],
                                    [m.col[1].z, s * m.col[k].z, m.col[3].z * PPU - OZ], [0, 0, 1.0]])
        return out

    def locals_of(self, w):
        out = {}
        for b in self.bones:
            L = np.linalg.inv(w[b.parent.name]) @ w[b.name] if b.parent else w[b.name]
            out[b.name] = (L[0, 2], L[1, 2]) + decompose(L[:2, :2])
        return out


def vertex_weights(o, s):
    """o's vertex s's weights {group: weight} (those over 1e-4)."""
    if isinstance(o, Stored):
        return o.weights[s]
    groups = {g.index: g.name for g in o.vertex_groups}
    return {groups[g.group]: g.weight for g in o.data.vertices[s].groups if g.weight > 1e-4}


def depth_of(o):
    """How far back o is (Blender's y: the farther, the earlier it is drawn)."""
    return o.depth if isinstance(o, Stored) else o.matrix_world.translation.y


def weighted_vertices(o, bones, rest_world, src, rest):
    """Spine's weighted vertices for o's points src (Blender vertex indices): each on its up to 4 heaviest bones."""
    verts = []
    for s in src:
        w = vertex_weights(o, s)
        top = sorted(w.items(), key=lambda kv: -kv[1])[:4]
        total = sum(x for _, x in top)
        assert top and all(b in bones.index for b, _ in top), "%s: vertex %d's groups %s" % (o.name, s, w)
        verts.append(len(top))
        p = np.append(rest[s], 1.0)
        for bname, wv in top:
            bx, by, _ = np.linalg.inv(rest_world[bname]) @ p
            verts += [bones.index[bname], round(float(bx), 2), round(float(by), 2), round(wv / total, 4)]
    return verts


def key(t):
    return {"time": round(float(t), 4)} if t > 0 else {}


def view_of(sc, blend):
    """The idle's camera: its middle (art px) and its square's side (art px), the symbol's square for the land too
    (the land's camera is taller: room for its drop)."""
    cam = sc.camera
    assert cam.data.type == "ORTHO" and sc.render.resolution_x == sc.render.resolution_y and \
        cam.data.shift_x == 0 and cam.data.shift_y == 0, "%s: not a square orthographic view" % blend
    assert np.allclose(np.array(cam.matrix_world.to_euler()), (math.pi / 2, 0, 0), atol=1e-4), "%s: camera turned" % blend
    return cam.matrix_world.translation.x * PPU, cam.matrix_world.translation.z * PPU, cam.data.ortho_scale * PPU


def parts(blend):
    """The scene's armature, its pieces (meshes it bends), its frame (a still card) and its deforms (shape-keyed). (A
    hit's burst card, hit_burst, is not one: the burst is made from its pieces, burst_of.)"""
    rig, = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.name != "hit_burst"]
    pieces = [o for o in meshes if o.modifiers]
    for o in pieces:                                                        # plain linear blend skinning, as Spine's
        arm, = o.modifiers
        assert arm.type == "ARMATURE" and arm.object == rig and arm.use_vertex_groups and not arm.use_bone_envelopes \
            and not arm.use_deform_preserve_volume and not arm.use_multi_modifier and not arm.vertex_group, o.name
    frames_obj = [o for o in meshes if not o.modifiers and o.name.endswith("_frame")]
    deforms = [o for o in meshes if not o.modifiers and o.data.shape_keys]
    assert len(frames_obj) == 1 and len(pieces) + 1 + len(deforms) == len(meshes), "%s: unknown objects" % blend
    return rig, pieces, frames_obj[0], deforms


def sample(sc, bones, pieces, deforms, per_frame, after, extra=None):
    """Every frame of the scene: the bones' locals (per_frame samples a frame, at their times), which pieces show, the
    keyed alphas, every piece's and deform's points (px); with `after`, also the bones and deforms of the frame after the
    last (a loop's seam); with `extra`, what extra(frame) gives every frame."""
    fps = sc.render.fps / sc.render.fps_base
    f0, f1 = sc.frame_start, sc.frame_end
    alpha_nodes = {o.name: material_of(o)[1] for o in pieces + deforms}
    out = {"fps": fps, "nframes": f1 - f0 + 1, "times": [], "samples": [], "visible": {o.name: [] for o in pieces},
           "alphas": {n: [] for n, a in alpha_nodes.items() if a is not None},
           "positions": {o.name: [] for o in pieces}, "depths": {o.name: [] for o in pieces}, "deform": {o.name: [] for o in deforms}, "extra": []}
    for f in range(f0, f1 + (2 if after else 1)):
        if f <= f1:
            for k in range(per_frame):
                sc.frame_set(f, subframe=k / per_frame)
                out["times"].append((f - f0 + k / per_frame) / fps)
                out["samples"].append(bones.locals_of(bones.worlds()))
        sc.frame_set(f)
        if f > f1:
            out["after"] = (bones.locals_of(bones.worlds()), {o.name: evaluated_px(o) for o in deforms})
            break
        for o in pieces:
            out["visible"][o.name].append(not o.hide_render)
        if any(o.hide_viewport for o in pieces + deforms):                  # (hidden ones are read too: their keys
            for o in pieces + deforms:                                      # hide them from the depsgraph as well)
                o.hide_viewport = False
            bpy.context.view_layer.update()
        for n in out["alphas"]:
            out["alphas"][n].append(float(alpha_nodes[n].outputs[0].default_value))
        for o in pieces:
            out["positions"][o.name].append(evaluated_px(o))
            out["depths"][o.name].append(o.matrix_world.translation.y)     # (keyed: a piece comes forward to show)
        for o in deforms:
            out["deform"][o.name].append(evaluated_px(o))
        if extra:
            out["extra"].append(extra(f))
    return out


def crop_padded(img, px0, px1, py0, py1):
    """img[py0:py1, px0:px1], clear where that reaches past the picture (a mesh may reach a little past its picture:
    the chanterelle's shocked eyes, on his body's grid)."""
    out = np.zeros((py1 - py0, px1 - px0, 4), np.float32)
    ih, iw = img.shape[:2]
    a0, a1, b0, b1 = max(px0, 0), min(px1, iw), max(py0, 0), min(py1, ih)
    out[b0 - py0:b1 - py0, a0 - px0:a1 - px0] = img[b0:b1, a0:a1]
    return out


class Stored:
    """A piece only the hit has (his shocked eyes: the user's hits of 2026-12-18 19:40), read from the hit's .blend at
    its frame 1 and kept as numbers (its picture, grid, rest place, weights and depth) for when the idle's .blend is
    open instead; material_of, grid_of, rest_px, vertex_weights and depth_of take it as they take a piece."""

    def __init__(self, o):
        self.name = o.name
        self.img = material_of(o)[0]
        assert material_of(o)[1] is None, "%s: a keyed alpha" % o.name
        ih, iw = self.img.shape[:2]
        self.grid = grid_of(o, iw, ih)
        self.rest = rest_px(o)
        self.weights = [vertex_weights(o, s) for s in range(len(o.data.vertices))]
        self.depth = o.matrix_world.translation.y


def fingerprint(o):
    """What a piece is: its picture, its points' weights (by group name) and its rest place (px)."""
    groups = {g.index: g.name for g in o.vertex_groups}
    weights = tuple(tuple(sorted((groups[g.group], round(g.weight, 6)) for g in v.groups)) for v in o.data.vertices)
    return material_of(o)[0], weights, rest_px(o)


def topology(o):
    """A deform's picture, triangles and uvs."""
    me = o.data
    uv = np.zeros((len(me.loops), 2)); vid = np.zeros(len(me.loops), int)
    me.uv_layers.active.data.foreach_get("uv", uv.ravel()); me.loops.foreach_get("vertex_index", vid)
    return material_of(o)[0], vid, uv


def transform_keys(arr, s0, times):
    """One bone's Spine timelines of its locals arr (samples x (x, y, rotation, scaleX, scaleY, shearY)) at times, from
    its setup s0, each channel thinned where its motion is a straight line (rdp)."""
    neutral = {"rotate": 0.0, "translate": 0.0, "scale": 1.0, "shear": 0.0}
    arr = np.asarray(arr, float)
    rot = np.degrees(np.unwrap(np.radians(arr[:, 2] - s0[2])))
    chans = {
        "rotate": (rot[:, None], 0.02, lambda v: {"value": round(float(v[0]), 3)}),
        "translate": (arr[:, 0:2] - np.array(s0[:2]), 0.02, lambda v: {"x": round(float(v[0]), 3), "y": round(float(v[1]), 3)}),
        "scale": (np.column_stack([arr[:, 3] / s0[3], arr[:, 4] / s0[4]]), 0.0002,
                  lambda v: {"x": round(float(v[0]), 5), "y": round(float(v[1]), 5)}),
        "shear": (np.column_stack([np.zeros(len(arr)), arr[:, 5] - s0[5]]), 0.02, lambda v: {"x": 0, "y": round(float(v[1]), 3)}),
    }
    bt = {}
    for ch, (vals, t_, fmt) in chans.items():
        if np.abs(vals - neutral[ch]).max() > t_:
            bt[ch] = [key(times[i]) | fmt(vals[i]) for i in rdp(times, vals, t_)]
    return bt


def bone_timelines(bones, setup, samples, times):
    """Spine bone timelines of samples (locals by Blender bone name) at times, from the setup pose, each channel thinned
    where its motion is a straight line (rdp)."""
    bone_tl = {}
    for b in bones.bones:
        bt = transform_keys([s[b.name] for s in samples], setup[b.name], times)
        if bt:
            bone_tl[bones.spine[b.name]] = bt
    return bone_tl


def affine_px(D):
    """A Blender world transform D that only turns about the view's axis (y) and scales, as the px map p -> a p + b."""
    D = np.array(D)
    assert np.allclose(D[1], [0, D[1, 1], 0, 0], atol=1e-6) and np.allclose(D[[0, 2], 1], 0, atol=1e-6), \
        "the hit's moves leave the picture's plane"
    a = D[np.ix_([0, 2], [0, 2])]
    O = np.array([OX, OZ])
    return a, a @ O + D[[0, 2], 3] * PPU - O


USER_MODULES = ("rig", "idle_rig", "hit_common", "hit_fx")


def user_modules(folder):
    """The hit's own scripts (folders/<hit>/scripts): rig.py (its settings: the burst's chips' colours and seed),
    hit_common.py (the timing), hit_fx.py (the burst). Every hit has its own copies, under the same names."""
    scripts = os.path.join(folder, "scripts")
    for n in USER_MODULES:
        sys.modules.pop(n, None)
    sys.path.insert(0, scripts)
    try:
        return [importlib.import_module(n) for n in ("rig", "hit_common", "hit_fx")]
    finally:
        sys.path.remove(scripts)
        for n in USER_MODULES:
            sys.modules.pop(n, None)


def burst_of(folder):
    """The hit's burst as its hit_compose.py draws it: hit_fx's pieces with the hit's seed and chips' colours, about
    where his middle is at the burst's frame, kept in the frames' picture (M px round the symbol). Returns the cards in
    drawing order [(slot name, kind, {frame: (x, y, size, turn, rgb, alpha)} where it shows)] (symbol px, y down),
    hit_fx's pictures {kind: float RGBA}, hit_common and the frame it bursts on."""
    rig, C, X = user_modules(folder)
    P = json.load(open(os.path.join(folder, "layers", "hit_points.json")))
    FOOT, MID, M = P["FOOT"], P["MID"], P["M"]
    assert P["LEN"] == C.LEN
    f = C.FX["frame"]
    lift, (sx, sy) = C.track(C.LIFT, f), C.track(C.SQUASH, f)
    # (hit_compose.where(f, MID): the pop turns and scales him about his middle, which stays put; then the squash about
    # his foot and the lift)
    centre = (FOOT[0] + sx * (MID[0] - FOOT[0]), FOOT[1] + sy * (MID[1] - FOOT[1]) - lift)
    cards, counts = [], {}
    for kind, _, state in X.pieces(C.FX, (-M, -M, 256 + M, 256 + M), C.LEN, centre, rig.HIT_CHIPS, rig.HIT_SEED):
        counts[kind] = counts.get(kind, 0) + 1
        states = {fr: state(fr) for fr in range(1, C.LEN + 1) if state(fr) is not None}
        frames = sorted(states)
        assert frames == list(range(frames[0], frames[-1] + 1)) and frames[-1] < C.LEN, "%s: a gap in its life" % kind
        cards.append(("fx_%s_%02d" % (kind, counts[kind]), kind, states))
    return cards, X.pictures(), C, f


def deform_keys(shapes, setup_shape, times, tol):
    """Deform keys (whole px offsets from the setup shape) where a straight line from the last would be tol off."""
    keys = []
    for f in rdp(times, shapes.reshape(len(shapes), -1), tol):
        off = np.round(shapes[f] - setup_shape).ravel()
        nz = np.nonzero(off)[0]
        k = key(times[f])
        if len(nz):
            k["offset"] = int(nz[0])
            k["vertices"] = [int(v) for v in off[nz[0]:nz[-1] + 1]]
        keys.append(k)
    return keys


def land_common(land_folder):
    """The land's timing as the user's frames were made with it (folders/<land>/scripts/land_common.py)."""
    spec = importlib.util.spec_from_file_location("land_common_%d" % len(sys.modules),
                                                  os.path.join(land_folder, "scripts", "land_common.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def foot_of(land_folder, land_blend, last):
    """The symbol's foot (its bottom edge, px of the 256 from its top) as land_compose.py takes it: under the lowest row
    that shows at rest, in the land's own last frame."""
    px = read_png(os.path.join(land_folder, "frames", "%s_%04d.png" % (land_blend, last)))
    assert px.shape[:2] == (SYMBOL_PX + LAND_TOP_PX, SYMBOL_PX), "%s: frames of %s" % (land_blend, px.shape)
    return int(np.nonzero(px[..., 3].max(1) > 0)[0].max()) + 1 - LAND_TOP_PX


regions, check = {}, {}
os.makedirs(OUT, exist_ok=True)
os.makedirs(STILLS, exist_ok=True)
fx_pictures = {}
for symbol, (name, blend, land_blend, hit_blend, frame_source) in PREMIUMS.items():
    folder = os.path.join(BLENDER_STUFF, "folders", blend)
    land_folder = os.path.join(BLENDER_STUFF, "folders", land_blend)
    hit_folder = os.path.join(BLENDER_STUFF, "folders", hit_blend)
    idle_path = os.path.join(BLENDER_STUFF, "IDLE", blend + ".blend")
    bpy.ops.wm.open_mainfile(filepath=idle_path)
    OX, OZ, span = view_of(bpy.context.scene, blend)                       # (to_px's, for both .blends)
    idle_names = {o.name for o in bpy.data.objects}
    density = min(1.0, ATLAS / span)                                        # atlas px per art px
    k_px = span / SYMBOL_PX                                                 # art px per px of a 256 px symbol
    spine_common.TOL = TOL * k_px

    # ------------------------------------------------ the land's .blend: him reacting (read first, kept as numbers)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(BLENDER_STUFF, land_blend + ".blend"))
    rig, pieces, frame_obj, deforms = parts(land_blend)
    land_bones = Bones(rig)
    land = sample(bpy.context.scene, land_bones, pieces, deforms, LAND_SAMPLES, after=False)
    land["rest"] = land_bones.worlds(rest=True)
    land["pieces"] = {o.name: fingerprint(o) for o in pieces}
    land["deforms"] = {o.name: topology(o) for o in deforms}
    land["frame"] = (material_of(frame_obj)[0], rest_px(frame_obj))

    # ------------------------------------------------ the hit's .blend: him reacting, then his moves as a whole (the
    # empty hit_mid, his rig and smoke on it), the fades (each card's hit_fade) (read first too, kept as numbers)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(BLENDER_STUFF, hit_blend + ".blend"))
    sc = bpy.context.scene
    sc.frame_set(sc.frame_start)
    rig, pieces, frame_obj, deforms = parts(hit_blend)
    mid_obj = bpy.data.objects["hit_mid"]
    assert "hit_burst" in bpy.data.objects and frame_obj.parent is None and rig.parent == mid_obj and \
        all(o.parent == mid_obj for o in deforms), "%s: not hit_scene.py's layout" % hit_blend
    hit_bones = Bones(rig)
    hit = {"rest": hit_bones.worlds(rest=True), "pieces": {o.name: fingerprint(o) for o in pieces},
           "deforms": {o.name: topology(o) for o in deforms}, "frame": (material_of(frame_obj)[0], rest_px(frame_obj))}
    mid0 = np.array(mid_obj.matrix_world)
    hit["only"] = [Stored(o) for o in pieces if o.name not in idle_names]  # (his shocked eyes)
    hit["mid"] = to_px(mid0[:3, 3][None])[0]                               # where `hit` is (px)
    fade_nodes = {o.name: fade_of(o) for o in pieces + deforms + [frame_obj]}
    hit |= sample(sc, hit_bones, pieces, deforms, HIT_SAMPLES, after=False, extra=lambda f: (
        affine_px(np.array(mid_obj.matrix_world) @ np.linalg.inv(mid0)),
        {n: float(v.outputs[0].default_value) for n, v in fade_nodes.items()}))
    sc.frame_set(sc.frame_start)
    assert np.abs(rest_px(frame_obj) - hit["frame"][1]).max() < 1e-6, "%s: the frame moves" % hit_blend

    # ------------------------------------------------ the idle's .blend: the skeleton
    bpy.ops.wm.open_mainfile(filepath=idle_path)
    sc = bpy.context.scene
    rig, pieces, frame_obj, deforms = parts(blend)
    bones = Bones(rig)
    short = lambda o: o.name.split("_", 1)[1]

    # the land and the hit are the idle's cut and rig: the same pieces, pictures, weights, rest places, bones and smoke
    rest_world = bones.worlds(rest=True)
    for what, other in (("land", land), ("hit", hit)):
        only = {o.name for o in other.get("only", [])}
        assert sorted(o.name for o in pieces) == sorted(n for n in other["pieces"] if n not in only) and \
            sorted(o.name for o in deforms) == sorted(other["deforms"]), "%s: other pieces in the %s" % (blend, what)
        for o in pieces:
            if not any(other["visible"][o.name]):                           # (never shown there: as it likes, unused;
                continue                                                    # the new hits' old lids)
            img, weights, rest = fingerprint(o)
            l_img, l_weights, l_rest = other["pieces"][o.name]
            assert np.array_equal(img, l_img), "%s: %s's picture differs in the %s" % (blend, o.name, what)
            assert weights == l_weights, "%s: %s's weights differ in the %s" % (blend, o.name, what)
            assert np.abs(rest - l_rest).max() < 1e-3, "%s: %s rests elsewhere in the %s" % (blend, o.name, what)
        for o in deforms:
            img, vid, uv = topology(o)
            l_img, l_vid, l_uv = other["deforms"][o.name]
            assert np.array_equal(img, l_img) and np.array_equal(vid, l_vid) and np.allclose(uv, l_uv, atol=1e-6), \
                "%s: %s differs in the %s" % (blend, o.name, what)
        assert np.array_equal(material_of(frame_obj)[0], other["frame"][0]) and \
            np.abs(rest_px(frame_obj) - other["frame"][1]).max() < 1e-3, "%s: the frame differs in the %s" % (blend, what)
        assert sorted(rest_world) == sorted(other["rest"]) and \
            all(np.allclose(rest_world[b], other["rest"][b], atol=1e-4) for b in rest_world), \
            "%s: the %s's bones rest elsewhere" % (blend, what)

    # ------------------------------------------------ sample the idle (and Blender's own places, for the mesh and checks)
    idle = sample(sc, bones, pieces, deforms, SAMPLES, after=True)
    fps, nframes = idle["fps"], idle["nframes"]
    duration = nframes / fps
    samples, positions, deform_px, alphas = idle["samples"], idle["positions"], idle["deform"], idle["alphas"]
    seam, seam_deform = idle["after"]
    for o in hit["only"]:                                                   # the hit's own pieces: hidden but in it
        assert not hit["visible"][o.name][0], "%s: %s at the hit's start" % (blend, o.name)    # (at its end: faded)
        idle["visible"][o.name] = [False] * nframes
        land["visible"][o.name] = [False] * land["nframes"]
    pieces = pieces + hit["only"]
    assert all(np.allclose(seam[b], samples[0][b], atol=1e-3) for b in seam), "%s: the loop's seam moves" % blend
    for o in deforms:
        assert np.abs(seam_deform[o.name] - deform_px[o.name][0]).max() < 0.01, "%s: %s's loop seam" % (blend, o.name)
    times = np.array(idle["times"] + [duration])                            # the loop ends on its start
    samples = samples + [samples[0]]

    # the land: 60 fps, ending on the idle's frame 1 (its bones, pictures, glow and smoke)
    L = land_common(land_folder)
    assert land["nframes"] == L.LEN and land["fps"] == L.FPS, "%s: %d frames at %g fps" % (land_blend, land["nframes"], land["fps"])
    land_times = np.array(land["times"])
    assert np.allclose(land_times, np.arange(L.LEN) / L.FPS)
    end = land["samples"][-1]
    worst = max(np.abs(np.array(end[b]) - np.array(samples[0][b])).max() for b in end)
    assert worst < 1e-3, "%s: the land's last frame isn't the idle's first (%.4f)" % (land_blend, worst)
    for o in pieces:
        assert land["visible"][o.name][-1] == idle["visible"][o.name][0], "%s: %s at the land's end" % (land_blend, o.name)
    for n in alphas:
        assert abs(land["alphas"][n][-1] - alphas[n][0]) < 0.5 / 255, "%s: %s's glow at the land's end" % (land_blend, n)
    for o in deforms:
        d = np.abs(land["deform"][o.name][-1] - deform_px[o.name][0]).max()
        assert d < 0.05, "%s: %s at the land's end (%.3f px)" % (land_blend, o.name, d)

    # the drop and the thump (land_common's LIFT, px up, and THUMP, the height, about the foot) as the root's
    lift = np.array([L.track(L.LIFT, f) for f in range(1, L.LEN + 1)])
    thump = np.array([L.track(L.THUMP, f) for f in range(1, L.LEN + 1)])
    assert lift[-1] == 0 and thump[-1] == 1, "%s: the drop doesn't end at rest" % land_blend
    impact = land_times[np.nonzero(lift == 0)[0][0]]
    assert abs(impact - LAND_IMPACT) < 1e-6, "%s: impact at %.3f s, not constants LAND_IMPACT_MS" % (land_blend, impact)
    foot = foot_of(land_folder, land_blend, L.LEN)
    foot_y = (SYMBOL_PX / 2 - foot) * k_px                                  # (art px, y up from the middle)
    drop_y = foot_y * (1 - thump) + lift * k_px                             # y' = foot_y + (y - foot_y) * thump + lift

    def dropped(p, f):
        p = np.array(p, float).copy()
        p[..., 1] = p[..., 1] * thump[f] + drop_y[f]
        return p

    # the hit: 60 fps, starting on the idle's frame 1 (its bones, pictures, glow and smoke; his moves as a whole at
    # rest, nothing faded), ending with everything faded away
    hit_cards, pictures, HC, burst_frame = burst_of(hit_folder)
    assert hit["nframes"] == HC.LEN and hit["fps"] == HC.FPS, "%s: %d frames at %g fps" % (hit_blend, hit["nframes"], hit["fps"])
    hit_times = np.array(hit["times"])
    assert np.allclose(hit_times, np.arange(HC.LEN) / HC.FPS)
    for kind, px in pictures.items():                                       # (one set for all: hit_fx.py is shared)
        assert kind not in fx_pictures or np.array_equal(fx_pictures[kind], px), "%s: another fx_%s" % (hit_blend, kind)
        fx_pictures[kind] = px
    first = hit["samples"][0]
    worst = max(np.abs(np.array(first[b]) - np.array(samples[0][b])).max() for b in first)
    assert worst < 1e-3, "%s: the hit's first frame isn't the idle's first (%.4f)" % (hit_blend, worst)
    for o in pieces:
        assert hit["visible"][o.name][0] == idle["visible"][o.name][0], "%s: %s at the hit's start" % (hit_blend, o.name)
    for n in alphas:
        assert abs(hit["alphas"][n][0] - alphas[n][0]) < 0.5 / 255, "%s: %s's glow at the hit's start" % (hit_blend, n)
    affines = [e[0] for e in hit["extra"]]                                  # his moves as a whole, px -> px
    assert np.allclose(affines[0][0], np.eye(2), atol=1e-6) and np.allclose(affines[0][1], 0, atol=1e-3)
    fades = {n: np.array([e[1][n] for e in hit["extra"]]) for n in hit["extra"][0][1]}
    assert all(v[0] == 1 and v[-1] == 0 for v in fades.values()), "%s: the fades don't go 1 -> 0" % hit_blend
    mid = hit["mid"]
    # the smoke in `hit`'s place (the armature's px): his moves as a whole are `hit`'s
    hit_deform = {o.name: [np.linalg.solve(a, (np.array(p) - b).T).T for (a, b), p in zip(affines, hit["deform"][o.name])]
                  for o in deforms}
    for o in deforms:
        d = np.abs(hit_deform[o.name][0] - deform_px[o.name][0]).max()
        assert d < 0.05, "%s: %s at the hit's start (%.3f px)" % (hit_blend, o.name, d)
    burst_time = (burst_frame - 1) / HC.FPS
    assert abs(burst_time - HIT_BURST) < 1e-4, "%s: bursts at %.4f s, not constants PREMIUM_HIT_BURST_MS" % (hit_blend, burst_time)

    # ------------------------------------------------ bones: setup pose = frame 1, meshes bound to the rest places
    setup = samples[0]
    bones_json = [{"name": "root"}, {"name": "hit", "parent": "root", "x": round(float(mid[0]), 3),
                                     "y": round(float(mid[1]), 3)}]
    for b in bones.bones:
        x, y, rot, sx, sy, shy = setup[b.name]
        if not b.parent:                                                    # (on `hit`, at mid)
            x, y = x - mid[0], y - mid[1]
        d = {"name": bones.spine[b.name], "parent": bones.spine[b.parent.name] if b.parent else "hit",
             "length": round(b.length * PPU, 2), "rotation": round(rot, 3), "x": round(x, 3), "y": round(y, 3)}
        if abs(sx - 1) > 1e-4: d["scaleX"] = round(sx, 4)
        if abs(sy - 1) > 1e-4: d["scaleY"] = round(sy, 4)
        if abs(shy) > 1e-3: d["shearY"] = round(shy, 3)
        bones_json.append(d)

    for c, kind, _ in hit_cards:                                            # the burst's cards, on the root
        bones_json.append({"name": c, "parent": "root"})

    # ------------------------------------------------ slots: pieces shown and hidden (in the idle, the land or the hit),
    # never two at once, share one
    switching = [o for o in pieces if not all(idle["visible"][o.name]) or not all(land["visible"][o.name]) or
                 not all(hit["visible"][o.name])]
    visible = {o.name: idle["visible"][o.name] for o in switching}
    land_visible = {o.name: land["visible"][o.name] for o in switching}
    hit_visible = {o.name: hit["visible"][o.name] for o in switching}
    both = {n: visible[n] + land_visible[n] + hit_visible[n] for n in visible}
    shared = []                                                             # [[objects]]
    for o in sorted(switching, key=lambda o: o.name):
        for group in shared:
            if not any(any(a and b for a, b in zip(both[o.name], both[g.name])) for g in group):
                group.append(o)
                break
        else:
            shared.append([o])
    slot_of = {}
    for i, group in enumerate(shared):
        slot = "eyes" if i == 0 else "eyes%d" % (i + 1)
        for o in group:
            slot_of[o.name] = slot
    for o in pieces:
        slot_of.setdefault(o.name, short(o))
    for o in deforms:
        slot_of[o.name] = short(o)

    def depth(o):
        if o.name in visible:                                               # a shared slot: where its frame-1 piece is
            group = next(g for g in shared if o in g)
            first = [g for g in group if visible[g.name][0]]
            return depth_of(first[0] if first else group[0])
        return depth_of(o)

    # ------------------------------------------------ attachments
    skin, mesh_points = {}, {}
    # the frame: the user's 256 px picture as drawn, over the camera's square view (the .blend's card)
    frame_px = read_png(os.path.join(folder, frame_source))
    corners = rest_px(frame_obj)
    lo, hi = corners.min(0), corners.max(0)
    assert np.allclose(hi - lo, span, atol=0.5) and np.allclose((lo + hi) / 2, 0, atol=0.5), \
        "%s: the frame card isn't the camera's view" % blend
    packed, _ = material_of(frame_obj)
    if packed.shape[:2] == frame_px.shape[:2]:                              # (premultiplied: the colour of clear px
        pre = lambda p: p[..., :3] * p[..., 3:4]                            # differs, and doesn't show)
        assert np.abs(pre(packed) - pre(frame_px)).max() < 1.5 / 255 and np.abs(packed - frame_px)[..., 3].max() < 1.5 / 255, \
            "%s: another frame" % blend
    regions["%s/frame" % name] = frame_px
    skin["frame"] = {"frame": {"path": "%s/frame" % name, "x": 0, "y": 0, "width": round(span, 2),
                               "height": round(span, 2)}}
    sizes = ["frame %dx%d" % frame_px.shape[1::-1]]
    for o in pieces:
        img, _ = material_of(o)
        ih, iw = img.shape[:2]
        grid, X, Y = grid_of(o, iw, ih)
        own = isinstance(o, Stored)                                         # (only in the hit)
        P = None if own else np.array(positions[o.name])[:, grid]           # (frames, rows, columns, 2)
        P_land = None if own or not any(land["visible"][o.name]) else np.array(land["positions"][o.name])[:, grid]
        P_hit = np.array(hit["positions"][o.name])[:, grid] if any(hit["visible"][o.name]) else None   # (with his
        # moves as a whole; none for a piece the land or the hit never shows: there it may be another mesh)
        rname = "%s/%s" % (name, short(o))
        if grid.size == 4:                                                  # a card: the whole picture, as it is
            region = shrink(img, density) if density < 1 else img
            pts, tris = [(0, 0), (0, 1), (1, 1), (1, 0)], [0, 1, 2, 0, 2, 3]
            px0, px1, py0, py1 = 0, iw, 0, ih
            note = "card"
        else:
            box = crop_of(img, X, Y, math.ceil(EDGE / density))
            j0, j1, i0, i1 = box
            px0, px1, py0, py1 = math.floor(X[i0]), math.ceil(X[i1]), math.floor(Y[j0]), math.ceil(Y[j1])
            part = crop_padded(img, px0, px1, py0, py1)
            region = shrink(part, density) if density < 1 else part
            show = showing_cells(region, X, Y, box, px0, py0)
            pts, tris, worst, cells = quadtree_mesh(np.concatenate([q for q in (P, P_land, P_hit) if q is not None]), box, show)
            note = "%d of Blender's %d points, worst %.2f art px (%.2f of a 256 px symbol)" % (
                len(pts), grid.size, worst, worst / k_px)
        regions[rname] = region
        src = [int(grid[j, i]) for j, i in pts]
        uvs = [((X[i] - px0) / (px1 - px0), (Y[j] - py0) / (py1 - py0)) for j, i in pts]
        att = {"type": "mesh", "path": rname, "uvs": [round(float(c), 5) for uv in uvs for c in uv], "triangles": tris,
               "vertices": weighted_vertices(o, bones, rest_world, src, rest_px(o)), "width": px1 - px0,
               "height": py1 - py0}
        skin.setdefault(slot_of[o.name], {})[short(o)] = att
        mesh_points[o.name] = (P, P_land, P_hit, pts)
        sizes.append("%s %dx%d (%s)" % (short(o), region.shape[1], region.shape[0], note))
    for o in deforms:                                                       # an unweighted mesh on `hit` (at mid)
        img, vid, uv = topology(o)
        ih, iw = img.shape[:2]
        me = o.data
        vuv = np.zeros((len(me.vertices), 2)); vuv[vid] = uv
        rname = "%s/%s" % (name, short(o))
        regions[rname] = img                                                # (tiny: kept as it is)
        shapes = np.array(deform_px[o.name])
        skin[slot_of[o.name]] = {short(o): {
            "type": "mesh", "path": rname, "uvs": [round(float(c), 5) for u, v in vuv for c in (u, 1 - v)],
            "triangles": [int(v) for v in vid], "vertices": [round(float(c), 2) for c in (shapes[0] - mid).ravel()],
            "width": iw, "height": ih}}
        assert all(len(p.vertices) == 3 for p in me.polygons), "%s: not triangles" % o.name
        sizes.append("%s %dx%d (%d points, a shape a frame)" % (short(o), iw, ih, len(me.vertices)))
    fx_size = round(FX_UNIT * k_px, 3)
    for c, kind, _ in hit_cards:                                            # the burst's cards: hit_fx's pictures
        skin[c] = {c: {"path": "fx/%s" % kind, "width": fx_size, "height": fx_size}}

    # ------------------------------------------------ slots json, back to front
    slots_json, seen = [], set()
    for o in sorted(pieces + deforms + [frame_obj], key=lambda o: -depth(o)):
        slot = "frame" if o == frame_obj else slot_of[o.name]
        if slot in seen:
            continue
        seen.add(slot)
        d = {"name": slot, "bone": "hit" if o in deforms else "root"}
        if o.name in visible:
            first = [g for g in shared if o in g][0]
            shown = [g for g in first if visible[g.name][0]]
            if shown:
                d["attachment"] = short(shown[0])
        else:
            d["attachment"] = "frame" if o == frame_obj else short(o)
        if o.name in alphas:
            d["color"] = "ffffff%02x" % int(round(alphas[o.name][0] * 255))
        slots_json.append(d)
    slots_json += [{"name": c, "bone": c} for c, _, _ in hit_cards]         # (in front: no picture but in the hit)

    # every frame of the idle, the land and the hit draws its shown pieces in Blender's order there
    slot_index = {d["name"]: i for i, d in enumerate(slots_json)}
    for what, run in (("idle", idle), ("land", land), ("hit", hit)):
        vis_all = run["visible"]
        for f in range(len(vis_all[pieces[0].name])):
            shown = sorted((o for o in pieces if vis_all[o.name][f]), key=lambda o: -run["depths"][o.name][f])
            order = [slot_index[slot_of[o.name]] for o in shown]
            assert order == sorted(order), "%s: the %s's frame %d draws %s in another order" % (
                blend, what, f + 1, [o.name for o in shown])

    members = {}                                                            # slot: its pieces (by name)
    for o in pieces + deforms:
        members.setdefault(slot_of[o.name], []).append(o.name)

    def slot_alphas(vis, alph, nf, fade=None):
        """Every piece slot's alpha a frame: the one it shows (the first if none) times its glow and fade, if any."""
        out = {}
        for slot, ns in members.items():
            vals = []
            for f in range(nf):
                n = ([n for n in ns if n not in vis or vis[n][f]] or ns)[0]
                vals.append((alph[n][f] if n in alph else 1.0) * (fade[n][f] if fade else 1.0))
            out[slot] = np.array(vals)
        return out

    def attachment_keys(vis, nf, ftimes):
        out = {}
        for group in shared:
            keys, last = [], "?"
            for f in range(nf):
                shown = [g for g in group if vis[g.name][f]]
                nm = short(shown[0]) if shown else None
                if nm != last:
                    keys.append(key(ftimes[f]) | {"name": nm})
                    last = nm
            out[slot_of[group[0].name]] = {"attachment": keys}
        return out

    # ------------------------------------------------ the idle
    bone_tl = bone_timelines(bones, setup, samples, times)
    ftimes = np.arange(nframes) / fps
    slot_tl = attachment_keys(visible, nframes, ftimes)
    for n, al in alphas.items():
        vals = np.array(al + al[:1])[:, None]
        t_ = np.append(ftimes, duration)
        slot_tl.setdefault(slot_of[n], {})["alpha"] = [key(t_[i]) | {"value": round(float(vals[i, 0]), 4)}
                                                       for i in rdp(t_, vals, 0.5 / 255)]
    deform_tl = {}
    for o in deforms:                                                       # a key where a straight line from the last
        shapes = np.array(deform_px[o.name] + deform_px[o.name][:1])        # would be DEFORM_TOL off (rdp), to whole px
        keys = deform_keys(shapes, shapes[0], np.append(ftimes, duration), DEFORM_TOL * k_px)
        deform_tl.setdefault(slot_of[o.name], {})[short(o)] = {"deform": keys}
        sizes.append("%s: idle %d of %d shapes kept" % (short(o), len(keys), len(shapes)))
    idle_json = {"bones": bone_tl, "slots": slot_tl}
    if deform_tl:
        idle_json["attachments"] = {"default": deform_tl}

    # ------------------------------------------------ the land
    land_bone_tl = {"root": {
        "translate": [key(land_times[i]) | {"x": 0, "y": round(float(drop_y[i]), 3)}
                      for i in rdp(land_times, drop_y[:, None], 0.02)],
        "scale": [key(land_times[i]) | {"x": 1, "y": round(float(thump[i]), 5)}
                  for i in rdp(land_times, thump[:, None], 0.0002)],
    }} | bone_timelines(bones, setup, land["samples"], land_times)
    land_slot_tl = attachment_keys(land_visible, L.LEN, land_times)
    for n in alphas:
        vals = np.array(land["alphas"][n])[:, None]
        land_slot_tl.setdefault(slot_of[n], {})["alpha"] = [key(land_times[i]) | {"value": round(float(vals[i, 0]), 4)}
                                                            for i in rdp(land_times, vals, 0.5 / 255)]
    land_deform_tl = {}
    for o in deforms:
        keys = deform_keys(np.array(land["deform"][o.name]), np.array(deform_px[o.name][0]), land_times,
                           DEFORM_TOL * k_px)
        land_deform_tl.setdefault(slot_of[o.name], {})[short(o)] = {"deform": keys}
        sizes.append("%s: land %d of %d shapes kept" % (short(o), len(keys), L.LEN))
    land_json = {"bones": land_bone_tl, "slots": land_slot_tl,
                 "events": [{"time": round(float(impact), 4), "name": "impact"}]}
    if land_deform_tl:
        land_json["attachments"] = {"default": land_deform_tl}

    # ------------------------------------------------ the hit
    # his moves as a whole: `hit` (at mid) carried by them; his reaction: the rig's bones, as the land's
    hit_locals = [tuple(a @ mid + b) + decompose(a) for a, b in affines]
    hit_bone_tl = {"hit": transform_keys(hit_locals, (mid[0], mid[1], 0.0, 1.0, 1.0, 0.0), hit_times)} | \
        bone_timelines(bones, setup, hit["samples"], hit_times)
    hit_slot_tl = attachment_keys(hit_visible, HC.LEN, hit_times)
    hit_alphas = slot_alphas(hit["visible"], hit["alphas"], HC.LEN, fades) | {"frame": fades[frame_obj.name]}
    for slot, vals in hit_alphas.items():                                   # the fades (the ember's times its glow)
        hit_slot_tl.setdefault(slot, {})["alpha"] = [key(hit_times[i]) | {"value": round(float(vals[i]), 4)}
                                                     for i in rdp(hit_times, vals[:, None], 0.5 / 255)]
    hit_deform_tl = {}
    for o in deforms:
        keys = deform_keys(np.array(hit_deform[o.name]), np.array(deform_px[o.name][0]), hit_times, DEFORM_TOL * k_px)
        hit_deform_tl.setdefault(slot_of[o.name], {})[short(o)] = {"deform": keys}
        sizes.append("%s: hit %d of %d shapes kept" % (short(o), len(keys), HC.LEN))
    fx_keys = 0
    for c, kind, states in hit_cards:                                       # the burst: each card where it shows
        fs = sorted(states)
        t = (np.array(fs) - 1) / HC.FPS
        st = [states[f] for f in fs]
        xy = np.array([((s[0] - SYMBOL_PX / 2) * k_px, (SYMBOL_PX / 2 - s[1]) * k_px) for s in st])
        size = np.array([[s[2] / FX_UNIT] for s in st])
        turn = np.array([[s[3]] for s in st])                               # (+: anticlockwise, as Spine's)
        bt = {"translate": [key(t[i]) | {"x": round(float(xy[i, 0]), 3), "y": round(float(xy[i, 1]), 3)}
                            for i in rdp(t, xy, FX_TOL[0] * k_px)],
              "scale": [key(t[i]) | {"x": round(float(size[i, 0]), 5), "y": round(float(size[i, 0]), 5)}
                        for i in rdp(t, size, FX_TOL[1] / FX_UNIT)]}
        if np.abs(turn).max() > 0:
            bt["rotate"] = [key(t[i]) | {"value": round(float(turn[i, 0]), 3)} for i in rdp(t, turn, FX_TOL[2])]
        hit_bone_tl[c] = bt
        hit_slot_tl[c] = {"attachment": [key(t[0]) | {"name": c}, key(fs[-1] / HC.FPS) | {"name": None}],
                          "rgba": color_keys(t, [list(s[4]) + [min(1.0, s[5])] for s in st])}
        fx_keys += sum(len(k) for k in bt.values()) + len(hit_slot_tl[c]["rgba"])
    hit_json = {"bones": hit_bone_tl, "slots": hit_slot_tl,
                "events": [{"time": round(float(burst_time), 4), "name": "burst"}]}
    if hit_deform_tl:
        hit_json["attachments"] = {"default": hit_deform_tl}

    data = {
        "skeleton": {"spine": SPINE_VERSION, "x": round(-span / 2, 3), "y": round(-span / 2, 3), "width": round(span, 3),
                     "height": round(span, 3), "fps": 60, "images": "./images/", "audio": ""},
        "bones": bones_json,
        "slots": slots_json,
        "skins": [{"name": "default", "attachments": skin}],
        "events": {"impact": {}, "burst": {}},
        "animations": {"land": land_json, "idle": idle_json, "hit": hit_json},
    }
    path = os.path.join(OUT, "%s.json" % name)
    with open(path, "w", newline="\n") as fh:
        json.dump(data, fh, separators=(",", ":"))

    # ------------------------------------------------ the still (the pay table): frame 1 of the user's own 256 px sheet
    with open(os.path.join(folder, "export", "%s_sheet.json" % blend)) as fh:
        cell = json.load(fh)["frames"]["%s_0001.png" % blend]["frame"]
    assert cell["w"] == cell["h"] == SYMBOL_PX, "%s: the sheet's cells aren't %d px" % (blend, SYMBOL_PX)
    sheet = read_png(os.path.join(folder, "export", "%s_sheet.png" % blend))
    write_webp(sheet[cell["y"]:cell["y"] + SYMBOL_PX, cell["x"]:cell["x"] + SYMBOL_PX],
               os.path.join(STILLS, "%s.webp" % name))

    count = lambda tl: sum(len(k) for t in tl.values() for k in t.values())
    print("%s %s (%s): %.1f s loop, square %.0f art px, atlas %.3f px per art px, %d bones (%d keys), slots %s" % (
        symbol, name, blend, duration, span, density, len(bones.bones), count(bone_tl), [s["name"] for s in slots_json]))
    print("   land (%s): %.3f s, impact %.3f s, foot at %d px of 256, %d bone keys (root %d)" % (
        land_blend, land_times[-1], impact, foot, count(land_bone_tl), count({"root": land_bone_tl["root"]})))
    print("   hit (%s): %.3f s, burst %.3f s, %s at (%.1f, %.1f), %d rig keys, %d burst cards (%d keys)" % (
        hit_blend, hit_times[-1], burst_time, "hit", mid[0], mid[1], count({b: hit_bone_tl[b] for b in hit_bone_tl
                                                                             if not b.startswith("fx_")}),
        len(hit_cards), fx_keys))
    print("   " + "; ".join(sizes))
    print("   %s %d KB, still %s.webp" % (os.path.basename(path), os.path.getsize(path) // 1024, name))

    if CHECK:                  # Blender's places of every mesh point (and the burst's cards'), every slot's colour
        half = span / 2
        square = np.array([[-1, -1], [-1, 1], [1, 1], [1, -1]], float)      # (a region's corners, Spine's order)
        r3 = lambda ps: [[round(float(c), 3) for c in p] for p in ps]
        check[name] = {"idle": {}, "land": {}, "hit": {}}
        anims = (("idle", nframes, fps, visible, slot_alphas(idle["visible"], alphas, nframes)),
                 ("land", L.LEN, L.FPS, land_visible, slot_alphas(land["visible"], land["alphas"], L.LEN)),
                 ("hit", HC.LEN, HC.FPS, hit_visible, hit_alphas))
        for anim, nf, f_fps, vis, slot_alpha in anims:
            for f in sorted(set(range(0, nf, CHECK_EVERY)) | {nf - 1}):
                points, colours = {}, {s: [1, 1, 1, round(float(v[f]), 4)] for s, v in slot_alpha.items()}
                for o in pieces:
                    if o.name in vis and not vis[o.name][f]:
                        continue
                    P, P_land, P_hit, pts = mesh_points[o.name]
                    at = P[f] if anim == "idle" else dropped(P_land[f], f) if anim == "land" else P_hit[f]
                    points["%s/%s" % (slot_of[o.name], short(o))] = r3(at[j, i] for j, i in pts)
                for o in deforms:
                    at = np.array(deform_px[o.name][f]) if anim == "idle" else \
                        dropped(land["deform"][o.name][f], f) if anim == "land" else np.array(hit["deform"][o.name][f])
                    points["%s/%s" % (slot_of[o.name], short(o))] = r3(at)
                points["frame/frame"] = r3(dropped(square * half, f) if anim == "land" else square * half)
                colours.setdefault("frame", [1, 1, 1, 1])
                if anim == "hit":
                    for c, kind, states in hit_cards:
                        s = states.get(f + 1)
                        if s is None:
                            continue
                        x, y, size, turn, rgb, a = s
                        cs, sn = math.cos(math.radians(turn)), math.sin(math.radians(turn))
                        q = square * size * k_px / 2
                        centre = np.array([(x - SYMBOL_PX / 2) * k_px, (SYMBOL_PX / 2 - y) * k_px])
                        points["%s/%s" % (c, c)] = r3(centre + q @ np.array([[cs, sn], [-sn, cs]]))
                        colours[c] = [round(float(v), 4) for v in list(rgb) + [min(1.0, a)]]
                check[name][anim][round(f / f_fps, 4)] = {"points": points, "colours": colours}

for kind, px in fx_pictures.items():                                       # the burst's pictures, as hit_fx makes them
    regions["fx/%s" % kind] = px
write_atlas(regions, OUT, NAME, page_w=PAGE_W, mipmaps=True)
if CHECK:
    with open(CHECK, "w") as fh:
        json.dump(check, fh)
    print("check data:", CHECK)
