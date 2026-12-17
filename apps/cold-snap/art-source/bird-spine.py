"""The bird that flies in and lands on the snow left of the board as a bonus starts (Bird.svelte): the user's great tit,
bird_land.blend (2026-12-07), which puts IDLE/bird_idle.blend's standing bird and folders/bird_fly's flying bird into one
skeleton, already exported to Spine 4.2 by its own scripts (blender stuff/folders/bird_land/scripts/verify_spine.py ->
folders/bird_land/spine; what it does: that folder's README), copied into the game with its atlas made smaller:

  static/assets/spines/bird/bird.json    the skeleton as exported: `fly` (3 s loop, the flying bird hovering up and to
                                         the left of the origin), `land` (2.47 s: it comes down, folds up and turns into
                                         the standing bird, ending on idle's first frame), `idle` (6 s loop); the origin
                                         is on the ground between the standing bird's feet, and they chain with no mixing.
                                         Plus its eyelids and `blink` (added here, below).
  static/assets/spines/bird/bird.atlas   the atlas: its regions at SCALE, mipmapped (it never hands over to a still)
  static/assets/spines/bird/bird.webp    its page

The export's page is 2048 x 2048 at the art's full size (the standing bird is about 1160 x 1050), but the game draws it
about a tenth of that, so each region is cut out of the page, shrunk to SCALE (premultiplied, spine_common.shrink) and
packed again (spine_common.write_atlas). The regions are untrimmed and unrotated and the meshes' uvs are fractions of
their region, so the skeleton is unchanged.

Its blink (the user, 2026-12-07: "while the idle animation can u make him blink"; played now and then over the idle on
track 1 by BirdSpine): the standing bird's eye is painted on its body (a black oval with a white highlight, sitting
where the cheek's white meets the dark cap, which comes down behind its right side), so two lids are painted here from
the body's own picture: half shut (the top of the eye covered, its highlight gone) and shut (all of it covered, with a
dark line curving down where it closes). What covers the eye is the face as it would be without it: the cap's edge
going on behind it as a smooth dip from where it meets the eye's upper left to where it leaves on its right (level at
both ends, as it is outside), its navy above and the cheek's white below, each carried in from just outside the eye.
Each lid is a mesh made of the body mesh's own triangles round the eye (the same points, weights and triangles), its
picture cut to just those, so it bends exactly as the eye does whatever the head does. They are in a slot of their
own (stand_eyelid) over the body and under the wing, empty but in `blink`: half shut, shut, half shut, open.

Rerun after the bird is exported again (from apps/cold-snap, ~5 s):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python art-source/bird-spine.py
"""
import os, sys, json
import numpy as np
import OpenImageIO as oiio

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spine_common
from spine_common import shrink, write_atlas

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff", "folders", "bird_land", "spine")
SRC_NAME = "bird_land"
OUT = os.path.join(APP, "static", "assets", "spines", "bird")
NAME = "bird"
ANIMATIONS = ("fly", "land", "idle")  # (as exported; `blink` is added here)
SCALE = 0.35
# px between the pictures: room for the smaller mip levels it is drawn with
spine_common.PAD = 8


def parse_atlas(path):
    """The export's atlas: one page, regions with only `bounds` (no rotation, trimming or offsets)."""
    page, regions, current = None, {}, None
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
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


page_name, bounds = parse_atlas(os.path.join(SRC, SRC_NAME + ".atlas"))
config = oiio.ImageSpec()
config.attribute("oiio:UnassociatedAlpha", 1)
page = oiio.ImageBuf(os.path.join(SRC, page_name), 0, 0, config).get_pixels(oiio.FLOAT)
assert page.shape[2] == 4, "the page has no alpha"

# The eyelids (see the top). In the body's picture's px (stand_body, 838 x 861): the eye's oval (middle, half its
# width, half its height); how far past its outline the face is painted in (its soft edge), and how far past it the
# lids reach, the body's own px from there out (drawn small, the eye's edge is blurred out that far by the smaller
# mip levels, and the lids' soft edge closer in let it show as a faint grey ring); where the cap's edge meets the
# eye (upper left) and leaves it (right); the shut eye's line (its height at the eye's sides and how far it sags in
# the middle, of the eye's half height; how far across, of its half width; how thick, px); the half shut lid's edge
# (its height at the sides and its sag, of the half height); and the blink (s: half shut from 0, shut, half shut,
# open; played as made).
EYE = {"x": 570.0, "y": 262.0, "a": 38.5, "b": 53.0}
LID_REACH = 3.0
LID_COVER = 24.0
CAP_EDGE = ((550.0, 207.0), (613.0, 277.0))
SHUT_LINE = {"y": 0.16, "sag": 0.32, "across": 0.92, "width": 24.0}
HALF_EDGE = {"y": -0.08, "sag": 0.28}
BLINK = (0.04, 0.12, 0.16)
LID_SLOT = "stand_eyelid"
LIDS = ("stand_eyelid_half", "stand_eyelid_shut")


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def eyelids(body):
    """The half shut and shut lids over the body's picture (straight-alpha RGBA, the body's size)."""
    h, w = body.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64) + 0.5
    lum = body[..., :3].mean(-1)
    # px past the eye's outline (roughly: negative inside), and how much of each px the lids cover
    out = (np.sqrt(((xx - EYE["x"]) / EYE["a"]) ** 2 + ((yy - EYE["y"]) / EYE["b"]) ** 2) - 1) * min(EYE["a"], EYE["b"])
    painted = np.clip(LID_REACH + 0.5 - out, 0, 1)
    cover = np.clip(LID_COVER + 0.5 - out, 0, 1)
    # the face without the eye: under the cap's edge the cheek's white, over it the cap, each from its nearest px
    # just outside the eye (not the soft px between them)
    (x0, y0), (x1, y1) = CAP_EDGE
    edge = y0 + (y1 - y0) * smoothstep(x0, x1, xx)
    below = np.clip((yy - edge) / np.sqrt(1 + np.gradient(edge, axis=1) ** 2) + 0.5, 0, 1)[..., None]
    ring = (out > LID_REACH + 1.5) & (out < LID_REACH + 6)
    iy, ix = np.nonzero(painted > 0)
    sides = []
    for side in (lum > 0.88, lum < 0.3):
        ky, kx = np.nonzero(ring & side)
        layer = body[..., :3].copy()
        for k in range(0, len(iy), 3000):
            near = ((iy[k : k + 3000, None] - ky[None]) ** 2 + (ix[k : k + 3000, None] - kx[None]) ** 2).argmin(1)
            layer[iy[k : k + 3000], ix[k : k + 3000]] = body[ky[near], kx[near], :3]
        sides.append(layer)
    covered = (painted > 0)[..., None]
    face = np.where(covered, sides[0] * below + sides[1] * (1 - below), body[..., :3])
    for _ in range(2):  # (softens the carried-in colours' streaks)
        acc = sum(np.roll(np.roll(face, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        face = np.where(covered, acc / 9, face)

    def lid(alpha, line=None):
        rgba = np.zeros((h, w, 4), np.float32)
        rgb = face.copy()
        if line is not None:
            ink = np.median(body[out < -3][:, :3], axis=0)  # the eye's own black
            rgb = rgb * (1 - line[..., None]) + ink * line[..., None]
            alpha = np.maximum(alpha, line)
        rgba[..., :3] = rgb
        rgba[..., 3] = alpha * np.clip(body[..., 3] / 0.99, 0, 1)  # (never past the bird's own edge)
        return rgba

    across = np.clip((xx - EYE["x"]) / EYE["a"], -1, 1)
    half_edge = EYE["y"] + EYE["b"] * (HALF_EDGE["y"] + HALF_EDGE["sag"] * (1 - across**2))
    half = lid(cover * np.clip(half_edge - yy + 0.5, 0, 1))
    # the shut eye's line: a round-ended stroke along a curve sagging down from side to side
    pts = [(EYE["x"] + EYE["a"] * u, EYE["y"] + EYE["b"] * (SHUT_LINE["y"] + SHUT_LINE["sag"] * (1 - u * u)))
           for u in np.linspace(-SHUT_LINE["across"], SHUT_LINE["across"], 25)]
    d = np.full(xx.shape, 1e9)
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        vx, vy = bx - ax, by - ay
        t = np.clip(((xx - ax) * vx + (yy - ay) * vy) / (vx * vx + vy * vy), 0, 1)
        d = np.minimum(d, np.hypot(xx - ax - t * vx, yy - ay - t * vy))
    shut = lid(cover, np.clip(SHUT_LINE["width"] / 2 + 0.5 - d, 0, 1))
    return half, shut


def lid_mesh(body_mesh, lid_alpha):
    """The body mesh's triangles that the lids reach (the same points, weights and triangles), and the box of the
    body's picture they span (px: x, y, w, h), which the lids' pictures are cut to."""
    bw, bh = body_mesh["width"], body_mesh["height"]
    uvs = np.array(body_mesh["uvs"]).reshape(-1, 2) * (bw, bh)
    vertices, k = [], 0
    raw = body_mesh["vertices"]
    assert len(raw) != len(uvs) * 2, "the body mesh is expected to be weighted"
    while k < len(raw):
        n = int(raw[k])
        vertices.append(raw[k : k + 1 + 4 * n])
        k += 1 + 4 * n
    assert len(vertices) == len(uvs)
    ys, xs = np.nonzero(lid_alpha > 0)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    tris = np.array(body_mesh["triangles"]).reshape(-1, 3)
    lo, hi = uvs[tris].min(1), uvs[tris].max(1)
    hit = tris[(hi[:, 0] >= box[0]) & (lo[:, 0] <= box[2]) & (hi[:, 1] >= box[1]) & (lo[:, 1] <= box[3])]
    used = sorted(set(hit.ravel().tolist()))
    index = {v: i for i, v in enumerate(used)}
    x0, y0 = np.floor(uvs[used].min(0)).astype(int)
    x1, y1 = np.ceil(uvs[used].max(0)).astype(int)
    cw, ch = x1 - x0, y1 - y0
    mesh = {
        "type": "mesh",
        "uvs": [round(float(c), 6) for v in used for c in ((uvs[v, 0] - x0) / cw, (uvs[v, 1] - y0) / ch)],
        "triangles": [index[v] for v in hit.ravel().tolist()],
        "vertices": [c for v in used for c in vertices[v]],
        "hull": 0,
        "width": int(cw),
        "height": int(ch),
    }
    return mesh, (int(x0), int(y0), int(cw), int(ch)), len(hit)


x, y, w, h = bounds["stand_body"]
body_px = np.ascontiguousarray(page[y : y + h, x : x + w])
lids = eyelids(body_px)

with open(os.path.join(SRC, SRC_NAME + ".json"), encoding="utf-8") as f:
    skeleton = json.load(f)
for animation in ANIMATIONS:
    assert animation in skeleton["animations"], "expected `%s` in the export" % animation
skin = skeleton["skins"][0]["attachments"]
assert set(skin["stand_body"]) == {"stand_body"}
lid, (lx, ly, lw, lh), triangles = lid_mesh(skin["stand_body"]["stand_body"], np.maximum(lids[0][..., 3], lids[1][..., 3]))
slot_names = [slot["name"] for slot in skeleton["slots"]]
skeleton["slots"].insert(slot_names.index("stand_body") + 1, {"name": LID_SLOT, "bone": "root"})
skin[LID_SLOT] = {name: dict(lid) for name in LIDS}
half, shut, opened = BLINK
skeleton["animations"]["blink"] = {
    "slots": {
        LID_SLOT: {
            "attachment": [
                {"name": LIDS[0]},
                {"time": half, "name": LIDS[1]},
                {"time": shut, "name": LIDS[0]},
                {"time": opened, "name": None},
            ]
        }
    }
}
print("eyelids: %d of the body's triangles, %d x %d px of its picture" % (triangles, lw, lh))

regions = {name: shrink(np.ascontiguousarray(page[y : y + h, x : x + w]), SCALE) for name, (x, y, w, h) in bounds.items()}
for name, picture in zip(LIDS, lids):
    regions[name] = shrink(np.ascontiguousarray(picture[ly : ly + lh, lx : lx + lw]), SCALE)
write_atlas(regions, OUT, NAME)
with open(os.path.join(OUT, NAME + ".json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(skeleton, f, separators=(",", ":"))
print("%s.json %d KB" % (NAME, os.path.getsize(os.path.join(OUT, NAME + ".json")) // 1024))
