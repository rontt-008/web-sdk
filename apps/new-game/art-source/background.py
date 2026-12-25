"""Mushroom Maniacs' background: the user's autumn forest, IDLE/autumn_forest_idle.blend in 'blender stuff' (its
scripts, layers and frames in folders/autumn_forest_idle; the user, 2026-12-15: "add IDLE\\autumn_forest_idle.blend as
the game background"). The game draws its loop live (src/game/autumnForest.ts, AutumnForest.svelte), as the .blend's
material does, from the same layers and settings. This writes what that needs:

  static/assets/background.webp       the picture without its branches (source/forest_bare.webp, copied as it is):
                                      the shader's base, and what shows outside AREA
  static/assets/forest-branches.webp  the 14 branches (layers/branch_<n>.png), packed: their colours on top (as they
                                      are, also where they are clear: they run on past the edges), their alpha below
                                      (in red), lossless
  static/assets/forest-hide.webp      AREA: what hides the branches' cut ends (layers/occluders_1/2.png, trunks and
                                      rocks), one per channel: the first three on top, the next three below, lossless
  src/game/autumnForestRig.ts         the branches (layers/layout.json: where each is held and sways, its place in
                                      forest-branches.webp, the box it can reach), the wind's and the rays' waves
                                      (scripts/bake_motion.py's, with its random numbers drawn the same way, checked
                                      against layers/wind.exr and rays.exr), the rays' average, and rig.py's settings

Run with Blender's Python (numpy + OpenImageIO), from apps/new-game:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/background.py
"""
import json, math, os, shutil, sys
import numpy as np
import OpenImageIO as oiio

SRC = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff", "folders", "autumn_forest_idle")
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(APP, "static", "assets")
RIG_TS = os.path.join(APP, "src", "game", "autumnForestRig.ts")

sys.path.insert(0, os.path.join(SRC, "scripts"))
import rig  # noqa: E402  (no Blender in it: settings only)

# px a branch can move past its box: its bend (the far end moves sway px, nearer parts less) and its leaves' drift;
# with a margin, and one more for the linear reading
FLUTTER = math.hypot(*rig.BRANCH_FLUTTER)
MARGIN = 3


def read(path, fmt=oiio.UINT8):
    """As stored: colours not multiplied by alpha (Blender reads the layers Channel Packed)."""
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    inp = oiio.ImageInput.open(path, config)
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
    assert (read(path)[..., :3] == a).all(), name + " doesn't read back exactly"
    return path


layout = json.load(open(os.path.join(SRC, "layers", "layout.json")))
W, H = layout["size"]
branches = layout["branches"]

# ---------------------------------------------------------------- the box each branch can reach, and AREA
for b in branches:
    x0, y0, w, h = b["box"]
    ax, ay = b["at"]
    far = max(math.hypot(x - ax, y - ay) for x in (x0, x0 + w) for y in (y0, y0 + h))
    angle = b["sway"] / b["length"]                   # the most it turns (radians), |gust| and s being at most 1
    move = (far + FLUTTER) / (1 - angle) * angle + FLUTTER + MARGIN
    b["reachBox"] = [math.floor(x0 - move), math.floor(y0 - move), math.ceil(x0 + w + move), math.ceil(y0 + h + move)]
# all of it from the top, down to the lowest a branch reaches or the rays' end, whichever is lower
area_rows = min(H, max(max(b["reachBox"][3] for b in branches), rig.RAY_FADE[1]) + 2)

# ---------------------------------------------------------------- the picture, the branches, what hides them
shutil.copyfile(os.path.join(SRC, "source", rig.SOURCE), os.path.join(OUT, "background.webp"))
picture = read(os.path.join(SRC, "source", rig.SOURCE))
assert picture.shape[:2] == (H, W)

# shelf-packed, tallest first: a branch's colour at (x, y) of its place, its alpha the same rows down
ATLAS_W = 1024
layers = [read(os.path.join(SRC, "layers", b["file"])) for b in branches]
order = sorted(range(len(branches)), key=lambda i: -layers[i].shape[0])
x = y = shelf = 0
for i in order:
    h, w = layers[i].shape[:2]
    assert (layers[i][..., 3][[0, -1]] == 0).all() and (layers[i][..., 3][:, [0, -1]] == 0).all(), \
        branches[i]["name"] + ": not clear all round its edge (the shader's Clip relies on it)"
    if x + w > ATLAS_W:
        x, y, shelf = 0, y + shelf, 0
    branches[i]["place"] = [x, y]
    x, shelf = x + w, max(shelf, h)
atlas_rows = y + shelf
atlas = np.zeros((2 * atlas_rows, ATLAS_W, 3), np.uint8)
for b, layer in zip(branches, layers):
    px, py = b["place"]
    h, w = layer.shape[:2]
    atlas[py:py + h, px:px + w] = layer[..., :3]
    atlas[atlas_rows + py:atlas_rows + py + h, px:px + w, 0] = layer[..., 3]
write("forest-branches.webp", atlas)

hides = np.concatenate([read(os.path.join(SRC, "layers", "occluders_%d.png" % k)) for k in (1, 2)], axis=2)
n_hides = len(layout["occluders"])
assert not hides[..., n_hides:].any(), "more hiders than layout.json names"
assert n_hides <= 6, "forest-hide.webp holds six"
# (only AREA's rows: below it no branch reaches)
hide =np.zeros((2 * area_rows, W, 3), np.uint8)
hide[:area_rows] = hides[:area_rows, :, 0:3]
hide[area_rows:] = hides[:area_rows, :, 3:6]
write("forest-hide.webp", hide)

# ---------------------------------------------------------------- the waves, as bake_motion.py draws them
C = np.arange(rig.STRIP_W)[None, :] + 0.0
T = np.arange(rig.LOOP)[:, None] + 0.0


def waves(rng, kxs, kt_of, n_per, amp_of):
    """bake_motion.waves, keeping each wave (kx, kt, amplitude, phase) and what the sum was divided by."""
    out = np.zeros((rig.LOOP, rig.STRIP_W))
    kept = []
    for kx in kxs:
        for _ in range(n_per):
            kt = kt_of(kx)
            amp = amp_of(kx)
            phase = rng.uniform(0, 2 * math.pi)
            out += amp * np.cos(2 * math.pi * (kx * C / rig.STRIP_W - kt * T / rig.LOOP) + phase)
            kept.append([int(kx), int(kt), float(amp), float(phase)])
    norm = float(np.abs(out).max())
    return out / norm, {"norm": norm, "waves": kept}


rng = np.random.default_rng(rig.WIND_SEED)
gust_kt = lambda kx: int(rng.integers(rig.GUST_TURNS[0], rig.GUST_TURNS[1] + 1))
sway, sway_w = waves(rng, range(rig.GUST_WAVES[0], rig.GUST_WAVES[1] + 1), gust_kt, 2, lambda kx: 1.0 / kx)
updown, _ = waves(rng, range(rig.GUST_WAVES[0], rig.GUST_WAVES[1] + 1), gust_kt, 2, lambda kx: 1.0 / kx)
flut_kt = lambda kx: int(rng.integers(rig.FLUTTER_TURNS[0], rig.FLUTTER_TURNS[1] + 1)) * int(rng.choice([-1, 1]))
kxs = rng.integers(rig.FLUTTER_WAVES[0], rig.FLUTTER_WAVES[1] + 1, 24)
flut_x, flut_x_w = waves(rng, kxs, flut_kt, 1, lambda kx: 1.0)
flut_y, flut_y_w = waves(rng, rng.integers(rig.FLUTTER_WAVES[0], rig.FLUTTER_WAVES[1] + 1, 24), flut_kt, 1,
                         lambda kx: 1.0)

rng = np.random.default_rng(rig.RAY_SEED)
v0, v1, soft = rig.RAY_BAND
drift_phase = float(rng.uniform(0, 2 * math.pi))
drift = rig.RAY_DRIFT[0] * np.sin(2 * math.pi * T / rig.LOOP + drift_phase)
centres = np.linspace(v0, v1, rig.RAY_SHAFTS + 2)[1:-1] + rng.uniform(-15, 15, rig.RAY_SHAFTS)
shafts = np.zeros((rig.LOOP, rig.STRIP_W))
shaft_list = []
for c in centres:
    w = float(rng.uniform(*rig.RAY_WIDTH))
    k = int(rng.integers(1, 4))
    pa = float(rng.uniform(0, 2 * math.pi))
    a = 0.5 + 0.5 * np.cos(2 * math.pi * k * T / rig.LOOP + pa)
    a = a * a * (3 - 2 * a)
    kd = int(rng.integers(1, 3))
    pd = float(rng.uniform(0, 2 * math.pi))
    d = rig.RAY_DRIFT[1] * np.sin(2 * math.pi * kd * T / rig.LOOP + pd)
    shafts += a * np.exp(-((C - c - drift - d) / w) ** 2)
    shaft_list.append([float(c), w, k, pa, kd, pd])
shafts_norm = float(shafts.max())
shafts /= shafts_norm
mean = shafts.mean(0)
patch_kt = lambda kx: max(1, round(kx * rig.RAY_PATCH_SPEED * rig.LOOP / rig.STRIP_W))
patch_w, patch_waves = waves(rng, range(4, 11), patch_kt, 2, lambda kx: 1.0 / kx ** 0.5)
patches = 1 + rig.RAY_PATCHES * patch_w

# checked against the .blend's own bakes (row 0 = frame 1 at the bottom, as Blender reads them)
wind_exr = read(os.path.join(SRC, "layers", "wind.exr"), oiio.FLOAT)[::-1]
rays_exr = read(os.path.join(SRC, "layers", "rays.exr"), oiio.FLOAT)[::-1]
for name, mine, theirs in (("gust", sway, wind_exr[..., 0]), ("up/down", updown, wind_exr[..., 1]),
                           ("flutter x", flut_x, wind_exr[..., 2]), ("flutter y", flut_y, wind_exr[..., 3]),
                           ("shafts", shafts, rays_exr[..., 0]), ("patches", patches, rays_exr[..., 1]),
                           ("mean", np.broadcast_to(mean, shafts.shape), rays_exr[..., 2])):
    err = float(np.abs(mine - theirs).max())
    assert err < 1e-5, "%s differs from the bake by %g" % (name, err)
    print("  %-10s matches the bake within %.1e" % (name, err))

# the rays' average is only needed where their band is (v from v0 - soft to v1 + soft, and the next column)
mean_from = int(math.floor(v0 - soft)) - 1
mean_to = int(math.ceil(v1 + soft)) + 2

# ---------------------------------------------------------------- the rig for the shader
def num(v):
    return float("%.9g" % v)


rig_data = {
    "picture": {"width": W, "height": H},
    "area": {"x": 0, "y": 0, "width": W, "height": area_rows},
    "atlas": {"width": ATLAS_W, "rows": atlas_rows},
    "fps": rig.FPS,
    "frames": rig.LOOP,
    "strip": rig.STRIP_W,
    "branches": [
        {
            "name": b["name"],
            "at": [num(v) for v in b["at"]],
            "box": b["box"],
            "place": b["place"],
            "length": num(b["length"]),
            "reach": num(b["reach"]),
            "sway": num(b["sway"]),
            "held": [[side, num(v)] for side, v in b["held"]],
            "behind": b["behind"],
            "reachBox": b["reachBox"],
        }
        for b in branches
    ],
    "wind": {
        "lag": rig.BRANCH_LAG,
        "flutter": list(rig.BRANCH_FLUTTER),
        "gust": sway_w,
        "flutterX": flut_x_w,
        "flutterY": flut_y_w,
    },
    "rays": {
        "angle": rig.RAY_ANGLE,
        "band": list(rig.RAY_BAND),
        "fade": list(rig.RAY_FADE),
        "gain": rig.RAY_GAIN,
        "colour": list(rig.RAY_COLOUR),
        "drift": [rig.RAY_DRIFT[0], drift_phase, rig.RAY_DRIFT[1]],
        "shafts": {"norm": shafts_norm, "list": shaft_list},
        "patches": {"gain": rig.RAY_PATCHES, **patch_waves},
        "mean": {"from": mean_from, "values": [num(v) for v in mean[mean_from:mean_to]]},
    },
}
with open(RIG_TS, "w", encoding="utf-8", newline="\n") as f:
    f.write("// Made by art-source/background.py from the user's IDLE/autumn_forest_idle.blend (its folder's layers/layout.json,\n"
            "// scripts/rig.py and bake_motion.py's waves): don't edit, run it again. See autumnForest.ts.\n\n"
            "export const RIG = %s as const;\n" % json.dumps(rig_data, indent="\t"))

print("PICTURE", W, H, "AREA rows", area_rows, "ATLAS", ATLAS_W, "x", atlas_rows, "(x2)")
for name in ("background.webp", "forest-branches.webp", "forest-hide.webp"):
    print("  %-22s %4d KB" % (name, os.path.getsize(os.path.join(OUT, name)) // 1024))
