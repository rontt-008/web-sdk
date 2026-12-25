"""The SWAMP FEVER logo (Logo.svelte, and the start screen, LoadingScreen): the user's swamp_fever_logo_idle.blend
('blender stuff' IDLE/; 2026-12-22: "add this logo to the left"), as a Spine 4.2 skeleton, so the game moves its pieces
instead of holding its 120 frames:

  static/assets/spines/logo/logo.json    1 unit = 1 px of the .blend's 1774 x 887 frames, their middle at 0, 0; `idle`:
                                         a seamless 4 s loop, each of the ten letters floating on its own (bobbing,
                                         swaying, tilting and breathing round its middle) over the still wooden sign
  static/assets/spines/logo/logo.atlas   one page, the pieces at SCALE of their size, with mipmaps: in the game it is
  static/assets/spines/logo/logo.webp    drawn much smaller than on the start screen

Back to front: `sign` (the sign and the dark between the letters, both still, laid together here), the letters, SWAMP
then FEVER, and the lotus and the two lumps of slime, still, in front. Everything is read from the .blend (opened only,
never saved): each piece is a flat card showing a part of a full-size picture; the letters' place, turn and size at every
frame, thinned to the keys a straight line can't do without. The setup pose is the logo as drawn. How it was made:
blender stuff/folders/swamp_fever_logo_idle/README.md.

Run in Blender after the .blend changes (~10 s), from apps/swamp-fever; it prints LOGO_ART for constants.ts:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python-exit-code 1 --python art-source/logo-spine.py
  ... -- <check.json>    also writes where Blender has each letter's corners at every frame, to compare with Spine's
"""
import json
import math
import os
import sys

import bpy
import numpy as np
import OpenImageIO as oiio
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "static", "assets", "spines", "logo")
BLEND = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff", "IDLE", "swamp_fever_logo_idle.blend")
STILL_BACK, STILL_FRONT = ("sign", "plaque"), ("slime_L", "slime_R", "lotus")
LETTERS = 10
PPU = 100            # px per Blender unit
SCALE = 0.8          # the atlas's density
PAGE = (2048, 1024)
PAD = 6              # px between the pictures (room for the smaller mipmaps)
EDGE = 3             # px clear round each piece
SHOWS = 8            # alpha (of 255) from which a pixel counts as the logo's
TOL = {"translate": 0.15, "rotate": 0.02, "scale": 0.0003}   # px, degrees, scale a key left out may matter
QUALITY = 92

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []

bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
W, H = scene.render.resolution_x, scene.render.resolution_y
camera = scene.camera
assert camera.data.type == "ORTHO" and abs(camera.data.ortho_scale * PPU - W) < 0.01
assert np.allclose([camera.location.x * PPU, camera.location.z * PPU], [W / 2, H / 2], atol=0.01)
fps = scene.render.fps / scene.render.fps_base
frames = range(scene.frame_start, scene.frame_end + 1)
times = np.arange(len(frames) + 1) / fps                                  # (the last: the first frame again)

cards = sorted((ob for ob in bpy.data.objects if ob.type == "MESH"), key=lambda ob: -ob.location.y)
names = [ob.name for ob in cards]
letters = [ob for ob in cards if ob.name.startswith("letter_")]
assert len(letters) == LETTERS and set(names) == {ob.name for ob in letters} | set(STILL_BACK + STILL_FRONT), names
assert names[:2] == list(STILL_BACK) and set(names[-3:]) == set(STILL_FRONT), "drawn in another order: %s" % names
assert all(len(ob.data.vertices) == 4 and ob.parent is None and not ob.modifiers for ob in cards)


def picture_of(card):
    """A card's full-size picture (straight alpha, row 0 at the top), and its origin in it (px, y down)"""
    image = next(n.image for n in card.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE")
    assert image.size[:] == (W, H), card.name
    pixels = np.empty(W * H * 4, np.float32)
    image.pixels.foreach_get(pixels)
    pixels = pixels.reshape(H, W, 4)[::-1].copy()
    uvs, points = np.empty((4, 2)), np.empty((4, 2))
    for loop in card.data.loops:
        uvs[loop.vertex_index] = card.data.uv_layers.active.data[loop.index].uv[:]
    for i, vertex in enumerate(card.data.vertices):
        points[i] = vertex.co.x * PPU, vertex.co.z * PPU
    origin = uvs * (W, H) - points                                        # (1 px of the picture is 1 px of the logo)
    assert np.allclose(origin, origin[0], atol=0.01), "%s isn't drawn at its picture's size" % card.name
    # nothing of the picture is outside of the card
    left, right = uvs[:, 0].min() * W, uvs[:, 0].max() * W
    top, bottom = (1 - uvs[:, 1].max()) * H, (1 - uvs[:, 1].min()) * H
    ys, xs = np.nonzero(pixels[..., 3] * 255 > SHOWS)
    assert xs.min() >= left - 0.01 and xs.max() < right + 0.01 and ys.min() >= top - 0.01 and ys.max() < bottom + 0.01
    return pixels, (origin[0][0], H - origin[0][1])


def premultiplied(pixels):
    return np.dstack([pixels[..., :3] * pixels[..., 3:], pixels[..., 3]])


def pose_of(card):
    """A card's origin (px from the logo's middle, y up), turn (degrees, anticlockwise) and size"""
    assert abs(card.rotation_euler.x) < 1e-9 and abs(card.rotation_euler.z) < 1e-9
    x, y = card.location.x * PPU - W / 2, card.location.z * PPU - H / 2
    return [x, y, -math.degrees(card.rotation_euler.y), card.scale.x, card.scale.z]


def keys(values, tolerance):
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


def timeline(values, channel, axes):
    return [({"time": round(float(times[i]), 4)} if i else {})
            | {axis: round(float(v), 5) or 0 for axis, v in zip(axes, values[i])} for i in keys(values, TOL[channel])]


# ---------------------------------------------------------------- the pieces: their pictures (premultiplied) and origins
pieces = {}
for card in cards:
    pixels, origin = picture_of(card)
    pieces[card.name] = [premultiplied(pixels), origin]
    if card not in letters:
        assert not card.animation_data and np.allclose(pose_of(card), [0, 0, 0, 1, 1], atol=1e-4), card.name
sign, dark = (pieces.pop(name)[0] for name in STILL_BACK)
pieces = {"sign": [dark + sign * (1 - dark[..., 3:]), (W / 2, H / 2)], **pieces}

# ---------------------------------------------------------------- the letters at every frame, the first again at the end
poses = {ob.name: [] for ob in letters}
corners = {ob.name: [] for ob in letters}
boxes = {}
for name, (pixels, _) in pieces.items():
    ys, xs = np.nonzero(pixels[..., 3] * 255 > SHOWS)
    boxes[name] = (max(0, xs.min() - EDGE), max(0, ys.min() - EDGE), min(W, xs.max() + 1 + EDGE),
                   min(H, ys.max() + 1 + EDGE))
for frame in frames:
    scene.frame_set(frame)
    for ob in letters:
        poses[ob.name].append(pose_of(ob))
        (left, top, right, bottom), (ox, oy) = boxes[ob.name], pieces[ob.name][1]
        placed = [ob.matrix_world @ Vector(((x - ox) / PPU, 0, (oy - y) / PPU))
                  for x, y in ((left, top), (right, top), (left, bottom), (right, bottom))]
        corners[ob.name].append([[p.x * PPU - W / 2, p.z * PPU - H / 2] for p in placed])

# ---------------------------------------------------------------- the skeleton
bones, slots, attachments, animation, regions = [{"name": "root"}], [], {}, {}, {}
for name, (pixels, (ox, oy)) in pieces.items():
    left, top, right, bottom = boxes[name]
    moving = name in poses
    at = (ox - W / 2, H / 2 - oy) if moving else (0, 0)                   # its bone's place, the logo as drawn
    if moving:
        bones.append({"name": name, "parent": "root", "x": round(at[0], 3), "y": round(at[1], 3)})
        values = np.array(poses[name] + poses[name][:1])
        animation[name] = {
            "translate": timeline(values[:, :2] - at, "translate", "xy"),
            "rotate": timeline(values[:, 2:3], "rotate", ["value"]),
            "scale": timeline(values[:, 3:], "scale", "xy"),
        }
    slots.append({"name": name, "bone": name if moving else "root", "attachment": name})
    attachments[name] = {name: {
        "x": round((left + right - W) / 2 - at[0], 3), "y": round((H - top - bottom) / 2 - at[1], 3),
        "width": int(right - left), "height": int(bottom - top)}}
    # its picture, smaller (premultiplied still, so its clear edges don't darken), then as files hold it
    crop = np.ascontiguousarray(pixels[top:bottom, left:right])
    height, width = crop.shape[:2]
    size = round(width * SCALE), round(height * SCALE)
    source = oiio.ImageBuf(oiio.ImageSpec(width, height, 4, oiio.FLOAT))
    source.set_pixels(oiio.ROI(0, width, 0, height, 0, 1, 0, 4), crop)
    small = oiio.ImageBufAlgo.resize(source, roi=oiio.ROI(0, size[0], 0, size[1], 0, 1, 0, 4)).get_pixels(oiio.FLOAT)
    small = np.clip(small, 0, 1)
    alpha = small[..., 3:]
    small[..., :3] = np.where(alpha > 0, small[..., :3] / np.maximum(alpha, 1e-6), 0)
    regions[name] = np.clip(np.round(small * 255), 0, 255).astype(np.uint8)

skeleton = {
    "skeleton": {"spine": "4.2.40", "x": -W / 2, "y": -H / 2, "width": W, "height": H, "fps": fps},
    "bones": bones,
    "slots": slots,
    "skins": [{"name": "default", "attachments": attachments}],
    "animations": {"idle": {"bones": animation}},
}
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "logo.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(skeleton, f, separators=(",", ":"))

# ---------------------------------------------------------------- the page: each picture, the biggest first, in the
# highest free place (then the leftmost) it fits in
page = np.zeros((PAGE[1], PAGE[0], 4), np.uint8)
free = np.full(PAGE[0], PAD)                                              # how far down each column is taken
placed = {}
for name, picture in sorted(regions.items(), key=lambda item: -item[1].shape[0]):
    height, width = picture.shape[:2]
    tops = [free[x : x + width].max() for x in range(PAD, PAGE[0] - PAD - width + 1)]
    x = int(np.argmin(tops))
    y, x = int(tops[x]), x + PAD
    assert y + height + PAD <= PAGE[1], "the logo doesn't fit the page: make SCALE smaller"
    page[y : y + height, x : x + width] = picture
    free[max(0, x - PAD) : x + width + PAD] = y + height + PAD
    placed[name] = (x, y, width, height)
webp = os.path.join(OUT, "logo.webp")
spec = oiio.ImageSpec(*PAGE, 4, oiio.UINT8)
spec.attribute("oiio:UnassociatedAlpha", 1)
spec.attribute("compression", "webp:%d" % QUALITY)
out = oiio.ImageOutput.create(webp)
assert out.open(webp, spec), out.geterror()
out.write_image(page)
out.close()
with open(os.path.join(OUT, "logo.atlas"), "w", encoding="utf-8", newline="\n") as f:
    f.write("logo.webp\n\tsize: %d, %d\n\tfilter: MipMapLinearLinear, Linear\n" % PAGE)
    for name in pieces:
        f.write("%s\n\tbounds: %d, %d, %d, %d\n" % ((name,) + placed[name]))

# ---------------------------------------------------------------- what shows of it, over the whole loop
reach = np.array([box for name, box in boxes.items() if name not in poses])
left, top = reach[:, 0].min() + EDGE, reach[:, 1].min() + EDGE
right, bottom = reach[:, 2].max() - EDGE, reach[:, 3].max() - EDGE
places = np.concatenate([np.array(c).reshape(-1, 2) for c in corners.values()])
assert places[:, 0].min() > left - W / 2 and places[:, 0].max() < right - W / 2, "a letter reaches past the sign"
assert places[:, 1].max() < H / 2 - top and places[:, 1].min() > H / 2 - bottom, "a letter reaches past the sign"
print("LOGO %.1f s loop, %d keys; %s; the page is full to %d of %d px" % (
    times[-1], sum(len(k) for t in animation.values() for k in t.values()),
    ", ".join("%s %.0f KB" % (n, os.path.getsize(os.path.join(OUT, n)) / 1024) for n in sorted(os.listdir(OUT))),
    free.max(), PAGE[1]))
print("LOGO_ART = { width: %d, shiftX: %g, above: %g, below: %g }" % (
    right - left, (left + right - W) / 2, H / 2 - top, bottom - H / 2))

if args:
    with open(args[0], "w", encoding="utf-8") as f:
        json.dump({"fps": fps, "corners": corners}, f)
