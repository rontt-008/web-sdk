"""The bonus's frog WILD (FrogWild.svelte): the user's 2 x 2 frog in a log frame ('blender stuff/frog/frog_wild_<animation>.blend';
2026-12-23: "theres every single animation you need for the frog wild except the win animation ill make it later", and later
that day the win, frog_wild_hit.blend: "add this and trigger when the wild connects"), as one Spine 4.2 skeleton:

  static/assets/spines/frog-wild/frog-wild.json    at rest it is the still, 512 x 512 px, its origin in the middle
    land          drops the last bit down and hits the board at IMPACT, heavy; ends on the still
    idle          a 6 s loop from the still
    shoot         opens his mouth, crouches and comes at the player, as his tongue goes out (it ends where pulled_start begins)
    pulled_start  the tongue has the fly: he is yanked off the board
    pulled_loop   he hangs from his tongue, over and over, while the game moves him to the fly's square
    arrive        down on the new square (IMPACT_ARRIVE), swallows the fly; ends on the still. It goes on from pulled_loop at
                  ARRIVE_FROM
    hit           a win: he crouches, jumps up laughing and thumps back down, on the same beat as the symbols' hits; starts and
                  ends on the still
  static/assets/spines/frog-wild/frog-wild.atlas   its pictures, one page. No mipmaps, as the other symbols have none
  static/assets/spines/frog-wild/frog-wild.webp
  static/assets/spines/frog-wild/water.webp        the water behind him, which the game draws with the .blends' own shader
                                                   (FrogWildWater.svelte)
  static/assets/symbols/frog-wild.webp             the still, for the rules page
  src/game/frogWildRig.ts                          the water's outline and the times the game needs

frog_wild_open.blend isn't used: `shoot` opens his mouth itself.

What the .blends are (how they were made: blender stuff/frog/folders/frog_wild_<animation>/README.md and scripts/): cut-outs
drawn 3 x bigger than the 512 px, 1 unit = 100 of those px. The empty `Symbol` carries it all; the armature FrogRig bends a fine grid
mesh of the frog (`fw_body`, and the part round his mouth, `fw_mouth_<step>`, a picture for each step it is open);
`fw_lip_<step>` is his open mouth once more, over him, in one piece with his head as it comes at the player; pictures of his
lids; the cattail on two bones; the splash's drops. They are opened only, never saved.

How it becomes a skeleton:
- Each bone's keys are what brings Spine's to where Blender's is, every Blender frame, thinned to those a straight line
  can't do without (KEY_TOL). `head` hangs on `symbol`, not on `body` (in Blender it takes no size from it).
- The frog's mesh has just as many of Blender's points as keep it within TOL px of Blender's at every frame (spine_mesh.py).
  There are two of it, on the same picture, as the .blends bend him in two ways (CLOSE in their rig.py): `body` and
  `mouth_<step>` in land and idle, `body_close` and `close_<step>` in the others. At rest they are the same.
- The bumps the swallowed fly makes (arrive's shape keys) are bones of their own that grow (`fly_<n>_<bone>`).
- The mouth's pictures: MOUTHS of the steps, each step the nearest of them. All are as the newest of the .blends' mouth.py
  makes them (shoot's, arrive's and hit's: MOUTHS_FROM), and his lids are the hit's (LIDS_FROM), tidied where they meet the
  outlines of his eyes (its shut_lids.py): the others' are the same pictures before that.
- `water`, `water_up` are no real bones: the water's shader reads what the .blends' water does from them.
- `tongue` is where the tongue comes out of his mouth, its size how much bigger his head is.

Run in Blender after the .blends change (~1 min), from apps/swamp-fever:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python-exit-code 1 --python art-source/frog-wild-spine.py
  ... -- <check.json>    also writes where Blender has the points every few frames, to compare with Spine's
"""
import json
import math
import os
import sys

import bpy
import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from spine_mesh import crop_of, quadtree_mesh, showing_cells, skyline_pack  # noqa: E402

APP = os.path.dirname(HERE)
OUT = os.path.join(APP, "static", "assets", "spines", "frog-wild")
FROG = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff", "frog")
SIZE, UP = 512, 3                                  # px of the symbol; the .blends' pictures are UP x bigger
PPU = 100 / UP                                     # px a Blender unit
SHRINK = 2                                         # the atlas's pictures: so many times smaller than the .blends'
PAGE_W, PAGE_MOST = 2048, 2048
QUALITY = 92
TOL = 0.7                                          # px of the 512 (he is drawn at some 330 px on a 1080p screen)
KEY_TOL = 0.08
BUMP_LEAST = 0.015                                  # a bump's pull under this is left out
CHECK_EVERY = 5
IMPACT, IMPACT_ARRIVE = 0.1, 0.1                   # s: frame 7 of land and arrive, 60 a second
# the animations: name -> (.blend, its first and last frame, the frame after that the next one starts with)
ANIMATIONS = {
    "land": ("land", 1, 76, None),
    "idle": ("idle", 1, 180, ("idle", 1)),
    "shoot": ("shoot", 1, 31, ("pulled", 1)),
    "pulled_start": ("pulled", 1, 8, ("pulled", 9)),
    "pulled_loop": ("pulled", 9, 24, ("pulled", 9)),
    "arrive": ("arrive", 1, 120, None),
    "hit": ("hit", 1, 90, None),
}
# the two ways he bends: which animations, the .blend with the weights, the names of its meshes
WAYS = {"": (("land", "idle"), "idle", "body", "mouth_%02d"), "close": (("shoot", "pulled_start", "pulled_loop", "arrive", "hit"), "shoot", "body_close", "close_%02d")}
WAY_OF = {a: way for way, (animations_, *_) in WAYS.items() for a in animations_}
ARRIVE_FROM = 1 / 60                               # its 2nd frame is where the loop is when it has come round
MOUTHS, MOUTHS_FROM = [2, 5, 8, 16, 19, 26, 29, 35, 38, 41, 44, 46, 48, 50, 53], ("shoot", "arrive", "hit")
GRID, MOUTH_BOX = 16, (224, 384, 1040, 848)        # rig.py's, big px
LUMPS = [((380, 672), 118, 0.50), ((745, 645), 125, 0.42), ((520, 780), 115, 0.24), ((550, 875), 120, 0.24), ((585, 975), 130, 0.20),
         ((620, 1070), 145, 0.13)]                 # rig.py's: where, how far, how much (checked against the shape keys)
BONES = ["root", "body", "belly", "head", "jaw", "grass", "grass_tip", "pupil_L", "pupil_R"]
NAMES = {"root": "pad"}                            # (Spine has its own root)
PARENTS = {"root": "symbol", "body": "root", "belly": "body", "head": "symbol", "jaw": "head", "grass": "head", "grass_tip": "grass",
           "pupil_L": "head", "pupil_R": "head"}
LIDS, LIDS_FROM = ["lid20", "lid40", "lid60", "lid80", "lid100"], "hit"
DROPS = 13

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
check = {} if args else None
to_px = np.array([[PPU, 0, -SIZE / 2], [0, PPU, -SIZE / 2], [0, 0, 1]])       # Blender's x, z -> px from the middle, y up
from_px = np.linalg.inv(to_px)
from_big = lambda x, y: (np.asarray(x, float) / UP - SIZE / 2, SIZE / 2 - np.asarray(y, float) / UP)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def flat(matrix):
    """A 4 x 4 matrix's part in the picture's plane, for px"""
    m = np.array(matrix)
    assert np.abs(m[[0, 0, 2, 2], [1, 1, 1, 1]]).max() < 1e-5
    return to_px @ m[np.ix_([0, 2, 3], [0, 2, 3])] @ from_px


# ---------------------------------------------------------------- reading the .blends
def load(file):
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    picture = oiio.ImageInput.open(file, config)
    assert picture, file
    spec = picture.spec()
    pixels = np.asarray(picture.read_image(format="float")).reshape(spec.height, spec.width, spec.nchannels)
    picture.close()
    return pixels


def layer(animation, name):
    return load(os.path.join(FROG, "folders", "frog_wild_" + animation, "layers", name + ".png"))


class Blend:
    """An open .blend: what everything in it does at every frame"""

    def __init__(self, name):
        bpy.ops.wm.open_mainfile(filepath=os.path.join(FROG, "frog_wild_%s.blend" % name))
        self.name, self.scene = name, bpy.context.scene
        self.fps = self.scene.render.fps
        self.obs = {ob.name[3:]: ob for ob in bpy.data.objects if ob.name.startswith("fw_")}
        self.rig, self.symbol = bpy.data.objects["FrogRig"], bpy.data.objects["Symbol"]
        self.rest_in = {b.name: np.linalg.inv(np.array(b.matrix_local)) for b in self.rig.data.bones}
        self.heads = {b.name: (to_px @ [b.head_local.x, b.head_local.z, 1])[:2] for b in self.rig.data.bones}
        self.foot = (to_px @ [7.68, 0.15, 1])[:2]                             # rig.py's FOOT, 256, 507

    def rest(self, name):
        ob = self.obs[name]
        co = np.empty(len(ob.data.vertices) * 3)
        ob.data.vertices.foreach_get("co", co)
        return (np.column_stack([co.reshape(-1, 3)[:, [0, 2]], np.ones(len(ob.data.vertices))]) @ to_px.T)[:, :2]

    def weights(self, name):
        ob = self.obs[name]
        names = {g.index: g.name for g in ob.vertex_groups}
        out = {n: np.zeros(len(ob.data.vertices)) for n in names.values()}
        for v in ob.data.vertices:
            for g in v.groups:
                out[names[g.group]][v.index] = g.weight
        total = sum(out.values())
        assert np.allclose(total, 1, atol=2e-3), name
        return {b: w / total for b, w in out.items() if w.max() > 0}

    def evaluated(self, name):
        ob = self.obs[name]
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = ev.to_mesh()
        co = np.empty(len(mesh.vertices) * 3)
        mesh.vertices.foreach_get("co", co)
        ev.to_mesh_clear()
        world = np.array(ob.matrix_world)
        co = co.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3]
        return (np.column_stack([co[:, [0, 2]], np.ones(len(co))]) @ to_px.T)[:, :2]

    def read(self):
        """moves: how each bone moves what rests on it, px (3 x 3 a frame); cards: where the drops and the gulp's fold are; shown:
        which of the pictures that take turns; water: turn, slosh across, slosh up; lumps; tongue"""
        n = self.scene.frame_end
        self.moves = {b: np.empty((n, 3, 3)) for b in ["symbol", "tongue"] + BONES}
        self.cards = {k: np.empty((n, 3, 3)) for k in ["gulp"] + ["drop_%d" % (i + 1) for i in range(DROPS)] if k in self.obs}
        self.shown = {k: np.empty(n, bool) for k in self.obs}
        self.water, self.lumps, self.seen = np.empty((n, 3)), np.zeros((n, len(LUMPS))), {}
        nodes = self.obs["water"].active_material.node_tree.nodes
        keys = self.obs["body"].data.shape_keys
        tongue = bpy.data.objects.get("Tongue goes here")
        for i in range(n):
            self.scene.frame_set(i + 1)
            rig = np.array(self.rig.matrix_world)
            for b in BONES:
                pose = self.rig.pose.bones.get(b)
                if pose is None:                                              # (idle's and land's rig has no belly)
                    assert b == "belly"
                    self.moves[b][i] = self.moves["body"][i]
                else:
                    self.moves[b][i] = flat(rig @ np.array(pose.matrix) @ self.rest_in[b])
            self.moves["symbol"][i] = flat(rig)                               # (the rig rests on the symbol without a move)
            if tongue:
                self.moves["tongue"][i] = to_px @ np.array(tongue.matrix_world)[np.ix_([0, 2, 3], [0, 2, 3])]
            for k in self.cards:
                self.cards[k][i] = to_px @ np.array(self.obs[k].matrix_world)[np.ix_([0, 2, 3], [0, 2, 3])]
            for k, ob in self.obs.items():
                self.shown[k][i] = not ob.hide_render
            self.water[i] = [nodes[k].outputs[0].default_value for k in ("Turn", "Slosh across", "Slosh up")]
            if keys:
                self.lumps[i] = [keys.key_blocks["Fly %d" % (k + 1)].value for k in range(len(LUMPS))]
            if i % CHECK_EVERY == 0 or i == n - 1:
                self.seen[i] = {k: self.evaluated(k) for k in ("body", "grass", "pupil_L", "pupil_R", "eye_top", "frame")}


def bent(points, weights, moves):
    one = np.column_stack([points, np.ones(len(points))])
    return sum(np.einsum("fij,pj->fpi", moves[b][:, :2], one) * w[None, :, None] for b, w in weights.items())


grid_n = 1536 // GRID + 1
blends, places, weights = {}, {}, {}
for name in dict.fromkeys(a[0] for a in ANIMATIONS.values()):
    blend = blends[name] = Blend(name)
    blend.read()
    for way, (_, source, *_) in WAYS.items():                                 # the frog's grid and its weights
        if source != name:
            continue
        weights[way] = {b: np.zeros(grid_n * grid_n) for b in BONES}
        for part in ("body", "mouth_00"):
            rest = blend.rest(part)
            at_ = np.rint(np.column_stack([SIZE / 2 - rest[:, 1], rest[:, 0] + SIZE / 2]) * UP / GRID).astype(int)
            places[part] = at_[:, 0] * grid_n + at_[:, 1]
            for b, w in blend.weights(part).items():
                weights[way][b][places[part]] = w
        assert np.allclose(sum(weights[way].values()), 1)
        weights[way] = {b: w for b, w in weights[way].items() if w.max() > 0}
    if name == "shoot":
        grass = dict(rest=blend.rest("grass"), weights=blend.weights("grass"))
        outline = blend.rest("water")
        heads = dict(blend.heads, symbol=blend.foot, tongue=np.array(from_big(205 * UP, 214 * UP)))      # (rig.py's TONGUE)
    if name == "arrive":                                                      # the bumps are what LUMPS says
        rest, keys = blend.rest("body"), blend.obs["body"].data.shape_keys.key_blocks
        for k, ((x, y), far, much) in enumerate(LUMPS):
            co = np.empty(len(rest) * 3)
            keys["Fly %d" % (k + 1)].data.foreach_get("co", co)
            now = (np.column_stack([co.reshape(-1, 3)[:, [0, 2]], np.ones(len(rest))]) @ to_px.T)[:, :2]
            away = rest - np.array(from_big(x, y))
            pull = much * np.exp(-(away ** 2).sum(1) * UP * UP / (2 * far ** 2)) * smooth(((SIZE / 2 - rest[:, 1]) * UP - 594) / 80)
            assert np.abs(rest + away * pull[:, None] - now).max() < 0.02, "the bumps aren't rig.py's LUMPS any more"
assert blends["land"].fps == blends["arrive"].fps == blends["hit"].fps == 60 and blends["idle"].fps == blends["shoot"].fps == blends["pulled"].fps == 30

gy, gx = np.mgrid[0:grid_n, 0:grid_n]
rest = np.column_stack(from_big(gx.ravel() * GRID, gy.ravel() * GRID))

# ---------------------------------------------------------------- the bumps, as bones
bumps = []                                                                    # (name, on which bone, its middle, its pull at each point)
pulls = []
for k, ((x, y), far, much) in enumerate(LUMPS):
    away = rest - np.array(from_big(x, y))
    pull = np.exp(-(away ** 2).sum(1) * UP * UP / (2 * far ** 2)) * smooth((gy.ravel() * GRID - 594) / 80)
    pulls.append(pull)
    pull = np.where(pull > BUMP_LEAST, pull, 0)
    for b, w in weights["close"].items():
        if (pull * w).max() > 0.04:
            bumps.append(("fly_%d_%s" % (k + 1, NAMES.get(b, b)), b, k, np.where(pull * w > BUMP_LEAST / 2, pull, 0) * w))
full = {way: dict(w) for way, w in weights.items()}                                                          # the weights with the bumps' taken from their bones'
for name, b, k, w in bumps:
    full["close"][b] = full["close"][b] - w
    full["close"][name] = w
    heads[name] = np.array(from_big(*LUMPS[k][0]))
parent = dict(PARENTS, tongue="head", gulp="symbol", **{name: b for name, b, _, _ in bumps}, **{"drop_%d" % (i + 1): None for i in range(DROPS)})
heads["gulp"] = np.zeros(2) + 0
for i in range(DROPS):
    heads["drop_%d" % (i + 1)] = np.zeros(2)


# ---------------------------------------------------------------- each animation's frames, with the one the next starts with
def frames_of(animation):
    """[(blend, frame index)], and their times"""
    name, first, last, then = ANIMATIONS[animation]
    out = [(blends[name], f - 1) for f in range(first, last + 1)] + ([(blends[then[0]], then[1] - 1)] if then else [])
    return out, np.arange(len(out)) / blends[name].fps


runs = {}
for animation in ANIMATIONS:
    frames, times = frames_of(animation)
    pick = lambda table: np.array([table(b)[i] for b, i in frames])
    run = runs[animation] = dict(frames=frames, times=times)
    run["moves"] = {b: pick(lambda q, b=b: q.moves[b]) for b in ["symbol"] + BONES}
    run["lumps"] = pick(lambda q: q.lumps)
    # Blender's own way: the bumps first, then the bones
    points = 0
    one = np.ones((len(frames), len(rest), 1))
    moved = np.broadcast_to(rest, (len(frames),) + rest.shape).copy()
    for k, ((x, y), _, much) in enumerate(LUMPS):
        moved += run["lumps"][:, k, None, None] * much * pulls[k][None, :, None] * (rest - np.array(from_big(x, y)))[None]
    moved = np.concatenate([moved, one], 2)
    run["points"] = sum(np.einsum("fij,fpj->fpi", run["moves"][b][:, :2], moved) * w[None, :, None] for b, w in weights[WAY_OF[animation]].items())

# ---------------------------------------------------------------- the pictures
regions = {}


def smaller(pixels, times):
    height, width = pixels.shape[:2]
    pre = np.zeros((math.ceil(height / times) * times, math.ceil(width / times) * times, 4))
    pre[:height, :width] = pixels
    pre[..., :3] *= pre[..., 3:]
    pre = pre.reshape(pre.shape[0] // times, times, pre.shape[1] // times, times, 4).mean((1, 3))
    return np.dstack([pre[..., :3] / np.maximum(pre[..., 3:], 1e-6), pre[..., 3]])


def cut(name, pixels, origin, lines_=None):
    """Puts what shows of a picture on the page; its box (big px): x0, y0, x1, y1. A mesh's reaches to the grid lines round
    it (lines_: its first and last row's and column's px), as its cells do: past it they would show the pictures beside it"""
    if lines_ is None:
        ys, xs = np.nonzero(pixels[..., 3] > 0.5 / 255)
        margin = 2 * SHRINK
        lines_ = ys.min() - margin, ys.max() + 1 + margin, xs.min() - margin, xs.max() + 1 + margin
    y0, x0 = (max(0, math.floor(v)) // SHRINK * SHRINK for v in (lines_[0], lines_[2]))
    y1, x1 = (min(size, math.ceil(v)) for v, size in zip((lines_[1], lines_[3]), pixels.shape))
    regions[name] = small = smaller(pixels[y0:y1, x0:x1], SHRINK)
    return origin[0] + x0, origin[1] + y0, origin[0] + x0 + small.shape[1] * SHRINK, origin[1] + y0 + small.shape[0] * SHRINK


boxes, lid_boxes = (json.load(open(os.path.join(FROG, "folders", "frog_wild_" + a, "layers", "layout.json")))["boxes"] for a in ("arrive", LIDS_FROM))
skin, slots, drawn = {}, [], {}


def slot(name, bone, attachment=None):
    slots.append({"name": name, "bone": bone} | ({"attachment": attachment} if attachment else {}))
    skin.setdefault(name, {})


def card(slot_name, name, pixels, origin, bone):
    """A picture on one bone"""
    x0, y0, x1, y1 = cut(name, pixels, origin)
    (left, top), (right, bottom) = from_big(x0, y0), from_big(x1, y1)
    hx, hy = heads[bone]
    skin[slot_name][name] = {"x": round((left + right) / 2 - hx, 3), "y": round((top + bottom) / 2 - hy, 3),
                             "width": round(right - left, 3), "height": round(top - bottom, 3)}
    drawn[name] = dict(slot=slot_name, corners=np.array([[left, bottom], [left, top], [right, top], [right, bottom]]), bone=bone)


slot("water", "symbol")                                                       # (the game's own water goes in here)
slot("frame", "symbol", "frame")
card("frame", "frame", layer("arrive", "frame"), (0, 0), "symbol")

# the frog: a mesh over Blender's grid, cut along the box round his mouth
body = layer("arrive", "body")
lines = np.arange(grid_n) * GRID
mx0, my0, mx1, my1 = MOUTH_BOX
apart = (my0 // GRID, my1 // GRID, mx0 // GRID, mx1 // GRID)
mouths = {}


def mouth_file(name):
    files = (os.path.join(FROG, "folders", "frog_wild_" + a, "layers", "mouth", name + ".png") for a in MOUTHS_FROM)
    return next(f for f in files if os.path.exists(f))


for step in MOUTHS:
    mouths[step] = load(mouth_file("mouth_%02d" % step))
    assert mouths[step].shape == (my1 - my0 + 16, mx1 - mx0 + 16, 4)
alpha = body[..., 3].copy()
alpha[my0:my1, mx0:mx1] = np.maximum(alpha[my0:my1, mx0:mx1], np.max([m[8:-8, 8:-8, 3] for m in mouths.values()], 0))
seen = lambda a: a * (a > 0.5 / 255)
body_grid = crop_of(seen(alpha), lines, lines, 2 * SHRINK)
show = showing_cells(alpha, lines, lines, body_grid, 2 * SHRINK)
order = ["symbol"] + BONES + ["tongue"] + [b[0] for b in bumps] + ["gulp"] + ["drop_%d" % (i + 1) for i in range(DROPS)] + ["water", "water_up"]
index = {b: i + 1 for i, b in enumerate(order)}                               # (Spine's root is 0)


def mesh(path, points, w, tris, box):
    """points: px of the symbol; box: the picture's, big px"""
    x0, y0, x1, y1 = box
    uvs, vertices = [], []
    for n, (x, y) in enumerate(points):
        uvs += [round(((x + SIZE / 2) * UP - x0) / (x1 - x0), 5), round(((SIZE / 2 - y) * UP - y0) / (y1 - y0), 5)]
        on = [(b, float(v[n])) for b, v in w.items() if abs(v[n]) > 2e-3]
        total = sum(v for _, v in on)
        vertices.append(len(on))
        for b, v in on:
            vertices += [index[b], *(round(float(q), 1) for q in (x, y) - heads[b]), round(v / total, 3)]
    assert -1e-4 <= min(uvs) and max(uvs) <= 1.0001, path + "'s mesh reaches out of its picture"
    return {"type": "mesh", "path": path, "uvs": uvs, "triangles": [int(t) for t in np.ravel(tris)], "vertices": vertices,
            "width": int(x1 - x0), "height": int(y1 - y0)}


def piece(tris):
    used = np.unique(tris)
    return used, np.searchsorted(used, tris)


# which mouth and lip shows at every frame
nearest = lambda step: 0 if step == 0 else min(MOUTHS, key=lambda m: (abs(m - step), m))
steps = {way: set() for way in WAYS}
for animation, run in runs.items():
    run["mouth"], run["lip"] = [], []
    for b, i in run["frames"]:
        on = [int(k[6:]) for k in b.shown if k.startswith("mouth_") and b.shown[k][i]]
        over = [int(k[4:]) for k in b.shown if k.startswith("lip_") and b.shown[k][i]]
        assert len(on) == 1 or b.name == "land" and not on
        assert not over or over == on
        step = nearest(on[0] if on else 0)
        steps[WAY_OF[animation]].add(step)
        run["mouth"].append(WAYS[WAY_OF[animation]][3] % step)
        run["lip"].append("lip_%02d" % step if over else None)
    run["body"] = [WAYS[WAY_OF[animation]][2]] * len(run["frames"])
assert set().union(*steps.values()) == {0, *MOUTHS}, "MOUTHS nobody uses"

body_box = cut("body", body, (0, 0), lines[list(body_grid)])
mouth_box = (mx0 - 8, my0 - 8, mx1 + 8, my1 + 8)
for step in MOUTHS:
    regions["mouth_%02d" % step] = smaller(mouths[step], SHRINK)
slot("body", "root", WAYS[""][2])
slot("mouth", "root", WAYS[""][3] % 0)
points_kept, worst = 0, 0
for way, (animations_, _, body_name, mouth_name) in WAYS.items():
    P = np.concatenate([runs[a]["points"] for a in animations_]).reshape(-1, grid_n, grid_n, 2)
    kept_at, triangles, worst_here, _ = quadtree_mesh(P[::2], body_grid, show, TOL, apart)
    worst = max(worst, worst_here)
    points_kept += len(kept_at)
    kept = np.array([j * grid_n + i for j, i in kept_at])
    triangles = np.array(triangles).reshape(-1, 3)
    middle = np.array(kept_at)[triangles].mean(1)
    in_mouth = (middle[:, 0] > apart[0]) & (middle[:, 0] < apart[1]) & (middle[:, 1] > apart[2]) & (middle[:, 1] < apart[3])
    used, tris = piece(triangles[~in_mouth])
    skin["body"][body_name] = mesh("body", rest[kept[used]], {b: w[kept[used]] for b, w in full[way].items()}, tris, body_box)
    drawn[body_name] = dict(slot="body", ids=kept[used], way=way)
    used, tris = piece(triangles[in_mouth])
    mouth_w = {b: w[kept[used]] for b, w in full[way].items()}
    parent_mesh = None
    for step in sorted(steps[way]):
        name = mouth_name % step
        if step == 0:                                                         # (shut: his own picture)
            skin["mouth"][name] = mesh("body", rest[kept[used]], mouth_w, tris, body_box)
            drawn[name] = dict(slot="mouth", ids=kept[used], way=way)
        elif parent_mesh is None:
            parent_mesh = name
            skin["mouth"][name] = mesh("mouth_%02d" % step, rest[kept[used]], mouth_w, tris, mouth_box)
        else:
            skin["mouth"][name] = {"type": "linkedmesh", "path": "mouth_%02d" % step, "parent": parent_mesh,
                                   "width": mouth_box[2] - mouth_box[0], "height": mouth_box[3] - mouth_box[1]}
lips = sorted({q for run in runs.values() for q in run["lip"] if q})
slot("lip", "head")
for name in lips:
    card("lip", name, load(mouth_file(name)), mouth_box[:2], "head")

for slot_name, names, bone, at_rest in (("wide_white", ["wide1_white", "wide2_white"], "head", None),
                                        ("gulp", [], "gulp", None),
                                        ("pupil_L", ["pupil_L"], "pupil_L", "pupil_L"), ("pupil_R", ["pupil_R"], "pupil_R", "pupil_R"),
                                        ("eye_top", ["eye_top"], "head", "eye_top"), ("wide_top", ["wide1_top", "wide2_top"], "head", None),
                                        ("lid", LIDS, "head", None)):
    slot(slot_name, bone, at_rest)
    for name in names:
        card(slot_name, name, *((layer(LIDS_FROM, name), lid_boxes[name][:2]) if name in LIDS else (layer("arrive", name), boxes[name][:2])), bone)
regions["gulp"] = smaller(layer("arrive", "gulp"), SHRINK)
skin["gulp"]["gulp"] = {"width": round(236 / UP, 3), "height": round(92 / UP, 3)}

# the cattail
stalk = layer("arrive", "grass")
gx_, gy_ = np.unique(np.round(grass["rest"][:, 0], 3)), np.unique(np.round(grass["rest"][:, 1], 3))[::-1]
stalk_grid = np.empty((len(gy_), len(gx_)), int)
stalk_grid[np.searchsorted(-gy_, -np.round(grass["rest"][:, 1], 3)), np.searchsorted(gx_, np.round(grass["rest"][:, 0], 3))] = np.arange(len(grass["rest"]))
X, Y = (np.linspace(0, n, len(g)) for n, g in ((stalk.shape[1], gx_), (stalk.shape[0], gy_)))
stalk_box_ = crop_of(seen(stalk[..., 3]), X, Y, 4)
stalk_points = np.concatenate([bent(grass["rest"], grass["weights"], run["moves"]) for run in runs.values()])
at_, stalk_tris, stalk_worst, _ = quadtree_mesh(stalk_points[::2][:, stalk_grid], stalk_box_, showing_cells(stalk[..., 3], X, Y, stalk_box_, 4), TOL / 2)
stalk_kept = np.array([stalk_grid[j, i] for j, i in at_])
stalk_box = cut("grass", stalk, boxes["grass"][:2], (Y[stalk_box_[0]], Y[stalk_box_[1]], X[stalk_box_[2]], X[stalk_box_[3]]))
slot("grass", "root", "grass")
skin["grass"]["grass"] = mesh("grass", grass["rest"][stalk_kept], {b: w[stalk_kept] for b, w in grass["weights"].items()}, stalk_tris, stalk_box)
drawn["grass"] = dict(slot="grass", stalk=stalk_kept)
regions["drop"] = smaller(layer("arrive", "drop"), SHRINK)
for i in range(DROPS):
    slot("drop_%d" % (i + 1), "drop_%d" % (i + 1))
    skin["drop_%d" % (i + 1)]["drop"] = {"width": round(PPU, 3), "height": round(PPU, 3)}


# ---------------------------------------------------------------- the bones' keys
def keep(times, values, tolerance):
    """The fewest of the frames such that straight lines between them stay within tolerance of all the others"""
    kept_, stack = {0, len(times) - 1}, [(0, len(times) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        along = ((times[a + 1:b] - times[a]) / (times[b] - times[a]))[:, None]
        off = np.abs(values[a + 1:b] - (values[a] + (values[b] - values[a]) * along)).max(1)
        if off.max() > tolerance:
            mid = a + 1 + int(np.argmax(off))
            kept_.add(mid)
            stack += [(a, mid), (mid, b)]
    return sorted(kept_)


def timed(time, **more):
    return ({"time": round(float(time), 4)} if time > 0 else {}) | more


def timeline(times, values, tolerance, names, digits):
    return [timed(times[i], **{n: round(float(v), digits) or 0 for n, v in zip(names, values[i])}) for i in keep(times, values, tolerance)]


def taken_apart(local):
    """(x, y, turn in degrees, wide, tall) of 3 x 3 matrices, which must not slant"""
    x, y = local[:, :2, 0], local[:, :2, 1]
    wide, tall = np.hypot(*x.T), np.hypot(*y.T)
    slant = np.abs((x * y).sum(1) / np.maximum(wide * tall, 1e-12))
    assert slant.max() < 2e-3, "slanted by %.4f" % slant.max()
    turn = np.degrees(np.unwrap(np.arctan2(x[:, 1], x[:, 0])))
    return np.column_stack([local[:, 0, 2], local[:, 1, 2], turn - round(turn[0] / 360) * 360, wide, tall])


def bone_keys(times, poses, reach):
    out = {}
    turn_tol = math.degrees(KEY_TOL / reach)
    if np.abs(poses[:, 2]).max() > turn_tol / 2:
        out["rotate"] = timeline(times, poses[:, 2:3], turn_tol, ["value"], 3)
    if np.abs(poses[:, :2]).max() > KEY_TOL / 2:
        out["translate"] = timeline(times, poses[:, :2], KEY_TOL, ["x", "y"], 2)
    if np.abs(poses[:, 3:] - 1).max() > KEY_TOL / reach / 2:
        out["scale"] = timeline(times, poses[:, 3:], KEY_TOL / reach, ["x", "y"], 4)
    return out


rested = lambda b: np.array([[1, 0, heads[b][0]], [0, 1, heads[b][1]], [0, 0, 1]])
reaches = {"symbol": 360, "root": 260, "body": 250, "belly": 130, "head": 210, "jaw": 110, "grass": 100, "grass_tip": 60, "pupil_L": 16, "pupil_R": 16}
bones = [{"name": "root"}]
for b in order:
    p = parent.get(b)
    x, y = heads.get(b, np.zeros(2)) - (heads[p] if p else 0)
    bones.append({"name": NAMES.get(b, b), "parent": NAMES.get(p, p) if p else "root"} | {k: round(float(v), 3) for k, v in (("x", x), ("y", y)) if abs(v) > 5e-4})


def turns(times, names):
    """A slot's pictures, by name, as they change"""
    return [timed(times[i], name=n) for i, n in enumerate(names) if i == 0 or n != names[i - 1]]


# the water: the game's goes on by itself, round once in 6 s, as it does in idle, land and shoot; what pulled and arrive do
# besides is on the bone `water`: x 1000 x the extra turn, y 10 x the slosh across; `water_up`: x 10 x the slosh up (the hit's
# comes back round to the still's for its last frame; the game's doesn't have to: only its slosh is taken)
arrive_turn = blends["arrive"].water[:, 0] - np.arange(120) / 60 / 6
wash = arrive_turn[0] - arrive_turn[-1]                                       # where it has to start to end at 0


def extra_water(animation):
    out = np.zeros((len(runs[animation]["frames"]), 3))
    for n, (b, i) in enumerate(runs[animation]["frames"]):
        turn, across, up = b.water[i]
        if b.name == "arrive":
            extra = arrive_turn[i] - arrive_turn[-1]
        elif b.name == "pulled":                                              # (motion.py's: from the shot's to WATER_AT, then to and fro)
            k = smooth(i / 8)
            extra = wash * k + 0.030 * math.sin(2 * math.pi * (i - 8) / 16) * k
        else:
            extra = 0
        out[n] = extra, across, up
    return out


animations, notes = {}, []
for animation, run in runs.items():
    times, frames = run["times"], run["frames"]
    world = {b: run["moves"][b] @ rested(b) for b in ["symbol"] + BONES}
    keys = {}
    for b in ["symbol"] + BONES:
        local = world[b] if b == "symbol" else np.linalg.inv(world[parent[b]]) @ world[b]
        poses = taken_apart(local) - np.append(heads[b] - (heads[parent[b]] if parent.get(b) else 0), [0, 0, 0])
        if found := bone_keys(times, poses, reaches[b]):
            keys[NAMES.get(b, b)] = found
    # the tongue's bone doesn't move on his head
    for b, i in frames:
        if b.name in ("shoot", "pulled", "arrive"):
            on_head = np.linalg.inv(b.moves["head"][i]) @ b.moves["tongue"][i]
            assert np.abs(on_head[:2, 2] - heads["tongue"]).max() < 0.02
    for name, b, k, _ in bumps:
        size = 1 + run["lumps"][:, k:k + 1] * LUMPS[k][2]
        if np.abs(size - 1).max() > 1e-4:
            keys[name] = {"scale": timeline(times, np.repeat(size, 2, 1), 0.002, ["x", "y"], 4)}
    slot_keys = {"body": {"attachment": turns(times, run["body"])}, "mouth": {"attachment": turns(times, run["mouth"])}, "lip": {"attachment": turns(times, run["lip"])}}
    for name, choices in (("lid", LIDS), ("wide_white", ["wide1_white", "wide2_white"]), ("wide_top", ["wide1_top", "wide2_top"]), ("eye_top", ["eye_top"])):
        chosen = []
        for b, i in frames:
            on = [c for c in choices if c in b.shown and b.shown[c][i]]
            assert len(on) <= 1
            chosen.append(on[0] if on else None)
        slot_keys[name] = {"attachment": turns(times, chosen)}
        run[name] = chosen
    for c in ["gulp"] + ["drop_%d" % (i + 1) for i in range(DROPS)]:
        if c not in frames[0][0].cards:
            continue
        flight = np.array([b.cards[c][i] for b, i in frames])
        on = np.nonzero(np.hypot(*flight[:, :2, 0].T) > 0.01 * PPU)[0]
        if not len(on):
            continue
        a, z = max(on[0] - 1, 0), min(on[-1] + 1, len(frames) - 1)
        assert len(on) == on[-1] - on[0] + 1
        flight = flight[a:z + 1] / np.array([PPU, PPU, 1])                    # (its picture is a unit big on the bone, or its own size)
        if c == "gulp":
            flight = np.linalg.inv(run["moves"]["symbol"][a:z + 1]) @ flight
        out_ = np.hypot(*flight[:, :2, 0].T) < 0.011                          # (as small as nothing: its turn is anything)
        flight[out_, :2, 0], flight[out_, :2, 1] = np.array([1, 0]) * 0.001, np.array([0, 1]) * 0.001
        for q in np.nonzero(out_)[0]:                                         # (the turn of the frame beside it, and its place)
            by = q + 1 if q + 1 < len(flight) and not out_[q + 1] else q - 1
            flight[q, :2, :2] = flight[by, :2, :2] * 0.001 / np.hypot(*flight[by, :2, 0])
            flight[q, :2, 2] = flight[by, :2, 2]
        poses, t = taken_apart(flight), times[a:z + 1]
        keys[c] = {"translate": timeline(t, poses[:, :2], KEY_TOL * 2, ["x", "y"], 2), "scale": timeline(t, poses[:, 3:], 0.006, ["x", "y"], 4),
                   "rotate": timeline(t, poses[:, 2:3], 1.0, ["value"], 2)}
        picture = "gulp" if c == "gulp" else "drop"
        slot_keys[c] = {"attachment": ([timed(0, name=None)] if a else []) + [timed(t[0], name=picture), timed(t[-1], name=None)]}
    extra = extra_water(animation)
    if np.abs(extra).max() > 1e-4:
        keys["water"] = {"translate": timeline(times, extra[:, :2] * [1000, 10], 1.0, ["x", "y"], 1)}
        keys["water_up"] = {"translate": timeline(times, np.column_stack([extra[:, 2] * 10, extra[:, 2] * 0]), 1.0, ["x", "y"], 1)}
    animations[animation] = {"slots": slot_keys, "bones": keys}
    notes.append("%s %.3f s, %d keys" % (animation, times[-1], sum(len(k) for s in (*keys.values(), *slot_keys.values()) for k in s.values())))

there = alpha[np.minimum(gy.ravel() * GRID, 1535), np.minimum(gx.ravel() * GRID, 1535)] > 0
# land and arrive end on the still, idle and shoot start on it, hit does both; land and arrive hit the board at IMPACT
for animation, i in (("land", -1), ("arrive", -1), ("idle", 0), ("shoot", 0), ("hit", 0), ("hit", -1)):
    off = np.hypot(*(runs[animation]["points"][i] - rest).T)[there].max()
    assert off < 0.06, "%s isn't on the still where it should be: %.3f px off" % (animation, off)
    assert runs[animation]["mouth"][i] == WAYS[WAY_OF[animation]][3] % 0 and not runs[animation]["lid"][i] and runs[animation]["eye_top"][i]
for animation, when in (("land", IMPACT), ("arrive", IMPACT_ARRIVE)):
    lift = runs[animation]["moves"]["symbol"][:, 1, 2] + (runs[animation]["moves"]["symbol"][:, 1, 1] - 1) * heads["symbol"][1]
    assert abs(runs[animation]["times"][np.nonzero(np.abs(lift) < 0.1)[0][0]] - when) < 1e-4, "%s hits the board at another time" % animation
# (arrive is on its way down by then: a few px)
loop_end, on_from = runs["pulled_loop"]["points"][-1], runs["arrive"]["points"][round(ARRIVE_FROM * 60)]
assert np.hypot(*(loop_end - on_from).T).max() < 4, "arrive doesn't go on from the loop: %.2f px" % np.hypot(*(loop_end - on_from).T).max()

# ---------------------------------------------------------------- how far it is from Blender's
for animation in ANIMATIONS:
    run, worst_ = runs[animation], {}
    for n, (b, i) in enumerate(run["frames"]):
        if i in b.seen:
            ids = np.arange(len(rest)) if b.name == "land" else places["body"]       # (the land's isn't cut round the mouth)
            off = np.hypot(*(run["points"][n][ids] - b.seen[i]["body"]).T)
            worst_["body"] = max(worst_.get("body", 0), off[there[ids]].max())
            off = bent(grass["rest"], grass["weights"], {k: run["moves"][k][n:n + 1] for k in grass["weights"]})[0] - b.seen[i]["grass"]
            worst_["grass"] = max(worst_.get("grass", 0), np.hypot(*off.T).max())
    print("AGAINST BLENDER %-13s %s" % (animation, ", ".join("%s %.3f px" % q for q in worst_.items())))
    assert max(worst_.values()) < 0.3

skeleton = {
    "skeleton": {"spine": "4.2.40", "x": -SIZE / 2, "y": -SIZE / 2, "width": SIZE, "height": SIZE, "fps": 60},
    "bones": bones, "slots": slots, "skins": [{"name": "default", "attachments": skin}], "animations": animations}
os.makedirs(OUT, exist_ok=True)
path = os.path.join(OUT, "frog-wild.json")
with open(path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(skeleton, f, separators=(",", ":"))
print("FROG WILD %d bones, %d slots, %d + %d points of Blender's %d (within %.2f, %.2f px), %d KB; %s" % (
    len(bones), len(slots), points_kept, len(stalk_kept), len(rest) + len(grass["rest"]), worst, stalk_worst, os.path.getsize(path) // 1024, "; ".join(notes)))


# ---------------------------------------------------------------- the page, the water, the still, the game's numbers
def write(file, pixels, quality):
    height, width = pixels.shape[:2]
    spec = oiio.ImageSpec(width, height, pixels.shape[2], oiio.UINT8)
    spec.attribute("oiio:UnassociatedAlpha", 1)
    spec.attribute("compression", "webp:%d" % quality)
    out = oiio.ImageOutput.create(file)
    assert out.open(file, spec), out.geterror()
    out.write_image(np.clip(np.round(pixels * 255), 0, 255).astype(np.uint8).copy())
    out.close()
    print("%s %d x %d, %.0f KB" % (os.path.basename(file), width, height, os.path.getsize(file) / 1024))


orders = [sorted(regions, key=key) for key in (
    lambda n: (-regions[n].shape[0], n), lambda n: (-regions[n].shape[1], n), lambda n: (-regions[n].shape[0] * regions[n].shape[1], n))]
placed, height = min((skyline_pack([(n, regions[n]) for n in o], PAGE_W) for o in orders), key=lambda p: p[1])
print("PAGE %d x %d needed, %d pictures, %.2f of it used" % (PAGE_W, height, len(regions), sum(r.shape[0] * r.shape[1] for r in regions.values()) / PAGE_W / height))
assert height <= PAGE_MOST, "the pictures don't fit the page"
page_h = -(-height // 4) * 4
page = np.zeros((page_h, PAGE_W, 4))
for name, (x, y, w, h) in placed.items():
    page[y:y + h, x:x + w] = regions[name]
write(os.path.join(OUT, "frog-wild.webp"), page, QUALITY)
with open(os.path.join(OUT, "frog-wild.atlas"), "w", encoding="utf-8", newline="\n") as f:
    f.write("frog-wild.webp\n\tsize: %d, %d\n\tfilter: Linear, Linear\n" % (PAGE_W, page_h))
    for name in sorted(placed):
        f.write("%s\n\tbounds: %d, %d, %d, %d\n" % ((name,) + placed[name]))

water = layer("arrive", "water")
assert water[..., 3].min() > 0.99
write(os.path.join(OUT, "water.webp"), smaller(water, SHRINK)[..., :3], QUALITY)
still = layer("arrive", "still")
write(os.path.join(APP, "static", "assets", "symbols", "frog-wild.webp"), still, 95)

# the water's outline: as many of its points as keep it within 0.4 px, seen from its middle one after another
ring = outline
keep_ring, stack = {0, len(ring) // 2, len(ring)}, [(0, len(ring) // 2), (len(ring) // 2, len(ring))]
closed = np.vstack([ring, ring[:1]])
while stack:
    a, b = stack.pop()
    if b - a < 2:
        continue
    d = closed[b] - closed[a]
    off = np.abs(np.cross(np.append(d, 0), np.column_stack([closed[a + 1:b] - closed[a], np.zeros(b - a - 1)]))[:, 2]) / np.hypot(*d)
    if off.max() > 0.4:
        mid = a + 1 + int(np.argmax(off))
        keep_ring.add(mid)
        stack += [(a, mid), (mid, b)]
ring = closed[sorted(keep_ring - {len(outline)})]
angle = np.unwrap(np.arctan2(ring[:, 1], ring[:, 0]))
assert (np.diff(angle) > 0).all() or (np.diff(angle) < 0).all(), "the water can't be drawn as a fan"
with open(os.path.join(APP, "src", "game", "frogWildRig.ts"), "w", encoding="utf-8", newline="\n") as f:
    f.write("""// Written by art-source/frog-wild-spine.py: what the game needs of the frog WILD's .blends (FrogWild).
// prettier-ignore
export const FROG_WILD_RIG = {
	// px of his picture, 2 x 2 cells
	size: %d,
	// s into `land` and `arrive` he hits the board
	impact: %s,
	// s into `arrive` where `pulled_loop` leaves off
	arriveFrom: %s,
	// px under his middle he stands on: his slot for the water and the lettering (FrogWild) hang on a bone there
	foot: %d,
	// the water behind him (FrogWildWater): its outline, x and y in px from the middle, y down
	water: %s,
} as const;
""" % (SIZE, json.dumps(IMPACT), json.dumps(round(ARRIVE_FROM, 5)), round(-blends["shoot"].foot[1]), json.dumps([round(float(v), 1) for x, y in ring for v in (x, -y)])))
print("RIG %d points of the water's outline" % len(ring))

if args:                                                                      # Blender's own, at the points Spine has
    for animation, run in runs.items():
        out = check[animation] = {}
        for n in range(0, len(run["frames"]), CHECK_EVERY):
            now = {}
            for name, d in drawn.items():
                if "ids" in d:
                    where = run["points"][n][d["ids"]]
                elif "stalk" in d:
                    where = bent(grass["rest"][d["stalk"]], {b: w[d["stalk"]] for b, w in grass["weights"].items()}, {b: run["moves"][b][n:n + 1] for b in grass["weights"]})[0]
                else:
                    where = bent(d["corners"], {d["bone"]: np.ones(4)}, {d["bone"]: run["moves"][d["bone"]][n:n + 1]})[0]
                now[name] = np.round(where, 3).ravel().tolist()
            b, i = run["frames"][n]
            tongue_ = b.moves["tongue"][i] if b.name in ("shoot", "pulled", "arrive") else None
            out[round(float(run["times"][n]), 5)] = {"points": now, "shows": {k: run[k][n] for k in ("body", "mouth", "lip", "lid", "wide_white", "wide_top", "eye_top")},
                                                     "tongue": tongue_ is not None and [round(float(v), 3) for v in (tongue_[0, 2], tongue_[1, 2], np.hypot(*tongue_[:2, 0]) / PPU)]}
    with open(args[0], "w", encoding="utf-8") as f:
        json.dump(check, f)
