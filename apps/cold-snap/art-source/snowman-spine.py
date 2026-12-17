"""The snowman standing on the cliff right of the board (Snowman.svelte): the user's snowman_shocked_natural.blend (the
same snowman, the one skeleton, with all its animations: shocked_natural, excited, idle, idle_sway, warm_up, nose_fall,
hide, nose_juggle, big_win, shocked and surprised), already exported to Spine 4.2 by its own scripts (blender
stuff/folders/snowman_shocked_natural/scripts -> folders/snowman_shocked_natural/spine; its README: "Use this Spine file
in place of ..snowman_excitedspine", which was in place of IDLE/snowman_idle_sway.blend's), copied into the game
with its atlas made smaller:

  static/assets/spines/snowman/snowman.json    the skeleton as exported (its parts, the legs bending meshes, and its
                                               effects' slots, hidden but while they play), with only the ANIMATIONS
                                               the game plays: its `idle_sway` loop (4 s: its idle, the user,
                                               2026-12-10: "replace idle with the provided one"), `nose_fall` (5 s,
                                               once: as the bonus ends), `nose_juggle` (5.8 s, once: now and then)
                                               `hide` (6.5 s: on the bonus, held hidden till the free spins
                                               start, SnowmanSpine) and `shocked_natural` (3 s, once: a small
                                               flinch, stare and gulp as a win and its multiplier merge; the user,
                                               2026-12-10: "add this shocked reaction animation when the win and
                                               multi merge"). They blink by themselves (the user's own blinks;
                                               the blink this added, its eyes split in two, was taken out the same
                                               day: "remove character blinking i added my self when i updated the
                                               animations")
  static/assets/spines/snowman/snowman.atlas   the atlas, its regions at SCALE and mipmapped (filter MipMapLinearLinear)
  static/assets/spines/snowman/snowman.webp    its page

The export's page is at the art's full size (the snowman is about 900 x 1130), but the game draws it about 340 units
wide (under half the art's size), so each region is cut out of it, shrunk to SCALE (premultiplied, so the transparent
edges don't darken) and packed again with PAD px between them (room for the smaller mip levels). The regions are
untrimmed and unrotated, region attachments are drawn at their own width/height whatever the region's size in px and
mesh uvs are fractions of their region, so the skeleton is unchanged.

Rerun after the snowman is exported again (from apps/cold-snap):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/snowman-spine.py
"""
import os
import json
import numpy as np
import OpenImageIO as oiio

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff", "folders", "snowman_shocked_natural", "spine")
NAME = "snowman"
# the animations the game plays (SnowmanSpine); the export's others (idle, warm_up, excited, big_win, shocked,
# surprised) are left out till it plays them (each is 40-180 KB of keys)
ANIMATIONS = ("idle_sway", "nose_fall", "nose_juggle", "hide", "shocked_natural")
OUT = os.path.join(APP, "static", "assets", "spines", "snowman")
SCALE = 0.5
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
    size = (max(1, round(w * SCALE)), max(1, round(h * SCALE)))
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
