"""The mascot standing right of the board (Mascot.svelte): the user's grumpy smoking mushroom, IDLE/mushroom_mascot_idle.blend
(2026-12-16: "add this mascot to the right of the slot"), exported to Spine 4.2 by its own scripts (blender
stuff/folders/mushroom_mascot_idle/scripts/export_spine.py -> folders/mushroom_mascot_idle/spine, checked against
Blender by its verify_spine.py), copied into the game with its atlas made smaller:

  static/assets/spines/mascot/mushroom_mascot_idle.json    the skeleton as exported: its `idle` loop (6 s: breaths,
                                                          a slow sway, a side-eye glance and blink, a drag on the
                                                          cigarette, its smoke rising all the time)
  static/assets/spines/mascot/mushroom_mascot_idle.atlas   the atlas, its regions at SCALE and mipmapped
  static/assets/spines/mascot/mushroom_mascot_idle.webp    its page

The export's page is at the art's full size (the mushroom is 999 x 1159), but the game draws it about a third of that,
so each region is cut out of it, shrunk to SCALE (premultiplied, so the transparent edges don't darken) and packed
again with PAD px between them (room for the smaller mip levels). The regions are untrimmed and unrotated, region
attachments are drawn at their own width/height whatever the region's size in px and mesh uvs are fractions of their
region, so the skeleton is unchanged. (The same as Snow Blind's art-source/snowman-spine.py.)

Rerun after the mascot is exported again (from apps/new-game):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/mascot-spine.py
"""
import os
import json
import numpy as np
import OpenImageIO as oiio

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff", "folders", "mushroom_mascot_idle", "spine")
NAME = "mushroom_mascot_idle"
ANIMATIONS = ("idle",)
OUT = os.path.join(APP, "static", "assets", "spines", "mascot")
# drawn ~0.32 of the art's size in main units, up to ~0.66 in a 2x screen's pixels
SCALE = 0.75
# kept at full size: the smoke's 9 x 32 px picture is the wisp's cross-section, stretched over the whole wisp (its
# cel-style edges would blur)
FULL_SIZE = ("smoke_wisp",)
PAD = 8
PAGE_WIDTH = 1024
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

def pack(order):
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
        if x + w + PAD > PAGE_WIDTH:
            free.append((x, y, PAGE_WIDTH - x, row + PAD))
            x, y, row = PAD, y + row + PAD, 0
        placed[name] = (x, y, w, h)
        if row and h < row:
            free.append((x, y + h + PAD, w + PAD, row - h))
        x, row = x + w + PAD, max(row, h)
    return placed, 1 << int(np.ceil(np.log2(max(py + ph for _, py, _, ph in placed.values()) + PAD)))


# tallest first, widest first or biggest first, whichever makes the smallest page
size_of = {name: image.shape[:2] for name, image in shrunk.items()}
orders = [sorted(shrunk, key=key) for key in (
    lambda n: -size_of[n][0], lambda n: -size_of[n][1], lambda n: -size_of[n][0] * size_of[n][1])]
placed, height = min((pack(order) for order in orders), key=lambda packed: packed[1])

atlas = np.zeros((height, PAGE_WIDTH, 4), np.float32)
for name, (x, y, w, h) in placed.items():
    atlas[y : y + h, x : x + w] = shrunk[name]
# back to straight alpha, as the page is stored (Pixi premultiplies it again as it uploads it)
alpha = atlas[..., 3:4]
atlas[..., :3] = np.where(alpha > 0, atlas[..., :3] / np.maximum(alpha, 1e-6), 0)
atlas = np.clip(np.round(atlas * 255), 0, 255).astype(np.uint8)

os.makedirs(OUT, exist_ok=True)
webp = os.path.join(OUT, NAME + ".webp")
spec = oiio.ImageSpec(PAGE_WIDTH, height, 4, oiio.UINT8)
spec.attribute("oiio:UnassociatedAlpha", 1)
spec.attribute("compression", "webp:%d" % QUALITY)
out = oiio.ImageOutput.create(webp)
out.open(webp, spec)
out.write_image(atlas)
out.close()

with open(os.path.join(OUT, NAME + ".atlas"), "w", encoding="utf-8", newline="\n") as f:
    f.write("%s.webp\n\tsize: %d, %d\n\tfilter: MipMapLinearLinear, Linear\n" % (NAME, PAGE_WIDTH, height))
    for name in regions:
        f.write("%s\n\tbounds: %d, %d, %d, %d\n" % ((name,) + placed[name]))

# the skeleton as exported (compact)
with open(os.path.join(SRC, NAME + ".json"), encoding="utf-8") as f:
    skeleton = json.load(f)
for animation in ANIMATIONS:
    assert animation in skeleton["animations"], "expected `%s` in the export" % animation
skeleton["animations"] = {name: skeleton["animations"][name] for name in ANIMATIONS}

with open(os.path.join(OUT, NAME + ".json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(skeleton, f, separators=(",", ":"))

for name in regions:
    print("%-8s %4dx%-4d -> %3dx%-3d at %d,%d" % ((name, *regions[name][2:]) + placed[name][2:] + placed[name][:2]))
print("page %dx%d (%.1f MB on the graphics card with its mipmaps), %s.webp %d KB, %s.json %d KB" % (
    PAGE_WIDTH, height, PAGE_WIDTH * height * 4 * 4 / 3 / 1e6, NAME, os.path.getsize(webp) // 1024,
    NAME, os.path.getsize(os.path.join(OUT, NAME + ".json")) // 1024))
