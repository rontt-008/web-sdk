"""The high symbols, the user's snowy premiums, from their .blends in blender stuff (what they do and how they are built
and tuned: blender stuff/folders/<blend>/README.md):

  land   <stem>_land.blend (top level): the symbol drops in from 19 px above, already falling, thumps onto the ground
         (it squashes, its snow squashes, sags or slumps and springs back a moment later), bounces twice and settles
         on the still (54 frames at 60 fps), the same land as the icy letters (letters-spine.py)
  hit    <stem>_hit.blend (top level): it wins: crouches, springs up, hangs, lands, springs out and pops away to
         nothing, bursting into snow (a flash, a ring, puffs, snowflakes, chips of itself, glints); the symbol is gone
         by frame 66 and the burst by 85, the last frame (86 at 60 fps) is empty, so the tumble can fill its cell
  idle   IDLE/<stem>_idle.blend: a seamless loop (120 frames at 30 fps, 4 s) from the still: the symbol breathes and
         leans a little round its foot, its parts move in slow waves (the snow puffs and rocks, the antlers spread,
         the berries swell, the leaf stirs, the tree sways); the game loops it at rest

  H1 tree (pine_tree)   H2 antlers (antlers)   H3 berries (red_berries)   H4 pinecone (pinecone)

  static/assets/symbols/<name>.webp                      the still: the square round the symbol, at the art's own px
  static/assets/spines/premiums/premiums.atlas + .webp   one page for all four and the burst's six pictures, with
                                                         no mipmaps, like the stills: with them the skeleton looked
                                                         softer than the still it hands over to (the user, 2026-12-03:
                                                         "when the land animation ends the symbols resolution becomes
                                                         better and its kinda distracting")
  static/assets/spines/premiums/<name>.json             each one's skeleton, its land and its hit
  static/assets/spines/premiums/<name>_idle.json        each one's idle: a skeleton of its own on the same picture

Each .blend is one picture (symbol.png, packed in it, 256 x 256; the camera canvas is 14 px taller, on top) on a grid
mesh `symbol` of Blender's 2 px points, weighted to a DropRig: `drop` falls (or crouches, jumps), squashes and bounces
the whole symbol, `pop` under it carries the picture (the swell, the lean and, in the hit, the shrink to nothing), and
a bone per piece of snow (or berry cap, or leaf) moves it on its own. A symbol's land and hit have the same picture,
bones and weights (checked), so they are one skeleton and one mesh. That picture is the source of the still too, so the
land ends exactly on the still and the hit starts on it. (It has the same alpha as the chat copies the stills were
first cut from, 2026-12-02, by premium-symbols.py; their colours were recompressed in chat.)

The hit's extras (spine_common.burst, shared with the letters' hits):
- The symbol's material `fade` (its opacity, keyed 1 -> 0 over frames 61-66): the symbol slot's alpha.
- The burst: cards `fx_<kind>_<n>`, each a flat square (1 Blender unit, 100 px) in front of the symbol showing one of
  six pictures (fx_<kind>.png, the same in all four .blends), keyed every frame: place, size, turn (in the picture's
  plane) and object colour. Their material is the picture times the object colour, its alpha times the colour's alpha,
  over what's behind: in Spine a region on the card's bone, its slot's colour the object colour (sRGB, as Spine tints
  the sRGB picture; Blender multiplies in linear) and alpha. The cards keep their depth, so their slots go back to
  front by it, after the symbol. They have no attachment in the setup pose: the hit shows them (the land never does).

The stills (as premium-symbols.py cut them): the faint dark haze (alpha SPECK or less) is cleared and near-solid pixels
(alpha OPAQUE or more) made solid. Each still is an exact pixel crop (no resampling) of a square round the middle of the
symbol's box, sized so the four look the same size: its measure, the mean of its biggest side and the square root of
its area (alpha > 128), is FILL of the square. The game draws every square at constants PREMIUM_SIZE rows, so each
premium's measure is FILL * PREMIUM_SIZE rows (0.88: a little more than the letters' ~0.84). The skeleton's bounds are
that square, round its middle (the root), so the game sizes the land and hit exactly like the still.

The idles are skeletons of their own (the same picture, square and root; their own mesh, refined against the idle's
frames): the antlers' and berries' idles have bones the land hasn't (antler_L/R, berry_F/L/R, with the tips' snow and
the caps under them) and other weights, and the tree's sways by a Simple Deform (Bend) after its rig, which Spine
hasn't. The bend becomes bones (bend_as_bones): bend_0 .. bend_n under pop, about BEND_STEP px apart from the tree's
foot up to its top; at every frame each is put where the bend takes the row of points at its height (the best turn and
shift from Blender's points there without the bend to with it: the bend turns each row as one), the mesh's points
follow the nearest one instead of pop, and each snow band hangs from the one nearest the middle of its weights. A point
between levels is off by its distance squared times the bend's curvature over 2: hundredths of a px. Each idle is
checked by skinning its mesh with the bones' places (before the keys are thinned) against Blender's, every frame.

How a rig becomes a skeleton is in spine_common.py (copied from Crystal Hollows): the mesh is its quadtree over
Blender's grid, refined until every point that shows stays within TOL source px of Blender's at every frame of both
animations.
- `impact` event where the land's `drop` bone first comes down on the ground; it must be constants LAND_IMPACT_MS
  (stateGame's landLead starts every land that long before the symbol reaches its cell, letters and premiums alike).

Run from apps/cold-snap (~40 s):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python art-source/premiums-spine.py
  ... -- <check.json>   also writes Blender's own positions of the mesh's points (and the cards' corners and colours)
                        at every CHECK_EVERY-th frame there
"""
import bpy, os, sys, json, math
import numpy as np
import OpenImageIO as oiio
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spine_common
from spine_common import (PPU, EDGE, FX, Rig, image_px, mesh_attachment, setup_pose, sample, timelines, impact, burst,
                          write_skeleton, write_atlas, grid_of, positions, crop_of, showing_cells, quadtree_mesh)

spine_common.TOL = 0.5
APP = os.path.dirname(HERE)
BLENDS = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff")
PREMIUMS = [("tree", "pine_tree"), ("antlers", "antlers"), ("berries", "red_berries"), ("pinecone", "pinecone")]   # H1-H4
STILLS = os.path.join(APP, "static", "assets", "symbols")
OUT = os.path.join(APP, "static", "assets", "spines", "premiums")
NAME = "premiums"
FILL = 0.81
PREMIUM_SIZE = 1.086                 # (constants.ts PREMIUM_SIZE: the squares' size on the board, rows)
LAND_IMPACT = 0.1                    # (constants.ts LAND_IMPACT_MS, s)
SPECK = 8
OPAQUE = 240
QUALITY = 92
PAGE_W = 512
CHECK_EVERY = 3
BEND_STEP = 16                       # source px between the tree idle's bend bones (see the top)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CHECK = argv[0] if argv else None


def picture(o):
    """The symbol's picture, cleaned (uint8 RGBA, row 0 = top), and its size."""
    px, iw, ih = image_px(o)
    img = np.clip(np.round(px * 255), 0, 255).astype(np.uint8)
    alpha = img[..., 3]
    img[alpha <= SPECK] = 0
    img[..., 3][alpha >= OPAQUE] = 255
    return img, iw, ih


def square_of(img):
    """The still's square in whole source px (left, top, span) and the symbol's box and measure."""
    ys, xs = np.nonzero(img[..., 3] > 0)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    sy, sx = np.nonzero(img[..., 3] > 128)
    measure = (max(sx.max() - sx.min() + 1, sy.max() - sy.min() + 1) + np.sqrt(len(sx))) / 2
    span = int(round(measure / FILL))
    assert span >= max(x1 - x0, y1 - y0) + 2, "its box %d x %d does not fit a square of %d" % (x1 - x0, y1 - y0, span)
    return (int(round((x0 + x1) / 2 - span / 2)), int(round((y0 + y1) / 2 - span / 2)), span), (x1 - x0, y1 - y0), measure


def cut(source, left, top, span):
    """The square of the source, on a clear canvas where it runs off it."""
    canvas = np.zeros((span, span) + source.shape[2:], source.dtype)
    sx0, sy0 = max(left, 0), max(top, 0)
    sx1, sy1 = min(left + span, source.shape[1]), min(top + span, source.shape[0])
    canvas[sy0 - top : sy1 - top, sx0 - left : sx1 - left] = source[sy0:sy1, sx0:sx1]
    return canvas


def write_still(path, img):
    spec = oiio.ImageSpec(img.shape[1], img.shape[0], 4, oiio.UINT8)
    spec.attribute("oiio:UnassociatedAlpha", 1)
    spec.attribute("compression", "webp:%d" % QUALITY)
    out = oiio.ImageOutput.create(path)
    out.open(path, spec)
    out.write_image(np.ascontiguousarray(img))
    out.close()


def weights(o):
    """The mesh's weights, (points, groups), and its groups' names."""
    names = [g.name for g in o.vertex_groups]
    W = np.zeros((len(o.data.vertices), len(names)))
    for v in o.data.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    return W, names


def rigid(A, B):
    """The turn and shift (3 x 3, Spine's px) that best take points A to points B (least squares)."""
    ca, cb = A.mean(0), B.mean(0)
    U, _, Vt = np.linalg.svd((A - ca).T @ (B - cb))
    R = Vt.T @ U.T
    assert np.linalg.det(R) > 0
    M = np.eye(3)
    M[:2, :2], M[:2, 2] = R, cb - R @ ca
    return M


def bend_as_bones(r, o, bend, rest_y, img_top):
    """The tree's sway (its Simple Deform Bend, after the rig) as bones: see the top. Sets r up with them (names,
    parents, worlds) and gives which of them each vertex follows for `pop` (bone_of for mesh_attachment)."""
    foot = r.px(bend.origin.matrix_world.translation)
    n = int(math.ceil((img_top - foot[1]) / BEND_STEP)) + 1
    heights = foot[1] + np.arange(n) * (img_top - foot[1]) / (n - 1)
    names = ["bend_%d" % i for i in range(n)]
    # every frame, without the bend and with it: the bend takes each height's row of points (where the rig put them)
    # somewhere else, turned and shifted as one (exactly, as Blender bends: round one centre, by an angle that grows
    # with the height)
    bend.show_viewport = False
    P_flat = positions(r, o)
    bend.show_viewport = True
    P_bent = positions(r, o)
    assert np.abs(P_bent[0] - P_flat[0]).max() < 1e-3 and np.abs(P_bent - P_flat).max() > 1, "the bend isn't seen"
    G = np.empty((len(P_flat), n, 3, 3))
    for k in range(len(P_flat)):
        for i, h in enumerate(heights):
            row = np.abs(P_flat[k, :, 1] - h) <= 1.01
            assert row.sum() > 50, "too few points at %.1f px" % h
            G[k, i] = rigid(P_flat[k, row], P_bent[k, row])
    level = lambda y: int(np.clip(np.round((y - heights[0]) / (heights[1] - heights[0])), 0, n - 1))
    # each part follows the level nearest the middle of its weights
    W, groups = weights(o)
    parts = {g: level(float((W[:, c] * rest_y).sum() / W[:, c].sum())) for c, g in enumerate(groups) if g != "pop"}
    assert all(r.parent[p] == "pop" for p in parts), "a part not under pop"
    at = r.names.index("pop") + 1                                           # (parents before children)
    r.names = r.names[:at] + names + r.names[at:]
    r.parent.update({b: "pop" for b in names})
    r.parent.update({p: names[i] for p, i in parts.items()})
    base = r.worlds
    rest = base(rest=True)
    bend_rest = {}
    for b, h in zip(names, heights):                                        # turned as pop is, on the bend's axis
        bend_rest[b] = rest["pop"].copy()
        bend_rest[b][:2, 2] = (foot[0], h)
    unpop = np.linalg.inv(rest["pop"])

    def worlds(rest=False):
        w = base(rest)
        if rest:
            w.update(bend_rest)
            return w
        k = r.sc.frame_current - r.f0
        for i, b in enumerate(names):
            w[b] = G[k, i] @ w["pop"] @ unpop @ bend_rest[b]
        for p, i in parts.items():
            w[p] = G[k, i] @ w[p]
        return w
    r.worlds = worlds
    print("  bend: %d levels %.1f px apart from the foot (%.1f px) up; parts on levels %s" % (
        n, heights[1] - heights[0], foot[1], parts))
    vertex_level = [level(y) for y in rest_y]
    return lambda s, b: names[vertex_level[s]] if b == "pop" else b


def skinned(r, att, frames):
    """Where Spine puts the attachment's points with the rig's worlds at the given frames (no key thinning)."""
    index_of = {n: i for i, n in enumerate(r.names)}
    out = []
    for f in frames:
        r.sc.frame_set(f)
        w = r.worlds()
        M = [w[n] for n in r.names[1:]]
        M.insert(0, np.eye(3))
        v, pts, i = att["vertices"], [], 0
        while i < len(v):
            p = np.zeros(3)
            for j in range(v[i]):
                b, x, y, wt = v[i + 1 + 4 * j: i + 5 + 4 * j]
                p += wt * (M[b] @ np.array([x, y, 1.0]))
            pts.append(p[:2])
            i += 1 + 4 * v[i]
        out.append(pts)
    return np.array(out)


regions, check, fx_pictures = {}, {}, {}
os.makedirs(STILLS, exist_ok=True)
for name, stem in PREMIUMS:
    # ------------------------------------------------------------ the land, the still and the mesh's grid
    bpy.ops.wm.open_mainfile(filepath=os.path.join(BLENDS, stem + "_land.blend"))
    o = bpy.data.objects["symbol"]
    img, iw, ih = picture(o)
    (left, top, span), (bw, bh), measure = square_of(img)
    path = os.path.join(STILLS, "%s.webp" % name)
    write_still(path, cut(img, left, top, span))
    rows = PREMIUM_SIZE / span
    print("%s: square x%d y%d %d px -> %s.webp %d KB: drawn %.3f x %.3f rows, measure %.3f rows" % (
        name, left, top, span, name, os.path.getsize(path) // 1024, bw * rows, bh * rows, measure * rows))

    # the skeleton's root is the still's middle (Blender's px: y up from the picture's bottom)
    origin = (left + span / 2, ih - (top + span / 2))
    r = Rig("DropRig", origin)
    assert r.pieces == [o] and not r.cards, "%s land: more than the one mesh" % name
    assert all(r.rig.data.bones[g.name].use_deform for g in o.vertex_groups), "%s: a group of no deforming bone" % name
    land_setup, _, land_bones_json = setup_pose(r)
    grid, X, Y = grid_of(o, iw, ih)
    P_land = positions(r, o)[:, grid]                                       # (frames, rows, columns, 2)
    land_times, land_samples, land_alphas, _ = sample(r, False, {})
    land_tl, _ = timelines(r, land_setup, land_times, land_samples, land_alphas)
    hit_at = impact(land_times, land_samples, land_setup, "drop")
    assert abs(hit_at - LAND_IMPACT) < 0.5 / r.fps, "%s: impact at %.3f s, not constants LAND_IMPACT_MS" % (name, hit_at)
    land_W, land_groups = weights(o)
    co = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    land_fps = r.fps

    # ------------------------------------------------------------ the hit: the same picture, bones and weights
    bpy.ops.wm.open_mainfile(filepath=os.path.join(BLENDS, stem + "_hit.blend"))
    o = bpy.data.objects["symbol"]
    assert np.array_equal(picture(o)[0], img), "%s: the hit's picture is not the land's" % name
    hit_W, hit_groups = weights(o)
    assert hit_groups == land_groups and np.array_equal(hit_W, land_W), "%s: the hit's weights are not the land's" % name
    r = Rig("DropRig", origin, card_prefixes=(FX,))
    assert r.pieces == [o], "%s hit: more than the one mesh" % name
    # (antlers_hit.blend was once saved without its burst, 2026-12-03; the user wants it kept, 2026-12-08)
    assert r.cards, "%s hit: no snow burst (no %s_ cards) in %s_hit.blend" % (name, FX, stem)
    assert r.fps == land_fps
    setup, rest_world, bones_json = setup_pose(r)
    for n in land_setup:
        assert np.allclose(land_setup[n], setup[n], atol=1e-4), "%s: bone %s rests elsewhere in the hit" % (name, n)
    assert bones_json[:len(land_bones_json)] == land_bones_json
    assert np.array_equal(grid_of(o, iw, ih)[0], grid)
    P_hit = positions(r, o)[:, grid]
    hit_times, hit_samples, hit_alphas, _ = sample(r, False, {})
    hit_tl, _ = timelines(r, setup, hit_times, hit_samples, hit_alphas)

    # the symbol's fade and the burst's cards, every frame
    sc = r.sc
    b = burst(r, o, hit_times, fx_pictures)
    fades = b.fades

    # ------------------------------------------------------------ the mesh, close to Blender in both
    box = crop_of(img, X, Y, EDGE)
    j0, j1, i0, i1 = box
    px0, px1, py0, py1 = math.floor(X[i0]), math.ceil(X[i1]), math.floor(Y[j0]), math.ceil(Y[j1])
    region = img[py0:py1, px0:px1].astype(np.float32) / 255
    show = showing_cells(region, X, Y, box, px0, py0)
    # (the hit's frames from where it has faded out are left out: the symbol is gone, shrunk to nothing)
    shown = [k for k, a in enumerate(fades) if a > 0]
    pts, tris, worst, cells = quadtree_mesh(np.concatenate([P_land, P_hit[shown]]), box, show)
    src = [int(grid[j, i]) for j, i in pts]
    uvs = [((X[i] - px0) / (px1 - px0), (Y[j] - py0) / (py1 - py0)) for j, i in pts]
    rname = "%s/symbol" % name
    regions[rname] = region
    skin = {"symbol": {"symbol": mesh_attachment(r, o, rest_world, rname, src, uvs, tris, None, px1 - px0, py1 - py0)}}
    print("  crop %dx%d px, %d of %d cells show, quadtree %d cells: %d points (Blender's grid: %d), %d triangles, "
          "worst %.2f px off Blender" % (px1 - px0, py1 - py0, show.sum(), show.size, cells, len(src), grid.size,
                                         len(tris) // 3, worst))

    # ------------------------------------------------------------ the burst's cards (back to front) and the animations
    cards = b.cards
    skin.update(b.skin)
    slots_json = [{"name": "symbol", "bone": "root", "attachment": "symbol"}] + b.slots
    hit_slots = b.slot_timelines
    animations = {
        "land": {"bones": land_tl, "events": [{"time": round(hit_at, 4), "name": "impact"}]},
        "hit": {"bones": hit_tl, "slots": hit_slots},
    }
    pts_at = lambda P, k: np.array([P[k, j, i] for j, i in pts])
    still_at = np.column_stack([co[src, 0] * PPU - origin[0], co[src, 2] * PPU - origin[1]])
    off = lambda P, k: float(np.hypot(*(pts_at(P, k) - still_at).T).max())
    print("  land: %.3f s, starts %.2f px and ends %.2f px from the still, impact at %.3f s, %d keys" % (
        land_times[-1], off(P_land, 0), off(P_land, len(P_land) - 1), hit_at,
        sum(len(k) for t in land_tl.values() for k in t.values())))
    assert off(P_land, len(P_land) - 1) < 0.01, "%s: the land doesn't end on the still" % name
    gone = next(k for k, a in enumerate(fades) if a == 0)
    print("  hit: %.3f s, starts %.2f px from the still, gone from %.3f s, %d cards, %d bone keys, %d colour keys" % (
        hit_times[-1], off(P_hit, 0), hit_times[gone], len(cards),
        sum(len(k) for t in hit_tl.values() for k in t.values()),
        sum(len(s["rgba"]) for s in hit_slots.values())))
    assert off(P_hit, 0) < 0.01, "%s: the hit doesn't start on the still" % name

    if CHECK:                                                               # Blender's places, to check Spine against
        def frames_of(n):
            return sorted(set(range(0, n, CHECK_EVERY)) | {n - 1})
        entry = {"land": {round(k / r.fps, 4): {"symbol": pts_at(P_land, k).round(3).tolist()}
                          for k in frames_of(len(P_land))}, "hit": {}}
        for k in frames_of(len(P_hit)):
            sc.frame_set(r.f0 + k)
            frame = {"symbol": pts_at(P_hit, k).round(3).tolist() if fades[k] > 0 else None,
                     "_alpha": {"symbol": round(fades[k], 4)}}
            for c in cards:                                                  # Spine's order: BL, UL, UR, BR
                m = c.matrix_world
                frame[c.name] = [r.px(m @ Vector((x, 0, z))).round(3).tolist()
                                 for x, z in ((-0.5, -0.5), (-0.5, 0.5), (0.5, 0.5), (0.5, -0.5))]
                frame["_alpha"][c.name] = round(b.colours[c.name][k][3], 4)
            entry["hit"][round(k / r.fps, 4)] = frame
        check[name] = entry

    path = os.path.join(OUT, "%s.json" % name)
    write_skeleton(path, span, bones_json, slots_json, skin, animations, events=("impact",))
    print("  %d bones, %d slots, %s %d KB" % (len(r.names), len(slots_json), os.path.basename(path),
                                              os.path.getsize(path) // 1024))

    # ------------------------------------------------------------ the idle: its own skeleton on the same picture
    bpy.ops.wm.open_mainfile(filepath=os.path.join(BLENDS, "IDLE", stem + "_idle.blend"))
    o = bpy.data.objects["symbol"]
    assert np.array_equal(picture(o)[0], img), "%s: the idle's picture is not the land's" % name
    r = Rig("DropRig", origin)
    assert r.pieces == [o] and not r.cards, "%s idle: more than the one mesh" % name
    assert np.array_equal(grid_of(o, iw, ih)[0], grid)
    mods = [m.type for m in o.modifiers]
    assert mods in (["ARMATURE"], ["ARMATURE", "SIMPLE_DEFORM"]), "%s idle: modifiers %s" % (name, mods)
    bone_of = None
    if "SIMPLE_DEFORM" in mods:                                             # the tree's sway
        bend = o.modifiers[1]
        assert bend.deform_method == "BEND" and bend.origin is not None and not bend.vertex_group
        rest_y = co[:, 2] * PPU - origin[1]
        bone_of = bend_as_bones(r, o, bend, rest_y, ih - np.nonzero(img[..., 3] > 0)[0].min() - origin[1])
    setup, rest_world, bones_json = setup_pose(r)
    P_idle = positions(r, o)[:, grid]
    idle_times, idle_samples, idle_alphas, _ = sample(r, True, {})
    idle_tl, _ = timelines(r, setup, idle_times, idle_samples, idle_alphas)
    ipts, itris, iworst, icells = quadtree_mesh(P_idle, box, show)
    isrc = [int(grid[j, i]) for j, i in ipts]
    iuvs = [((X[i] - px0) / (px1 - px0), (Y[j] - py0) / (py1 - py0)) for j, i in ipts]
    att = mesh_attachment(r, o, rest_world, rname, isrc, iuvs, itris, None, px1 - px0, py1 - py0, bone_of=bone_of)
    iat = lambda k: np.array([P_idle[k, j, i] for j, i in ipts])
    istill = np.column_stack([co[isrc, 0] * PPU - origin[0], co[isrc, 2] * PPU - origin[1]])
    # Spine's skinning with the rig's own places (before the keys are thinned) against Blender's, at every frame
    off_spine = np.hypot(*(skinned(r, att, range(r.f0, r.f1 + 1)) - np.array([iat(k) for k in range(len(P_idle))])).T)
    print("  idle: %.3f s loop, quadtree %d cells: %d points, %d triangles, worst %.2f px off Blender; skinned "
          "worst %.2f px off it; starts %.2f px from the still, %d keys" % (
              idle_times[-1], icells, len(isrc), len(itris) // 3, iworst, off_spine.max(),
              float(np.hypot(*(iat(0) - istill).T).max()), sum(len(k) for t in idle_tl.values() for k in t.values())))
    assert float(np.hypot(*(iat(0) - istill).T).max()) < 0.01, "%s: the idle doesn't start on the still" % name
    assert off_spine.max() < 0.5, "%s: the idle's bones don't bend it as Blender does" % name
    path = os.path.join(OUT, "%s_idle.json" % name)
    write_skeleton(path, span, bones_json, [{"name": "symbol", "bone": "root", "attachment": "symbol"}],
                   {"symbol": {"symbol": att}}, {"idle": {"bones": idle_tl}})
    print("  %d bones, %s %d KB" % (len(r.names), os.path.basename(path), os.path.getsize(path) // 1024))
    if CHECK:
        check[name]["idle"] = {round(k / r.fps, 4): {"symbol": iat(k).round(3).tolist()}
                               for k in sorted(set(range(0, len(P_idle), CHECK_EVERY)) | {len(P_idle) - 1})}

for kind, px in fx_pictures.items():
    regions["fx/%s" % kind] = px
write_atlas(regions, OUT, NAME, page_w=PAGE_W, mipmaps=False)    # as sharp as the stills (see the top)
if CHECK:
    with open(CHECK, "w") as fh:
        json.dump(check, fh)
    print("check data:", CHECK)
