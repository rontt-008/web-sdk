"""The mascot standing right of the board (Mascot.svelte): the user's grumpy smoking mushroom, exported to Spine 4.2
with all four of his animations in one skeleton by the user's mushroom_mascot_no_win.blend's own scripts (blender
stuff/folders/mushroom_mascot_no_win/scripts/export_spine.py -> folders/mushroom_mascot_no_win/spine, checked against
Blender by its verify_spine.py; its skeleton is his big win's, which is his shocked reaction's, which is his idle's,
each with more in it; till 2026-12-21 the big win's export, with the first three), copied into the game with its atlas
made smaller:

  static/assets/spines/mascot/mushroom_mascot.json    the skeleton as exported, its animations:
                                                     `idle`    (IDLE/mushroom_mascot_idle.blend, 2026-12-16: "add this
                                                               mascot to the right of the slot") 6 s loop: breaths, a
                                                               slow sway, a side-eye glance and blink, a drag on the
                                                               cigarette, its smoke rising all the time
                                                     `big_win` (mushroom_mascot_big_win.blend, 2026-12-20: "add this
                                                               animation to the mascot when you get a win") 6 s once: a
                                                               double take, a smirk, a long drag and a nod; starts and
                                                               ends on the idle's first frame
                                                     `shocked` (mushroom_mascot_shocked.blend, 2026-12-20: "and the
                                                               shocked one when u get a bonus") 5 s once: his jaw drops,
                                                               the cigarette falls to the ground; ends on a pose (held)
                                                     `no_win`  (mushroom_mascot_no_win.blend, 2026-12-21: "add this
                                                               animation to the character and trigger when a dead
                                                               spin") 6 s once: a drag, an eye roll, a sigh of smoke
                                                               puffs, a flat look, back to the reels; starts and ends
                                                               on the idle's first frame
  static/assets/spines/mascot/mushroom_mascot.atlas   the atlas, its regions at SCALE and mipmapped
  static/assets/spines/mascot/mushroom_mascot.webp    its page

The export's page is at the art's full size (the mushroom is 999 x 1159, three times over: his body as drawn, without
the cigarette and without the cigarette's tipping part), but the game draws it about 0.4 of that, so each region is cut
out of it, shrunk to SCALE (premultiplied, so the transparent edges don't darken) and packed again with PAD px between
them (room for the smaller mip levels), on whichever of PAGE_WIDTHS makes the smallest page. The regions are untrimmed
and unrotated, region attachments are drawn at their own width/height whatever the region's size in px and mesh uvs
are fractions of their region, so the skeleton is unchanged. (The same as Snow Blind's art-source/snowman-spine.py.)

Rerun after the mascot is exported again (from apps/new-game):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/mascot-spine.py
"""
import os
import json
import numpy as np
import OpenImageIO as oiio

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff", "folders", "mushroom_mascot_no_win", "spine")
NAME = "mushroom_mascot_no_win"
ANIMATIONS = ("idle", "big_win", "shocked", "no_win")
OUT = os.path.join(APP, "static", "assets", "spines", "mascot")
OUT_NAME = "mushroom_mascot"
# drawn ~0.41 of the art's size in main units (MASCOT.height 480), up to ~0.83 in a 2x screen's pixels
SCALE = 0.75
# kept at full size: the smoke's 9 x 32 px picture is the wisp's cross-section, stretched over the whole wisp (its
# cel-style edges would blur)
FULL_SIZE = ("smoke_wisp",)
PAD = 8
PAGE_WIDTHS = (1024, 2048)
QUALITY = 92


def parse_atlas(path):
    """The export's atlas: one page, regions with only `bounds` (no rotation, trimming or offsets)."""
    lines = [line.rstrip("\n") for line in open(path, encoding="utf-8")]
    page, regions, current = None, {}, None
    for line in lines:
        if not line.strip():
            continue
        if page is None:
            page = line.strip()
            continue
        if line.startswith("\t") or ":" in line:
            key, value = [part.strip() for part in line.split(":", 1)]
            if current is None:
                assert key in ("size", "filter", "format", "repeat", "pma"), key
                assert not (key == "pma" and value == "true"), "premultiplied pages are not handled"
            else:
                assert key == "bounds", "region %s has %s, which is not handled" % (current, key)
                regions[current] = [int(v) for v in value.split(",")]
        else:
            current = line.strip()
    return page, regions


def read(path):
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    return oiio.ImageBuf(path, 0, 0, config)


page_name, regions = parse_atlas(os.path.join(SRC, NAME + ".atlas"))
page = read(os.path.join(SRC, page_name))
page = oiio.ImageBufAlgo.premult(page)

# each region on its own, shrunk
shrunk = {}
for name, (x, y, w, h) in regions.items():
    cut = oiio.ImageBufAlgo.cut(page, oiio.ROI(x, x + w, y, y + h))
    scale = 1 if name in FULL_SIZE else SCALE
    size = (max(1, round(w * scale)), max(1, round(h * scale)))
    small = oiio.ImageBufAlgo.resize(cut, roi=oiio.ROI(0, size[0], 0, size[1], 0, 1, 0, 4))
    shrunk[name] = np.clip(small.get_pixels(oiio.FLOAT), 0, 1)

def pack(order, page_width):
    """The regions packed in rows in this order; the room left at a row's end and under the shorter regions in it
    (free, rectangles x, y, w, h, each with PAD on its right and bottom) taken first by regions that fit, so the
    small ones fill gaps instead of starting a row of their own. Returns where each goes and the page's height."""
    placed, free, x, y, row = {}, [], PAD, PAD, 0
    for name in order:
        h, w = shrunk[name].shape[:2]
        gap = next((r for r in free if w + PAD <= r[2] and h + PAD <= r[3]), None)
        if gap:
            free.remove(gap)
            gx, gy, gw, gh = gap
            placed[name] = (gx, gy, w, h)
            free += [(gx + w + PAD, gy, gw - w - PAD, h + PAD), (gx, gy + h + PAD, gw, gh - h - PAD)]
            continue
        if x + w + PAD > page_width:
            free.append((x, y, page_width - x, row + PAD))
            x, y, row = PAD, y + row + PAD, 0
        placed[name] = (x, y, w, h)
        if row and h < row:
            free.append((x, y + h + PAD, w + PAD, row - h))
        x, row = x + w + PAD, max(row, h)
    return placed, page_width, 1 << int(np.ceil(np.log2(max(py + ph for _, py, _, ph in placed.values()) + PAD)))


# tallest first, widest first or biggest first, on each page width, whichever makes the smallest page (the squarer
# of two the same)
size_of = {name: image.shape[:2] for name, image in shrunk.items()}
orders = [sorted(shrunk, key=key) for key in (
    lambda n: -size_of[n][0], lambda n: -size_of[n][1], lambda n: -size_of[n][0] * size_of[n][1])]
placed, PAGE_WIDTH, height = min(
    (pack(order, width) for width in PAGE_WIDTHS for order in orders),
    key=lambda packed: (packed[1] * packed[2], abs(packed[1] - packed[2])))

atlas = np.zeros((height, PAGE_WIDTH, 4), np.float32)
for name, (x, y, w, h) in placed.items():
    atlas[y : y + h, x : x + w] = shrunk[name]
# back to straight alpha, as the page is stored (Pixi premultiplies it again as it uploads it)
alpha = atlas[..., 3:4]
atlas[..., :3] = np.where(alpha > 0, atlas[..., :3] / np.maximum(alpha, 1e-6), 0)
atlas = np.clip(np.round(atlas * 255), 0, 255).astype(np.uint8)

os.makedirs(OUT, exist_ok=True)
webp = os.path.join(OUT, OUT_NAME + ".webp")
spec = oiio.ImageSpec(PAGE_WIDTH, height, 4, oiio.UINT8)
spec.attribute("oiio:UnassociatedAlpha", 1)
spec.attribute("compression", "webp:%d" % QUALITY)
out = oiio.ImageOutput.create(webp)
out.open(webp, spec)
out.write_image(atlas)
out.close()

with open(os.path.join(OUT, OUT_NAME + ".atlas"), "w", encoding="utf-8", newline="\n") as f:
    f.write("%s.webp\n\tsize: %d, %d\n\tfilter: MipMapLinearLinear, Linear\n" % (OUT_NAME, PAGE_WIDTH, height))
    for name in regions:
        f.write("%s\n\tbounds: %d, %d, %d, %d\n" % ((name,) + placed[name]))

# the skeleton as exported (compact)
with open(os.path.join(SRC, NAME + ".json"), encoding="utf-8") as f:
    skeleton = json.load(f)
for animation in ANIMATIONS:
    assert animation in skeleton["animations"], "expected `%s` in the export" % animation
skeleton["animations"] = {name: skeleton["animations"][name] for name in ANIMATIONS}

# The smoke wisp's deform keys are most of the file (954 numbers 30 times a second, in every animation; they can't be
# thinned: each one moves the wisp): to DEFORM_DECIMALS (0.1 px of the art, drawn under half that size), 4.5 -> 3.9 MB
# (the user, 2026-12-21: "optimize and zip")
DEFORM_DECIMALS = 1
for animation in skeleton["animations"].values():
    for skin in animation.get("attachments", {}).values():
        for slot in skin.values():
            for timeline in slot.values():
                for key in timeline.get("deform", []):
                    if "vertices" in key:
                        key["vertices"] = [round(value, DEFORM_DECIMALS) for value in key["vertices"]]

with open(os.path.join(OUT, OUT_NAME + ".json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(skeleton, f, separators=(",", ":"))

for name in regions:
    print("%-13s %4dx%-4d -> %3dx%-3d at %d,%d" % ((name, *regions[name][2:]) + placed[name][2:] + placed[name][:2]))
print("page %dx%d (%.1f MB on the graphics card with its mipmaps), %s.webp %d KB, %s.json %d KB" % (
    PAGE_WIDTH, height, PAGE_WIDTH * height * 4 * 4 / 3 / 1e6, OUT_NAME, os.path.getsize(webp) // 1024,
    OUT_NAME, os.path.getsize(os.path.join(OUT, OUT_NAME + ".json")) // 1024))
