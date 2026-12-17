"""The ice multiplier symbol (M): the user's frozen snowman (a square block of glowing blue ice with an angry little
snowman frozen inside it; the user, 2026-12-03: "add this as the symbol that triggers the ice blocks but this one
doesnt break") and its two animations in blender stuff (what they do and how they are built:
blender stuff/folders/<name>/README.md):

  land     frozen_snowman_land.blend: it drops in from 19 px above, already falling, thumps down on frame 7 (0.1 s, as
           the letters, premiums and free spins symbol do), bounces twice and settles; a frost ring rushes out, snow
           and ice chips kick up, a surge of light runs up the block and a shine sweeps over it (72 frames at 60 fps,
           from frame 66 the plain artwork; 384 px frames)
  win      frozen_snowman_trigger.blend ("trigger it when the frozen snowman triggers the ice"): it charges, pops up
           swelling with a flash and an icy shockwave, floats pulsing with light rays turning behind it, and drops
           back with a squash (120 frames at 60 fps, frames 1 and 116-120 the plain artwork; 336 px frames)

Their glows, flashes, shines and effects are made in their materials, not moved pieces, so they are their rendered
frames (frames/, the 256 px artwork in their middle), played at 30 fps (every STEP-th frame, each fading into the next
in the game, SymbolSheet) and stopped on the first plain frame at the end (the rest is the still), each cut to what
shows and packed on one page, at the art's own px (as the still: no resizing, so they are as sharp as it). As
free-spins.py does the free spins symbol's:

  static/assets/symbols/frozen-snowman.webp                     the still: a square round the block (its middle the
                                                                middle of what is solid, alpha > 128), at the art's px
  static/assets/sprites/frozenSnowmanDrop/... .webp + .json     the land's frames (TexturePacker hash)
  static/assets/sprites/frozenSnowmanTrigger/... .webp + .json  the win's frames
  src/game/frozenSnowmanArt.ts                                  how big to draw them

Every frame's box (sourceSize) is centred on the still's middle, so the game draws each centred on the symbol's place.
The still and the frames are cleaned the same way as the free spins symbol's: alpha SPECK or less cleared, OPAQUE or
more made solid.

Run from apps/cold-snap, after rendering the .blends' frames:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/frozen-snowman.py
"""
import os, json, math, importlib.util
import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
FOLDERS = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff", "folders")
# the animations: their folders' names and the game's keys for their frames
SHEETS = (("frozen_snowman_land", "frozenSnowmanDrop"), ("frozen_snowman_trigger", "frozenSnowmanTrigger"))
SYMBOLS = os.path.join(APP, "static", "assets", "symbols")
SPRITES = os.path.join(APP, "static", "assets", "sprites")
STILL = os.path.join(SYMBOLS, "frozen-snowman.webp")
TS = os.path.join(APP, "src", "game", "frozenSnowmanArt.ts")
SPECK = 8
OPAQUE = 240
QUALITY = 92
MARGIN = 2           # px round what shows, in the still's square
FILL_ROWS = 1.0      # how tall its solid block (alpha >= 128) is drawn (rows): a cell's height, at its own shape, as
                     # the ice blocks the M drops (the user, 2026-12-03: "make the frozen snowman symbol bigger",
                     # then "make the icy snowman take the whole slot"; constants ICE_BLOCK_FIT)
STEP = 2             # every other frame: 30 fps
PAGE_W = 2048
PAD = 2              # px between frames on a page


def read(path):
    """uint8 straight-alpha RGBA (row 0 = top): as stored (OpenImageIO would premultiply it)."""
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    px = oiio.ImageBuf(path, 0, 0, config).get_pixels(oiio.UINT8)
    assert px.ndim == 3 and px.shape[2] == 4, "%s: not RGBA" % path
    return px


def clean(img):
    img = img.copy()
    alpha = img[..., 3]
    img[alpha <= SPECK] = 0
    img[..., 3][alpha >= OPAQUE] = 255
    return img


def write_webp(path, img):
    spec = oiio.ImageSpec(img.shape[1], img.shape[0], 4, oiio.UINT8)
    spec.attribute("oiio:UnassociatedAlpha", 1)
    spec.attribute("compression", "webp:%d" % QUALITY)
    out = oiio.ImageOutput.create(path)
    out.open(path, spec)
    out.write_image(np.ascontiguousarray(img))
    out.close()


def cut(source, left, top, span):
    """The square of the source, on a zero canvas where it runs off it."""
    canvas = np.zeros((span, span) + source.shape[2:], source.dtype)
    sx0, sy0 = max(left, 0), max(top, 0)
    sx1, sy1 = min(left + span, source.shape[1]), min(top + span, source.shape[0])
    canvas[sy0 - top : sy1 - top, sx0 - left : sx1 - left] = source[sy0:sy1, sx0:sx1]
    return canvas


def box_of(alpha):
    ys, xs = np.nonzero(alpha)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def rig_of(name):
    """An animation's settings (its folder's scripts/rig.py, what built its .blend)."""
    spec = importlib.util.spec_from_file_location("rig_" + name, os.path.join(FOLDERS, name, "scripts", "rig.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# the still
art = read(os.path.join(FOLDERS, SHEETS[0][0], "source", "frozen_snowman.png"))
H, W = art.shape[:2]
still_art = clean(art)
x0, y0, x1, y1 = box_of(still_art[..., 3] >= 128)
middle = ((x0 + x1) / 2, (y0 + y1) / 2)
sx0, sy0, sx1, sy1 = box_of(still_art[..., 3] > 0)
reach = max(middle[0] - sx0, sx1 - middle[0], middle[1] - sy0, sy1 - middle[1])
span = 2 * (math.ceil(reach) + MARGIN)
left, top = int(round(middle[0] - span / 2)), int(round(middle[1] - span / 2))
centre = (left + span / 2, top + span / 2)
measure = y1 - y0
size = FILL_ROWS * span / measure
os.makedirs(SYMBOLS, exist_ok=True)
write_webp(STILL, cut(still_art, left, top, span))
print("still: solid %dx%d px, middle (%.1f, %.1f); square x%d y%d %d px -> %s %d KB; solid %d px tall, drawn %.4f rows" % (
    x1 - x0, y1 - y0, middle[0], middle[1], left, top, span, os.path.basename(STILL), os.path.getsize(STILL) // 1024,
    measure, size))


def export(name, key):
    """An animation's frames played (every STEP-th from 1, stopped on the first plain one at the end), each cut to what
    shows, in a box centred on the still's middle, packed on one page: sprites/<key>/<key>.webp + .json. Returns its
    numbers for frozenSnowmanArt.ts."""
    rig = rig_of(name)
    count = rig.LENGTH
    path = os.path.join(FOLDERS, name, "frames", name + "_%04d.png")
    assert os.path.exists(path % count) and not os.path.exists(path % (count + 1)), "%s: expected %d frames" % (
        name, count)
    assert np.array_equal(read(os.path.join(FOLDERS, name, "source", "frozen_snowman.png")), art), "%s: other art" % name
    rest = min(a for a, b in rig.PLAIN if b == count)
    played = list(range(1, rest, STEP))
    played.append(min(played[-1] + STEP, count))
    images = [clean(read(path % f)) for f in played]
    fh, fw = images[0].shape[:2]
    ox, oy = rig.MARGIN, rig.MARGIN
    assert (fw, fh) == (W + 2 * rig.MARGIN, H + 2 * rig.MARGIN), "%s: frames are %dx%d" % (name, fw, fh)
    for f in (played[-1],) + ((1,) if any(a == 1 for a, b in rig.PLAIN) else ()):
        plain = clean(read(path % f))
        diff = np.abs(plain[oy:oy + H, ox:ox + W].astype(int) - still_art.astype(int))
        outside = plain[..., 3].astype(int).sum() - plain[oy:oy + H, ox:ox + W, 3].astype(int).sum()
        assert diff.max() <= 4 and outside == 0, "%s frame %d isn't the plain artwork (off by %d, %d outside)" % (
            name, f, diff.max(), outside)
    impact = None
    if hasattr(rig, "LIFT"):
        down = next(k[0] for k in rig.LIFT if k[1] == 0)
        assert down in played, "%s: the impact frame isn't played" % name
        impact = (down - 1) / rig.FPS

    cx, cy = centre[0] + ox, centre[1] + oy
    union = np.zeros((fh, fw), bool)
    for img in images:
        union |= img[..., 3] > 0
    ux0, uy0, ux1, uy1 = box_of(union)
    half_w = int(math.ceil(max(cx - ux0, ux1 - cx)))
    half_h = int(math.ceil(max(cy - uy0, uy1 - cy)))
    bx, by = int(cx - half_w), int(cy - half_h)
    frames = []
    for img in images:
        fx0, fy0, fx1, fy1 = box_of(img[..., 3] > 0)
        frames.append(("%s_%02d" % (key, len(frames)), img[fy0:fy1, fx0:fx1], (fx0 - bx, fy0 - by)))
    order = sorted(range(len(frames)), key=lambda k: -frames[k][1].shape[0])
    placed, x, y, shelf = {}, PAD, PAD, 0
    for k in order:
        h, w = frames[k][1].shape[:2]
        if x + w + PAD > PAGE_W:
            x, y, shelf = PAD, y + shelf + PAD, 0
        placed[k] = (x, y)
        x, shelf = x + w + PAD, max(shelf, h)
    page_h = y + shelf + PAD
    assert page_h <= 4096, "%s: the page is %d px tall: some graphics cards take no more than 4096" % (name, page_h)
    page = np.zeros((page_h, PAGE_W, 4), np.uint8)
    data = {"frames": {}, "animations": {key: []},
            "meta": {"app": "art-source/frozen-snowman.py", "image": key + ".webp", "format": "RGBA8888",
                     "size": {"w": PAGE_W, "h": page_h}, "scale": "1"}}
    for k, (frame, img, (tx, ty)) in enumerate(frames):
        px, py = placed[k]
        h, w = img.shape[:2]
        page[py:py + h, px:px + w] = img
        data["frames"][frame] = {"frame": {"x": px, "y": py, "w": w, "h": h}, "rotated": False, "trimmed": True,
                                 "spriteSourceSize": {"x": tx, "y": ty, "w": w, "h": h},
                                 "sourceSize": {"w": 2 * half_w, "h": 2 * half_h}}
        data["animations"][key].append(frame)
    out = os.path.join(SPRITES, key)
    os.makedirs(out, exist_ok=True)
    write_webp(os.path.join(out, key + ".webp"), page)
    with open(os.path.join(out, key + ".json"), "w", newline="\n") as fh_:
        json.dump(data, fh_, indent=1)
    print("%s: %d frames %s ... %s of %d (%g fps), in a %dx%d box on one %dx%d page: %d KB (%.1f MB on the graphics "
          "card)%s" % (key, len(frames), played[:3], played[-2:], count, rig.FPS / STEP, 2 * half_w, 2 * half_h,
                       PAGE_W, page_h, os.path.getsize(os.path.join(out, key + ".webp")) // 1024,
                       PAGE_W * page_h * 4 / 1e6, ", impact at %.3f s" % impact if impact is not None else ""))
    sheet = {"width": round(2 * half_w / span, 5), "height": round(2 * half_h / span, 5), "frames": len(frames),
             "fps": rig.FPS / STEP}
    if impact is not None:
        sheet["impact"] = round(impact, 4)
    return sheet


sheets = {key: export(name, key) for name, key in SHEETS}


def ts_line(key):
    values = ", ".join("%s: %s" % (k, "%g" % v if isinstance(v, float) else v) for k, v in sheets[key].items())
    return "\t%s: { %s },\n" % (key, values)


with open(TS, "w", encoding="utf-8", newline="\n") as f:
    f.write("// Made by art-source/frozen-snowman.py from the user's frozen_snowman_land and _trigger .blends: don't\n"
            "// edit, rerun it. The ice multiplier symbol (M), the frozen snowman: how big its still's square is drawn\n"
            "// (rows) and its land's and win's frames (their boxes in still squares, centred on its middle; fps; the\n"
            "// land's impact, s).\n"
            "export const FROZEN_SNOWMAN_ART = {\n"
            "\tsize: %s,\n" % round(size, 5) + "".join(ts_line(key) for _, key in SHEETS) + "};\n")
print("->", os.path.relpath(TS, APP))
