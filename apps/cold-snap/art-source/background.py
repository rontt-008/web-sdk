"""The background: the user's snowy mountains with northern lights moving in the sky (2026-12-08: "make this the
background", blender stuff/IDLE/northern_lights_idle.blend; its scripts and layers in folders/northern_lights_idle).
The .blend is one picture card whose material adds the aurora layer and twinkling stars to the open sky, moved by
motion baked into two small images (one row per frame of its 12 s loop); NorthernLights.svelte does the same in a
WebGL shader (src/game/northernLights.ts), over the sky (AREA) only. This writes what it reads:

  static/assets/background.webp      the picture (source/mountains.webp, copied as it is; also the start screen's)
  static/assets/aurora-light.webp    the aurora layer (layers/aurora_light.exr: the light it adds to the sky, linear,
                                     - where it darkens it), its top LIGHT_ROWS rows, each channel as
                                     0.5 + 0.5 * sign(v) * sqrt(|v| / LIGHT_MAX) (finer near 0, where the dark sky needs
                                     it), lossless
  static/assets/aurora-sky.webp      AREA: red = how much is open sky (layers/sky_mask.png), green = a star's
                                     brightness, blue = when it twinkles (layers/stars.png), as they are, lossless
  static/assets/aurora-motion.webp   the motion (layers/aurora_motion.exr), one row per frame from the top (frame 1
                                     first), one column per SPARSE px of the bake's strip (it changes smoothly over
                                     hundreds of px: read back in between, it is within 0.03 px): column k is the strip
                                     at k * SPARSE + (SPARSE - 1) / 2. Its top half: red = how far the aurora is moved
                                     down, green = its columns' tops right, blue = their feet right, each
                                     0.5 + 0.5 * v / its range; its bottom half: red = the waxing and waning,
                                     0.5 + 0.5 * (v - 1) / its range
  static/assets/aurora-rays.webp     red = the rays (layers/aurora_rays.exr), 0.5 + 0.5 * (v - 1) / its range; one row
                                     per frame (frame 1 first), one column per px of the strip (they are fine)

The data pictures have no alpha (the browser would premultiply it into the rest). Prints the numbers
src/game/northernLights.ts needs; check them there when the .blend's layers are made again.

Run with Blender's Python (numpy + OpenImageIO), from apps/cold-snap:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/background.py
"""
import json, os, shutil
import numpy as np
import OpenImageIO as oiio

SRC = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff", "folders", "northern_lights_idle")
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(APP, "static", "assets")

# the motion moves the aurora at most ~14 px down/up and ~27 px sideways: rows of the aurora layer kept below the
# sky's lowest px (and one more for the shader's linear reading); and rows of AREA below the sky (all picture: its
# bottom edge meets the still picture unchanged)
LIGHT_MARGIN = 24
AREA_MARGIN = 4
LIGHT_MAX = 1.0
# the motion's ranges (px), the rays' and the waxing and waning's (either side of 1); px of the strip a column of
# aurora-motion.webp stands for
DOWN, TOP, LOW = 16.0, 28.0, 20.0
RAYS, PATCHES = 0.6, 0.35
SPARSE = 4


def read(path, fmt=oiio.FLOAT):
    inp = oiio.ImageInput.open(path)
    assert inp, oiio.geterror()
    a = np.asarray(inp.read_image(format=fmt))
    inp.close()
    return a


def write(name, a):
    """RGB bytes as lossless WebP; checked by reading it back."""
    path = os.path.join(OUT, name)
    a = np.ascontiguousarray(a, np.uint8)
    spec = oiio.ImageSpec(a.shape[1], a.shape[0], 3, oiio.UINT8)
    spec.attribute("compression", "lossless")
    out = oiio.ImageOutput.create(path)
    out.open(path, spec)
    out.write_image(a)
    out.close()
    assert (read(path, oiio.UINT8)[..., :3] == a).all(), name + " doesn't read back exactly"
    return path


def byte(v):
    """0 .. 1 -> a byte, rounded; out of range is an error (the ranges above are too small)."""
    assert v.min() >= 0 and v.max() <= 1, (v.min(), v.max())
    return np.round(v * 255)


layout = json.load(open(os.path.join(SRC, "layers", "layout.json")))
W, H = layout["size"]

shutil.copyfile(os.path.join(SRC, "source", "mountains.webp"), os.path.join(OUT, "background.webp"))

sky = read(os.path.join(SRC, "layers", "sky_mask.png"), oiio.UINT8)
stars = read(os.path.join(SRC, "layers", "stars.png"), oiio.UINT8)
assert (sky[..., 0] == sky[..., 1]).all() and (sky[..., 0] == sky[..., 2]).all(), "the sky mask isn't grey"
assert stars[..., 2].max() == 0, "stars.png has blue"
rows = np.nonzero(sky[..., 0].max(axis=1))[0]
area = rows.max() + 1 + AREA_MARGIN
assert not stars[area:, :, 0].any(), "stars below the sky"
write("aurora-sky.webp", np.dstack([sky[:area, :, 0], stars[:area, :, 0], stars[:area, :, 1]]))

light = read(os.path.join(SRC, "layers", "aurora_light.exr"))[..., :3]
assert light.shape[:2] == (H, W)
light_rows = rows.max() + 1 + LIGHT_MARGIN
lit = light[:light_rows]
assert np.abs(lit).max() <= LIGHT_MAX, np.abs(lit).max()
write("aurora-light.webp", byte(0.5 + 0.5 * np.sign(lit) * np.sqrt(np.abs(lit) / LIGHT_MAX)))

# (the .exr's rows run from the last frame at the top: the bake writes frame 1 at v = 0, Blender's bottom)
motion = read(os.path.join(SRC, "layers", "aurora_motion.exr"))[::-1]
rays = read(os.path.join(SRC, "layers", "aurora_rays.exr"))[::-1]
frames, strip = motion.shape[:2]
assert SPARSE == 4 and strip % SPARSE == 0
# (the strip at k * 4 + 1.5: halfway between its columns 4k + 1 and 4k + 2, as the shader's linear reading would be)
sparse = 0.5 * (motion[:, 1::SPARSE] + motion[:, 2::SPARSE])
zeros = np.zeros(sparse.shape[:2])
moves = np.dstack([byte(0.5 + 0.5 * sparse[..., k] / r) for k, r in enumerate((DOWN, TOP, LOW))])
patches = np.dstack([byte(0.5 + 0.5 * (sparse[..., 3] - 1) / PATCHES), zeros, zeros])
write("aurora-motion.webp", np.concatenate([moves, patches]))
write("aurora-rays.webp", np.dstack([byte(0.5 + 0.5 * (rays[..., 0] - 1) / RAYS), np.zeros((frames, strip, 2))]))

print("PICTURE", W, H, "AREA rows", area, "LIGHT rows", light_rows, "STRIP", strip, "x", frames, "frames, SPARSE",
      SPARSE)
for name in ("background.webp", "aurora-light.webp", "aurora-sky.webp", "aurora-motion.webp", "aurora-rays.webp"):
    print("  %-20s %4d KB" % (name, os.path.getsize(os.path.join(OUT, name)) // 1024))
