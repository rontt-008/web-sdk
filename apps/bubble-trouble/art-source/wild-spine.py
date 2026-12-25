"""The WILD's animations (WildSpine.svelte): the user's framed pufferfish ('blender stuff': pufferfish_wild_land.blend,
pufferfish_wild_hit.blend, IDLE/pufferfish_wild_idle.blend; 2026-12-25: "add this wild symbol its the main thing in the game add
"WILD" and "2x" on the symbol"), as one Spine 4.2 skeleton, and its still picture:

  static/assets/symbols/W.webp                the still (the rules, the bonus menu's cards, the start screen), 512 x 512: theirs
                                              (folders/pufferfish_wild_hit/export/pufferfish_wild_still.png, from its layers), with
                                              WILD and 2x on it
  static/assets/symbols/W-big.webp            the same with 8x, for a big one (4 of them merged)
  static/assets/spines/wild/wild.json         its `land`, `idle` and `hit`, round the middle of its 256 px cell
    land   drops in (hits the board at IMPACT), he floats up in his frame and bobs back
    idle   a 4 s loop from the still
    hit    (a win) it jumps up, he puffs up and bursts out over his frame; the thump (THUMP) knocks the air out of him. It ends
           on the still
  static/assets/spines/wild/wild.atlas, .webp           its pictures for a WILD of one cell,
  static/assets/spines/wild/wild-big.atlas, .webp       and the same ones sharp enough for one of 2 x 2 or 3 x 3. No mipmaps

Each .blend is flat cards (how they were made: blender stuff/folders/pufferfish_wild_<animation>/README.md) on the empty `whole`, at
the symbol's foot: the scene and he, his fins and his eyes' pictures are fine grids that shape keys bend; the frame and the three
bubbles are one picture each; and what flies about (fx_...: bubbles, glints, rings, light). A card's properties: alpha, flash (how much
it is lit up), shine (where the band of light is), cell (which of its strip's pictures). Depth is order. 1 unit = 100 px.

How it becomes a skeleton (the .blends are opened only, never saved), with what the fish (premiums-spine.py) and the chests
(fs-spine.py) are made with:
- what bends is a mesh of as few of Blender's points as keep it within TOL px, on `whole` (the scene) or `him`, its moves bones
  that change size (premiums-spine.py says how); his eyes' pictures go with his body's moves.
- what flies about has slots and bones of its own, the idle's apart from the others'.
- flash: over a piece its shape in the light's colour (its bright parts), as opaque as the flash.
- shine: what shows of the frame, the scene and him halfway through it, in the light's colour, SHINE_STEPS times over, each clipped
  to a narrower band.
- WILD, in the game's lettering, is a picture on a bone of its own, `wild`; the multiplier is written by the game (it changes), in the
  empty slot `multiplier`, on a bone of its own at its right edge. Both are in front of him and give a little with his moves (LETTERS).

It checks what it wrote against Blender's own: every point at every CHECK_EVERY-th frame.

Run in Blender after the .blends change (~1 min), from apps/bubble-trouble:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python-exit-code 1 --python art-source/wild-spine.py
"""
import json
import math
import os
import subprocess
import sys
import tempfile

import bpy
import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from spine_keys import (  # noqa: E402
    at, held, longest_rising, pixels_of, pose_of, pose_timelines, shown, timeline, times_, undone, write_webp)
from spine_mesh import crop_of, moves_of, quadtree_mesh, showing_cells, skyline_pack  # noqa: E402

ASSETS = os.path.join(os.path.dirname(HERE), "static", "assets")
OUT = os.path.join(ASSETS, "spines", "wild")
FONT = os.path.join(os.path.dirname(HERE), "src", "game", "gameFont.ts")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
BLENDER_STUFF = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff")
ANIMATIONS = ("land", "idle", "hit")
CELL = 256           # px: the cell (constants' SYMBOL_SIZE)
PPU = 100            # px per Blender unit
IMPACT = 0.1         # s into the land it first hits the board: constants' LAND_IMPACT_MS
# s into the hit: he bursts out of his frame, and thumps down again: constants' WILD.burst, WILD.thump
BURST, THUMP = 10 / 60, 45 / 60
TOL, MOVE_TOL, POINT_TOL = 0.6, 0.2, 0.35                # px a mesh, its moves and those a point is weighted to may be off
KEY_TOL, MOVE_KEY_TOL = 0.06, 0.12                       # px a key left out may move any point,
KEY_TOL_FLYING = 0.4                                     # and of what flies about
WEIGHT = 0.02        # of each move's bone
ALPHA_TOL = 1 / 255
STILL = 0.02         # px: this near its place it is at rest
UNSEEN = 1.5 / 255   # an opacity (or a size) under this isn't drawn
CHECK_EVERY = 6
PAGE_W, PAGE_MOST = 2048, 2048
# How big the pictures are on each page, for what they are in Blender (4 px to one of the symbol's; what is lit up and what flies
# about less): the big ones as big as fit the page (BIG_SIZES, the first that does)
LIT, FLYING = 0.3, {"fx_glow": 0.25, "fx_rays": 0.5, "fx_ring": 0.5, "fx_glint": 0.25, "fx_bubble": 0.34}
SMALL_SIZE, BIG_SIZES = 0.5, (1.0, 0.95, 0.9, 0.85, 0.8, 0.75, 0.7)
# the light, as build_scene.py's material has it: its colour, how strong the shine is, how far its band reaches to each side of its
# middle (px of x + y / 2, y down) and what it lights: brighter than `dark`, `gain` times
LIGHT = {"color": (1.0, 0.985, 0.90), "strong": 0.66, "half": 26.0, "dark": 0.26, "gain": 2.6}
SHINE_STEPS = 4
# The lettering, in px of the symbol from its top left corner: WILD's middle, the multiplier's right edge, and their sizes (a capital's
# height, GameText). (LETTERS.wild is only here; constants' WILD.label has the multiplier's size too)
LETTERS = {"wild": dict(text="WILD", size=60, x=128, y=220, color="blue"), "multiplier": dict(text="2\u00d7", size=72, x=240, y=45, color="yellow")}
# (GameText's; blue is the font's own)
COLORS = {"yellow": ("#c25500", "#ff9f1a", "#ffc93c", "#ffec94", "#ffffff"), "purple": ("#4d22b5", "#8a50f3", "#b17eff", "#dec6ff", "#ffffff")}

BENT = ("scene", "tail", "far", "body", "look", "lids", "fin")
HIS = BENT[1:]                                           # (all of him goes as one)
WITH_BODY = ("body", "look", "lids")
LIT_UP = ("scene", "frame", "tail", "far", "body", "fin")
BUBBLES = ("bub_0", "bub_1", "bub_2")
PIECES = ("scene", *BUBBLES, "frame", "tail", "far", "body", "look", "lids", "fin")      # (back to front)
AT_REST = [p for p in PIECES if p not in ("look", "lids")]


# ---------------------------------------------------------------- reading a .blend
def track(idb, path, frames, default):
    """A value at every frame, from its keys"""
    data = idb.animation_data
    if data and data.action:
        for layer in data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        if bag.slot_handle == data.action_slot_handle and curve.data_path == path:
                            return np.array([curve.evaluate(f) for f in frames])
    return np.full(len(frames), float(default))


def points_of(data):
    """The points of a mesh or a shape key, px, y up"""
    co = np.empty(len(data) * 3)
    data.foreach_get("co", co)
    return co.reshape(-1, 3)[:, [0, 2]] * PPU


def read(animation):
    """Every card at every frame: its matrix (px from the middle of the cell, y up), how its points are bent, how opaque and lit it
    is, which cell of its strip it shows, its depth; and where `whole` is. `seen`: where Blender itself has the bent ones' points"""
    folder = ["IDLE"] if animation == "idle" else []
    bpy.ops.wm.open_mainfile(filepath=os.path.join(BLENDER_STUFF, *folder, "pufferfish_wild_%s.blend" % animation), load_ui=False)
    scene = bpy.context.scene
    assert scene.frame_start == 1
    count, fps = scene.frame_end, scene.render.fps / scene.render.fps_base
    frames = np.arange(1, count + 1)
    whole = bpy.data.objects["whole"]
    obs = [ob for ob in bpy.data.objects if ob.type == "MESH" and not ob.hide_render]
    cards = {}
    for ob in obs:
        mesh = ob.data
        picture = mesh.materials[0].name
        (image,) = [n.image for n in mesh.materials[0].node_tree.nodes if n.type == "TEX_IMAGE"]
        width, height = image.size
        uv = np.empty((len(mesh.vertices), 2))
        for loop, spot in zip(mesh.loops, mesh.uv_layers[0].data):
            uv[loop.vertex_index] = spot.uv
        flying = picture.startswith("fx_")
        assert flying or ob.name in PIECES and ob.parent == whole, ob.name
        card = cards[ob.name] = dict(
            picture=picture, image=image, flying=flying, rest=points_of(mesh.shape_keys.reference_key.data if mesh.shape_keys else mesh.vertices),
            # (its points on its picture, px from the top left, and how many pictures its strip has)
            on=np.column_stack([uv[:, 0] * width, (1 - uv[:, 1]) * height]), cells=round(1 / uv[:, 0].max()) if ob.name in ("look", "lids") or flying else 1,
            at=np.zeros((count, 2, 3)), alpha=np.zeros(count), flash=np.zeros(count), shine=np.zeros(count), cell=np.zeros(count, int), depth=np.zeros(count))
        if ob.name in BENT:
            moved = np.zeros((count, len(mesh.vertices), 2))
            for key in mesh.shape_keys.key_blocks:
                if key != mesh.shape_keys.reference_key:
                    assert key.relative_key == mesh.shape_keys.reference_key and not key.mute and not key.vertex_group
                    value = track(mesh.shape_keys, 'key_blocks["%s"].value' % key.name, frames, key.value)
                    moved += value[:, None, None] * (points_of(key.data) - card["rest"])[None]
            card["moved"] = moved

    def matrix(ob):
        m = ob.matrix_world
        return np.array([[m[0][0], m[0][2], m[0][3] * PPU], [m[2][0], m[2][2], m[2][3] * PPU]])

    carried, seen = np.zeros((count, 2, 3)), {}
    for i in range(count):
        scene.frame_set(i + 1)
        carried[i] = matrix(whole)
        for ob in obs:
            card = cards[ob.name]
            card["at"][i] = matrix(ob)
            card["alpha"][i], card["flash"][i], card["shine"][i] = (float(ob.get(k, d)) for k, d in (("alpha", 1), ("flash", 0), ("shine", -9999)))
            card["cell"][i], card["depth"][i] = round(ob.get("cell", 0)), ob.matrix_world[1][3]
        if i % CHECK_EVERY == 0:
            graph = bpy.context.evaluated_depsgraph_get()
            seen[i] = {}
            for name in BENT:
                ev = bpy.data.objects[name].evaluated_get(graph) if name in cards else None
                if ev is None:
                    continue
                mesh = ev.to_mesh()
                points = points_of(mesh.vertices)
                ev.to_mesh_clear()
                m = cards[name]["at"][i]
                seen[i][name] = points @ m[:, :2].T + m[:, 2]
    for card in cards.values():
        a = card["at"]
        card["size"] = np.sqrt(np.abs(a[:, 0, 0] * a[:, 1, 1] - a[:, 0, 1] * a[:, 1, 0]))
        card["alpha"] = np.clip(card["alpha"], 0, 1)
        card["seen"] = (card["alpha"] > UNSEEN) & (card["size"] > 2 * UNSEEN)
    pictures = {}
    for card in cards.values():
        if card["picture"] not in pictures:
            pictures[card["picture"]] = pixels_of(card["image"])
        card["pixels"] = pictures[card["picture"]]
        del card["image"]
    return dict(cards=cards, carried=carried, fps=fps, count=count, seen=seen)


# ---------------------------------------------------------------- pictures
regions = {}         # name -> (its pixels as Blender has them, how big it is on each page: the small one, the big one)
BIG = object()       # (as big as fits)


def region(name, pixels, small, big):
    assert name not in regions, name
    regions[name] = (pixels, small, big)
    return name


def resized(pixels, share):
    """A picture smaller (its edges with their own opacity)"""
    height, width = pixels.shape[:2]
    w, h = max(1, round(width * share)), max(1, round(height * share))
    if (w, h) == (width, height):
        return pixels
    pre = np.ascontiguousarray(np.dstack([pixels[..., :3] * pixels[..., 3:], pixels[..., 3]]).astype(np.float32))
    source = oiio.ImageBuf(oiio.ImageSpec(width, height, 4, oiio.FLOAT))
    source.set_pixels(oiio.ROI(), pre)
    out = np.clip(oiio.ImageBufAlgo.resize(source, roi=oiio.ROI(0, w, 0, h, 0, 1, 0, 4), filtername="triangle").get_pixels(oiio.FLOAT), 0, 1)
    return np.dstack([np.minimum(out[..., :3] / np.maximum(out[..., 3:], 1e-6), 1), out[..., 3]])


def cropped(pixels, margin=4):
    """What shows of a picture and a little round it: (first column, first row, last column, last row)"""
    ys, xs = np.nonzero(pixels[..., 3] > 0.5 / 255)
    height, width = pixels.shape[:2]
    return max(0, xs.min() - margin), max(0, ys.min() - margin), min(width, xs.max() + 1 + margin), min(height, ys.max() + 1 + margin)


def attachment(name, pixels, box, small, big):
    """A picture cut to what shows of it, as a region: box is where all of it lies, px from its bone, y up"""
    height, width = pixels.shape[:2]
    x0, y0, x1, y1 = cropped(pixels)
    across, down = (box[2] - box[0]) / width, (box[3] - box[1]) / height
    wide, tall = (x1 - x0) * across, (y1 - y0) * down
    path = region(name, pixels[y0:y1, x0:x1], small, big)
    return {"path": path, "x": round(float(box[0] + x0 * across + wide / 2), 3), "y": round(float(box[3] - y0 * down - tall / 2), 3),
            "width": round(float(wide), 3), "height": round(float(tall), 3)}


def lit(pixels):
    """What the light does to a picture: its colour, as opaque as it is mixed in"""
    bright = np.clip(np.clip(pixels[..., :3].max(-1) - LIGHT["dark"], 0, 1) * LIGHT["gain"], 0, 1)
    return np.dstack([np.broadcast_to(np.array(LIGHT["color"]), pixels[..., :3].shape), bright * pixels[..., 3]]).astype(np.float32)


def over(top, under):
    """One picture over another"""
    a = top[..., 3:] + under[..., 3:] * (1 - top[..., 3:])
    colour = (top[..., :3] * top[..., 3:] + under[..., :3] * under[..., 3:] * (1 - top[..., 3:])) / np.maximum(a, 1e-6)
    return np.dstack([colour, a]).astype(np.float32)


def looked_up(grid, x, y):
    """A grid's values (rows, columns, n) between its points, 0 past its edges"""
    height, width = grid.shape[:2]
    out = np.zeros((*x.shape, grid.shape[2]))
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    for dj in (0, 1):
        for di in (0, 1):
            a, b = i + di, j + dj
            on = (a >= 0) & (a < width) & (b >= 0) & (b < height)
            share = (1 - np.abs(x - a)) * (1 - np.abs(y - b)) * on
            out += share[..., None] * grid[np.clip(b, 0, height - 1), np.clip(a, 0, width - 1)]
    return out


def grid_of(card):
    """Its points' columns and rows: (how many rows, how many columns)"""
    columns = len(np.unique(np.round(card["on"][:, 0], 2)))
    rows = len(card["rest"]) // columns
    assert rows * columns == len(card["rest"])
    return rows, columns


def as_bent(card, i, reach, scale):
    """A bent picture as it looks at a frame, on a canvas `reach` px to each side of its bone, `scale` px to one"""
    rows, columns = grid_of(card)
    rest, moved = card["rest"].reshape(rows, columns, 2), card["moved"][i].reshape(rows, columns, 2)
    place = card["on"].reshape(rows, columns, 2)
    x0, y0, dx, dy = rest[0, 0, 0], rest[0, 0, 1], rest[0, 1, 0] - rest[0, 0, 0], rest[1, 0, 1] - rest[0, 0, 1]
    side = 2 * reach * scale
    spot = (np.arange(side) + 0.5) / scale - reach
    qx, qy = np.meshgrid(spot, -spot)                                       # (y up)
    px, py = qx.copy(), qy.copy()
    for _ in range(40):                                                     # (where the point that is there now comes from)
        d = looked_up(moved, np.clip((px - x0) / dx, 0, columns - 1.001), np.clip((py - y0) / dy, 0, rows - 1.001))
        px, py = 0.5 * px + 0.5 * (qx - d[..., 0]), 0.5 * py + 0.5 * (qy - d[..., 1])
    ix = place[0, 0, 0] + (px - x0) / dx * (place[0, 1, 0] - place[0, 0, 0])
    iy = place[0, 0, 1] + (py - y0) / dy * (place[1, 0, 1] - place[0, 0, 1])
    pixels = card["pixels"]
    w = pixels.shape[1] // card["cells"]
    pixels = pixels[:, (c := int(card["cell"][i]) % card["cells"]) * w : (c + 1) * w]
    pre = looked_up(np.dstack([pixels[..., :3] * pixels[..., 3:], pixels[..., 3]]), ix - 0.5, iy - 0.5)
    return np.dstack([pre[..., :3] / np.maximum(pre[..., 3:], 1e-6), pre[..., 3]]).astype(np.float32)


# ---------------------------------------------------------------- the lettering
def lettering(scale, letters=LETTERS):
    """WILD and 2x (LETTERS) as GameText draws them, `scale` px to one of the symbol's, each on a picture as big as the cell"""
    source = open(FONT, encoding="utf-8").read()
    font = json.loads(source[source.index('{"capital"') :].strip().rstrip(";"))
    top, bottom, side = font["capital"]["top"], font["capital"]["bottom"], font["side"]
    svgs = []
    for name, what in letters.items():
        outline, *own = font["colors"]
        under, face, *bands, shine = COLORS.get(what["color"], own)
        unit, x, drawn = what["size"] / (bottom - top), 0, ""
        for i, char in enumerate(what["text"]):
            glyph = font["glyphs"][char]
            drawn += '<g transform="translate(%s 0)"><path d="%s" fill="%s"/><path d="%s" fill="%s" transform="translate(0 %s)"/><path d="%s" fill="%s"/>' % (
                x, glyph["outline"], outline, glyph["face"], under, side, glyph["face"], face)
            for k, (band, colour) in enumerate(zip(font["bands"], bands)):
                drawn += '<clipPath id="%s%d%d"><rect x="-100" y="-1300" width="3000" height="%s"/></clipPath><path d="%s" fill="%s" clip-path="url(#%s%d%d)"/>' % (
                    name, i, k, 1300 + band, glyph["face"], colour, name, i, k)
            drawn += '<path d="%s" fill="%s"/></g>' % (glyph["shine"], shine)
            x += glyph["advance"]
        left = what["x"] - x * unit * (1 if name == "multiplier" else 0.5)
        svgs.append('<svg width="%d" height="%d" viewBox="0 0 %d %d"><g transform="translate(%s %s) scale(%s)">%s</g></svg>' % (
            CELL * scale, CELL * scale, CELL, CELL, left, what["y"] - (top + bottom) / 2 * unit, unit, drawn))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        page, png = os.path.join(folder, "page.html"), os.path.join(folder, "page.png")
        with open(page, "w", encoding="utf-8") as f:
            f.write("<body style='margin:0;display:flex'>" + "".join(svgs))
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--user-data-dir=" + os.path.join(folder, "edge"), "--force-device-scale-factor=1",
                        "--default-background-color=00000000", "--window-size=%d,%d" % (2 * CELL * scale, CELL * scale), "--screenshot=" + png,
                        "file:///" + page.replace("\\", "/")], check=True, timeout=60, capture_output=True)
        config = oiio.ImageSpec()
        config.attribute("oiio:UnassociatedAlpha", 1)
        picture = oiio.ImageInput.open(png, config)
        sheet = picture.read_image("float")
        picture.close()
    return {name: sheet[:, i * CELL * scale : (i + 1) * CELL * scale] for i, name in enumerate(letters)}


def give(times, keys):
    """How the lettering swells: smoothly through (s, size)"""
    out = np.full(len(times), keys[-1][1], float)
    for (a, v), (b, w) in zip(keys, keys[1:]):
        on = (times >= a) & (times < b)
        t = (times[on] - a) / (b - a)
        out[on] = v + (w - v) * t * t * (3 - 2 * t)
    return out


# (the multiplier a little after WILD)
LETTERS_MOVE = {
    "land": [(0, 1), (IMPACT, 1), (IMPACT + 0.07, 0.94), (IMPACT + 0.17, 1.07), (IMPACT + 0.28, 0.98), (IMPACT + 0.38, 1)],
    "hit": [(0, 1), (0.07, 1), (BURST - 0.02, 0.93), (BURST + 0.09, 1.2), (BURST + 0.2, 1.09), (THUMP - 0.12, 1.1), (THUMP, 1.02), (THUMP + 0.06, 0.93), (THUMP + 0.16, 1.05),
            (THUMP + 0.27, 0.985), (THUMP + 0.36, 1)],
}
LATER = {"wild": 0.0, "multiplier": 0.035}


# ---------------------------------------------------------------- the skeleton
def export():
    runs = {name: read(name) for name in ANIMATIONS}
    rest = runs["hit"]
    foot = runs["idle"]["carried"][0]
    him_at = rest["cards"]["body"]["at"][0]
    assert np.allclose(foot[:, :2], np.eye(2), atol=1e-5) and np.allclose(him_at[:, :2], np.eye(2), atol=1e-5)
    place = {n: rest["cards"][n]["at"][0] for n in AT_REST}

    for name, run in runs.items():
        cards = run["cards"]
        assert set(AT_REST) <= {n for n, c in cards.items() if not c["flying"]} <= set(PIECES), name
        for n in (n for n in PIECES if n in cards):
            other = next(r["cards"][n] for r in runs.values() if n in r["cards"])
            assert np.allclose(cards[n]["rest"], other["rest"], atol=1e-3) and np.array_equal(cards[n]["pixels"], other["pixels"]), "%s's %s is another picture" % (name, n)
            order = [cards[p]["depth"] for p in PIECES if p in cards]
        for i in range(run["count"]):                                       # (the pieces' own order never changes)
            order = [cards[p]["depth"][i] for p in PIECES if p in cards and cards[p]["seen"][i]]
            assert order == sorted(order, reverse=True), (name, i)
        for f in [0] * (name != "land") + [-1] * (name != "idle"):           # it starts and ends on the still
            for n in AT_REST:
                assert np.abs(cards[n]["at"][f] - place[n]).max() < STILL and cards[n]["alpha"][f] > 0.999, "%s: %s isn't at rest at frame %d" % (name, n, f)
                assert "moved" not in cards[n] or np.abs(cards[n]["moved"][f]).max() < STILL, "%s: %s is bent at frame %d" % (name, n, f)
            assert not any(c["seen"][f] for n, c in cards.items() if n not in AT_REST), "%s: more shows at frame %d" % (name, f)
        for n in HIS:                                                       # (he goes as one)
            if n in cards:
                on = cards[n]["seen"]
                assert np.abs(cards[n]["at"][on] - cards["body"]["at"][on]).max() < 1e-3, (name, n)
                assert (np.abs(cards[n]["alpha"][on] - 1) < 1e-6).all()
        assert (cards["scene"]["seen"] & cards["frame"]["seen"] & cards["body"]["seen"]).all()
    down = runs["land"]["carried"][:, 1, 2] - foot[1, 2]
    impact = np.nonzero(np.abs(down) < STILL)[0][0] / runs["land"]["fps"]
    assert abs(impact - IMPACT) < 1e-4, "it lands at %.4f s: change LAND_IMPACT_MS" % impact

    # the times: a frame's, and the loop's end, which is its start again. What does nothing any more at the end is left off
    per_frame = ("at", "alpha", "flash", "shine", "cell", "depth", "size", "seen", "moved")
    for name, run in runs.items():
        cards, count = run["cards"], run["count"]
        if name == "idle":
            cut = lambda v: np.concatenate([v, v[:1]])
        else:
            busy = np.zeros(count, bool)
            for n, card in cards.items():
                if n not in AT_REST:
                    busy |= card["seen"]
                    continue
                busy |= (np.abs(card["at"] - place[n]).max((1, 2)) > STILL / 2) | (card["flash"] > UNSEEN) | (card["shine"] > -100) | ~card["seen"]
                if "moved" in card:
                    busy |= np.abs(card["moved"]).max((1, 2)) > STILL
            last = np.nonzero(busy)[0][-1] + 2
            cut = lambda v: v[:last]
        for card in cards.values():
            for k in per_frame:
                if k in card:
                    card[k] = cut(card[k])
        run["carried"] = cut(run["carried"])
        run["times"] = np.arange(len(run["carried"])) / run["fps"]

    # ------------------------------------------------ the meshes
    meshes = {}
    for n in BENT:
        in_ = [run["cards"][n] for run in runs.values() if n in run["cards"]]
        card = in_[0]
        rows, columns = grid_of(card)
        grid = np.arange(rows * columns).reshape(rows, columns)
        X, Y = card["on"].reshape(rows, columns, 2)[0, :, 0], card["on"].reshape(rows, columns, 2)[:, 0, 1]
        assert np.allclose(card["on"].reshape(rows, columns, 2)[..., 0], X, atol=1e-2) and (np.diff(X) > 0).all() and (np.diff(Y) > 0).all()
        w = card["pixels"].shape[1] // card["cells"]
        used = sorted({int(c) for o in in_ for c in o["cell"][o["seen"]]}) if card["cells"] > 1 else [0]
        pictures = {c: card["pixels"][:, c * w : (c + 1) * w] for c in used}
        opacity = np.max([p[..., 3] for p in pictures.values()], 0)
        opacity = opacity * (opacity > 0.5 / 255)
        x0, y0, x1, y1 = cropped(np.dstack([opacity] * 4))
        # (no point of it lies past its mesh)
        x0, y0, x1, y1 = max(x0, math.ceil(X[0])), max(y0, math.ceil(Y[0])), min(x1, math.floor(X[-1])), min(y1, math.floor(Y[-1]))
        box = crop_of(opacity, X, Y, 4)
        frames = np.concatenate([o["moved"] for o in in_])[::2] + card["rest"]
        places, triangles, worst, _ = quadtree_mesh(frames[:, grid], box, showing_cells(opacity, X, Y, box, 4), TOL)
        meshes[n] = dict(kept=np.array([grid[j, i] for j, i in places]), triangles=[int(t) for t in triangles], worst=worst, rest=card["rest"],
                         uvs=[round(float(c), 5) for j, i in places for c in ((X[i] - x0) / (x1 - x0), (Y[j] - y0) / (y1 - y0))],
                         size={"width": int(x1 - x0) // 2, "height": int(y1 - y0) // 2},
                         pictures={(n if card["cells"] == 1 else "%s_%d" % (n, c)): p[y0:y1, x0:x1] for c, p in pictures.items()})

    # their moves, over all three animations: his eyes' pictures have his body's
    groups = {"scene": ["scene"], "tail": ["tail"], "far": ["far"], "body": list(WITH_BODY), "fin": ["fin"]}
    movers = {}
    for group, members in groups.items():
        kept = [meshes[n]["kept"] for n in members]
        moved = []
        for run in runs.values():
            cards = run["cards"]
            row = []
            for n, k in zip(members, kept):
                if n in cards:
                    row.append(cards[n]["moved"][:, k])
                else:                                                       # (not in this one: as the body's nearest points go)
                    near = [int(np.argmin(np.hypot(*(cards[group]["rest"] - p).T))) for p in meshes[n]["rest"][k]]
                    row.append(cards[group]["moved"][:, near])
            moved.append(np.concatenate(row, 1))
        share, reach = moves_of(np.concatenate(moved), MOVE_TOL, POINT_TOL)
        bones = ["%s_%d" % (group, k + 1) for k in range(len(reach))]
        movers[group] = dict(bones=bones, furthest=np.abs(reach).max((1, 2)), share={})
        for name, run in runs.items():
            movers[group]["share"][name], share = np.split(share, [len(run["times"])])
        for n, own in zip(members, np.split(reach, np.cumsum([len(k) for k in kept])[:-1], 1)):
            meshes[n].update(reach=own, bones=bones)

    # ------------------------------------------------ bones
    offset = lambda m, on: [round(float(v), 3) or 0 for v in m[:, 2] - on[:, 2]]
    spot = lambda what: [what["x"] - CELL / 2 - foot[0, 2], CELL / 2 - what["y"] - foot[1, 2]]
    bones = [{"name": "root"}, dict(name="whole", parent="root", x=round(foot[0, 2], 3) or 0, y=round(foot[1, 2], 3))]
    bones += [{"name": b, "parent": "whole"} for b in movers["scene"]["bones"]]
    bones += [dict(name=n, parent="whole", x=(o := offset(place[n], foot))[0], y=o[1]) for n in BUBBLES]
    bones += [dict(name="him", parent="whole", x=(o := offset(him_at, foot))[0], y=o[1])]
    bones += [{"name": b, "parent": "him"} for g in groups if g != "scene" for b in movers[g]["bones"]]
    bones += [{"name": "shine", "parent": "whole"}]
    bones += [dict(name=n, parent="whole", x=round(spot(w)[0], 3), y=round(spot(w)[1], 3)) for n, w in LETTERS.items()]
    index = lambda name: next(i for i, b in enumerate(bones) if b["name"] == name)

    # ------------------------------------------------ slots and pictures
    slots, skin, written = {}, {}, {}
    for n in PIECES:
        if n in BENT:
            d, base = meshes[n], "him" if n in HIS else "whole"
            slots[n] = "root"
            # (in its bone's px: the scene's place is not where `whole` is)
            points = d["rest"][d["kept"]] + (np.zeros(2) if n in HIS else (place[n] - foot)[:, 2])
            vertices, own = [], []
            for p, here in enumerate(points):
                on = [k for k in range(len(d["bones"])) if d["reach"][k, p].any()]
                left_over = round(1 - WEIGHT * len(on), 4)
                far = np.round(d["reach"][on, p] / WEIGHT, 1)
                here = np.round((here - WEIGHT * far.sum(0)) / left_over, 2)
                vertices += [len(on) + 1, index(base), *(float(v) for v in here), left_over]
                for k, (x, y) in zip(on, far):
                    vertices += [index(d["bones"][k]), float(x), float(y), WEIGHT]
                own.append((here, left_over, on, far))
            written[n] = own
            mesh = {"type": "mesh", "uvs": d["uvs"], "triangles": d["triangles"], "vertices": [int(v) if v == int(v) else v for v in vertices], **d["size"]}
            first = None
            for label, pixels in d["pictures"].items():
                path = region("wild/" + label, pixels, SMALL_SIZE, BIG)
                skin.setdefault(n, {})[label] = mesh | {"path": path} if first is None else {"type": "linkedmesh", "path": path, "parent": first, **d["size"]}
                first = first or label
            if n in LIT_UP:
                slots["lit_" + n] = "root"
                skin["lit_" + n] = {"lit": mesh | {"path": region("wild/%s_lit" % n, lit(d["pictures"][n]), LIT, LIT)}}
        else:
            card = rest["cards"][n]
            slots[n] = n if n in BUBBLES else "whole"
            box = [*card["rest"].min(0), *card["rest"].max(0)]
            if n == "frame":
                box = [v + o for v, o in zip(box, [*(place[n] - foot)[:, 2]] * 2)]
            skin[n] = {n: attachment("wild/" + n, card["pixels"], box, SMALL_SIZE, BIG)}
            if n in LIT_UP:
                slots["lit_" + n] = "whole"
                skin["lit_" + n] = {"lit": attachment("wild/%s_lit" % n, lit(card["pixels"]), box, LIT, LIT)}

    # ------------------------------------------------ the shine: what shows halfway through it, in the light's colour
    hit = runs["hit"]["cards"]
    run_over = (hit["frame"]["shine"] > -LIGHT["half"]) & (hit["frame"]["shine"] < 1.5 * CELL + LIGHT["half"])
    middle = int(np.nonzero(run_over)[0].mean())
    reach, scale = 150, 2
    him = np.zeros((2 * reach * scale, 2 * reach * scale, 4), np.float32)
    for n in HIS:
        if n in hit and hit[n]["seen"][middle]:
            him = over(as_bent(hit[n], middle, reach, scale), him)
    side = CELL * scale
    behind = np.zeros((side, side, 4), np.float32)
    for n in ("scene", "frame"):
        card = rest["cards"][n]
        box = np.array([*card["rest"].min(0), *card["rest"].max(0)]) + [*place[n][:, 2]] * 2
        picture = resized(card["pixels"], scale / 4)
        x, y = round((box[0] + CELL / 2) * scale), round((CELL / 2 - box[3]) * scale)
        layer = np.zeros_like(behind)
        layer[y : y + picture.shape[0], x : x + picture.shape[1]] = picture
        behind = over(layer, behind)
    # (not where he is in front of it then)
    back = undone(times_(undone(runs["hit"]["carried"][middle : middle + 1]), hit["body"]["at"][middle : middle + 1]))[0]
    spots = (np.arange(side) + 0.5) / scale - CELL / 2
    gx, gy = np.meshgrid(spots, -spots)
    there = np.stack([gx, gy], -1) - foot[:, 2]
    there = there @ back[:, :2].T + back[:, 2]
    hidden = looked_up(him[..., 3:], (there[..., 0] + reach) * scale - 0.5, (reach - there[..., 1]) * scale - 0.5)[..., 0]
    behind = lit(behind)
    behind[..., 3] *= 1 - hidden
    whole_box = [-CELL / 2 - foot[0, 2], -CELL / 2 - foot[1, 2], CELL / 2 - foot[0, 2], CELL / 2 - foot[1, 2]]
    shines = {"back": ("whole", attachment("wild/back_shine", behind, whole_box, 0.6, 0.6)),
              "him": ("him", attachment("wild/him_shine", lit(him), [-reach, -reach, reach, reach], 0.6, 0.6))}
    levels = [LIGHT["strong"] * k / SHINE_STEPS for k in range(SHINE_STEPS + 1)]
    band_slots = []
    for k in range(SHINE_STEPS):
        opaque = 1 - (1 - levels[k + 1]) / (1 - levels[k])
        half = LIGHT["half"] * (1 - (k + 0.5) / SHINE_STEPS)
        names = ["shine%d_%s" % (k, n) for n in shines]
        band = "band%d" % k
        # where x + y / 2 (px of the symbol from its top left corner, y down) is within `half` of the bone's
        edge = lambda side_, y: (side_ * half - y / 2 - CELL / 2 - foot[0, 2], CELL / 2 - y - foot[1, 2])
        corners = [edge(-1, -60), edge(1, -60), edge(1, CELL + 60), edge(-1, CELL + 60)]
        slots[band] = "shine"
        skin[band] = {"band": {"type": "clipping", "end": names[-1], "vertexCount": 4, "vertices": [round(float(v), 3) for p in corners for v in p]}}
        for slot, (bone, what) in zip(names, shines.values()):
            slots[slot] = bone
            skin[slot] = {"shine": dict(what) | {"color": "ffffff%02x" % round(opaque * 255)}}
        band_slots += [band, *names]

    # ------------------------------------------------ the lettering
    letters = lettering(4)
    x, y = LETTERS["wild"]["x"], LETTERS["wild"]["y"]
    slots["wild"], slots["multiplier"] = "wild", "multiplier"
    skin["wild"] = {"wild": attachment("wild/lettering", letters["wild"], [-x, y - CELL, CELL - x, y], SMALL_SIZE, BIG)}

    # ------------------------------------------------ what flies about: a slot and a bone each, the idle's apart
    def gap(run, card):
        """In front of how many of the pieces it is, most of the time it shows"""
        ahead = np.array([sum(run["cards"][p]["depth"][i] > card["depth"][i] for p in AT_REST) for i in np.nonzero(card["seen"])[0]])
        return int(np.median(ahead))

    flying, gaps, pages = {}, {}, {}
    for name in ("hit", "land", "idle"):
        run, prefix = runs[name], "idle" if name == "idle" else "fx"
        cards = sorted((gap(run, c), -c["depth"][0], n) for n, c in run["cards"].items() if c["flying"] and c["seen"].any())
        free = [] if name != "land" else sorted(gaps, key=lambda s: (gaps[s], s))
        flying[name] = {}
        for g, _, n in cards:                                               # (the land's: the hit's slot nearest to its place)
            if free:
                slot = min(free, key=lambda s: abs(gaps[s] - g))
                free.remove(slot)
            else:
                slot = "%s%02d" % (prefix, sum(s.startswith(prefix) for s in gaps))
                gaps[slot] = g
            flying[name][n] = slot
    for slot in gaps:
        bones.append({"name": slot, "parent": "root"})
        slots[slot] = slot
        skin[slot] = {}

    def picture(card, cell):
        name, columns = card["picture"], card["cells"]
        label = name[3:] + ("_%d" % cell if columns > 1 else "")
        if label not in pages:
            w = card["pixels"].shape[1] // columns
            pages[label] = attachment("wild/" + label, card["pixels"][:, cell * w : (cell + 1) * w], [*card["rest"].min(0), *card["rest"].max(0)], FLYING[name], FLYING[name])
        return label, pages[label]

    # the order they are drawn in when nothing is keyed: units that stay together, a piece with its light, the shine and the lettering
    own = lambda n: [n] + ["lit_" + n] * (n in LIT_UP)
    units = {n: own(n) for n in PIECES}
    units["body"] = [*own("body"), "look", "lids"]
    del units["look"], units["lids"]
    units |= {"band0": [*band_slots, "wild", "multiplier"]} | {s: [s] for s in gaps}
    setup = [s for s in gaps if gaps[s] == 0]
    for i, n in enumerate(AT_REST):
        setup += [n] + ["band0"] * (n == AT_REST[-1]) + [s for s in gaps if gaps[s] == i + 1]
    assert sorted(setup) == sorted(units)
    slots = {s: slots[s] for unit in setup for s in units[unit]}
    place_of = {s: i for i, s in enumerate(slots)}
    rank = {u: i for i, u in enumerate(setup)}

    # ------------------------------------------------ the animations
    furthest = 1.25 * CELL                                                  # (on `whole`)
    animations, notes, off = {}, [], 0.0
    for name, run in runs.items():
        times, cards = run["times"], run["cards"]
        bone_keys, slot_keys = {}, {}
        back = undone(run["carried"])

        def pose(bone, matrices, home, far, tolerance):
            keys = pose_timelines(times, pose_of(matrices) - [*home, 0, 0, 0, 0], far, tolerance)
            if keys:
                bone_keys[bone] = keys

        pose("whole", run["carried"], foot[:, 2], furthest, KEY_TOL)
        pose("him", times_(back, cards["body"]["at"]), offset(him_at, foot), CELL / 2, KEY_TOL)
        for d in movers.values():
            for k, (bone, most) in enumerate(zip(d["bones"], d["furthest"])):
                share = d["share"][name][:, k]
                if np.abs(share).max() * most > MOVE_KEY_TOL / 2:
                    bone_keys[bone] = {"scale": timeline(times, 1 + share, MOVE_KEY_TOL / most, ["x", "y"], 4)}
        for n in BUBBLES:
            seen, alpha = cards[n]["seen"], cards[n]["alpha"]
            pose(n, times_(back, held(cards[n]["at"], seen)), offset(place[n], foot), 20, KEY_TOL)
            if not seen.all():
                slot_keys[n] = {"attachment": shown(times, [n if s else None for s in seen])}
            if (np.abs(alpha[seen] - 1) > ALPHA_TOL).any():
                slot_keys.setdefault(n, {})["alpha"] = timeline(times, held(alpha, seen)[:, None], 2 * ALPHA_TOL, ["value"])
        for n in ("look", "lids"):
            if n in cards and cards[n]["seen"].any():
                slot_keys[n] = {"attachment": shown(times, ["%s_%d" % (n, c) if s else None for s, c in zip(cards[n]["seen"], cards[n]["cell"])])}
        for n in LIT_UP:
            flash = np.clip(cards[n]["flash"], 0, 1)
            on = flash > UNSEEN
            if on.any():
                near = on | np.append(on[1:], False) | np.append(False, on[:-1])                   # (it fades in and out from nothing)
                slot_keys["lit_" + n] = {"attachment": shown(times, ["lit" if o else None for o in near]),
                                         "alpha": timeline(times, np.where(near, flash, 0)[:, None], ALPHA_TOL, ["value"])}

        shine = cards["frame"]["shine"]
        runs_over = (shine > -LIGHT["half"]) & (shine < 1.5 * CELL + LIGHT["half"])
        if runs_over.any():
            a, b = np.nonzero(runs_over)[0][[0, -1]]
            assert runs_over[a : b + 1].all()
            path = np.concatenate([[2 * shine[a] - shine[a + 1]], shine[a : b + 1], [2 * shine[b] - shine[b - 1]]])       # (on from before to after)
            bone_keys["shine"] = {"translate": timeline(times[a - 1 : b + 2], np.column_stack([path, 0 * path]), KEY_TOL, ["x", "y"], 2)}
            for slot in band_slots:
                label = "band" if slot.startswith("band") else "shine"
                slot_keys[slot] = {"attachment": [at(times[a - 1], name=label), at(times[b + 1], name=None)]}

        if name in LETTERS_MOVE:
            for bone, later in LATER.items():
                size = give(times, [(t + later * (t > 0), v) for t, v in LETTERS_MOVE[name]])
                bone_keys[bone] = {"scale": timeline(times, np.column_stack([size, size]), 0.002, ["x", "y"], 4)}

        for n, slot in flying[name].items():
            card = cards[n]
            seen = card["seen"]
            lasts = seen | np.append(False, seen[:-1])                      # (a frame more, going out)
            lasts &= seen | (card["size"] > 2 * UNSEEN)                     # (but not where it has gone elsewhere)
            labels = []
            for i in range(len(times)):
                label, what = picture(card, int(card["cell"][i]) % card["cells"]) if lasts[i] else (None, None)
                if label:
                    skin[slot][label] = what
                labels.append(label)
            corners = card["rest"]
            far = max(1.0, np.hypot(*corners.T).max() * card["size"].max())
            pose(slot, held(card["at"], seen), (0, 0), far, KEY_TOL_FLYING)
            slot_keys[slot] = {"attachment": shown(times, labels)}
            alpha = np.where(lasts, np.where(seen, card["alpha"], 0), held(card["alpha"], seen))
            if (np.abs(alpha - 1) > ALPHA_TOL).any():
                slot_keys[slot]["alpha"] = timeline(times, alpha[:, None], 2 * ALPHA_TOL, ["value"])

        # the order: changed where two that show swap, as few of them moved out of the setup's as will do
        depths = {n: cards[n] for n in AT_REST} | {s: cards[n] for n, s in flying[name].items()}
        order_keys, now = [], None
        for i in range(len(times)):
            want = sorted((u for u, card in depths.items() if card["seen"][i]), key=lambda u: -depths[u]["depth"][i])
            if [u for u in now or setup if u in set(want)] == want:
                if now is None:
                    now = list(setup)
                    order_keys.append(at(times[i]))
                continue
            stay = {want[j] for j in longest_rising([rank[u] for u in want])}
            moved = set(want) - stay
            now = [u for u in setup if u not in moved]
            for before, u in zip([None, *want], want):
                if u in moved:
                    now.insert(now.index(before) + 1 if before else 0, u)
            # Spine's offsets: how far a slot moves from its place in the setup; the others fill what is left, in order
            where = {s: j for j, s in enumerate(s for u in now for s in units[u])}
            order_keys.append(at(times[i], offsets=[{"slot": s, "offset": where[s] - place_of[s]} for u in setup if u in moved for s in units[u]]))
        animations[name] = {"slots": slot_keys, "bones": bone_keys} | ({"drawOrder": order_keys} if len(order_keys) > 1 else {})

        keys = sum(len(t) for b in (*bone_keys.values(), *slot_keys.values()) for t in b.values())
        most = max(sum(c["seen"][i] for c in cards.values()) for i in range(len(times)))
        notes.append("%s %.3f s, %d keys, %d orders, %d cards at most" % (name, times[-1], keys, len(order_keys), most))

        # ------------------------------------------------ against Blender's own
        def value(bone, kind, time, names, default):
            """A bone's timeline at a time, as Spine reads it (straight lines)"""
            keys = bone_keys.get(bone, {}).get(kind)
            if not keys:
                return np.array(default, float)
            t = [k.get("time", 0) for k in keys]
            return np.array([np.interp(time, t, [k[n_] for k in keys]) for n_ in names])

        def matrix_at(bone, home, time):
            (x, y), (turn,), (wide, tall), (_, skew) = (value(bone, "translate", time, "xy", (0, 0)), value(bone, "rotate", time, ["value"], [0]),
                                                        value(bone, "scale", time, "xy", (1, 1)), value(bone, "shear", time, "xy", (0, 0)))
            a, b = math.radians(turn), math.radians(turn + skew + 90)
            return np.array([[math.cos(a) * wide, math.cos(b) * tall, home[0] + x], [math.sin(a) * wide, math.sin(b) * tall, home[1] + y]])

        for i, seen in run["seen"].items():
            if i >= len(times):
                continue
            whole = matrix_at("whole", foot[:, 2], times[i])
            him_ = times_(whole[None], matrix_at("him", offset(him_at, foot), times[i])[None])[0]
            for n, points in seen.items():
                if not cards[n]["seen"][i]:
                    continue
                d = meshes[n]
                sizes = np.array([value(b, "scale", times[i], "xy", (1, 1)) for b in d["bones"]]).reshape(-1, 2)
                local = np.array([here * w + WEIGHT * (far * sizes[on]).sum(0) for here, w, on, far in written[n]])
                m = him_ if n in HIS else whole
                off = max(off, np.hypot(*(local @ m[:, :2].T + m[:, 2] - points[d["kept"]]).T).max())
    assert off < 1.0, off

    skeleton = {
        "skeleton": {"spine": "4.2.40", "x": -CELL / 2, "y": -CELL / 2, "width": CELL, "height": CELL, "fps": 60},
        "bones": bones,
        "slots": [{"name": s, "bone": b} | ({"attachment": s} if s in AT_REST or s == "wild" else {}) for s, b in slots.items()],
        "skins": [{"name": "default", "attachments": skin}],
        "animations": animations,
    }
    path = os.path.join(OUT, "wild.json")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(skeleton, f, separators=(",", ":"))
    print("WILD %d bones (%d moves), %d slots, %d points of Blender's %d, %d weights, %.2f px off Blender's, %.0f KB; %s" % (
        len(bones), sum(len(d["bones"]) for d in movers.values()), len(slots), sum(len(d["kept"]) for d in meshes.values()), sum(len(d["rest"]) for d in meshes.values()),
        sum(len(o[2]) + 1 for w in written.values() for o in w), off, os.path.getsize(path) / 1024, "; ".join(notes)))

    # the still: theirs, from its layers, with the lettering
    still = np.zeros((4 * CELL, 4 * CELL, 4), np.float32)
    for n in AT_REST:
        card = rest["cards"][n]
        # (where its picture's corner is, from any of its points)
        corner = (card["rest"][0] + place[n][:, 2] + [CELL / 2, -CELL / 2]) * [4, -4] - card["on"][0]
        x, y = (round(v) for v in corner)
        assert np.abs(corner - [x, y]).max() < 0.05, (n, corner)
        h, w = card["pixels"].shape[:2]
        layer = np.zeros_like(still)
        layer[y : y + h, x : x + w] = card["pixels"]
        still = over(layer, still)
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    source = oiio.ImageInput.open(os.path.join(BLENDER_STUFF, "folders", "pufferfish_wild_hit", "export", "pufferfish_wild_still.png"), config)
    theirs = source.read_image(format="float")
    source.close()
    mine = resized(still, 0.25)
    gap_ = np.abs(mine[..., :3] * mine[..., 3:] - theirs[..., :3] * theirs[..., 3:]).mean() * 255
    assert gap_ < 3, "the still isn't theirs: %.1f off" % gap_
    for name, pictures in {"W": letters, "W-big": lettering(4, LETTERS | {"multiplier": LETTERS["multiplier"] | dict(text="8\u00d7", color="purple")})}.items():
        whole_ = still
        for picture_ in pictures.values():
            whole_ = over(picture_, whole_)
        write_webp(os.path.join(ASSETS, "symbols", name + ".webp"), np.clip(np.round(resized(whole_, 0.5) * 255), 0, 255).astype(np.uint8), 92)


def write_page(name, sizes):
    """The pictures on a page: sizes(region) says how big each is"""
    pictures = {n: resized(pixels, sizes(n)) for n, (pixels, _, _) in regions.items()}
    orders = [sorted(pictures, key=key) for key in (
        lambda n: (-pictures[n].shape[0], n), lambda n: (-pictures[n].shape[1], n), lambda n: (-pictures[n].shape[0] * pictures[n].shape[1], n))]
    placed, height = min((skyline_pack([(n, pictures[n]) for n in order], PAGE_W) for order in orders), key=lambda p: p[1])
    if height > PAGE_MOST:
        return False
    height += -height % 4
    page = np.zeros((height, PAGE_W, 4), np.uint8)
    for n, (x, y, w, h) in placed.items():
        page[y : y + h, x : x + w] = np.clip(np.round(pictures[n] * 255), 0, 255)
    write_webp(os.path.join(OUT, name + ".webp"), page)
    with open(os.path.join(OUT, name + ".atlas"), "w", encoding="utf-8", newline="\n") as f:
        f.write("%s.webp\n\tsize: %d, %d\n\tfilter: Linear, Linear\n" % (name, PAGE_W, height))
        for n in sorted(placed):
            f.write("%s\n\tbounds: %d, %d, %d, %d\n" % ((n,) + tuple(int(v) for v in placed[n])))
    print("PAGE %s %d x %d, %d pictures, %.2f of it used" % (
        name, PAGE_W, height, len(pictures), sum(p.shape[0] * p.shape[1] for p in pictures.values()) / PAGE_W / height))
    return True


os.makedirs(OUT, exist_ok=True)
export()
assert write_page("wild", lambda n: regions[n][1])
size = next(s for s in BIG_SIZES if write_page("wild-big", lambda n: s if regions[n][2] is BIG else regions[n][2]))
print("the big ones %.2f of Blender's" % size)
print("WROTE " + ", ".join("%s %.0f KB" % (name, os.path.getsize(os.path.join(OUT, name)) / 1024) for name in sorted(os.listdir(OUT))))
