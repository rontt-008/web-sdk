"""The free spins symbol (S, the scatter): the user's icy FS badge (a round badge of cracked blue ice with a golden F and
S on it, snow on top, on its upper sides and along its bottom) and its three animations in blender stuff (what they do
and how they are built and tuned: blender stuff/folders/ice_fs_drop/README.md, ice_fs_trigger/, ice_fs_idle/):

  land     ice_fs_drop.blend (top level): it drops in from 19 px above, already falling, thumps down on frame 7 (0.1 s,
           as the letters and premiums do), bounces twice and settles; its F and S hop up off the badge, flash and land
           back, a shine sweeps over them (72 frames at 60 fps, from frame 66 the plain artwork)
  win      ice_fs_trigger.blend (top level): what the scatters play as they trigger the free spins: it charges, pops up
           swelling with a flash, an icy shockwave and light rays, floats pulsing with light, and settles (120 frames at
           60 fps, frames 1 and 116-120 the plain artwork)
  idle     IDLE/ice_fs_idle.blend: nothing moves; a light travels round the ice inside the badge, then a shine sweeps
           down the letters and two twinkles glint on them (120 frames at 30 fps), as the letters' idle does

The land and the win have glows, flashes, shines, rays and a shockwave made in their materials, not moved pieces, so
they are their rendered frames (frames/), played at 30 fps (every STEP-th frame, each fading into the next in the game,
SymbolSheet) and stopped on the first plain frame at the end (the rest is the still), each cut to what shows and
packed on one page, at the art's own px (as the still: no resizing, so they are as sharp as it). The idle is the
letters' glow shader (LetterGlow) with the badge's numbers, the letters' shine and the twinkles, so it costs no frames.

  static/assets/symbols/free-spins.webp            the still: a square round the badge (its middle the middle of what
                                                   is solid, alpha > 128), at the art's own px
  static/assets/symbols/free-spins-glow.png        the idle's masks over that square: red how much the shine lights it
                                                   (the letters' light parts), green the ice's cracks, blue its depth
  static/assets/symbols/free-spins-twinkle.webp    the twinkles' glint
  static/assets/sprites/freeSpinsDrop/...  .webp + .json      the land's frames (TexturePacker hash)
  static/assets/sprites/freeSpinsTrigger/... .webp + .json    the win's frames
  src/game/freeSpinsArt.ts                         how big to draw them, and the idle's numbers and keys

Every frame's box (sourceSize) is centred on the still's middle, so the game draws each centred on the symbol's place.
The still, the frames and the masks are all cleaned the same way as the letters' stills: alpha SPECK or less cleared
(the art's faint haze), OPAQUE or more made solid (its insides are stored a touch see-through, ~250).

The idle, in linear colour like Blender's (c the still's, as the badge and letter materials do it; the light's masks
are 0 under the letters, so it is the same on the whole picture):
  spot  = (1 - smoothstep(0, 1, distance in picture px / radius)) * power
  lit   = c * (1 + (power * whole + spot * spot_k) * depth) + (c * tint + white) * spot * crack * cracks
  out   = mix(lit, 1, exp(-((0.5 u + v - shine) / width)^2) * strength * shine mask)
Its numbers are the idle's rig.py (what built the .blend); the keys (the light's place and power, the shine's place,
the twinkles') are read from the .blend, every frame. It checks the sums against the rendered frames.

Run from apps/cold-snap (~30 s), after rendering the three .blends' frames:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python art-source/free-spins.py
"""
import bpy, os, sys, json, math, importlib.util
import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
BLENDS = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff")
FOLDERS = os.path.join(BLENDS, "folders")
DROP, TRIGGER, IDLE = "ice_fs_drop", "ice_fs_trigger", "ice_fs_idle"
IDLE_BLEND = os.path.join(BLENDS, "IDLE", IDLE + ".blend")
SYMBOLS = os.path.join(APP, "static", "assets", "symbols")
SPRITES = os.path.join(APP, "static", "assets", "sprites")
STILL = os.path.join(SYMBOLS, "free-spins.webp")
MASKS = os.path.join(SYMBOLS, "free-spins-glow.png")
TWINKLE = os.path.join(SYMBOLS, "free-spins-twinkle.webp")
TS = os.path.join(APP, "src", "game", "freeSpinsArt.ts")
SPECK = 8
OPAQUE = 240
QUALITY = 92
MARGIN = 2           # px round what shows, in the still's square
LOOK_ROWS = 0.9      # how big it looks on the board (rows): the mean of its tallest side and the square root of its
                     # area (alpha > 128), as the premiums' measure (0.88 rows) and the letters' (~0.84)
STEP = 2             # every other frame: 30 fps
PAGE_W = 2048
PAD = 2              # px between frames on a page
LUMA = (0.2126, 0.7152, 0.0722)    # Blender's RGB to BW (linear Rec.709)


def rig_of(name):
    """An animation's settings (its folder's scripts/rig.py, what built its .blend)."""
    spec = importlib.util.spec_from_file_location("rig_" + name, os.path.join(FOLDERS, name, "scripts", "rig.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read(path):
    """uint8 straight-alpha RGBA (row 0 = top): as stored (OpenImageIO would premultiply it)."""
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    px = oiio.ImageBuf(path, 0, 0, config).get_pixels(oiio.UINT8)
    assert px.ndim == 3 and px.shape[2] == 4, "%s: not RGBA" % path
    return px


def same(a, b):
    """The same pictures (uint8 straight RGBA): the same alpha, and the same colour where it shows."""
    shows = a[..., 3] > 0
    return np.array_equal(a[..., 3], b[..., 3]) and np.array_equal(a[shows], b[shows])


def clean(img):
    img = img.copy()
    alpha = img[..., 3]
    img[alpha <= SPECK] = 0
    img[..., 3][alpha >= OPAQUE] = 255
    return img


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


def blend_image(name):
    """A packed image of the open .blend, float as stored (row 0 = top)."""
    im = bpy.data.images[name]
    w, h = im.size
    px = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(px)
    return px.reshape(h, w, 4)[::-1].copy()


def to_linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def cut(source, left, top, span):
    """The square of the source (any channels), on a zero canvas where it runs off it."""
    canvas = np.zeros((span, span) + source.shape[2:], source.dtype)
    sx0, sy0 = max(left, 0), max(top, 0)
    sx1, sy1 = min(left + span, source.shape[1]), min(top + span, source.shape[0])
    canvas[sy0 - top : sy1 - top, sx0 - left : sx1 - left] = source[sy0:sy1, sx0:sx1]
    return canvas


def box_of(alpha):
    ys, xs = np.nonzero(alpha)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


# ---------------------------------------------------------------- the artwork and the still
art = read(os.path.join(FOLDERS, DROP, "layers", "symbol.png"))
for name in (DROP, TRIGGER, IDLE):
    assert same(read(os.path.join(FOLDERS, name, "source", "ice_fs.png")), art), "%s: other artwork" % name
H, W = art.shape[:2]
still_art = clean(art)
x0, y0, x1, y1 = box_of(still_art[..., 3] >= 128)
middle = ((x0 + x1) / 2, (y0 + y1) / 2)                       # the middle of what is solid
sx0, sy0, sx1, sy1 = box_of(still_art[..., 3] > 0)
reach = max(middle[0] - sx0, sx1 - middle[0], middle[1] - sy0, sy1 - middle[1])
span = 2 * (math.ceil(reach) + MARGIN)
left, top = int(round(middle[0] - span / 2)), int(round(middle[1] - span / 2))
centre = (left + span / 2, top + span / 2)                     # (whole px: span is even)
solid = still_art[..., 3] > 128
measure = (max(x1 - x0, y1 - y0) + math.sqrt(solid.sum())) / 2
size = LOOK_ROWS * span / measure
os.makedirs(SYMBOLS, exist_ok=True)
write_image(STILL, cut(still_art, left, top, span))
print("still: solid %dx%d px, middle (%.1f, %.1f); square x%d y%d %d px -> %s %d KB; measure %.1f px, drawn %.4f rows" % (
    x1 - x0, y1 - y0, middle[0], middle[1], left, top, span, os.path.basename(STILL), os.path.getsize(STILL) // 1024,
    measure, size))

# ---------------------------------------------------------------- the land and the win: their frames, packed


def frames_of(name):
    """The frames played (every STEP-th from 1, stopped on the first plain one at the end: from there it is the
    still) and how many there are."""
    r = rig_of(name)
    count = r.LENGTH
    path = os.path.join(FOLDERS, name, "frames", name + "_%04d.png")
    assert os.path.exists(path % count) and not os.path.exists(path % (count + 1)), "%s: expected %d frames" % (
        name, count)
    rest = min(a for a, b in r.PLAIN if b == count)            # the plain frames at the end
    played = list(range(1, rest, STEP))
    played.append(min(played[-1] + STEP, count))
    return path, played, count, r


def pack(name, images, art_at):
    """The frames (uint8 RGBA, all the same size, the artwork's top left at art_at in them), each cut to what shows
    and packed on one page: sprites/<name>/<name>.webp + .json. Every frame's box is centred on the still's middle
    and reaches round what shows of all of them. Returns the box's size (px)."""
    cx, cy = centre[0] + art_at[0], centre[1] + art_at[1]
    union = np.zeros(images[0].shape[:2], bool)
    for img in images:
        union |= img[..., 3] > 0
    ux0, uy0, ux1, uy1 = box_of(union)
    half_w = int(math.ceil(max(cx - ux0, ux1 - cx)))
    half_h = int(math.ceil(max(cy - uy0, uy1 - cy)))
    bx, by = int(cx - half_w), int(cy - half_h)                # the box's top left, in the frame
    frames = []
    for img in images:
        fx0, fy0, fx1, fy1 = box_of(img[..., 3] > 0)
        frames.append(("%s_%02d" % (name, len(frames)), img[fy0:fy1, fx0:fx1], (fx0 - bx, fy0 - by)))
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
    data = {"frames": {}, "animations": {name: []},
            "meta": {"app": "art-source/free-spins.py", "image": name + ".webp", "format": "RGBA8888",
                     "size": {"w": PAGE_W, "h": page_h}, "scale": "1"}}
    for k, (frame, img, (tx, ty)) in enumerate(frames):
        px, py = placed[k]
        h, w = img.shape[:2]
        page[py:py + h, px:px + w] = img
        data["frames"][frame] = {"frame": {"x": px, "y": py, "w": w, "h": h}, "rotated": False, "trimmed": True,
                                 "spriteSourceSize": {"x": tx, "y": ty, "w": w, "h": h},
                                 "sourceSize": {"w": 2 * half_w, "h": 2 * half_h}}
        data["animations"][name].append(frame)
    out = os.path.join(SPRITES, name)
    os.makedirs(out, exist_ok=True)
    write_image(os.path.join(out, name + ".webp"), page)
    with open(os.path.join(out, name + ".json"), "w", newline="\n") as fh:
        json.dump(data, fh, indent=1)
    print("%s: %d frames in a %dx%d box, cut to what shows, on one %dx%d page: %d KB (%.1f MB on the graphics card)" % (
        name, len(frames), 2 * half_w, 2 * half_h, PAGE_W, page_h,
        os.path.getsize(os.path.join(out, name + ".webp")) // 1024, PAGE_W * page_h * 4 / 1e6))
    return 2 * half_w, 2 * half_h


sheets = {}
for name, key, art_at in ((DROP, "freeSpinsDrop", None), (TRIGGER, "freeSpinsTrigger", None)):
    path, played, count, r = frames_of(name)
    images = [clean(read(path % f)) for f in played]
    fh, fw = images[0].shape[:2]
    # where the artwork is in the frames: the drop's have room on top, the trigger's all round
    ox, oy = (fw - W) // 2, fh - H - getattr(r, "MARGIN", 0)
    for f in (played[-1],) + ((1,) if any(a == 1 for a, b in r.PLAIN) else ()):
        plain = clean(read(path % f))
        diff = np.abs(plain[oy:oy + H, ox:ox + W].astype(int) - still_art.astype(int))
        outside = plain[..., 3].astype(int).sum() - plain[oy:oy + H, ox:ox + W, 3].astype(int).sum()
        # (8-bit renders: a few of 255 off, at most)
        assert diff.max() <= 4 and outside == 0, "%s frame %d isn't the plain artwork (off by %d, %d outside)" % (
            name, f, diff.max(), outside)
    impact = None
    if name == DROP:                                           # where it first comes down: a frame played
        down = next(k[0] for k in r.LIFT if k[1] == 0)
        assert down in played, "the drop's impact frame isn't played"
        impact = (down - 1) / r.FPS
    w_px, h_px = pack(key, images, (ox, oy))
    sheets[key] = {"width": w_px / span, "height": h_px / span, "frames": len(played),
                   "fps": r.FPS / STEP, "impact": impact}
    print("  frames %s ... %s of %d (%g fps), the artwork at (%d, %d) in them%s" % (
        played[:4], played[-3:], count, r.FPS / STEP, ox, oy,
        ", impact at %.3f s" % impact if impact is not None else ""))

# ---------------------------------------------------------------- the idle: its masks, numbers and keys
rig = rig_of(IDLE)
bpy.ops.wm.open_mainfile(filepath=IDLE_BLEND)
sc = bpy.context.scene
fps = sc.render.fps / sc.render.fps_base
assert fps == rig.FPS and (sc.frame_start, sc.frame_end) == (1, rig.LENGTH)
assert same(np.clip(np.round(blend_image("symbol.png") * 255), 0, 255).astype(np.uint8), art), \
    "the idle's artwork isn't the drop's"
glow_masks = blend_image("glow.png")
assert bpy.data.images["glow.png"].colorspace_settings.name == "Non-Color"
assert np.allclose(glow_masks, read(os.path.join(FOLDERS, DROP, "layers", "glow.png")) / 255, atol=1e-6)

# the shine's mask: how much it lights each pixel, as the letter materials do it (their light parts: lit, by their
# own colour, through how much of them shows: the S in front of the F)
shine_mask = np.zeros((H, W), np.float32)
for name in ("letter_F", "letter_S"):
    layer = blend_image(name + ".png")
    assert bpy.data.images[name + ".png"].colorspace_settings.name == "sRGB"
    lum = (to_linear(layer[..., :3]) * LUMA).sum(axis=2)
    lit = np.clip((lum - 0.18) * 4, 0, 1)
    shine_mask = shine_mask * (1 - layer[..., 3]) + lit * layer[..., 3]
masks = np.dstack([shine_mask, glow_masks[..., 1], glow_masks[..., 2]])
write_image(MASKS, cut(np.clip(np.round(masks * 255), 0, 255).astype(np.uint8), left, top, span), webp=False)
print("idle masks -> %s %d KB" % (os.path.basename(MASKS), os.path.getsize(MASKS) // 1024))

g = rig.GLOW
numbers = {"radius": float(g["radius"]), "whole": float(g["whole"]), "spot": float(g["body"]),
           "crack": float(g["cracks"]), "tint": round(1 - g["crack_white"], 4), "white": float(g["crack_white"])}
shine = {"strength": float(rig.SHINE_STRENGTH), "width": round(rig.SHINE_WIDTH / span, 5)}
badge_nt = bpy.data.materials["badge"].node_tree
letter_nts = [bpy.data.materials[n].node_tree for n in ("letter_F", "letter_S")]
twinkles = sorted((o for o in bpy.data.objects if o.name.startswith("fx_glint")), key=lambda o: o.name)
assert len(twinkles) == len(rig.TWINKLES)
assert not [o for o in bpy.data.objects if o.name.startswith("fx_") and o not in twinkles], "sparkles other than glints"
glint = blend_image(next(n.image.name for n in twinkles[0].active_material.node_tree.nodes if n.type == "TEX_IMAGE"))
write_image(TWINKLE, np.clip(np.round(glint * 255), 0, 255).astype(np.uint8))
keys, twinkle_keys = [], [[] for _ in twinkles]
uv = lambda x, y: ((x - left) / span, (y - top) / span)
for f in range(1, rig.LENGTH + 1):
    sc.frame_set(f)
    gx, gy, power = (badge_nt.nodes[n].outputs[0].default_value for n in ("glow_x", "glow_y", "glow_power"))
    final = badge_nt.nodes["Final"].outputs[0].default_value
    shines = {round(nt.nodes["Shine"].outputs[0].default_value, 4) for nt in letter_nts}
    assert len(shines) == 1, "frame %d: the letters' shines differ" % f
    pos = shines.pop()
    # (the shine's place along 0.5 u + v of the still's square; off the picture on its plain frames)
    shine_at = (pos - 0.5 * left - top) / span if final < 0.5 and pos > -500 else -10
    u, v = uv(gx * W, (1 - gy) * H)
    keys.append([round(u, 5), round(v, 5), round(power if final < 0.5 else 0.0, 4), round(shine_at, 5)])
    for k, o in enumerate(twinkles):
        m = o.matrix_world
        x_axis = m.col[0].xyz                                  # the card's own x, 1 unit = 100 px across
        alpha = o.color[3]
        cx_, cy_ = uv(m.translation.x * 100, H - m.translation.z * 100)
        # (its turn on the screen, clockwise, y down)
        twinkle_keys[k].append([round(cx_, 5), round(cy_, 5), round(x_axis.length * 100 / span, 5),
                                round(math.atan2(-x_axis.z, x_axis.x), 4), round(alpha, 4)])
twinkle_runs = []
for k, ks in enumerate(twinkle_keys):
    on = [i for i, t in enumerate(ks) if t[4] > 0 and t[2] > 1e-4]
    assert on == list(range(on[0], on[-1] + 1)), "twinkle %d isn't one run" % k
    twinkle_runs.append({"from": on[0], "keys": ks[on[0]:on[-1] + 1]})
lit_frames = [i + 1 for i, k in enumerate(keys) if k[2] > 0]
# (where the shine is over the letters: along 0.5 u + v of the still's square, px of its mask)
ys_, xs_ = np.nonzero(cut(masks[..., 0], left, top, span) > 0)
along = (0.5 * (xs_ + 0.5) + (ys_ + 0.5)) / span
shine_frames = [i + 1 for i, k in enumerate(keys) if along.min() - 2 * shine["width"] < k[3] < along.max() + 2 * shine["width"]]
print("idle: %d frames at %g fps, light frames %d-%d, shine frames %d-%d, %d twinkles (frames %s)" % (
    len(keys), fps, lit_frames[0], lit_frames[-1], shine_frames[0], shine_frames[-1], len(twinkle_runs),
    ", ".join("%d-%d" % (t["from"] + 1, t["from"] + len(t["keys"])) for t in twinkle_runs)))

# the sums against the rendered frames (away from the twinkles, which the game draws as sprites)
still_sq = cut(still_art, left, top, span).astype(np.float32) / 255
masks_sq = cut(np.clip(np.round(masks * 255), 0, 255).astype(np.uint8), left, top, span).astype(np.float32) / 255
vv, uu = (np.mgrid[0:span, 0:span] + 0.5) / span
worst = (0, 0, 0)
for f in range(1, rig.LENGTH + 1):
    u, v, power, shine_at = keys[f - 1]
    c = to_linear(still_sq[..., :3])
    d = np.hypot(uu - u, vv - v) * span / numbers["radius"]
    t = np.clip(d, 0, 1)
    spot = (1 - t * t * (3 - 2 * t)) * power
    lit = c * (1 + ((power * numbers["whole"] + spot * numbers["spot"]) * masks_sq[..., 2])[..., None]) + \
        (c * numbers["tint"] + numbers["white"]) * (spot * numbers["crack"] * masks_sq[..., 1])[..., None]
    band = np.exp(-(((0.5 * uu + vv) - shine_at) / shine["width"]) ** 2) * shine["strength"] * masks_sq[..., 0]
    lit = lit + (1 - lit) * band[..., None]
    out = to_srgb(lit)
    frame = cut(clean(read(os.path.join(FOLDERS, IDLE, "frames", IDLE + "_%04d.png" % f))), left, top,
                span).astype(np.float32) / 255
    near = np.zeros((span, span), bool)
    for t_ in twinkle_runs:
        i = f - 1 - t_["from"]
        if 0 <= i < len(t_["keys"]):
            tu, tv, ts = t_["keys"][i][:3]
            near |= (np.abs(uu - tu) < ts * 0.75) & (np.abs(vv - tv) < ts * 0.75)
    solid_ = (still_sq[..., 3] >= 1) & (frame[..., 3] >= 1) & ~near
    diff = np.abs(out - frame[..., :3])[solid_]
    if diff.max() > worst[0]:
        worst = (diff.max(), f, float(np.percentile(diff, 99.9)))
print("idle sums vs the renders: worst %.1f/255 (frame %d), 99.9%% of the pixels within %.1f/255" % (
    worst[0] * 255, worst[1], worst[2] * 255))
assert worst[2] * 255 <= 4, "the idle's sums don't match the renders"

# ---------------------------------------------------------------- what the game draws
fmt = lambda x: ("%.5f" % x).rstrip("0").rstrip(".")
with open(TS, "w", newline="\n") as fh:
    fh.write("// Made by art-source/free-spins.py from the user's ice_fs_drop, ice_fs_trigger and IDLE/ice_fs_idle\n")
    fh.write("// .blends: don't edit, rerun it. The free spins symbol (S): how big its still's square is drawn (rows),\n")
    fh.write("// its land's and win's frames (their boxes in still squares, centred on its middle; fps; the land's\n")
    fh.write("// impact, s) and its idle (LetterGlow: the badge material's numbers and, every frame, the light's\n")
    fh.write("// place (u right, v down, in the still's square), power and the shine's place along 0.5 u + v; each\n")
    fh.write("// twinkle's frames from `from`: [u, v, size, turn (rad, clockwise), alpha]).\n")
    fh.write("export const FREE_SPINS_ART = {\n")
    fh.write("\tsize: %s,\n" % fmt(size))
    for key, s in sheets.items():
        fh.write("\t%s: { width: %s, height: %s, frames: %d, fps: %s%s },\n" % (
            key, fmt(s["width"]), fmt(s["height"]), s["frames"], fmt(s["fps"]),
            ", impact: %s" % fmt(s["impact"]) if s["impact"] is not None else ""))
    fh.write("\tglow: {\n\t\tfps: %s,\n" % fmt(fps))
    for k, v in numbers.items():
        fh.write("\t\t%s: %s,\n" % (k, fmt(v)))
    fh.write("\t\tspan: %d,\n" % span)
    fh.write("\t\tshine: { strength: %s, width: %s },\n" % (fmt(shine["strength"]), fmt(shine["width"])))
    fh.write("\t\tkeys: [\n%s\n\t\t],\n" % "\n".join("\t\t\t[%s]," % ", ".join(fmt(x) for x in k) for k in keys))
    fh.write("\t\ttwinkles: [\n")
    for t in twinkle_runs:
        fh.write("\t\t\t{\n\t\t\t\tfrom: %d,\n\t\t\t\tkeys: [\n%s\n\t\t\t\t],\n\t\t\t},\n" % (t["from"], "\n".join(
            "\t\t\t\t\t[%s]," % ", ".join(fmt(x) for x in k) for k in t["keys"])))
    fh.write("\t\t],\n\t},\n} as const;\n")
print("->", os.path.relpath(TS, APP), os.path.getsize(TS) // 1024, "KB")
