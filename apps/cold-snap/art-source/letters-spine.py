"""The low symbols, the user's snowy ice letters, from their .blends in blender stuff (what they do and how they are built
and tuned: blender stuff/folders/ice_<letter>_drop/README.md and ice_<letter>_idle/README.md):

  land   ice_<letter>_drop.blend (top level): the letter drops in from 19 px above, already falling, thumps onto the
         ground (the crystal squashes, its snow squashes, sags and springs back a moment later), bounces twice and
         settles on the still (54 frames at 60 fps)
  idle   IDLE/ice_<letter>_idle.blend: nothing moves; once a loop a soft light travels through the inside of the ice,
         lighting its cracks white-hot (120 frames at 30 fps, the light on from about frame 7 to 85)
  hit    ice_<letter>_hit.blend (top level): it wins: the premiums' hit (premiums-spine.py), crouches, springs up,
         hangs, lands, springs out and pops away to nothing, bursting into snow; the letter is gone by frame 66 and the
         burst by 85, the last frame (86 at 60 fps) is empty, so the tumble can fill its cell

  L1 A   L2 K   L3 Q   L4 J

  static/assets/symbols/<letter>.webp                 the still: the square round the letter, at the art's own px
  static/assets/symbols/<letter>-glow.png             the idle's masks over that square (green: the cracks, blue: the
                                                      ice's depth; red, the ice, is not used by the glow)
  static/assets/spines/letters/letters.atlas + .webp   one page for all four and the burst's six pictures, with
                                                         no mipmaps, like the stills: with them the skeleton looked
                                                         softer than the still it hands over to (the user, 2026-12-03:
                                                         "when the land animation ends the symbols resolution becomes
                                                         better and its kinda distracting")
  static/assets/spines/letters/<letter>.json          each one's skeleton, its land and its hit
  src/game/letterGlow.ts                              the idle's light, frame by frame, and its shader's numbers

Each .blend is one picture (symbol.png, packed in it, 256 x 256; the drop's camera canvas is 14 px taller, on top)
on a grid mesh `symbol` of Blender's 2 px points, weighted to a DropRig: `drop` falls, squashes, bounces and rocks the
whole letter, `pop` under it carries the picture, and a bone per piece of snow (snow_top, its drips, the blobs)
squashes and sags it on its own. That packed picture (the same in the drop, the idle and the hit, checked) is the
source of the still, the land, the hit and the glow, so the land ends exactly on the still, the hit starts on it and
the glow lies exactly over it.

The hit has the drop's picture and bones (checked) but not its weights: its cut gives each piece of snow all of its
outline where it faces the open (blender stuff/folders/ice_<letter>_hit/README.md), so in Spine, whose weights belong
to a mesh, it is a second mesh `symbol_hit` in the symbol's slot over the same region, which the hit swaps in from its
start. Its fade and burst are the premiums' (spine_common.burst; the burst's six pictures are the same as theirs).

The idle is the material's glow (EEVEE, Standard view): a light at (glow_x, glow_y) (the picture's uv) with
glow_power, all keyed every frame. In linear colour, c the picture's:
  spot  = (1 - smoothstep(0, 1, distance in picture px / RADIUS)) * power
  out   = c * (1 + (power * WHOLE + spot * SPOT) * depth) + (c * TINT + WHITE) * spot * CRACK * cracks
The game draws that with a shader over the still (LetterGlow.svelte); this reads the numbers from each .blend's nodes
(and checks they are wired the same) and the light's place per frame, moved into the still's square.

The stills: the cut-out's faint dark haze (alpha SPECK or less) is cleared and its insides, stored a touch see-through
(alpha ~250), are made solid (alpha OPAQUE or more), so the board doesn't show through. The letters are evened out, so
they look the same size on the reels (in Crystal Hollows, drawn at one common scale, the user found the A "kinda large"
and the J "kinda small"): each one's look of size, the mean of its height and the square root of its area (alpha >
128), is scaled to the four's mean; the biggest of them after that (its widest or tallest side) fills FILL of the
still's square, and each is centred on its own outline. The square is cut at the art's own pixels (no resizing), so
each still has its own px size; the game draws them all the same size. The skeleton's bounds are that square, round
its middle (the root), so the game sizes the land exactly like the still.

How a rig becomes a skeleton is in spine_common.py (copied from Crystal Hollows): each mesh is its quadtree over
Blender's grid, refined until every point that shows stays within TOL source px of Blender's at every frame of its
animation (TOL is tightened here: a source px of these 256 px pictures is ~0.7 screen px at 1080p).
- `impact` event where the `drop` bone first comes down on the ground; it must be constants LAND_IMPACT_MS (stateGame's
  landLead starts the land that long before the reel hits the bottom of its slide, so the letter lands as the reel
  stops; the tumble starts it that long before the letter reaches its cell).

Run from apps/cold-snap (~30 s):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python art-source/letters-spine.py
  ... -- <check.json>   also writes Blender's own positions of the meshes' points (and the burst cards' corners and
                        colours) at every CHECK_EVERY-th frame there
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
LETTERS = ["a", "k", "q", "j"]       # best paying first (L1-L4)
LAND = "ice_%s_drop.blend"
IDLE = os.path.join("IDLE", "ice_%s_idle.blend")
HIT = "ice_%s_hit.blend"
LAND_IMPACT = 0.1                    # (constants.ts LAND_IMPACT_MS, s)
STILLS = os.path.join(APP, "static", "assets", "symbols")
OUT = os.path.join(APP, "static", "assets", "spines", "letters")
GLOW_TS = os.path.join(APP, "src", "game", "letterGlow.ts")
NAME = "letters"
FILL = 0.94
SPECK = 8
OPAQUE = 240
QUALITY = 92
PAGE_W = 512                         # the four pictures (each ~200 px) and the burst's six (64-256 px)
CHECK_EVERY = 3
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CHECK = argv[0] if argv else None

# the idle material's numbers: (node, input) of each, and how its nodes are wired (checked the same in all four)
GLOW_NUMBERS = {"radius": ("Math", 1), "whole": ("Math.002", 1), "spot": ("Math.003", 1), "crack": ("Math.007", 1),
                "tint": ("Math.006", 0), "white": ("Vector Math.005", 1), "scale": ("Vector Math.001", 1)}


def pixels(im):
    """A Blender image's pixels, float RGBA as stored (row 0 = top)."""
    w, h = im.size
    px = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(px)
    return px.reshape(h, w, 4)[::-1].copy()


def picture(o):
    """The symbol's picture, cleaned (uint8 RGBA, row 0 = top), and its size."""
    px, iw, ih = image_px(o)
    img = np.clip(np.round(px * 255), 0, 255).astype(np.uint8)
    alpha = img[..., 3]
    img[alpha <= SPECK] = 0
    img[..., 3][alpha >= OPAQUE] = 255
    return img, iw, ih


def look_of(img):
    """The letter's outline box (x0, y0, x1, y1) and its look of size (source px)."""
    ys, xs = np.where(img[..., 3] > 0)
    solid = img[..., 3] > 128
    rows = np.where(solid.any(axis=1))[0]
    return (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1), ((rows.max() + 1 - rows.min()) + np.sqrt(solid.sum())) / 2


def square_of(middle, span):
    """The square a still shows, in whole source px: (left, top, span)."""
    span = int(round(span))
    return int(round(middle[0] - span / 2)), int(round(middle[1] - span / 2)), span


def cut(source, left, top, span):
    """The square of the source (any channels), on a zero canvas where it runs off it."""
    canvas = np.zeros((span, span) + source.shape[2:], source.dtype)
    sx0, sy0 = max(left, 0), max(top, 0)
    sx1, sy1 = min(left + span, source.shape[1]), min(top + span, source.shape[0])
    canvas[sy0 - top : sy1 - top, sx0 - left : sx1 - left] = source[sy0:sy1, sx0:sx1]
    return canvas


def write_image(path, img, webp=True):
    """uint8 straight-alpha RGBA as a webp, or uint8 RGB as a png (lossless, for masks)."""
    spec = oiio.ImageSpec(img.shape[1], img.shape[0], img.shape[2], oiio.UINT8)
    if webp:
        spec.attribute("oiio:UnassociatedAlpha", 1)
        spec.attribute("compression", "webp:%d" % QUALITY)
    out = oiio.ImageOutput.create(path)
    out.open(path, spec)
    out.write_image(np.ascontiguousarray(img))
    out.close()


def open_blend(pattern, letter):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(BLENDS, pattern % letter))
    return bpy.data.objects["symbol"]


def wiring(nt):
    return sorted("%s.%s>%s.%s" % (l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier)
                  for l in nt.links)


# ---------------------------------------------------------------- the pictures, their evened squares and the stills
pictures = {}
for letter in LETTERS:
    pictures[letter] = picture(open_blend(LAND, letter))[0]
looks = {letter: look_of(img) for letter, img in pictures.items()}
mean_look = np.mean([look for _, look in looks.values()])
scales = {letter: mean_look / look for letter, (_, look) in looks.items()}
side = max(max(x1 - x0, y1 - y0) * scales[letter] for letter, ((x0, y0, x1, y1), _) in looks.items()) / FILL
squares = {}
os.makedirs(STILLS, exist_ok=True)
for letter in LETTERS:
    (x0, y0, x1, y1), look = looks[letter]
    left, top, span = squares[letter] = square_of(((x0 + x1) / 2, (y0 + y1) / 2), side / scales[letter])
    path = os.path.join(STILLS, "%s.webp" % letter)
    write_image(path, cut(pictures[letter], left, top, span))
    print("%s: look %.1f px, scale %.3f, square x%d y%d %d px -> %s.webp %dx%d, %d KB" % (
        letter, look, scales[letter], left, top, span, letter, span, span, os.path.getsize(path) // 1024))

# ---------------------------------------------------------------- the idles: the glow's masks and light
glow = {"fps": None, "numbers": None, "keys": {}}
wired = None
for letter in LETTERS:
    left, top, span = squares[letter]
    o = open_blend(IDLE, letter)
    sc = bpy.context.scene
    img, iw, ih = picture(o)
    assert np.array_equal(img, pictures[letter]), "%s: the idle's picture is not the drop's" % letter
    nt = o.active_material.node_tree
    if wired is None:
        wired = wiring(nt)
    assert wiring(nt) == wired, "%s: the glow's nodes are wired differently" % letter
    numbers = {}
    for k, (node, i) in GLOW_NUMBERS.items():
        v = nt.nodes[node].inputs[i].default_value
        numbers[k] = round(float(v[0] if hasattr(v, "__len__") else v), 4)
        if hasattr(v, "__len__"):
            assert len(set(round(float(c), 4) for c in v[:2])) == 1, "%s: %s differs by channel" % (letter, k)
    assert numbers["scale"] == iw == ih, "%s: the light's distance is not in the picture's px" % letter
    assert glow["numbers"] in (None, numbers), "%s: other glow numbers %s" % (letter, numbers)
    fps = sc.render.fps / sc.render.fps_base
    assert glow["fps"] in (None, fps)
    glow["numbers"], glow["fps"] = numbers, fps
    masks = pixels(bpy.data.images["glow.png"])
    assert bpy.data.images["glow.png"].colorspace_settings.name == "Non-Color"
    path = os.path.join(STILLS, "%s-glow.png" % letter)
    write_image(path, cut(np.clip(np.round(masks[..., :3] * 255), 0, 255).astype(np.uint8), left, top, span), webp=False)
    keys = []
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f)
        gx, gy, power = (nt.nodes[n].outputs[0].default_value for n in ("glow_x", "glow_y", "glow_power"))
        # into the still's square: u right, v down (the picture's uv has v up)
        keys.append([round((gx * iw - left) / span, 5), round(((1 - gy) * ih - top) / span, 5), round(power, 4)])
    glow["keys"][letter] = keys
    on = [i for i, k in enumerate(keys) if k[2] > 0]
    print("%s idle: %d frames at %g fps, light on frames %d-%d, glow masks -> %s %d KB" % (
        letter, len(keys), fps, on[0] + 1, on[-1] + 1, os.path.basename(path), os.path.getsize(path) // 1024))

with open(GLOW_TS, "w", newline="\n") as fh:
    n = glow["numbers"]
    fh.write("// Made by art-source/letters-spine.py from the user's IDLE/ice_<letter>_idle.blends: don't edit, rerun it.\n")
    fh.write("// The letters' idle, a light travelling through the ice (LetterGlow): its material's numbers and,\n")
    fh.write("// every frame, the light's place (u right, v down, in the still's square) and power.\n")
    fh.write("export const LETTER_GLOW = {\n\tfps: %g,\n" % glow["fps"])
    fh.write("\t// the light's radius in the picture's px, and how much the whole ice, the light and its cracks glow\n")
    fh.write("\tradius: %g,\n\twhole: %g,\n\tspot: %g,\n\tcrack: %g,\n\ttint: %g,\n\twhite: %g,\n" % (
        n["radius"], n["whole"], n["spot"], n["crack"], n["tint"], n["white"]))
    fh.write("\t// the picture's px across each still's square\n\tspan: { %s },\n" % ", ".join(
        "%s: %d" % (l, squares[l][2]) for l in LETTERS))
    fh.write("\t// [u, v, power] per frame\n\tkeys: {\n")
    for letter in LETTERS:
        fh.write("\t\t%s: [\n%s\n\t\t],\n" % (letter, "\n".join("\t\t\t[%s, %s, %s]," % tuple(
            ("%g" % x) for x in k) for k in glow["keys"][letter])))
    fh.write("\t},\n} as const;\n")
print("glow keys ->", os.path.relpath(GLOW_TS, APP), os.path.getsize(GLOW_TS) // 1024, "KB")

# ---------------------------------------------------------------- the skeletons: the land and the hit
regions, check, fx_pictures = {}, {}, {}


def mesh(r, o, rest_world, P, box, show, grid, X, Y, rname, label):
    """The quadtree mesh within TOL of Blender at every frame of P, as a weighted attachment of the open .blend's
    symbol (its own weights): its grid points (j, i), their Blender vertices and the attachment."""
    j0, j1, i0, i1 = box
    px0, px1, py0, py1 = math.floor(X[i0]), math.ceil(X[i1]), math.floor(Y[j0]), math.ceil(Y[j1])
    pts, tris, worst, cells = quadtree_mesh(P, box, show)
    src = [int(grid[j, i]) for j, i in pts]
    uvs = [((X[i] - px0) / (px1 - px0), (Y[j] - py0) / (py1 - py0)) for j, i in pts]
    print("  %s mesh: quadtree %d cells: %d points (Blender's grid: %d), %d triangles, worst %.2f px off Blender" % (
        label, cells, len(src), grid.size, len(tris) // 3, worst))
    return pts, src, mesh_attachment(r, o, rest_world, rname, src, uvs, tris, None, px1 - px0, py1 - py0)


def rest_points(o, src, origin):
    """Where the mesh's points are at rest (the still), in the skeleton's px."""
    co = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    return np.column_stack([co[src, 0] * PPU - origin[0], co[src, 2] * PPU - origin[1]])


for letter in LETTERS:
    left, top, span = squares[letter]

    # ------------------------------------------------------------ the land (the drop)
    o = open_blend(LAND, letter)
    img, iw, ih = picture(o)
    assert np.array_equal(img, pictures[letter])
    origin = (left + span / 2, ih - (top + span / 2))
    r = Rig("DropRig", origin)
    assert r.pieces == [o] and not r.cards, "%s: more than the one mesh" % letter
    assert all(r.rig.data.bones[g.name].use_deform for g in o.vertex_groups), "%s: a group of no deforming bone" % letter
    land_setup, land_rest, land_bones_json = setup_pose(r)
    land_names, land_groups, fps = list(r.names), [g.name for g in o.vertex_groups], r.fps
    grid, X, Y = grid_of(o, iw, ih)
    P_land = positions(r, o)[:, grid]                                       # (frames, rows, columns, 2)
    land_times, land_samples, land_alphas, _ = sample(r, False, {})
    land_tl, _ = timelines(r, land_setup, land_times, land_samples, land_alphas)
    hit_at = impact(land_times, land_samples, land_setup, "drop")
    assert abs(hit_at - LAND_IMPACT) < 0.5 / fps, "%s: impact at %.3f s, not constants LAND_IMPACT_MS" % (letter, hit_at)

    # the picture at its own px (the still's), one region for both meshes
    box = crop_of(img, X, Y, EDGE)
    j0, j1, i0, i1 = box
    px0, px1, py0, py1 = math.floor(X[i0]), math.ceil(X[i1]), math.floor(Y[j0]), math.ceil(Y[j1])
    region = img[py0:py1, px0:px1].astype(np.float32) / 255
    show = showing_cells(region, X, Y, box, px0, py0)
    rname = "%s/symbol" % letter
    regions[rname] = region
    print("%s: crop %dx%d px, %d of %d cells show" % (letter, px1 - px0, py1 - py0, show.sum(), show.size))
    land_pts, land_src, land_mesh = mesh(r, o, land_rest, P_land, box, show, grid, X, Y, rname, "land")
    land_still = rest_points(o, land_src, origin)

    # ------------------------------------------------------------ the hit: the same picture and bones, its own weights
    o = open_blend(HIT, letter)
    assert np.array_equal(picture(o)[0], img), "%s: the hit's picture is not the drop's" % letter
    assert [g.name for g in o.vertex_groups] == land_groups, "%s: the hit's weight groups are not the drop's" % letter
    r = Rig("DropRig", origin, card_prefixes=(FX,))
    assert r.pieces == [o] and r.fps == fps, "%s hit: more than the one mesh, or another frame rate" % letter
    setup, rest_world, bones_json = setup_pose(r)
    # (the land's mesh names its bones by their place in the hit's list)
    assert r.names[:len(land_names)] == land_names and bones_json[:len(land_bones_json)] == land_bones_json
    for n in land_setup:
        assert np.allclose(land_setup[n], setup[n], atol=1e-4), "%s: bone %s rests elsewhere in the hit" % (letter, n)
    assert np.array_equal(grid_of(o, iw, ih)[0], grid)
    P_hit = positions(r, o)[:, grid]
    hit_times, hit_samples, hit_alphas, _ = sample(r, False, {})
    hit_tl, _ = timelines(r, setup, hit_times, hit_samples, hit_alphas)
    b = burst(r, o, hit_times, fx_pictures)
    # (the frames from where it has faded out are left out: the symbol is gone, shrunk to nothing)
    shown = [k for k, a in enumerate(b.fades) if a > 0]
    hit_pts, hit_src, hit_mesh = mesh(r, o, rest_world, P_hit[shown], box, show, grid, X, Y, rname, "hit")
    hit_still = rest_points(o, hit_src, origin)

    # ------------------------------------------------------------ the skeleton: the hit swaps in its own mesh
    skin = {"symbol": {"symbol": land_mesh, "symbol_hit": hit_mesh}} | b.skin
    slots_json = [{"name": "symbol", "bone": "root", "attachment": "symbol"}] + b.slots
    hit_slots = b.slot_timelines
    hit_slots["symbol"] = {"attachment": [{"name": "symbol_hit"}]} | hit_slots["symbol"]
    animations = {
        "land": {"bones": land_tl, "events": [{"time": round(hit_at, 4), "name": "impact"}]},
        "hit": {"bones": hit_tl, "slots": hit_slots},
    }
    pts_at = lambda P, pts, k: np.array([P[k, j, i] for j, i in pts])
    off = lambda P, pts, still, k: float(np.hypot(*(pts_at(P, pts, k) - still).T).max())
    land_end = off(P_land, land_pts, land_still, len(P_land) - 1)
    print("  land: %.3f s, starts %.2f px and ends %.2f px from the still, impact at %.3f s, %d keys" % (
        land_times[-1], off(P_land, land_pts, land_still, 0), land_end, hit_at,
        sum(len(k) for t in land_tl.values() for k in t.values())))
    assert land_end < 0.01, "%s: the land doesn't end on the still" % letter
    gone = next(k for k, a in enumerate(b.fades) if a == 0)
    hit_start = off(P_hit, hit_pts, hit_still, 0)
    print("  hit: %.3f s, starts %.2f px from the still, gone from %.3f s, %d cards, %d bone keys, %d colour keys" % (
        hit_times[-1], hit_start, hit_times[gone], len(b.cards), sum(len(k) for t in hit_tl.values() for k in t.values()),
        sum(len(s["rgba"]) for s in hit_slots.values())))
    assert hit_start < 0.01, "%s: the hit doesn't start on the still" % letter

    if CHECK:                                                               # Blender's places, to check Spine against
        def frames_of(n):
            return sorted(set(range(0, n, CHECK_EVERY)) | {n - 1})
        entry = {"land": {round(k / fps, 4): {"symbol": pts_at(P_land, land_pts, k).round(3).tolist()}
                          for k in frames_of(len(P_land))}, "hit": {}}
        for k in frames_of(len(P_hit)):
            r.sc.frame_set(r.f0 + k)
            frame = {"symbol": pts_at(P_hit, hit_pts, k).round(3).tolist() if b.fades[k] > 0 else None,
                     "_alpha": {"symbol": round(b.fades[k], 4)}}
            for c in b.cards:                                                # Spine's order: BL, UL, UR, BR
                m = c.matrix_world
                frame[c.name] = [r.px(m @ Vector((x, 0, z))).round(3).tolist()
                                 for x, z in ((-0.5, -0.5), (-0.5, 0.5), (0.5, 0.5), (0.5, -0.5))]
                frame["_alpha"][c.name] = round(b.colours[c.name][k][3], 4)
            entry["hit"][round(k / fps, 4)] = frame
        check[letter] = entry

    path = os.path.join(OUT, "%s.json" % letter)
    write_skeleton(path, span, bones_json, slots_json, skin, animations, events=("impact",))
    print("  %d bones, %d slots, %s %d KB" % (len(r.names), len(slots_json), os.path.basename(path),
                                              os.path.getsize(path) // 1024))

for kind, px in fx_pictures.items():
    regions["fx/%s" % kind] = px
write_atlas(regions, OUT, NAME, page_w=PAGE_W, mipmaps=False)    # as sharp as the stills (see the top)
if CHECK:
    with open(CHECK, "w") as fh:
        json.dump(check, fh)
    print("check data:", CHECK)
