"""The user's unframed mushroom symbols, each a cut-out rig in three .blends (how each is cut, rigged and moved: blender
stuff/folders/<blend name>/README.md, the scripts the same in a symbol's three folders), as Spine skeletons that land,
loop their idle and hit (ending gone), like the framed premiums (premiums-spine.py):

  wild          the gold WILD letters in front of a white mushroom on its rocks (2026-12-18: "add these 3 animations
                for the wild"): IDLE/mushroom_wild_idle, mushroom_wild_drop, mushroom_wild_hit, and its `spawn`
                (2026-12-19: "add this wild mushroom spawn animation"): mushroom_wild_spawn
  blue_log      two glowing blue mushrooms growing out of a mossy log (2026-12-18: "add 1 of each animation,so each
                symbol should have land/hit/idle"): IDLE/blue_log_idle, blue_log_land, blue_log_hit
  mossy_skull   a skull under moss with three orange mushrooms on top (the same message): IDLE/mossy_skull_idle,
                mossy_skull_land, mossy_skull_hit

and with `-- letters`, the lows' stone letters the same way (2026-12-19: "i made hit and land animations for the non
premiums add them"): a, k, q, j, 10 from rock_<x>_land and rock_<x>_hit (no idle: at rest each is its setup pose,
the still; the whole picture moves as one piece on the `root` bone), to static/assets/spines/letters/<x>.json and
letters.atlas + .webp (their 256 px pictures at their own size), no stills (symbol-pictures.py's are the same
pictures)

  idle   a seamless loop from the still (120 frames at 30 fps, 4 s): the mushrooms sway and breathe (the wild's word
         floats, a ripple through its letters)
  land   the premiums' drop: 19.4 px of a 256 px symbol up, already falling, hits the board at 0.1 s and bounces twice;
         the soft parts squash and spring back (54 frames at 60 fps); its last frame is the still
  hit    a reaction (the mushrooms crouch, spring up and wobble; the wild's letters pop out like jelly), then the
         premiums' come-closer and pop in their burst, on the premiums' frames (107 at 60 fps): gone from frame 87,
         the last frame empty; its frames 1-3 are the still
  spawn  (the wild's only: a hit's WILD appearing in an empty cell) sparkles spiral in and gather into a glow, it
         goes poof (the hit's burst without chips and dust) and the WILD grows out of it from nothing, untwisting,
         overshoots and settles, its letters wobbling (90 frames at 60 fps): frame 1 empty, frames 82-90 the still

  static/assets/spines/mushrooms/<name>.json               each one's skeleton: its `land`, `idle` and `hit`
  static/assets/spines/mushrooms/mushrooms.atlas + .webp   one page for all of them (their pictures and the burst's),
                                                           mipmapped, as the premiums' (always drawn as the skeleton,
                                                           never handed to a still), packed in the order that gives
                                                           the lowest page
  static/assets/symbols/<name>.webp                        the still for the rules' pay table (the user's own
                                                           folders/<idle>/export/<symbol>_still.png, 256 px)

Each .blend: an armature bending grid meshes of the symbol's pictures; 1 Blender unit = 100 px of the symbol's own
picture, the picture in Blender's x and z, its square the 256 px cell (the wild's picture is 1254 px; the others' are
the 256 px symbol itself, drawn 4 x bigger for Blender: their mesh has a point at every corner of its 256 px).
- wild: armature `WildRig`, meshes `wild_mushroom` (the mushroom on its rocks) and `wild_letters` in front (the letters'
  picture, 2000 x 671, placed on the mushroom's at 0.68 of its px); bones root (the foot), stem, cap, word, W I L D.
- blue_log, mossy_skull: armature `Rig`, mesh `art`; bones root (the base and moss) and one per mushroom.
A symbol's three .blends have the same pictures, grids, weights and bone rests (checked). Each material has a `Fade`
value (its opacity: keyed in the hit) and a `Coverage` value (the render's second pass only). The hit also has a
picture sequence of the burst in front (`wild_burst`, `burst`: layers/burst, drawn by the folder's burst.py with
hit_fx.py, the premiums' burst): here it is that burst's own pieces (hit_fx.pieces with the hit's FX, chips' colours,
seed and centre), each a card fx_<kind>_<n> (a region fx/<kind> of hit_fx's own pictures, the same for all, on its own
bone under `root`), keyed every frame it shows (place, size, turn, colour) and thinned like the bones, as
premiums-spine.py's.

How it becomes a skeleton (spine_common.py):
- Bones: Spine's `root` in the middle of the symbol's cell (the still's middle); the armature's (same names and
  parents; its `root` is `rig` here, renamed in the opened file only, never saved, checked to bend it the same), 1
  unit = 1 px of the symbol's picture, y up; then the burst's cards' bones, on `root`. The setup pose is the rig at
  rest: the idle's frame 1, the land's last and the hit's first (checked against Blender), the still symbol.
- Slots, back to front by depth: the meshes (weighted: each point on up to 4 bones, Blender's weights), then the
  burst's cards in hit_fx's drawing order (no picture but in the hit).
- The meshes: spine_common's quadtree over Blender's grid (points kept where the picture shows, refined until every
  point is within TOL px of a 256 px symbol of where Blender puts it, at every frame of the idle, the land and the hit
  while it shows).
- Keys: the bones every Blender frame, thinned where the motion is a straight line. The idle loops (its frame 121 is
  its frame 1). The hit's fades are the slots' alphas.
- `impact` where the drop first hits (constants LAND_IMPACT_MS) and `burst` where the burst flashes (constants
  PREMIUM_HIT_BURST_MS), both checked; the spawn's `poof` where it goes poof (constants WILD_SPAWN.poof).
- The spawn (a picture sequence in front too, `wild_burst`: its folder's burst.py, the gathering sparkles of its
  gather() and the poof, hit_fx.pieces with its SPAWN_FX) the same way: its cards spawn_<kind>_<n>, its fade-in the
  meshes' slot alphas.
- Pictures cropped to what shows, shrunk to ATLAS px across the cell.

Run from apps/new-game (~1 min):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python art-source/mushrooms-spine.py
  ... -- letters        the letters instead
  ... -- [letters] <check.json>   also writes Blender's own place for every mesh point every CHECK_EVERY-th frame there, of
                        each idle, land and hit (with the burst's cards' corners and every slot's colour), for a
                        spine-core comparison
"""
import bpy, os, sys, json, math, itertools, importlib
import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spine_common
from spine_common import (PPU, EDGE, SPINE_VERSION, Rig, image_px, mesh_attachment, setup_pose, sample, timelines,
                          impact, write_atlas, crop_of, showing_cells, quadtree_mesh, shrink, rdp, color_keys)

APP = os.path.dirname(HERE)
BLENDER_STUFF = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff")


def plain(stem):
    """A symbol rigged as blue_log and mossy_skull are (their shared scripts' rig.py)."""
    return dict(blends={"idle": os.path.join("IDLE", stem + "_idle.blend"), "land": stem + "_land.blend",
                        "hit": stem + "_hit.blend"},
                hit_folder=stem + "_hit", still=os.path.join(stem + "_idle", "export", stem + "_still.png"),
                rig="Rig", pieces=[("art", "symbol")], burst="burst", size=256)


def rock(stem):
    """A stone letter (rock_a, rock_k, rock_q, rock_j, rock_10): rigged as blue_log is, but with no idle (the still
    at rest is its setup pose) and no parts of its own (the whole picture on the `root` bone: stone doesn't bend).
    Its still for the rules is symbol-pictures.py's (the same picture)."""
    return dict(blends={"land": stem + "_land.blend", "hit": stem + "_hit.blend"}, hit_folder=stem + "_hit",
                still=None, rig="Rig", pieces=[("art", "symbol")], burst="burst", size=256)


SYMBOLS = {
    "wild": dict(blends={"idle": os.path.join("IDLE", "mushroom_wild_idle.blend"), "land": "mushroom_wild_drop.blend",
                         "hit": "mushroom_wild_hit.blend"},
                 hit_folder="mushroom_wild_hit",
                 spawn="mushroom_wild_spawn.blend", spawn_folder="mushroom_wild_spawn",
                 still=os.path.join("mushroom_wild_idle", "export", "mushroom_wild_still.png"),
                 rig="WildRig", pieces=[("wild_mushroom", "mushroom"), ("wild_letters", "letters")],
                 burst="wild_burst", size=1254),
    "blue_log": plain("blue_log"),
    "mossy_skull": plain("mossy_skull"),
}
# the lows' stone letters (2026-12-19: "i made hit and land animations for the non premiums add them":
# rock_<a|k|q|j|10>_land and _hit .blends): `-- letters`
LETTERS = {name: rock("rock_" + name) for name in ("a", "k", "q", "j", "10")}
# what is made: OUT/<name>.json for each symbol and one NAME.atlas page; ATLAS: atlas px across the cell (the
# mushrooms' twice their 256 px, as the premiums'; the letters' their own 256 px: their pictures are 256 px and
# the game drew them as those stills); BIG: atlas px, pictures taller than this are packed first, in every order
# (then the rest)
SETS = {
    "mushrooms": dict(symbols=SYMBOLS, atlas=512, big=256),
    "letters": dict(symbols=LETTERS, atlas=256, big=128),
}
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NAME = argv.pop(0) if argv and argv[0] in SETS else "mushrooms"
OUT = os.path.join(APP, "static", "assets", "spines", NAME)
STILLS = os.path.join(APP, "static", "assets", "symbols")
CELL = 256
ATLAS = SETS[NAME]["atlas"]
TOL_PX = 0.25           # px of a 256 px symbol a mesh point may be off Blender's, at any frame
LAND_IMPACT = 0.1       # s (constants.ts LAND_IMPACT_MS)
HIT_BURST = 1.3833      # s (constants.ts PREMIUM_HIT_BURST_MS)
SPAWN_POOF = 0.3833     # s (constants.ts WILD_SPAWN.poof)
FX_UNIT = 100           # px of a 256 px symbol across a burst card at scale 1 (as premiums-spine.py's)
FX_TOL = (0.1, 0.3, 0.1)  # a burst card's keys: place (px of a 256 px symbol), size (px), turn (deg)
BIG = SETS[NAME]["big"]
CHECK_EVERY = 3
CHECK = argv[0] if argv else None


def grid_placed(o, iw, ih, size):
    """Blender's grid of a mesh on its picture, placed on the symbol's picture (size px square) by a scale and shift
    (the wild's letters at 0.68; the 4 x pictures at 0.25): its vertex indices by (row from the top, column), where
    its rows and columns are in its own picture (px), and the scale (symbol picture px per px of its own)."""
    me = o.data
    uv = np.zeros((len(me.loops), 2)); vid = np.zeros(len(me.loops), int)
    me.uv_layers.active.data.foreach_get("uv", uv.ravel()); me.loops.foreach_get("vertex_index", vid)
    vuv = np.zeros((len(me.vertices), 2)); vuv[vid] = uv
    gu, gv = np.unique(np.round(vuv[:, 0], 6)), np.unique(np.round(vuv[:, 1], 6))
    assert len(gu) * len(gv) == len(me.vertices), "%s is not a regular grid" % o.name
    iu, iv = np.searchsorted(gu, np.round(vuv[:, 0], 6)), np.searchsorted(gv, np.round(vuv[:, 1], 6))
    grid = np.full((len(gv), len(gu)), -1)
    grid[len(gv) - 1 - iv, iu] = np.arange(len(vuv))
    assert (grid >= 0).all()
    X, Y = gu * iw, (1 - gv[::-1]) * ih
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    px_, py_ = co[grid, 0] * PPU, size - co[grid, 2] * PPU                # on the symbol's picture (y down)
    s = (px_[0, -1] - px_[0, 0]) / (X[-1] - X[0])
    assert np.allclose(px_, px_[0, 0] + s * (X[None, :] - X[0]), atol=0.01) and \
        np.allclose(py_, py_[0, 0] + s * (Y[:, None] - Y[0]), atol=0.01), "%s is not its picture, scaled" % o.name
    return grid, X, Y, s


def weights(o):
    names = [g.name for g in o.vertex_groups]
    W = np.zeros((len(o.data.vertices), len(names)), np.float32)
    for v in o.data.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    return W, names


def evaluated(o):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = o.evaluated_get(dg).to_mesh()
    co = np.empty(len(ev.vertices) * 3); ev.vertices.foreach_get("co", co)
    o.evaluated_get(dg).to_mesh_clear()
    return co.reshape(-1, 3)


def positions32(r, o, grid):
    """Blender's place for every grid point at every frame, Spine's px: (frames, rows, columns, 2), float32."""
    out = np.empty((r.f1 - r.f0 + 1,) + grid.shape + (2,), np.float32)
    M = np.array(o.matrix_world)
    for k, f in enumerate(range(r.f0, r.f1 + 1)):
        r.sc.frame_set(f)
        co = evaluated(o) @ M[:3, :3].T + M[:3, 3]
        out[k, ..., 0] = ((co[:, 0] - r.OX) * PPU)[grid]
        out[k, ..., 1] = ((co[:, 2] - r.OZ) * PPU)[grid]
    return out


def rename_root(rig_name, meshes):
    """The armature's `root` is `rig` (Spine's own root is `root`): renamed in the open file (never saved), which
    renames its vertex groups and keys too; checked by bending the meshes at a few frames before and after."""
    sc = bpy.context.scene
    n = sc.frame_end - sc.frame_start
    frames = sorted({sc.frame_start, sc.frame_start + n // 4, sc.frame_start + n // 2, sc.frame_end - 3})
    before = []
    for f in frames:
        sc.frame_set(f)
        before.append([evaluated(o) for o in meshes])
    rig = bpy.data.objects[rig_name]
    rig.data.bones["root"].name = "rig"
    assert "rig" in rig.pose.bones and all("root" not in [g.name for g in o.vertex_groups] for o in meshes)
    for f, was in zip(frames, before):
        sc.frame_set(f)
        for o, co in zip(meshes, was):
            assert np.abs(evaluated(o) - co).max() < 1e-6, "%s bends otherwise with the root renamed" % o.name
    assert any(np.abs(b[0] - before[0][0]).max() > 0.005 for b in before[1:]), "nothing moves"


def user_modules(folder, burst=False):
    """The hit's (or the spawn's) own scripts (folders/<hit>/scripts): rig (its settings), motion (the timing and the
    burst's FX), hit_fx (the burst), and if asked burst (the spawn's gathering sparkles)."""
    scripts = os.path.join(folder, "scripts")
    names = ("rig", "motion", "hit_fx", "imgio", "burst")
    for n in names:
        sys.modules.pop(n, None)
    sys.path.insert(0, scripts)
    try:
        return [importlib.import_module(n) for n in ("rig", "motion", "hit_fx") + (("burst",) if burst else ())]
    finally:
        sys.path.remove(scripts)
        for n in names:
            sys.modules.pop(n, None)


def burst_of(folder, size, anim="hit"):
    """The hit's burst as its burst.py draws it: hit_fx's pieces with the hit's FX, seed and chips' colours, about
    the cell's middle, kept in the frames' picture; the spawn's (anim "spawn") the same with the spawn's FX, after
    its gathering sparkles (burst.gather), all in drawing order as its burst.py sorts them. Returns the cards in
    drawing order [(slot name, kind, {frame: (x, y, size, turn, rgb, alpha)} where it shows)] (px of the 256 px
    symbol, y down; named fx_<kind>_<n> for the hit, spawn_<kind>_<n> for the spawn), hit_fx's pictures, rig and
    motion."""
    R, M, X, *B = user_modules(folder, burst=anim == "spawn")
    assert R.ANIM == anim and R.CELL == CELL and getattr(R, "SIZE", CELL) == size and tuple(R.MID) == (size / 2,) * 2
    FW, FH = R.FRAME
    centre = (R.MID[0] * CELL / size, R.MID[1] * CELL / size)
    plist = X.pieces(M.FX, (-R.AT[0], -R.AT[1], FW - R.AT[0], FH - R.AT[1]), R.LEN, centre, R.HIT_CHIPS, R.HIT_SEED)
    if anim == "spawn":
        plist = sorted(B[0].gather(centre, R.HIT_SEED) + plist, key=lambda p: p[1])
    prefix = {"hit": "fx", "spawn": "spawn"}[anim]
    cards, counts = [], {}
    for kind, _, state in plist:
        counts[kind] = counts.get(kind, 0) + 1
        states = {fr: state(fr) for fr in range(1, R.LEN + 1) if state(fr) is not None}
        frames = sorted(states)
        assert frames == list(range(frames[0], frames[-1] + 1)) and frames[-1] < R.LEN, "%s: a gap in its life" % kind
        cards.append(("%s_%s_%02d" % (prefix, kind, counts[kind]), kind, states))
    return cards, X.pictures(), R, M


def card_keys(cards, fps, K):
    """A burst's cards' keys, each where it shows (place, size, turn; its picture and colour): (bone timelines, slot
    timelines, how many keys)."""
    bones, slots, n = {}, {}, 0
    for c, kind, states in cards:
        fs = sorted(states)
        t = (np.array(fs) - 1) / fps
        st = [states[f] for f in fs]
        xy = np.array([((s_[0] - CELL / 2) * K, (CELL / 2 - s_[1]) * K) for s_ in st])
        sz = np.array([[s_[2] / FX_UNIT] for s_ in st])
        turn = np.array([[s_[3]] for s_ in st])                             # (+: anticlockwise, as Spine's)
        bt = {"translate": [key(t[i]) | {"x": round(float(xy[i, 0]), 3), "y": round(float(xy[i, 1]), 3)}
                            for i in rdp(t, xy, FX_TOL[0] * K)],
              "scale": [key(t[i]) | {"x": round(float(sz[i, 0]), 5), "y": round(float(sz[i, 0]), 5)}
                        for i in rdp(t, sz, FX_TOL[1] / FX_UNIT)]}
        if np.abs(turn).max() > 0:
            bt["rotate"] = [key(t[i]) | {"value": round(float(turn[i, 0]), 3)} for i in rdp(t, turn, FX_TOL[2])]
        bones[c] = bt
        slots[c] = {"attachment": [key(t[0]) | {"name": c}, key(fs[-1] / fps) | {"name": None}],
                    "rgba": color_keys(t, [list(s_[4]) + [min(1.0, s_[5])] for s_ in st])}
        n += sum(len(k) for k in bt.values()) + len(slots[c]["rgba"])
    return bones, slots, n


def key(t):
    return {"time": round(float(t), 4)} if t > 0 else {}


def write_webp(px, path, quality=95):
    spec = oiio.ImageSpec(px.shape[1], px.shape[0], 4, oiio.UINT8)
    spec.attribute("oiio:UnassociatedAlpha", 1)
    spec.attribute("compression", "webp:%d" % quality)
    out = oiio.ImageOutput.create(path)
    out.open(path, spec)
    out.write_image(np.ascontiguousarray(px))
    out.close()


def export(name, cfg, regions, fx_pictures, check):
    """One symbol: its three .blends to <name>.json, its pictures added to regions (and the burst's to fx_pictures),
    its still to symbols/<name>.webp, Blender's places to check (if asked)."""
    size = cfg["size"]
    K = size / CELL                                                         # picture px per px of a 256 px symbol
    origin = (size / 2, size / 2)                                           # the cell's middle (Blender's x and z, px)
    pieces = cfg["pieces"]
    spine_common.TOL = TOL_PX * K
    blends = dict(cfg["blends"], **({"spawn": cfg["spawn"]} if "spawn" in cfg else {}))
    anims = [a for a in ("idle", "land", "hit", "spawn") if a in blends]  # (the letters have no idle; the wild a spawn)
    first, runs = None, {}
    for anim in anims:
        bpy.ops.wm.open_mainfile(filepath=os.path.join(BLENDER_STUFF, blends[anim]))
        sc = bpy.context.scene
        if anim in ("hit", "spawn"):                                        # (rebuilt from its pieces: burst_of)
            b = bpy.data.objects[cfg["burst"]]
            img = next(n.image for n in b.active_material.node_tree.nodes if n.type == "TEX_IMAGE")
            assert img.source == "SEQUENCE" and len(b.data.vertices) == 4 and not b.modifiers
            bpy.data.objects.remove(b)
        objs = [bpy.data.objects[n] for n, _ in pieces]
        rename_root(cfg["rig"], objs)
        r = Rig(cfg["rig"], origin)
        assert sorted(o.name for o in r.pieces) == sorted(n for n, _ in pieces) and not r.cards
        assert [o.name for o in sorted(objs, key=lambda o: -o.location.y)] == [n for n, _ in pieces], "depth order"
        for o in objs:
            assert o.parent == r.rig and all(r.rig.data.bones[g.name].use_deform for g in o.vertex_groups)
        pics, grids, wts = {}, {}, {}
        for o in objs:
            px, iw, ih = image_px(o)
            pics[o.name] = px
            grids[o.name] = grid_placed(o, iw, ih, size)
            wts[o.name] = weights(o)
        setup, rest_world, bones_json = setup_pose(r)
        if first is None:
            first = dict(pics=pics, grids=grids, wts=wts, setup=setup, bones_json=bones_json)
        else:
            for o in objs:
                n = o.name
                assert np.array_equal(pics[n], first["pics"][n]), "%s %s: %s's picture is not the idle's" % (name, anim, n)
                g, g0 = grids[n], first["grids"][n]
                assert np.array_equal(g[0], g0[0]) and np.allclose(g[1], g0[1]) and np.allclose(g[2], g0[2])
                assert wts[n][1] == first["wts"][n][1] and np.array_equal(wts[n][0], first["wts"][n][0]), \
                    "%s %s: %s's weights are not the idle's" % (name, anim, n)
            for n in setup:
                assert np.allclose(setup[n], first["setup"][n], atol=1e-4), "%s %s: bone %s rests elsewhere" % (
                    name, anim, n)
            assert bones_json == first["bones_json"]
        P = {o.name: positions32(r, o, grids[o.name][0]) for o in objs}
        times, samples, alphas, _ = sample(r, anim == "idle", {})
        tl, _ = timelines(r, setup, times, samples, alphas)
        fades = None
        if anim in ("hit", "spawn"):
            fades = {}
            for o in objs:
                node = o.active_material.node_tree.nodes["Fade"]
                vals = []
                for f in range(r.f0, r.f1 + 1):
                    sc.frame_set(f)
                    vals.append(float(node.outputs[0].default_value))
                fades[o.name] = np.array(vals)
            fs = list(fades.values())
            ends = (1, 0) if anim == "hit" else (0, 1)                      # (the hit fades out, the spawn in)
            assert all(np.array_equal(f_, fs[0]) for f_ in fs) and (fs[0][0], fs[0][-1]) == ends, "the %s's fades" % anim
        else:
            for o in objs:
                nt = o.active_material.node_tree
                assert nt.nodes["Fade"].outputs[0].default_value == 1 and not (
                    nt.animation_data and nt.animation_data.action)
        still = {}                                                          # where the setup pose puts every point
        for o in objs:
            co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
            g = grids[o.name][0]
            still[o.name] = np.stack([(co[g, 0] + o.matrix_world[0][3] - r.OX) * PPU,
                                      (co[g, 2] + o.matrix_world[2][3] - r.OZ) * PPU], -1)
        runs[anim] = dict(P=P, times=times, samples=samples, tl=tl, fades=fades, fps=r.fps)
        off = lambda k: max(float(np.hypot(*(P[n][k] - still[n]).transpose(2, 0, 1)).max()) for n in P)
        print("%s %s (%s): %d frames at %g fps, %.3f s; %d bone keys; frame 1 %.3f px off the still, the last %.3f px" % (
            name, anim, blends[anim], len(P[objs[0].name]), r.fps, times[-1],
            sum(len(k) for t in tl.values() for k in t.values()), off(0) / K, off(-1) / K))
        if anim == "idle":
            assert off(0) < 0.01 * K, "%s: the idle doesn't start on the still" % name
            sc.frame_set(r.f1 + 1)                                          # (the loop: its next frame is its first)
            assert max(np.abs(np.array(r.locals_of(r.worlds())[n]) - np.array(samples[0][n])).max()
                       for n in setup) < 1e-3, "%s: the idle doesn't loop" % name
        elif anim == "land":
            assert off(-1) < 0.01 * K, "%s: the land doesn't end on the still" % name
            hit_at = impact(times, samples, setup, "rig")
            assert abs(hit_at - LAND_IMPACT) < 0.5 / r.fps, "%s: impact at %.3f s, not LAND_IMPACT_MS" % (name, hit_at)
            runs[anim]["impact"] = hit_at
        elif anim == "hit":
            assert off(0) < 0.01 * K, "%s: the hit doesn't start on the still" % name
        else:
            assert off(-1) < 0.01 * K, "%s: the spawn doesn't end on the still" % name

    # ---------------------------------------------------------------- the meshes (the hit's .blend is open)
    skin, mesh_pts, sizes = {}, {}, []
    for oname, slot in pieces:
        o = bpy.data.objects[oname]
        grid, X, Y, s = first["grids"][oname]
        img = first["pics"][oname]
        box = crop_of(img, X, Y, EDGE)
        j0, j1, i0, i1 = box
        px0, px1, py0, py1 = math.floor(X[i0]), math.ceil(X[i1]), math.floor(Y[j0]), math.ceil(Y[j1])
        crop = np.zeros((py1 - py0, px1 - px0, 4), np.float32)             # (a grid may run past its picture)
        ya, yb, xa, xb = max(py0, 0), min(py1, img.shape[0]), max(px0, 0), min(px1, img.shape[1])
        crop[ya - py0:yb - py0, xa - px0:xb - px0] = img[ya:yb, xa:xb]
        region = shrink(crop, ATLAS / size * s)
        show = showing_cells(region, X, Y, box, px0, py0)
        frames = np.concatenate([runs[a]["P"][oname] if runs[a]["fades"] is None else
                                 runs[a]["P"][oname][runs[a]["fades"][oname] > 0] for a in anims])
        pts, tris, worst, cells = quadtree_mesh(frames, box, show)
        src = [int(grid[j, i]) for j, i in pts]
        uvs = [((X[i] - px0) / (px1 - px0), (Y[j] - py0) / (py1 - py0)) for j, i in pts]
        rname = "%s/%s" % (name, slot)
        regions[rname] = region
        skin[slot] = {slot: mesh_attachment(r, o, rest_world, rname, src, uvs, tris, None, px1 - px0, py1 - py0)}
        mesh_pts[oname] = pts
        sizes.append("%s: crop %dx%d px -> %dx%d, %d of %d cells show, quadtree %d cells: %d points (Blender's %d), "
                     "%d triangles, worst %.3f px of a 256 px symbol off Blender" % (
                         slot, px1 - px0, py1 - py0, region.shape[1], region.shape[0], show.sum(), show.size, cells,
                         len(src), grid.size, len(tris) // 3, worst / K))

    # ---------------------------------------------------------------- the burst
    hit_cards, pictures, R, M = burst_of(os.path.join(BLENDER_STUFF, "folders", cfg["hit_folder"]), size)
    assert R.LEN == len(runs["hit"]["times"]) and R.FPS == runs["hit"]["fps"]
    burst_time = (M.FX["frame"] - 1) / R.FPS
    assert abs(burst_time - HIT_BURST) < 1e-4, "%s: bursts at %.4f s, not PREMIUM_HIT_BURST_MS" % (name, burst_time)
    fade = runs["hit"]["fades"][pieces[0][0]]
    assert (fade > 0).nonzero()[0][-1] == M.GONE - 2, "%s: gone elsewhere" % name
    for kind, px in pictures.items():                                       # (one set for all: hit_fx.py is shared)
        assert kind not in fx_pictures or np.array_equal(fx_pictures[kind], px), "%s: another fx_%s" % (name, kind)
        fx_pictures[kind] = px
    spawn_cards = []
    if "spawn" in runs:                                                     # (the same pictures: hit_fx.py is shared)
        spawn_cards, pictures, SR, SM = burst_of(os.path.join(BLENDER_STUFF, "folders", cfg["spawn_folder"]), size,
                                                 "spawn")
        assert SR.LEN == len(runs["spawn"]["times"]) and SR.FPS == runs["spawn"]["fps"]
        poof_time = (SM.FX["frame"] - 1) / SR.FPS
        assert abs(poof_time - SPAWN_POOF) < 1e-4, "%s: poofs at %.4f s, not WILD_SPAWN.poof" % (name, poof_time)
        for kind, px in pictures.items():
            assert kind not in fx_pictures or np.array_equal(fx_pictures[kind], px), "%s: another fx_%s" % (name, kind)
            fx_pictures[kind] = px
    fx_size = round(FX_UNIT * K, 3)
    for c, kind, _ in hit_cards + spawn_cards:
        skin[c] = {c: {"path": "fx/%s" % kind, "width": fx_size, "height": fx_size}}

    # ---------------------------------------------------------------- the skeleton
    cards = hit_cards + spawn_cards
    bones_json = first["bones_json"] + [{"name": c, "parent": "root"} for c, _, _ in cards]
    slots_json = [{"name": slot, "bone": "root", "attachment": slot} for _, slot in pieces] + \
        [{"name": c, "bone": c} for c, _, _ in cards]                       # (in front: no picture but in a burst)

    def fade_keys(anim):                                                    # the meshes' fades: their slots' alphas
        times = runs[anim]["times"]
        out = {}
        for oname, slot in pieces:
            vals = runs[anim]["fades"][oname]
            out[slot] = {"alpha": [key(times[i]) | {"value": round(float(vals[i]), 4)}
                                   for i in rdp(times, vals[:, None], 0.5 / 255)]}
        return out
    hit_times = runs["hit"]["times"]
    hit_bones = dict(runs["hit"]["tl"])
    hit_slots = fade_keys("hit")
    cb, cs, fx_keys = card_keys(hit_cards, R.FPS, K)                        # the burst: each card where it shows
    hit_bones.update(cb)
    hit_slots.update(cs)
    if spawn_cards:
        spawn_bones = dict(runs["spawn"]["tl"])
        spawn_slots = fade_keys("spawn")
        cb, cs, spawn_fx_keys = card_keys(spawn_cards, SR.FPS, K)
        spawn_bones.update(cb)
        spawn_slots.update(cs)
    data = {
        "skeleton": {"spine": SPINE_VERSION, "x": -size / 2, "y": -size / 2, "width": size, "height": size, "fps": 60,
                     "images": "./images/", "audio": ""},
        "bones": bones_json,
        "slots": slots_json,
        "skins": [{"name": "default", "attachments": skin}],
        "events": {"impact": {}, "burst": {}} | ({"poof": {}} if spawn_cards else {}),
        "animations": {
            "land": {"bones": runs["land"]["tl"],
                     "events": [{"time": round(runs["land"]["impact"], 4), "name": "impact"}]},
            "idle": {"bones": runs["idle"]["tl"]} if "idle" in runs else None,
            "hit": {"bones": hit_bones, "slots": hit_slots,
                    "events": [{"time": round(burst_time, 4), "name": "burst"}]},
        },
    }
    if spawn_cards:
        data["animations"]["spawn"] = {"bones": spawn_bones, "slots": spawn_slots,
                                       "events": [{"time": round(poof_time, 4), "name": "poof"}]}
    if "idle" not in runs:
        del data["animations"]["idle"]
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "%s.json" % name)
    with open(path, "w", newline="\n") as fh:
        json.dump(data, fh, separators=(",", ":"))
    if cfg["still"]:
        os.makedirs(STILLS, exist_ok=True)
        still = oiio.ImageBuf(os.path.join(BLENDER_STUFF, "folders", cfg["still"])).get_pixels(oiio.UINT8)
        assert still.shape == (CELL, CELL, 4)
        write_webp(still, os.path.join(STILLS, "%s.webp" % name))
    count = lambda tl: sum(len(k) for t in tl.values() for k in t.values())
    print("%s: %d bones, slots %s" % (name, len(bones_json), [s["name"] for s in slots_json][:len(pieces)] +
                                      ["+ %d cards" % len(cards)]))
    print("   " + "\n   ".join(sizes))
    idle = ("idle %.1f s loop, %d keys" % (runs["idle"]["times"][-1], count(runs["idle"]["tl"]))
            if "idle" in runs else "no idle")
    print("   land %.3f s, impact %.3f s, %d keys; %s; hit %.3f s, burst %.4f s, %d rig keys, "
          "%d burst cards (%d keys)" % (runs["land"]["times"][-1], runs["land"]["impact"], count(runs["land"]["tl"]),
                                        idle, hit_times[-1], burst_time, count(runs["hit"]["tl"]), len(hit_cards),
                                        fx_keys))
    if spawn_cards:
        print("   spawn %.3f s, poof %.4f s, %d rig keys, %d cards (%d keys)" % (
            runs["spawn"]["times"][-1], poof_time, count(runs["spawn"]["tl"]), len(spawn_cards), spawn_fx_keys))
    print("   %s %d KB" % (os.path.basename(path), os.path.getsize(path) // 1024) +
          (", still %s.webp %d KB" % (name, os.path.getsize(os.path.join(STILLS, "%s.webp" % name)) // 1024)
           if cfg["still"] else ""))

    if check is not None:  # Blender's places of every mesh point (and the burst's cards'), every slot's colour
        square = np.array([[-1, -1], [-1, 1], [1, 1], [1, -1]], float)      # (a region's corners, Spine's order)
        r3 = lambda ps: [[round(float(c), 3) for c in p] for p in ps]
        check[name] = {}
        for anim in anims:
            run = runs[anim]
            nf = len(run["P"][pieces[0][0]])
            check[name][anim] = {}
            for f in sorted(set(range(0, nf, CHECK_EVERY)) | {nf - 1}):
                points, colours = {}, {}
                for oname, slot in pieces:
                    a = 1.0 if run["fades"] is None else float(run["fades"][oname][f])
                    colours[slot] = [1, 1, 1, round(a, 4)]                  # (faded out: still there, alpha 0)
                    points["%s/%s" % (slot, slot)] = r3(run["P"][oname][f][j, i] for j, i in mesh_pts[oname])
                if anim in ("hit", "spawn"):
                    for c, kind, states in (hit_cards if anim == "hit" else spawn_cards):
                        s_ = states.get(f + 1)
                        if s_ is None:
                            continue
                        x, y, sz, turn, rgb, a = s_
                        cs, sn = math.cos(math.radians(turn)), math.sin(math.radians(turn))
                        q = square * sz * K / 2
                        centre = np.array([(x - CELL / 2) * K, (CELL / 2 - y) * K])
                        points["%s/%s" % (c, c)] = r3(centre + q @ np.array([[cs, sn], [-sn, cs]]))
                        colours[c] = [round(float(v), 4) for v in list(rgb) + [min(1.0, a)]]
                check[name][anim][round(f / run["fps"], 4)] = {"points": points, "colours": colours}


regions, fx_pictures = {}, {}
check = {} if CHECK else None
for name, cfg in SETS[NAME]["symbols"].items():
    export(name, cfg, regions, fx_pictures, check)
for kind, px in fx_pictures.items():
    regions["fx/%s" % kind] = px
# the lowest page: the big pictures first, in every order, then the rest in every order (skyline packing)
big = sorted(n for n in regions if regions[n].shape[0] > BIG)
rest = sorted(n for n in regions if regions[n].shape[0] <= BIG)
best = min((list(a) + list(b) for a in itertools.permutations(big) for b in itertools.permutations(rest)),
           key=lambda o_: spine_common.skyline_pack([(n, regions[n]) for n in o_], spine_common.PAGE_W)[1])
write_atlas(regions, OUT, NAME, mipmaps=True, order=best)
if CHECK:
    with open(CHECK, "w") as fh:
        json.dump(check, fh)
    print("check data:", CHECK)
