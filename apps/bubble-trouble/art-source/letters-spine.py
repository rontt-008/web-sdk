"""The four letters' animations (SymbolSpine.svelte): the user's bubble letters, logo_<a|k|q|j>_land.blend and _hit.blend
('blender stuff'; 2026-12-25: "add these they are the only non premium symbols"), as one small Spine 4.2 skeleton each, and
their still pictures:

  static/assets/symbols/<L1..L4>.webp            the still (Symbol, the rules), 256 x 256: the user's
                                                 folders/logo_<letter>_hit/export/logo_<letter>_still.png
  static/assets/spines/letters/<L1..L4>.json     the letter, one picture on one bone (it doesn't bend), its head at
                                                 the middle of the letter's bottom, as in Blender; at rest it is the
                                                 still, in the middle of its 256 px cell
    land   drops in, already falling, hits the board at IMPACT and bounces twice, smaller each time
    hit    (a win) crouches, jumps up at you to 1.3 x its size, leaning, and lands back in its place. It stays.
  static/assets/spines/letters/letters.atlas     the four pictures: the stills' own pixels. No
  static/assets/spines/letters/letters.webp      mipmaps, as the stills have none: a letter looks the same as one and
                                                 as the other, so it can go from the still to its animation and back

Everything is read from the .blends (opened only, never saved): where Blender puts the letter at every frame, thinned to
the keys a straight line can't do without. Both start or end on the still, checked, and what they do nothing for at
their end is left off (the land's last 0.2 s). How they were made: blender stuff/folders/logo_<letter>_<land|hit>/README.md.

Run in Blender after the .blends change (~20 s), from apps/bubble-trouble:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python-exit-code 1 --python art-source/letters-spine.py
  ... -- <check.json>    also writes where Blender has each letter's corners at every frame, to compare with Spine's
"""
import json
import math
import os
import sys

import bpy
import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "static", "assets")
OUT = os.path.join(ASSETS, "spines", "letters")
BLENDER_STUFF = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff")
LETTERS = {"L1": "a", "L2": "k", "L3": "q", "L4": "j"}      # the best paying first
ANIMATIONS = ("land", "hit")
CELL = 256           # px: the pictures, the cell (constants' SYMBOL_SIZE)
PPU = 100            # px per Blender unit
IMPACT = 0.1         # s into the land it first hits the board: constants' LAND_IMPACT_MS
STILL = 0.02         # px: this near its place it is at rest
TOL = 0.04           # px a key left out may move any point of the letter
PAGE = (1024, 256)
PAD = 4              # px between the pictures
QUALITY = 95         # as the premiums' (premiums-spine.py)

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []


def picture_of(letter):
    """The letter's still, the same picture for both its animations"""
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    stills = []
    for animation in ANIMATIONS:
        path = os.path.join(BLENDER_STUFF, "folders", "logo_%s_%s" % (letter, animation), "export", "logo_%s_still.png" % letter)
        source = oiio.ImageInput.open(path, config)
        stills.append(source.read_image(format="uint8"))
        source.close()
        assert stills[-1].shape == (CELL, CELL, 4), "%s: %s" % (path, stills[-1].shape)
    assert np.array_equal(*stills), "%s: its land and its hit have another still" % letter
    return stills[0]


def write_webp(path, pixels):
    height, width = pixels.shape[:2]
    spec = oiio.ImageSpec(width, height, 4, oiio.UINT8)
    spec.attribute("oiio:UnassociatedAlpha", 1)
    spec.attribute("compression", "webp:%d" % QUALITY)
    out = oiio.ImageOutput.create(path)
    assert out.open(path, spec), out.geterror()
    out.write_image(np.ascontiguousarray(pixels))
    out.close()


def check_picture(mesh, letter, still):
    """The .blend's letter must be the game's: its picture (4 x bigger, for Blender) averages back to the still, drawn
    as it is, fully opaque."""
    nodes = mesh.data.materials[0].node_tree.nodes
    image = next(node.image for node in nodes if node.type == "TEX_IMAGE")
    width, height = image.size
    pixels = np.empty(width * height * 4, np.float32)
    image.pixels.foreach_get(pixels)
    pixels = pixels.reshape(height, width, 4)[::-1].astype(np.float64)
    scale = width // CELL
    assert (width, height) == (CELL * scale, CELL * scale), image.size[:]
    pixels[..., :3] *= pixels[..., 3:]
    pixels = pixels.reshape(CELL, scale, CELL, scale, 4).mean((1, 3))
    want = still / 255.0
    want[..., :3] *= want[..., 3:]
    off = np.abs(pixels - want).max(-1) * 255                             # (rounding, a hard edge here and there)
    assert off.mean() < 0.2 and off.max() < 8, "%s: another picture than its still (%.2f/255 off, up to %.1f)" % (
        letter, off.mean(), off.max())
    for value, name in ((1, "Fade"), (0, "Coverage")):
        assert nodes[name].outputs[0].default_value == value
    node_tree = mesh.data.materials[0].node_tree
    assert not (node_tree.animation_data and node_tree.animation_data.action), "its material is animated"


def read(letter, animation, still):
    """Where Blender has the letter's corners (top left, top right, bottom left, bottom right) at every frame, px from
    the middle of the cell, y up: (frames, 4, 2); its bone's head, the same way; and the frames a second."""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(BLENDER_STUFF, "logo_%s_%s.blend" % (letter, animation)))
    scene = bpy.context.scene
    meshes = [ob for ob in bpy.data.objects if ob.type == "MESH"]
    rigs = [ob for ob in bpy.data.objects if ob.type == "ARMATURE"]
    assert [ob.name for ob in meshes] == ["art"] and len(rigs) == 1, "%s: more than one picture" % letter
    mesh, rig = meshes[0], rigs[0]
    assert [bone.name for bone in rig.data.bones] == ["root"], "%s: more than one bone" % letter
    assert [group.name for group in mesh.vertex_groups] == ["root"]
    assert all(abs(v.groups[0].weight - 1) < 1e-6 for v in mesh.data.vertices), "the bone doesn't move all of it"
    check_picture(mesh, letter, still)

    def place(points):
        """Blender's x and z to px from the middle of the cell (the picture's bottom left corner is its origin)"""
        return np.column_stack([points[:, 0], points[:, 2]]) * PPU - CELL / 2

    rest = np.empty(len(mesh.data.vertices) * 3)
    mesh.data.vertices.foreach_get("co", rest)
    rest = place(rest.reshape(-1, 3))
    want = np.array([[-1, 1], [1, 1], [-1, -1], [1, -1]]) * CELL / 2
    corners = [int(np.argmin(np.hypot(*(rest - corner).T))) for corner in want]
    assert np.allclose(rest[corners], want, atol=1e-3)

    frames = []
    for frame in range(scene.frame_start, scene.frame_end + 1):
        scene.frame_set(frame)
        evaluated = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
        world = np.array(evaluated.matrix_world)
        data = evaluated.to_mesh()
        points = np.array([data.vertices[i].co[:] for i in corners])
        evaluated.to_mesh_clear()
        frames.append(place(points @ world[:3, :3].T + world[:3, 3]))
    head = place(np.array([(rig.matrix_world @ rig.data.bones["root"].head_local)[:]]))[0]
    return np.array(frames), head, scene.render.fps / scene.render.fps_base


def pose_of(corners, head):
    """The bone's move (px), turn (degrees, anticlockwise) and size that put the picture's corners there"""
    top_left, _, bottom_left, bottom_right = corners
    across, up = (bottom_right - bottom_left) / CELL, (top_left - bottom_left) / CELL
    assert abs(np.dot(across, up)) < 1e-4, "it is skewed"
    moved = bottom_left + across * (head[0] + CELL / 2) + up * (head[1] + CELL / 2)
    return [*(moved - head), math.degrees(math.atan2(across[1], across[0])), np.hypot(*across), np.hypot(*up)]


def keys(times, values, tolerance):
    """The fewest of the frames such that straight lines between them stay within tolerance of all the others"""
    keep, stack = {0, len(times) - 1}, [(0, len(times) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        along = ((times[a + 1 : b] - times[a]) / (times[b] - times[a]))[:, None]
        off = np.abs(values[a + 1 : b] - (values[a] + (values[b] - values[a]) * along)).max(1)
        if off.max() > tolerance:
            middle = a + 1 + int(np.argmax(off))
            keep.add(middle)
            stack += [(a, middle), (middle, b)]
    return sorted(keep)


def timeline(times, values, tolerance, names):
    out = []
    for i in keys(times, values, tolerance):
        key = {"time": round(float(times[i]), 4)} if times[i] else {}
        out.append(key | {name: round(float(v), 4) or 0 for name, v in zip(names, values[i])})
    return out


pictures, check = {}, {}
os.makedirs(OUT, exist_ok=True)
for symbol, letter in LETTERS.items():
    still = picture_of(letter)
    write_webp(os.path.join(ASSETS, "symbols", symbol + ".webp"), still)
    ys, xs = np.nonzero(still[..., 3] > 1)
    # its art (not the odd speck too faint to see) and 2 px clear round it, for smooth edges: left, top, right, bottom
    box = [max(0, xs.min() - 2), max(0, ys.min() - 2), min(CELL, xs.max() + 3), min(CELL, ys.max() + 3)]
    pictures[symbol] = still[box[1] : box[3], box[0] : box[2]]

    animations, head, notes = {}, None, []
    check[symbol] = {}
    for animation in ANIMATIONS:
        corners, bone, fps = read(letter, animation, still)
        assert head is None or np.allclose(head, bone, atol=1e-3), "%s: the bone rests elsewhere" % letter
        head = bone
        rest = np.array([[-1, 1], [1, 1], [-1, -1], [1, -1]]) * CELL / 2
        off = np.hypot(*(corners - rest).transpose(2, 0, 1)).max(1)
        moving = np.nonzero(off > STILL)[0]
        assert off[-1] < STILL, "%s %s doesn't end on the still" % (letter, animation)
        assert animation == "land" or off[0] < STILL, "%s %s doesn't start on the still" % (letter, animation)
        last = moving[-1] + 1                                             # (still from here on)
        poses = np.array([pose_of(frame, head) for frame in corners[: last + 1]])
        times = np.arange(last + 1) / fps
        if animation == "land":
            impact = times[np.nonzero(np.abs(poses[:, 1]) < STILL)[0][0]]
            assert abs(impact - IMPACT) < 1e-4, "%s lands at %.4f s: change LAND_IMPACT_MS" % (letter, impact)
        reach = CELL * 1.1                                                # (the furthest point from the bone's head)
        bone_keys = {
            "rotate": timeline(times, poses[:, 2:3], math.degrees(TOL / reach), ["value"]),
            "translate": timeline(times, poses[:, :2], TOL, ["x", "y"]),
            "scale": timeline(times, poses[:, 3:], TOL / reach, ["x", "y"]),
        }
        if not np.any(poses[:, 2]):
            del bone_keys["rotate"]
        animations[animation] = {"bones": {"letter": bone_keys}}
        check[symbol][animation] = {"fps": fps, "corners": np.round(corners, 4).tolist()}
        notes.append("%s %.3f s of %.3f, %d keys, up to %.2f x and %.0f px up" % (
            animation, times[-1], len(corners) / fps, sum(map(len, bone_keys.values())), poses[:, 3:].max(),
            poses[:, 1].max()))

    width, height = box[2] - box[0], box[3] - box[1]
    skeleton = {
        "skeleton": {"spine": "4.2.40", "x": -CELL / 2, "y": -CELL / 2, "width": CELL, "height": CELL, "fps": 60},
        "bones": [{"name": "root"},
                  {"name": "letter", "parent": "root", "x": round(float(head[0]), 3) or 0, "y": round(float(head[1]), 3)}],
        "slots": [{"name": "letter", "bone": "letter", "attachment": symbol}],
        "skins": [{"name": "default", "attachments": {"letter": {symbol: {
            "x": round(float((box[0] + box[2] - CELL) / 2 - head[0]), 3) or 0,
            "y": round(float((CELL - box[1] - box[3]) / 2 - head[1]), 3),
            "width": int(width), "height": int(height)}}}}],
        "animations": animations,
    }
    with open(os.path.join(OUT, symbol + ".json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(skeleton, f, separators=(",", ":"))
    print("LETTER %s = %-2s  %s" % (symbol, letter, "; ".join(notes)))

# the page: the pictures in rows, PAD px apart
page = np.zeros((PAGE[1], PAGE[0], 4), np.uint8)
placed, x, y, row = {}, PAD, PAD, 0
for symbol, picture in sorted(pictures.items(), key=lambda item: -item[1].shape[0]):
    height, width = picture.shape[:2]
    if x + width + PAD > PAGE[0]:
        x, y, row = PAD, y + row + PAD, 0
    assert y + height <= PAGE[1], "the letters don't fit the page"
    page[y : y + height, x : x + width] = picture
    placed[symbol] = (x, y, width, height)
    x, row = x + width + PAD, max(row, height)

write_webp(os.path.join(OUT, "letters.webp"), page)
with open(os.path.join(OUT, "letters.atlas"), "w", encoding="utf-8", newline="\n") as f:
    f.write("letters.webp\n\tsize: %d, %d\n\tfilter: Linear, Linear\n" % PAGE)
    for symbol in LETTERS:
        f.write("%s\n\tbounds: %d, %d, %d, %d\n" % ((symbol,) + placed[symbol]))
print("LETTERS " + ", ".join("%s %.1f KB" % (name, os.path.getsize(os.path.join(OUT, name)) / 1024)
                            for name in sorted(os.listdir(OUT))))

if args:
    with open(args[0], "w", encoding="utf-8") as f:
        json.dump(check, f)
