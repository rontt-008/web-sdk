"""The logo (LogoArt.svelte): the user's BUBBLE TROUBLE ('blender stuff': IDLE/bubble_trouble_logo_idle.blend; 2026-12-25: "add this
logo") as a Spine 4.2 skeleton:

  static/assets/spines/logo/logo.json    in the logo picture's px (1774 x 887), round its middle, y up. `idle`, 8 s, over and over: the
                                         letters float, small bubbles rise in front of them and behind, the O blows a big one that
                                         lifts the middle B of BUBBLE out of the word and pops, the light runs over the letters
  static/assets/spines/logo/logo.atlas   its pictures, SCALE of their size (one 2048 px page, not 4096: phones), mipmapped
  static/assets/spines/logo/logo.webp

The .blend comes with its loop as Spine, made from the same motion (blender stuff/folders/bubble_trouble_logo_idle: README.md,
spine/): this takes that one as it is, packs its pictures again, smaller, and holds it against the .blend, every piece in every frame.
Should they differ, the .blend was changed after its Spine was made (scripts/export_spine.py there makes it again). Nothing of the
user's is saved over.

Run in Blender after the .blend changes (~15 s), from apps/bubble-trouble; it prints LOGO_ART (constants.ts):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python-exit-code 1 --python art-source/logo-spine.py
"""
import json
import math
import os
import sys

import bpy
import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
STUFF = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff")
BLEND = os.path.join(STUFF, "IDLE", "bubble_trouble_logo_idle.blend")
MADE = os.path.join(STUFF, "folders", "bubble_trouble_logo_idle")
sys.path[:0] = [HERE, os.path.join(MADE, "scripts")]
sys.dont_write_bytecode = True
from spine_mesh import skyline_pack  # noqa: E402
from spine_view import look  # noqa: E402  (what a skeleton shows at a time, as the Spine runtimes work it out)

OUT = os.path.join(os.path.dirname(HERE), "static", "assets", "spines", "logo")
NAME = "bubble_trouble_logo"
PPU = 100            # px per Blender unit
MIDDLE = (8.87, 4.435)   # the logo picture's middle in the .blend: the skeleton's root
SMALL = ["bubble_small"] + ["pop_small_%d" % n for n in range(1, 6)]     # what the small bubbles' `cell` shows
SCALE = 0.73         # the atlas's pictures, of their own size
PAGE = (2048, 2048)
QUALITY = 92
TOL = 0.25           # px: how far a piece's corner may be off the .blend's


def write_webp(path, pixels):
    """RGBA 0..1, colours not multiplied by alpha"""
    h, w = pixels.shape[:2]
    spec = oiio.ImageSpec(w, h, 4, "uint8")
    spec.attribute("compression", "webp:%d" % QUALITY)
    spec.attribute("oiio:UnassociatedAlpha", 1)
    out = oiio.ImageOutput.create(path)
    out.open(path, spec)
    out.write_image(np.ascontiguousarray(np.rint(np.clip(pixels, 0, 1) * 255).astype(np.uint8)))
    out.close()


# ---------------------------------------------------------------- the Spine it comes with
with open(os.path.join(MADE, "spine", NAME + ".json"), encoding="utf-8") as f:
    skeleton = json.load(f)
skin = skeleton["skins"][0]["attachments"]
with open(os.path.join(MADE, "spine", NAME + ".atlas"), encoding="utf-8") as f:
    lines = f.read().split("\n")
buf = oiio.ImageBuf(os.path.join(MADE, "spine", lines[0]), 0, 0, oiio.ImageSpec())
page = buf.get_pixels(oiio.FLOAT)                                         # (colours multiplied by alpha, as OpenImageIO reads them)
pictures = {}
for name, line in zip(lines, lines[1:]):
    if line.strip().startswith("bounds:"):
        x, y, w, h = map(int, line.split(":")[1].split(","))
        pictures[name] = page[y : y + h, x : x + w]
assert set(pictures) == {name for shapes in skin.values() for name in shapes}
print("LOGO %d bones, %d slots, %d pictures on %d x %d" % (len(skeleton["bones"]), len(skeleton["slots"]), len(pictures), page.shape[1], page.shape[0]))


def corners(slot, name):
    """A picture's corners in its bone, px, y up"""
    a = skin[slot][name]
    w, h = a["width"] * a.get("scaleX", 1) / 2, a["height"] * a.get("scaleY", 1) / 2
    return np.array([(a["x"] - w, a["y"] - h), (a["x"] + w, a["y"] - h), (a["x"] + w, a["y"] + h), (a["x"] - w, a["y"] + h)])


def placed(points, x, y, turn, sx, sy, spin=0.0):
    turned = lambda p, a: p @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
    return turned(turned(points, math.radians(spin)) * (sx, sy), math.radians(turn)) + (x, y)


def silhouette(name, slot):
    """Points round what shows of a picture, in its bone"""
    seen = pictures[name][..., 3] > 0.2
    rows = np.nonzero(seen.any(1))[0]
    pts = np.array([(c, r) for r in rows for c in (seen[r].argmax(), seen.shape[1] - seen[r][::-1].argmax())], float)
    low, high = corners(slot, name)[0], corners(slot, name)[2]
    return np.stack([low[0] + pts[:, 0] / seen.shape[1] * (high[0] - low[0]), high[1] - pts[:, 1] / seen.shape[0] * (high[1] - low[1])], 1)


# ---------------------------------------------------------------- against the .blend, every frame
bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
fps, last = scene.render.fps, scene.frame_end
assert scene.frame_start == 1 and last / fps == max(k["time"] for t in skeleton["animations"]["idle"]["bones"].values() for keys in t.values() for k in keys if "time" in k)
cards = {ob.name: ob for ob in bpy.data.objects if ob.type == "MESH" and not ob.hide_render}
flat = {n: np.array([(v.co.x, v.co.z) for v in ob.data.vertices]) * PPU for n, ob in cards.items()}
# (in the .blend a picture of the big bubble's pop is a card of its own, and a small bubble's card shows one cell of a strip)
card_of = lambda slot, name: name if slot == "pop" else slot
bubble = lambda slot: slot.startswith(("behind", "front", "drop")) or slot in ("film", "bubble", "pop")
for slot, shapes in skin.items():
    for name in shapes:
        if name not in SMALL:
            assert np.allclose(corners(slot, name), flat[card_of(slot, name)], atol=0.02), "%s: another size in the .blend" % name
outline = {(slot, name): silhouette(name, slot) for slot, shapes in skin.items() for name in shapes}
worst, reach = 0.0, {k: [] for k in ("letters", "big bubble", "small bubbles")}
for frame in range(1, last + 1):
    scene.frame_set(frame)
    shown = look(skeleton, "idle", (frame - 1) / fps)
    there = {}
    for name, ob in cards.items():
        m = np.array(ob.matrix_world)
        if abs(m[0, 0] * m[2, 2] - m[0, 2] * m[2, 0]) > 1e-6:
            there[name] = m
    want = sorted(there, key=lambda n: -there[n][1, 3])
    have = [card_of(slot, name) for slot, name, _ in shown]
    assert have == want, "frame %d: other pieces, or in another order: %s" % (frame, sorted(set(have) ^ set(want)))
    for slot, name, pose in shown:
        m = there[card_of(slot, name)]
        if name in SMALL:
            assert SMALL[round(cards[slot]["cell"])] == name, (frame, slot, name)
        c = corners(slot, name)
        blender = (c @ m[np.ix_([0, 2], [0, 2])].T + (m[[0, 2], 3] - MIDDLE) * PPU)
        off = np.abs(placed(c, *pose) - blender).max()
        assert off < TOL, "frame %d: %s is %.2f px off" % (frame, slot, off)
        worst = max(worst, off)
        p = placed(outline[slot, name], *pose)
        kind = "letters" if not bubble(slot) and not slot.startswith("glint") else "big bubble" if slot in ("film", "bubble") else "small bubbles"
        if kind != "letters" or have.index(slot) < have.index("T"):         # (not the B in the bubble: over all the others then)
            reach[kind].append((*p.min(0), *p.max(0)))
print("CHECK %d frames against the .blend: the same pieces in the same order, at most %.3f px off" % (last, worst))
for kind, boxes in reach.items():
    boxes = np.array(boxes)
    reach[kind] = (*boxes[:, :2].min(0), *boxes[:, 2:].max(0))
    print("REACH %-13s left %.0f, right %.0f, above %.0f, below %.0f" % (kind, -reach[kind][0], reach[kind][2], reach[kind][3], -reach[kind][1]))
left, low, right, high = reach["letters"]
print("LOGO_ART = { width: %d, shiftX: %d, above: %d, below: %d, lifted: %d };" % (
    math.ceil(right - left), round((left + right) / 2), math.ceil(high), math.ceil(-low), math.ceil(reach["big bubble"][3] - high)))

# ---------------------------------------------------------------- the pictures again, smaller
small = {}
for name, picture in pictures.items():
    h, w = (round(n * SCALE) for n in picture.shape[:2])
    b = oiio.ImageBufAlgo.resize(oiio.ImageBuf(np.ascontiguousarray(picture)), "lanczos3", roi=oiio.ROI(0, w, 0, h, 0, 1, 0, 4))
    small[name] = np.clip(b.get_pixels(oiio.FLOAT), 0, 1)
where, tall = skyline_pack(sorted(small.items(), key=lambda item: -item[1].shape[0]), PAGE[0])
assert tall <= PAGE[1], "the pictures take %d px: a smaller SCALE" % tall
page = np.zeros((PAGE[1], PAGE[0], 4), np.float32)
for name, (x, y, w, h) in where.items():
    page[y : y + h, x : x + w] = small[name]
alpha = page[..., 3:]
os.makedirs(OUT, exist_ok=True)
write_webp(os.path.join(OUT, "logo.webp"), np.concatenate([np.where(alpha > 0, page[..., :3] / np.maximum(alpha, 1e-4), 0), alpha], -1))
with open(os.path.join(OUT, "logo.atlas"), "w", encoding="utf-8", newline="\n") as f:
    f.write("logo.webp\n\tsize: %d, %d\n\tfilter: MipMapLinearLinear, Linear\n" % PAGE)
    for name, box in where.items():
        f.write("%s\n\tbounds: %d, %d, %d, %d\n" % ((name,) + box))
for key in ("images", "audio"):
    skeleton["skeleton"].pop(key, None)
with open(os.path.join(OUT, "logo.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(skeleton, f, separators=(",", ":"))
print("LOGO page used to %d px; " % tall + ", ".join("%s %.0f KB" % (n, os.path.getsize(os.path.join(OUT, n)) / 1024) for n in sorted(os.listdir(OUT))))
