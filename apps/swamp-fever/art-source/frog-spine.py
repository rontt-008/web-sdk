"""The frog on the big lily pad (Frog.svelte): the user's five .blends of him ('blender stuff'; 2026-12-22: "add the frog
idle on the lily pad", IDLE/frog_idle.blend; 2026-12-23: "add this suck animation for the mascot", frog_tongue.blend;
2026-12-24: "add this when u get a bonus", frog_win.blend, and "add this if the player has more than 3 deadspins and 2 baits
... and when a bonus pays less than 50x", frog_losing_streak.blend, and "add this sleep animation randomly or when the player
hasnt done anything in 10 seconds", frog_sleep.blend), as one Spine 4.2 skeleton, in the art's px, its origin between his feet:

  static/assets/spines/frog/frog.json    idle      a 6 s loop (his head bobs over slow breaths, he chews on his cattail,
                                                   looks across and back, three lazy blinks)
                                         tongue    3 s, once, from the idle's first frame to it again: he spots something on
                                                   the board, pulls back, lunges at it with his mouth wide open, holds on,
                                                   snaps shut, chews and gulps. The tongue isn't in it: the game draws it
                                                   (FrogSteal), out of his mouth at the bone `tongue`
                                         win       3 s, once, from the idle's first frame to it again: his eyes go wide, he
                                                   throws himself back laughing, slaps his knee twice (0.72 s, 1.18 s), looks
                                                   at the player and winks (2.2 s)
                                         sad       4 s, once, from the idle's first frame to it again: his smile goes, he heaves
                                                   a sigh with his eyes shut (1.3 s), shakes his head, gives the player a sorry
                                                   look, shrugs (3.1 s) and smiles again
                                         fall_asleep   4.4 s, once, from the idle's first frame to the first of `asleep`: his lids get
                                                   heavy, he nods, catches himself (1.2 s), blinks (1.8 s), then he is off
                                         asleep    4 s, a loop: a breath in, a breath out
                                         wake_up   2.8 s, once, from `asleep`'s first frame to the idle's: a start, a look at the
                                                   player, a cool nod: he was never asleep
  static/assets/spines/frog/frog.atlas   their pictures, on two pages: `sad`'s and his sleep's own are on the second. No mipmaps: they'd make him
                                         softer than the art at most screens' sizes
  static/assets/spines/frog/frog.webp, frog-more.webp
  static/assets/spines/frog/frog-peek.json, frog-peek.atlas      just `tongue` and the first page, for the screens he only comes
                                         into for that (phones, tablets)

What the .blends are (their README.md and scripts/ in blender stuff/folders/<name>): cut-outs, 1 unit = 100 px of the art,
1254 x 1254; the armature FrogRig bends a fine grid with his picture on it. frog_tongue is made on the idle's rig: the same
bones and weights with a chest and a neck between his body and his head, which the idle doesn't use, his left knee a piece
of its own behind his arm, and round his mouth a picture for every step it opens. frog_win is made on the tongue's, with his
right forearm and hand cut free as well (what is behind them is painted in), on a grid FINE times as fine, his belly and his
knee giving (shape keys), tidier shut lids, and his right eye's on their own. So the others play on the win's rig, with its
pictures: with the arm on it he is what he was. frog_losing_streak is the win's, with sad lids and other pictures round his
mouth: his smile dropping, step by step, and his mouth coming open for the sigh. frog_sleep has three animations one after the
other on its timeline (PARTS), on the same rig again, with 20 lids of its own (he shuts his eyes slowly) and his mouth a crack open.

How they become a skeleton (as frog-wild-spine.py, which says more):
- Each bone's keys are what brings Spine's to where Blender's is, every Blender frame, thinned to those a straight line
  can't do without (KEY_TOL).
- His meshes have just as many of Blender's points as keep them within TOL px of Blender's at every frame (spine_mesh.py).
- The bumps that go through his cheeks and down his neck (shape keys) are bones of their own that grow (`fly_<n>`), and so are
  his belly and his knee.
- His arm is one picture with two sets of weights: `arm`, on its own bones, for the win, and `arm_rest`, which goes with his
  body just as when it was a part of it, for the others. So are his body and his mouths (`..._win`): with the hand on it, the
  tongue's keeps still under it; the win's doesn't.
- The mouth's pictures: MOUTHS of the steps, each step the nearest of them. The lids of his wink are the right half of both eyes'
  (SHARED), all but the first. His dropping smile (GLUMS), his sigh (SIGHS) and his mouth as he sleeps (OPENS) lie over his shut mouth: only the mesh's triangles
  something changes in, so they take little of the page.

The game draws him at about 0.4 of the art on a 1080p screen, up to SCALE in a 2x screen's pixels.

Run in Blender after a .blend changes (~30 s; it saves none), from apps/swamp-fever:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python-exit-code 1 --python art-source/frog-spine.py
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
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from spine_mesh import crop_of, quadtree_mesh, showing_cells, skyline_pack  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "static", "assets", "spines", "frog")
STUFF = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff")
SIZE = 1254                                        # px of the art
PPU = 100                                          # px a Blender unit
ORIGIN = 600, 1125                                 # the rig's root, px of the art from its top left
SCALE, MOUTH_SCALE = 0.8, 0.64                     # the atlas's pictures, of the art; his open mouths' (only a moment)
PAGE_W, PAGE_MOST = 2048, 2048
QUALITY = 92
TOL = 1.2                                          # px of the art
KEY_TOL = 0.2
BUMP_LEAST = 0.005                                 # a bump's pull under this is left out
CHECK_EVERY = 4
# the animations: name -> (.blend, what its objects' names start with, how many frames, the frame after the last: its first)
ANIMATIONS = {"idle": (os.path.join("IDLE", "frog_idle.blend"), "fr_", 180, True), "tongue": ("frog_tongue.blend", "ft_", 180, False),
              "win": ("frog_win.blend", "ft_", 180, False), "sad": ("frog_losing_streak.blend", "ft_", 240, False), "sleep": ("frog_sleep.blend", "ft_", 672, False)}
# (more than one on a .blend's timeline: name, from which frame up to which, does it loop; one that goes over to the next ends on its first)
PARTS = {"sleep": (("fall_asleep", 0, 265, False), ("asleep", 264, 504, True), ("wake_up", 504, 672, False))}
ASLEEP = tuple(name for name, *_ in PARTS["sleep"])
ARM_FREE = ("win", "sad", *ASLEEP)                          # with his right arm on its own bones, and the weights that go with it
MOUTHS = [2, 6, 10, 14, 19, 24, 26, 28, 30, 34, 38, 44, 47, 50]
GLUMS, SIGHS = [2, 5, 8, 12, 16, 20, 24, 28, 31, 34, 37, 40], [2, 5, 8, 11, 14, 17, 20]  # of 40 steps; of 20
OPENS = [2, 5, 8, 11, 13]                          # (of 20 as well, his smile 16 of 40 down)
# from their rig.py (all checked below against the .blend)
POINTS = 80                                        # the grid's, along each side
MOUTH_CELLS, MOUTH_PIC = (10, 21, 53, 46), (146, 322, 858, 744)
SAD_PIC = 146, 318, 900, 744                       # (the losing streak's mouths' box)
LUMPS = [((289, 612), 103, 0.60), ((609, 590), 109, 0.50), ((410, 704), 101, 0.24), ((436, 786), 105, 0.24), ((465, 873), 114, 0.20),
         ((495, 956), 127, 0.13)]                  # where, how far, how much
LUMPS_UNDER = 542.0
FINE = 3                                           # the arm's grid: each cell of the body's in FINE x FINE
ARM_FROM = 1088.0, 968.0                           # x: goes over from his shoulder to his forearm
WRIST = (845, 632), (-0.719, 0.694), (-32.0, 46.0)  # a point in it, the way to his hand, px that way: from his forearm to his hand
BELLY = (520, 860), 150.0, 0.10, (742.0, 850.0)    # where, how far, how much, y: from nothing to all of it
GIVE = (1040, 640), 95.0, 9.0                      # his knee under a slap: where, how far, px down
BONES = ["root", "body", "chest", "neck", "head", "jaw", "grass", "grass_tip", "pupil_L", "pupil_R", "arm", "hand"]
PARENTS = {"root": None, "body": "root", "chest": "body", "neck": "chest", "head": "neck", "jaw": "head", "grass": "head", "grass_tip": "grass",
           "pupil_L": "head", "pupil_R": "head", "arm": "body", "hand": "arm"}
NAMES = {"root": "frog_root"}                      # (Spine has its own root)
LIDS = ["lid20", "lid35", "lid40", "lid60", "lid70", "lid80", "lid100"] + ["lid%d_R" % n for n in (20, 40, 60, 80, 100)]
SLEEPY = {"sleepy%02d" % n: "lid%02d" % n for n in range(5, 101, 5)}      # his lids in frog_sleep: ours -> theirs
SHARED = {"lid%d_R" % n: "lid%d" % n for n in (40, 60, 80, 100)}
BETWEEN_EYES = 462                                 # px of the art, across: no lid reaches it
WIDE = ["wide1", "wide2"] + ["sad%d" % n for n in (1, 2, 3, 4)]  # his eyes wider open, and his sad ones: white under the pupils, a lid over them

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
to_px = np.array([[PPU, 0, -ORIGIN[0]], [0, PPU, ORIGIN[1] - SIZE], [0, 0, 1]])      # Blender's x, z -> px from the origin, y up
from_px = np.linalg.inv(to_px)
from_art = lambda x, y: (np.asarray(x, float) - ORIGIN[0], ORIGIN[1] - np.asarray(y, float))


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- reading the .blends
class Blend:
    """A .blend: what everything in it does at every frame"""

    def __init__(self, animation):
        file, self.starts, self.length, _ = ANIMATIONS[animation]
        bpy.ops.wm.open_mainfile(filepath=os.path.join(STUFF, file))
        self.scene = bpy.context.scene
        self.fps = self.scene.render.fps
        self.obs = {ob.name[len(self.starts):]: ob for ob in bpy.data.objects if ob.name.startswith(self.starts)}
        self.rig = bpy.data.objects["FrogRig"]
        self.rest_in = {b.name: np.linalg.inv(np.array(b.matrix_local)) for b in self.rig.data.bones}
        self.heads = {b.name: (to_px @ [b.head_local.x, b.head_local.z, 1])[:2] for b in self.rig.data.bones}

    def rest(self, name):
        ob = self.obs[name]
        co = np.empty(len(ob.data.vertices) * 3)
        ob.data.vertices.foreach_get("co", co)
        return (np.column_stack([co.reshape(-1, 3)[:, [0, 2]], np.ones(len(ob.data.vertices))]) @ to_px.T)[:, :2]

    def grid(self, name, side=POINTS):
        """Which of the grid's points an object has: row * side + column"""
        at = (np.column_stack([ORIGIN[1] - self.rest(name)[:, 1], self.rest(name)[:, 0] + ORIGIN[0]])) * (side - 1) / SIZE
        assert np.abs(at - np.rint(at)).max() < 1e-3, name + " isn't on the grid"
        at = np.rint(at).astype(int)
        return at[:, 0] * side + at[:, 1]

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
        mesh_ = ev.to_mesh()
        co = np.empty(len(mesh_.vertices) * 3)
        mesh_.vertices.foreach_get("co", co)
        ev.to_mesh_clear()
        world = np.array(ob.matrix_world)
        co = co.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3]
        return (np.column_stack([co[:, [0, 2]], np.ones(len(co))]) @ to_px.T)[:, :2]

    def read(self):
        """moves: how each bone moves what rests on it, px (3 x 3 a frame), and where the tongue and the gulp's fold are; shown: which
        of the pictures that take turns; lumps; gives: his belly and his knee; seen: where the points are, every few frames"""
        n = self.length
        flat = lambda m: np.array(m)[np.ix_([0, 2, 3], [0, 2, 3])]
        extra = {k: ob for k, ob in (("tongue", bpy.data.objects.get("Tongue goes here")), ("gulp", self.obs.get("gulp"))) if ob}
        self.moves = {b: np.empty((n, 3, 3)) for b in [*BONES, *extra]}
        self.shown = {k: np.empty(n, bool) for k in self.obs}
        self.lumps, self.gives, self.seen = np.zeros((n, len(LUMPS))), np.zeros((n, 2)), {}
        self.places = {k: self.grid(k) for k in ("body", "knee") if k in self.obs}
        keys = self.obs["body"].data.shape_keys
        keys = keys.key_blocks if keys else {}
        for i in range(n):
            self.scene.frame_set(i + 1)
            rig = np.array(self.rig.matrix_world)
            for b in BONES:
                on = b if b in self.rig.pose.bones else "body"                # (the idle's rig has no chest and neck, only the win's an arm)
                assert on == b or b in ("chest", "neck", "arm", "hand")
                whole = rig @ np.array(self.rig.pose.bones[on].matrix) @ self.rest_in[on]
                assert np.abs(whole[[0, 0, 2, 2], [1, 1, 1, 1]]).max() < 1e-5
                self.moves[b][i] = to_px @ flat(whole) @ from_px
            for k, ob in extra.items():
                self.moves[k][i] = to_px @ flat(ob.matrix_world) @ np.diag([1 / PPU, 1 / PPU, 1])
            for k, ob in self.obs.items():
                self.shown[k][i] = not ob.hide_render
            if "Fly 1" in keys:
                self.lumps[i] = [keys["Fly %d" % (k + 1)].value for k in range(len(LUMPS))]
            if "Belly" in keys:
                self.gives[i] = keys["Belly"].value, keys["Knee"].value if "Knee" in keys else 0
            if i % CHECK_EVERY == 0 or i == n - 1:
                self.seen[i] = {k: self.evaluated(k) for k in ("body", "knee", "arm", "grass", "pupil_L", "pupil_R", "eye_top") if k in self.obs}


def bent(points, weights_, moves):
    one = np.column_stack([points, np.ones(len(points))])
    return sum(np.einsum("fij,pj->fpi", moves[b][:, :2], one) * w[None, :, None] for b, w in weights_.items())


lines = np.linspace(0, SIZE, POINTS)
gy, gx = np.mgrid[0:POINTS, 0:POINTS]
art_x, art_y = lines[gx.ravel()], lines[gy.ravel()]
rest = np.column_stack(from_art(art_x, art_y))
pulls = [np.exp(-((art_x - x) ** 2 + (art_y - y) ** 2) / (2 * far ** 2)) * smooth((art_y - LUMPS_UNDER) / 70) for (x, y), far, _ in LUMPS]
# his belly grows round its middle; his knee goes down, a little wider
(x, y), far, much, (y0, y1) = BELLY
belly_pull = np.exp(-((art_x - x) ** 2 + (art_y - y) ** 2) / (2 * far ** 2)) * smooth((art_y - y0) / (y1 - y0)) * smooth((1088 - art_y) / 130) \
    * smooth((art_x - 212) / 120)
belly_move = (much * belly_pull)[:, None] * (rest - np.array(from_art(x, y)))
(x, y), far, much = GIVE
give_pull = np.exp(-((art_x - x) ** 2 + (art_y - y) ** 2) / (2 * far ** 2)) * smooth((art_x - 845) / 90)
give_move = (much * give_pull)[:, None] * np.column_stack([0.25 * (art_x - x) / far, -np.ones(len(rest))])
# the arm's finer grid: each of its points between four of the body's
side = (POINTS - 1) * FINE + 1
fine_lines = np.linspace(0, SIZE, side)
fine_j, fine_i = (g.ravel() for g in np.mgrid[0:side, 0:side])
in_j, in_i = np.minimum(fine_j // FINE, POINTS - 2), np.minimum(fine_i // FINE, POINTS - 2)
part_j, part_i = fine_j / FINE - in_j, fine_i / FINE - in_i
corners = [(in_j * POINTS + in_i, (1 - part_j) * (1 - part_i)), (in_j * POINTS + in_i + 1, (1 - part_j) * part_i),
           ((in_j + 1) * POINTS + in_i, part_j * (1 - part_i)), ((in_j + 1) * POINTS + in_i + 1, part_j * part_i)]


def finer(values, at=slice(None)):
    """What the body's grid has (a value a point, or frames x points x 2) at the finer grid's points `at`"""
    if values.ndim == 1:
        return sum(values[c[at]] * s[at] for c, s in corners)
    return sum(values[:, c[at]] * s[at][None, :, None] for c, s in corners)


blends = {}
blend = blends["idle"] = Blend("idle")
blend.read()
idle_ids, idle_weights = blend.grid("body"), blend.weights("body")
blend = blends["tongue"] = Blend("tongue")
blend.read()


def on_grid(parts, source):
    out = {b: np.zeros(POINTS * POINTS) for b in BONES}
    for part in parts:
        for b, w in source.weights(part).items():
            out[b][source.grid(part)] = w
    return {b: w for b, w in out.items() if w.max() > 0}


def moved_by(part, key, source, side=POINTS):
    """How far a shape key moves an object's points, px, and which of the grid's they are"""
    at_ = source.grid(part, side)
    co = np.empty(len(at_) * 3)
    source.obs[part].data.shape_keys.key_blocks[key].data.foreach_get("co", co)
    now = (np.column_stack([co.reshape(-1, 3)[:, [0, 2]], np.ones(len(at_))]) @ to_px.T)[:, :2]
    return now - source.rest(part), at_


PIECES = ("body", "mouth_00", "knee")
places = {part: blend.grid(part) for part in PIECES}
weights = {"body": on_grid(["body", "mouth_00"], blend), "knee": on_grid(["knee"], blend)}
grass = dict(rest=blend.rest("grass"), weights=blend.weights("grass"))
# the bumps are what LUMPS says
for part in ("body", "mouth_00"):
    for k, ((x, y), _, much) in enumerate(LUMPS):
        off, at_ = moved_by(part, "Fly %d" % (k + 1), blend)
        want = (much * pulls[k])[:, None] * (rest - np.array(from_art(x, y)))
        assert np.abs(want[at_] - off).max() < 0.05, "the bumps aren't rig.py's LUMPS any more"

win = blends["win"] = Blend("win")
win.read()
heads = win.heads
assert set(heads) == set(BONES)
for one in ("idle", "tongue"):
    for b in blends[one].heads:
        assert np.abs(blends[one].heads[b] - heads[b]).max() < 1e-3, "the rigs aren't the same any more: %s's %s" % (one, b)

# the win's own pieces are the tongue's, and its knee's weights; its body's are its own (no hand on it to keep still for)
for part in PIECES:
    assert np.array_equal(win.grid(part), places[part]), "the win's %s has other points" % part
other = on_grid(["knee"], win)
assert set(other) == set(weights["knee"]) and max(np.abs(other[b] - w).max() for b, w in weights["knee"].items()) < 3e-3, "the win's knee's weights aren't the tongue's"
weights["body_win"] = on_grid(["body", "mouth_00"], win)
assert np.allclose(sum(weights["body"].values()), 1) and np.allclose(sum(weights["body_win"].values()), 1)
BODY_OF = lambda animation: "body_win" if animation in ARM_FREE else "body"
# his arm's: as his body's at the shoulder, over to the forearm's bone, that to the hand's (build_scene.py)
on_arm = smooth((ARM_FROM[0] - fine_lines[fine_i]) / (ARM_FROM[0] - ARM_FROM[1]))
on_hand = smooth(((fine_lines[fine_i] - WRIST[0][0]) * WRIST[1][0] + (fine_lines[fine_j] - WRIST[0][1]) * WRIST[1][1] - WRIST[2][0]) / (WRIST[2][1] - WRIST[2][0]))
arm_weights = {b: finer(weights["body_win"][b]) for b in ("head", "jaw")}
free = 1 - arm_weights["head"] - arm_weights["jaw"]
arm_weights |= {b: finer(weights["body_win"][b]) * (1 - on_arm) for b in ("neck", "chest")}
arm_weights |= {"arm": free * on_arm * (1 - on_hand), "hand": free * on_arm * on_hand}
arm_weights["body"] = 1 - sum(arm_weights.values())
arm_points = win.grid("arm", side)
own = win.weights("arm")
for b, w in arm_weights.items():
    assert np.abs(own.get(b, 0) - w[arm_points]).max() < 3e-3, "the arm's weights aren't build_scene.py's any more: " + b
# ... and his belly and his knee give as BELLY and GIVE say
for part, key, want in (("body", "Belly", belly_move), ("body", "Knee", give_move), ("arm", "Knee", finer(give_move[None])[0])):
    off, at_ = moved_by(part, key, win, side if part == "arm" else POINTS)
    assert np.abs(want[at_] - off).max() < 0.05, "%s of his %s isn't rig.py's any more" % (key, part)
assert np.abs(win.rest("grass") - grass["rest"]).max() < 1e-3
# he sighs and sleeps on the win's rig: just its weights, its belly
for name in ("sad", "sleep"):
    one = blends[name] = Blend(name)
    one.read()
    assert set(one.heads) == set(BONES) and max(np.abs(one.heads[b] - heads[b]).max() for b in BONES) < 1e-3, name + "'s rig isn't the win's any more"
    for part, parts, want in (("body", ["body", "mouth_00"], weights["body_win"]), ("knee", ["knee"], weights["knee"])):
        other = on_grid(parts, one)
        assert set(other) == set(want) and max(np.abs(other[b] - w).max() for b, w in want.items()) < 3e-3, "%s's %s's weights aren't the win's" % (name, part)
    assert np.array_equal(one.grid("arm", side), arm_points)
    own = one.weights("arm")
    assert max(np.abs(own.get(b, 0) - w[arm_points]).max() for b, w in arm_weights.items()) < 3e-3, name + "'s arm's weights aren't the win's"
    off, at_ = moved_by("body", "Belly", one)
    assert np.abs(belly_move[at_] - off).max() < 0.05 and np.abs(one.rest("grass") - grass["rest"]).max() < 1e-3 and one.fps == 60
# the idle's own weights are these with the chest's and the neck's on the body
for b, w in idle_weights.items():
    own = sum(weights["body"].get(k, 0) for k in ((b, "chest", "neck") if b == "body" else (b,)))
    assert np.abs(own[idle_ids] - w).max() < 3e-3, "the idle's weights aren't the tongue's: " + b
assert blends["idle"].fps * 2 == blend.fps == win.fps == 60

# ---------------------------------------------------------------- the bumps, as bones
# A point goes with its own bones, and away from the bump's middle as far as that bone's growing takes it: as much of it on the
# bump's bone as the bump pulls it, as much less on the bone that one sits on (its weight may be under 0; they add up to 1)
bumps = []                                                                    # (name, on which bone, which)
full = {part: dict(w) for part, w in weights.items()}
for k, (middle, _, _) in enumerate(LUMPS):
    pull = np.where(pulls[k] > BUMP_LEAST, pulls[k], 0)
    b = max(weights["body"], key=lambda b: (weights["body"][b] * pull).sum())
    bumps.append(("fly_%d" % (k + 1), b, k))
    for part in ("body", "body_win"):                                         # (the win's too: it may start while he chews)
        full[part][b] = full[part][b] - pull
        full[part][bumps[-1][0]] = pull
    heads[bumps[-1][0]] = np.array(from_art(*middle))
# his belly and his knee the same way, in the win; the knee's bone goes down, too
gives = []                                                                    # (name, on which bone, at the most: down px, wider, taller)
for name, (middle, far, much, *_), pull, most in (("belly", BELLY, belly_pull, (0, BELLY[2], BELLY[2])),
                                                  ("knee_give", GIVE, give_pull, (GIVE[2], 0.25 * GIVE[2] / GIVE[1], 0))):
    pull = np.where(pull > BUMP_LEAST, pull, 0)
    b = max(weights["body_win"], key=lambda b: (weights["body_win"][b] * pull).sum())
    gives.append((name, b, most))
    full["body_win"][b] = full["body_win"][b] - pull
    full["body_win"][name] = pull
    heads[name] = np.array(from_art(*middle))
# (his arm on his knee gives with it)
full["arm"] = dict(arm_weights)
full["arm"][gives[1][1]] = full["arm"].get(gives[1][1], 0) - finer(full["body_win"]["knee_give"])
full["arm"]["knee_give"] = finer(full["body_win"]["knee_give"])
full["arm_rest"] = {b: finer(w) for b, w in full["body"].items()}
parent = dict(PARENTS, tongue="head", gulp=None, **{name: b for name, b, _ in [*bumps, *gives]})
heads["gulp"] = np.zeros(2)
heads["tongue"] = (np.linalg.inv(blend.moves["head"][0]) @ blend.moves["tongue"][0])[:2, 2]
order = BONES + ["tongue"] + [b[0] for b in [*bumps, *gives]] + ["gulp"]
index = {b: i + 1 for i, b in enumerate(order)}                               # (Spine's root is 0)

# ---------------------------------------------------------------- each animation's frames
# (of the arm's grid, the part he has: rows and columns)
STUFF_OF = lambda animation: os.path.join(STUFF, "folders", os.path.splitext(os.path.basename(ANIMATIONS[animation][0]))[0], "layers")
boxes = json.load(open(os.path.join(STUFF_OF("win"), "layout.json")))["boxes"]
idle_boxes, sad_boxes, sleep_boxes = (json.load(open(os.path.join(STUFF_OF(a), "layout.json")))["boxes"] for a in ("idle", "sad", "sleep"))
ax0, ay0, ax1, ay1 = boxes["arm"]
arm_j = max(0, np.searchsorted(fine_lines, ay0 - 8) - 1), np.searchsorted(fine_lines, ay1 + 8)
arm_i = max(0, np.searchsorted(fine_lines, ax0 - 8) - 1), np.searchsorted(fine_lines, ax1 + 8)
arm_shape = arm_j[1] - arm_j[0] + 1, arm_i[1] - arm_i[0] + 1
arm_ids = (np.arange(arm_j[0], arm_j[1] + 1)[:, None] * side + np.arange(arm_i[0], arm_i[1] + 1)[None]).ravel()
fine_rest = np.column_stack(from_art(fine_lines[fine_i], fine_lines[fine_j]))
runs = {}
for animation, first, last, loops, blend in [(name, *part, blend) for source, blend in blends.items() for name, *part in PARTS.get(source, ((source, 0, blend.length, ANIMATIONS[source][3]),))]:
    frames = list(range(first, last)) + ([first] if loops else [])
    run = runs[animation] = dict(blend=blend, frames=frames, times=np.arange(len(frames)) / blend.fps)
    run["moves"] = {b: m[frames] for b, m in blend.moves.items()}
    run["lumps"], run["gives"] = blend.lumps[frames], blend.gives[frames]
    # Blender's own way: the bumps first, then the bones
    moved = np.broadcast_to(rest, (len(frames),) + rest.shape).copy()
    for k, ((x, y), _, much) in enumerate(LUMPS):
        moved += run["lumps"][:, k, None, None] * much * pulls[k][None, :, None] * (rest - np.array(from_art(x, y)))[None]
    moved += run["gives"][:, 0, None, None] * belly_move[None] + run["gives"][:, 1, None, None] * give_move[None]
    bend = lambda points, by: sum(np.einsum("fij,fpj->fpi", run["moves"][b][:, :2], np.concatenate([points, np.ones((*points.shape[:2], 1))], 2)) * w[None, :, None]
                                  for b, w in by.items())
    run["body"] = bend(moved, weights[BODY_OF(animation)])
    run["knee"] = bent(rest, weights["knee"], run["moves"])
    # his arm: on its own bones in the win and as he sighs, a part of his body in the others
    run["arm_at"] = finer(run["body"], arm_ids) if animation not in ARM_FREE else bend(
        fine_rest[arm_ids][None] + run["gives"][:, 1, None, None] * finer(give_move[None], arm_ids), {b: w[arm_ids] for b, w in arm_weights.items()})

# ---------------------------------------------------------------- the pictures
regions, inside_of, skin, slots, drawn = {}, {}, {}, [], {}


def layer(name, animation="win"):
    file = os.path.join(STUFF_OF(animation), name + ".png")
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    picture = oiio.ImageInput.open(file, config)
    assert picture, file
    spec = picture.spec()
    pixels = np.asarray(picture.read_image(format="float")).reshape(spec.height, spec.width, spec.nchannels)
    picture.close()
    return pixels


def smaller(pixels, scale):
    pre = pixels.astype(np.float32).copy()
    pre[..., :3] *= pre[..., 3:]
    height, width = pre.shape[:2]
    buf = oiio.ImageBuf(oiio.ImageSpec(width, height, 4, oiio.FLOAT))
    buf.set_pixels(oiio.ROI(), pre)
    w, h = round(width * scale), round(height * scale)
    out = np.clip(oiio.ImageBufAlgo.resize(buf, roi=oiio.ROI(0, w, 0, h, 0, 1, 0, 4)).get_pixels(oiio.FLOAT), 0, 1)
    return np.dstack([np.clip(out[..., :3] / np.maximum(out[..., 3:], 1e-6), 0, 1) * (out[..., 3:] > 0), out[..., 3]])


def cut(name, pixels, origin, lines_=None, scale=SCALE):
    """Puts what shows of a picture on the page; its box (px of the art): x0, y0, x1, y1. A mesh's reaches to the grid lines round it
    (lines_: its first and last row's and column's px), as its cells do: past it they would show the pictures beside it"""
    if lines_ is None:
        ys, xs = np.nonzero(pixels[..., 3] > 0.5 / 255)
        lines_ = origin[1] + ys.min() - 2, origin[1] + ys.max() + 3, origin[0] + xs.min() - 2, origin[0] + xs.max() + 3
    y0, y1, x0, x1 = math.floor(lines_[0]), math.ceil(lines_[1]), math.floor(lines_[2]), math.ceil(lines_[3])
    whole = np.zeros((y1 - y0, x1 - x0, 4), np.float32)
    height, width = pixels.shape[:2]
    a, b = max(y0, origin[1]), min(y1, origin[1] + height)
    c, d = max(x0, origin[0]), min(x1, origin[0] + width)
    whole[a - y0:b - y0, c - x0:d - x0] = pixels[a - origin[1]:b - origin[1], c - origin[0]:d - origin[0]]
    regions[name] = smaller(whole, scale)
    return x0, y0, x1, y1


def slot(name, bone, attachment=None):
    slots.append({"name": name, "bone": bone} | ({"attachment": attachment} if attachment else {}))
    skin.setdefault(name, {})


boxes_cut = {}


def on_art(pixels, origin):
    """What shows of a picture (its colours times its alpha), where it is on the art"""
    out = np.zeros((SIZE, SIZE, 4))
    out[origin[1]:origin[1] + pixels.shape[0], origin[0]:origin[0] + pixels.shape[1]] = pixels * np.dstack([pixels[..., 3:]] * 3 + [np.ones(pixels.shape[:2])])
    return out


def card(slot_name, name, pixels, origin, bone, scale=SCALE):
    """A picture on one bone"""
    if name in SHARED:                                                        # a part of a picture that is there, from a whole px of it on
        whole = SHARED[name]
        x0, y0, x1, y1 = boxes_cut[whole]
        height, width = regions[whole].shape[:2]
        from_ = round((BETWEEN_EYES - x0) * width / (x1 - x0))
        inside_of[name] = whole, from_, 0, width - from_, height
        half, own_ = on_art(layer(whole), boxes[whole]), on_art(pixels, origin)
        half[:, :BETWEEN_EYES] = 0
        assert np.abs(half - own_).max() < 0.002, "%s isn't %s's right half" % (name, whole)
        x0 += from_ * (x1 - x0) / width
    else:
        x0, y0, x1, y1 = boxes_cut[name] = cut(name, pixels, origin, scale=scale)
    (left, top), (right, bottom) = from_art(x0, y0), from_art(x1, y1)
    hx, hy = heads[bone]
    skin[slot_name][name] = {"x": round((left + right) / 2 - hx, 3), "y": round((top + bottom) / 2 - hy, 3),
                             "width": round(right - left, 3), "height": round(top - bottom, 3)}
    drawn[name] = dict(slot=slot_name, corners=np.array([[left, bottom], [left, top], [right, top], [right, bottom]]), bone=bone)


def mesh(path, points, w, tris, box):
    """points: px from the origin; box: the picture's, px of the art"""
    x0, y0, x1, y1 = box
    uvs, vertices = [], []
    for n, (x, y) in enumerate(points):
        uvs += [round((x + ORIGIN[0] - x0) / (x1 - x0), 5), round((ORIGIN[1] - y - y0) / (y1 - y0), 5)]
        on = {b: float(v[n]) for b, v in w.items() if abs(v[n]) > 2e-3}
        on = {b: round(v / sum(on.values()), 4) for b, v in on.items()}
        most = max(on, key=on.get)
        on[most] = round(on[most] + 1 - sum(on.values()), 4)                  # (they add up to 1, or he'd be drawn towards the origin)
        vertices.append(len(on))
        for b, v in on.items():
            vertices += [index[b], *(round(float(q), 1) for q in (x, y) - heads[b]), v]
    assert -1e-4 <= min(uvs) and max(uvs) <= 1.0001, path + "'s mesh reaches out of its picture"
    return {"type": "mesh", "path": path, "uvs": uvs, "triangles": [int(t) for t in np.ravel(tris)], "vertices": vertices,
            "width": int(x1 - x0), "height": int(y1 - y0)}


def pieces(kept_at, triangles, inside=None):
    """The mesh's points and triangles (inside the box or not), as places on the grid"""
    kept = np.array([j * POINTS + i for j, i in kept_at])
    triangles = np.array(triangles).reshape(-1, 3)
    if inside is not None:
        middle = np.array(kept_at)[triangles].mean(1)
        r0, r1, k0, k1 = apart
        in_box = (middle[:, 0] > r0) & (middle[:, 0] < r1) & (middle[:, 1] > k0) & (middle[:, 1] < k1)
        triangles = triangles[in_box == inside]
    used = np.unique(triangles)
    return kept[used], np.searchsorted(used, triangles)


seen = lambda a: a * (a > 0.5 / 255)
body, knee = layer("body"), layer("knee")
assert body.shape == (SIZE, SIZE, 4)
mouths = {step: layer("mouth/mouth_%02d" % step) for step in MOUTHS}
mx0, my0, mx1, my1 = MOUTH_PIC
assert all(m.shape == (my1 - my0, mx1 - mx0, 4) for m in mouths.values())
c0, r0, c1, r1 = MOUTH_CELLS
apart = (r0, r1, c0, c1)
assert set(places["mouth_00"]) == {j * POINTS + i for j in range(r0, r1 + 1) for i in range(c0, c1 + 1)}, "his mouth isn't MOUTH_CELLS any more"
alpha = body[..., 3].copy()
alpha[my0:my1, mx0:mx1] = np.maximum(alpha[my0:my1, mx0:mx1], np.max([m[..., 3] for m in mouths.values()], 0))
# (his knee is behind him: where it alone shows, his own mesh has nothing)
P = np.concatenate([runs[a]["body"] for a in runs]).reshape(-1, POINTS, POINTS, 2)
body_grid = crop_of(seen(alpha), lines, lines, 3)
kept_at, triangles, worst, _ = quadtree_mesh(P[::2], body_grid, showing_cells(alpha, lines, lines, body_grid, 3), TOL, apart)
body_box = cut("body", body, (0, 0), lines[list(body_grid)])

knee_alpha = np.zeros((SIZE, SIZE))
kx0, ky0, kx1, ky1 = boxes["knee"]
knee_alpha[ky0:ky1, kx0:kx1] = knee[..., 3]
K = np.concatenate([runs[a]["knee"] for a in runs]).reshape(-1, POINTS, POINTS, 2)
rows, columns = np.unique(places["knee"] // POINTS), np.unique(places["knee"] % POINTS)
assert len(rows) * len(columns) == len(places["knee"])
knee_grid = (rows[0], rows[-1], max(columns[0], int(np.searchsorted(lines, np.nonzero(knee_alpha.max(0) > 0.5 / 255)[0].min() - 3)) - 1), columns[-1])
knee_kept, knee_triangles, knee_worst, _ = quadtree_mesh(K[::2], knee_grid, showing_cells(knee_alpha, lines, lines, knee_grid, 3), TOL / 2)
knee_box = cut("knee", knee, (kx0, ky0), lines[list(knee_grid)])

arm_pixels = layer("arm")
arm_alpha = np.zeros((SIZE, SIZE))
arm_alpha[ay0:ay1, ax0:ax1] = arm_pixels[..., 3]
arm_x, arm_y = fine_lines[arm_i[0]:arm_i[1] + 1], fine_lines[arm_j[0]:arm_j[1] + 1]
arm_grid = crop_of(seen(arm_alpha), arm_x, arm_y, 2)
A = np.concatenate([runs[a]["arm_at"][::2] for a in runs]).reshape(-1, *arm_shape, 2)
arm_kept, arm_triangles, arm_worst, _ = quadtree_mesh(A, arm_grid, showing_cells(arm_alpha, arm_x, arm_y, arm_grid, 2), TOL)
arm_box = cut("arm", arm_pixels, (ax0, ay0), (*arm_y[list(arm_grid[:2])], *arm_x[list(arm_grid[2:])]))

slot("knee", "root", "knee")
ids, tris = pieces(knee_kept, knee_triangles)
skin["knee"]["knee"] = mesh("knee", rest[ids], {b: w[ids] for b, w in full["knee"].items()}, tris, knee_box)
drawn["knee"] = dict(slot="knee", ids=ids, of="knee")
slot("body", "root", "body")
ids, tris = pieces(kept_at, triangles, inside=False)
for name in ("body", "body_win"):
    skin["body"][name] = mesh("body", rest[ids], {b: w[ids] for b, w in full[name].items()}, tris, body_box)
    drawn[name] = dict(slot="body", ids=ids, of="body")
slot("mouth", "root", "mouth_00")
ids, tris = pieces(kept_at, triangles, inside=True)
for step in MOUTHS:
    regions["mouth_%02d" % step] = smaller(mouths[step], MOUTH_SCALE)
for of, ending in (("body", ""), ("body_win", "_win")):
    mouth_w = {b: w[ids] for b, w in full[of].items()}
    skin["mouth"]["mouth_00" + ending] = mesh("body", rest[ids], mouth_w, tris, body_box)   # (shut: his own picture)
    for step in MOUTHS:
        name = "mouth_%02d" % step
        if step == MOUTHS[0]:
            skin["mouth"][name + ending] = mesh(name, rest[ids], mouth_w, tris, MOUTH_PIC)
        else:
            skin["mouth"][name + ending] = {"type": "linkedmesh", "path": name, "parent": "mouth_%02d%s" % (MOUTHS[0], ending), "width": mx1 - mx0, "height": my1 - my0}
    for step in (0, *MOUTHS):
        drawn["mouth_%02d%s" % (step, ending)] = dict(slot="mouth", ids=ids, of="body")

# his dropping smile and his sigh, over his shut mouth: the triangles anything changes in, each with the whole of him that is there
slot("glum", "root")
more = set()                                                                  # (the pictures only `sad` and his sleep show)
of_all = np.array(triangles).reshape(-1, 3)
corners_ = np.array(kept_at)[of_all]                                          # (triangles x 3 x row, column)
reach_y, reach_x = lines[corners_[..., 0]], lines[corners_[..., 1]]
for names in ({"glum_%02d" % s: ("mouth_g%02d_o00" % s, "sad") for s in GLUMS},
              {"sigh_%02d" % s: ("mouth_g40_o%02d" % s, "sad") for s in SIGHS} | {"open_%02d" % s: ("mouth_g16_o%02d" % s, "sleep") for s in OPENS}):
    his = {}
    for name, (file, of) in names.items():
        piece_ = layer("mouth/" + file, of)
        assert piece_.shape == (SAD_PIC[3] - SAD_PIC[1], SAD_PIC[2] - SAD_PIC[0], 4)
        his[name] = body.copy()
        his[name][SAD_PIC[1]:SAD_PIC[3], SAD_PIC[0]:SAD_PIC[2]] = piece_
    changes = np.max([np.abs(on_art(p, (0, 0)) - on_art(body, (0, 0))).max(2) for p in his.values()], 0) > 1.5 / 255
    # (a triangle's box holds a change)
    count = np.pad(changes.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    y0, y1, x0, x1 = (np.clip(v, 0, SIZE).astype(int) for v in (np.floor(reach_y.min(1)) - 1, np.ceil(reach_y.max(1)) + 1, np.floor(reach_x.min(1)) - 1, np.ceil(reach_x.max(1)) + 1))
    mine = of_all[(count[y1, x1] - count[y0, x1] - count[y1, x0] + count[y0, x0]) > 0]
    used = np.unique(mine)
    ids = np.array([kept_at[k][0] * POINTS + kept_at[k][1] for k in used])
    box_lines = art_y[ids].min(), art_y[ids].max(), art_x[ids].min(), art_x[ids].max()
    first = None
    for name, picture in his.items():
        more.add(name)
        box = cut(name, picture, (0, 0), box_lines, SCALE if name == "glum_40" else MOUTH_SCALE)       # (he keeps that one up for 2 s)
        size = {"width": box[2] - box[0], "height": box[3] - box[1]}
        if first is None:
            first = name
            skin["glum"][name] = mesh(name, rest[ids], {b: w[ids] for b, w in full["body_win"].items()}, np.searchsorted(used, mine), box)
        else:
            skin["glum"][name] = {"type": "linkedmesh", "path": name, "parent": first} | size
        drawn[name] = dict(slot="glum", ids=ids, of="body")
    ys, xs = np.nonzero(changes)
    print("%s: changes x %d .. %d, y %d .. %d; pictures x %d .. %d, y %d .. %d of the art, %d points; him there %.3f opaque" % (
        first[:4], xs.min(), xs.max(), ys.min(), ys.max(), box[0], box[2], box[1], box[3], len(ids), (body[..., 3][changes] > 0.999).mean()))

slot("gulp", "gulp")
fold = layer("gulp", "tongue")
regions["gulp"] = smaller(fold, SCALE)
skin["gulp"]["gulp"] = {"width": fold.shape[1], "height": fold.shape[0]}
for slot_name, names, bone, at_rest in (("wide_white", [w + "_white" for w in WIDE], "head", None),
                                        ("pupil_L", ["pupil_L"], "pupil_L", "pupil_L"), ("pupil_R", ["pupil_R"], "pupil_R", "pupil_R"),
                                        ("eye_top", ["eye_top"], "head", "eye_top"), ("wide_top", [w + "_top" for w in WIDE], "head", None),
                                        ("lid", LIDS + list(SLEEPY), "head", None)):
    slot(slot_name, bone, at_rest)
    for name in names:
        theirs = SLEEPY.get(name, name)
        of, its = ("sleep", sleep_boxes) if name in SLEEPY else next((a, b) for a, b in (("win", boxes), ("sad", sad_boxes), ("idle", idle_boxes)) if name in b)
        # (his sad eyes on their way there, and his lids on their way down, are only a moment, too)
        moment = of == "sad" and "sad4" not in name or of == "sleep" and theirs != "lid100"
        card(slot_name, name, layer(theirs, of), its[theirs][:2], bone, MOUTH_SCALE if moment else SCALE)
        more |= {name} if of in ("sad", "sleep") else set()

# his arm
slot("arm", "root", "arm_rest")
kept_arm = np.array([j * arm_shape[1] + i for j, i in arm_kept])
arm_tris = np.array(arm_triangles).reshape(-1, 3)
for name in ("arm", "arm_rest"):
    ids = arm_ids[kept_arm]
    skin["arm"][name] = mesh("arm", fine_rest[ids], {b: w[ids] for b, w in full[name].items()}, arm_tris, arm_box)
    drawn[name] = dict(slot="arm", ids=kept_arm, of="arm_at")

# the cattail
stalk = layer("grass")
gx_, gy_ = np.unique(np.round(grass["rest"][:, 0], 3)), np.unique(np.round(grass["rest"][:, 1], 3))[::-1]
stalk_grid = np.empty((len(gy_), len(gx_)), int)
stalk_grid[np.searchsorted(-gy_, -np.round(grass["rest"][:, 1], 3)), np.searchsorted(gx_, np.round(grass["rest"][:, 0], 3))] = np.arange(len(grass["rest"]))
X, Y = (np.linspace(0, n, len(g)) for n, g in ((stalk.shape[1], gx_), (stalk.shape[0], gy_)))
stalk_cut = crop_of(seen(stalk[..., 3]), X, Y, 3)
stalk_points = np.concatenate([bent(grass["rest"], grass["weights"], run["moves"]) for run in runs.values()])
at_, stalk_tris, stalk_worst, _ = quadtree_mesh(stalk_points[::2][:, stalk_grid], stalk_cut, showing_cells(stalk[..., 3], X, Y, stalk_cut, 3), TOL / 2)
stalk_kept = np.array([stalk_grid[j, i] for j, i in at_])
sx, sy = boxes["grass"][:2]
stalk_box = cut("grass", stalk, (sx, sy), (sy + Y[stalk_cut[0]], sy + Y[stalk_cut[1]], sx + X[stalk_cut[2]], sx + X[stalk_cut[3]]))
slot("grass", "root", "grass")
skin["grass"]["grass"] = mesh("grass", grass["rest"][stalk_kept], {b: w[stalk_kept] for b, w in grass["weights"].items()}, stalk_tris, stalk_box)
drawn["grass"] = dict(slot="grass", stalk=stalk_kept)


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
        out["scale"] = timeline(times, poses[:, 3:], KEY_TOL / reach, ["x", "y"], 5)
    return out


rested = lambda b: np.array([[1, 0, heads[b][0]], [0, 1, heads[b][1]], [0, 0, 1]])
reaches = {"root": 700, "body": 900, "chest": 700, "neck": 600, "head": 560, "jaw": 300, "grass": 260, "grass_tip": 150, "pupil_L": 45, "pupil_R": 45, "tongue": 100, "arm": 480, "hand": 340}
bones = [{"name": "root"}]
for b in order:
    p = parent.get(b)
    x, y = heads[b] - (heads[p] if p else 0)
    bones.append({"name": NAMES.get(b, b), "parent": NAMES.get(p, p) if p else "root"} | {k: round(float(v), 3) for k, v in (("x", x), ("y", y)) if abs(v) > 5e-4})


def turns(times, names):
    """A slot's pictures, by name, as they change"""
    return [timed(times[i], name=n) for i, n in enumerate(names) if i == 0 or n != names[i - 1]]


nearest = lambda step: 0 if step == 0 else min(MOUTHS, key=lambda m: (abs(m - step), m))
# (the slots whose pictures change -> what a run calls them)
SHOWN = {"body": "whole"} | {s: s for s in ("mouth", "glum", "gulp", "lid", "wide_white", "wide_top", "eye_top", "arm")}
animations, notes = {}, []
for animation, run in runs.items():
    times, frames, blend = run["times"], run["frames"], run["blend"]
    world = {b: run["moves"][b] @ rested(b) for b in BONES}
    if "tongue" in run["moves"]:
        world["tongue"] = run["moves"]["tongue"]
    keys = {}
    for b in world:
        local = np.linalg.inv(world[parent[b]]) @ world[b] if parent[b] else world[b]
        poses = taken_apart(local) - np.append(heads[b] - (heads[parent[b]] if parent[b] else 0), [0, 0, 0])
        if found := bone_keys(times, poses, reaches[b]):
            keys[NAMES.get(b, b)] = found
    for name, b, k in bumps:
        size = 1 + run["lumps"][:, k:k + 1] * LUMPS[k][2]
        if np.abs(size - 1).max() > 1e-4:
            keys[name] = {"scale": timeline(times, np.repeat(size, 2, 1), 0.002, ["x", "y"], 4)}
    for g, (name, b, (down, wider, taller)) in enumerate(gives):
        much = run["gives"][:, g:g + 1]
        if np.abs(much).max() > 1e-4:
            keys[name] = {"scale": timeline(times, 1 + much * [[wider, taller]], 0.0005, ["x", "y"], 5)}
            if down:
                keys[name]["translate"] = timeline(times, much * [[0, -down]], KEY_TOL / 2, ["x", "y"], 2)
    shown = lambda names: [next((n for n in names if n in blend.shown and blend.shown[n][i]), None) for i in frames]
    steps = [k for k in blend.shown if k.startswith("mouth_")]
    glum = [(int(n[7:9]), int(n[11:13])) if n and "_g" in n else (0, 0) for n in shown(steps)]
    kind, down, opens = ("open", 16, OPENS) if animation in ASLEEP else ("sigh", 40, SIGHS)
    assert all(g == down for g, o in glum if o)
    run["glum"] = ["%s_%02d" % (kind, min(opens, key=lambda s: abs(s - o))) if o else "glum_%02d" % min(GLUMS, key=lambda s: abs(s - g)) if g else None for g, o in glum]
    run["mouth"] = ["mouth_%02d%s" % (nearest(int(n[6:]) if n and "_g" not in n else 0), "_win" if animation in ARM_FREE else "") for n in shown(steps)]
    run["whole"] = [BODY_OF(animation)] * len(frames)
    run["lid"], run["eye_top"] = shown(LIDS), shown(["eye_top"])
    if animation in ASLEEP:
        ours = {theirs: name for name, theirs in SLEEPY.items()}
        run["lid"] = [ours.get(n) for n in shown(list(ours))]
    run["wide_white"], run["wide_top"] = shown([w + "_white" for w in WIDE]), shown([w + "_top" for w in WIDE])
    if "gulp" in blend.shown:
        on = np.nonzero(blend.shown["gulp"])[0]
        assert len(on) == on[-1] - on[0] + 1
        poses, t = taken_apart(run["moves"]["gulp"][on]), times[on]
        keys["gulp"] = {"translate": timeline(t, poses[:, :2], KEY_TOL * 2, ["x", "y"], 2), "scale": timeline(t, poses[:, 3:], 0.006, ["x", "y"], 4),
                        "rotate": timeline(t, poses[:, 2:3], 0.5, ["value"], 2)}
    run["gulp"] = ["gulp" if "gulp" in blend.shown and blend.shown["gulp"][i] else None for i in frames]
    run["arm"] = ["arm" if animation in ARM_FREE else "arm_rest"] * len(frames)
    slot_keys = {s: {"attachment": turns(times, run[k])} for s, k in SHOWN.items()}
    animations[animation] = {"slots": slot_keys, "bones": keys}
    notes.append("%s %.3f s, %d keys" % (animation, times[-1], sum(len(k) for s in (*keys.values(), *slot_keys.values()) for k in s.values())))
assert {n.removesuffix("_win") for run in runs.values() for n in run["mouth"]} == {"mouth_%02d" % s for s in (0, *MOUTHS)}, "MOUTHS nobody uses"
assert {n for n in runs["sad"]["glum"] if n} == {"glum_%02d" % s for s in GLUMS} | {"sigh_%02d" % s for s in SIGHS}, "GLUMS or SIGHS nobody uses"
assert {n for a in ASLEEP for n in runs[a]["glum"] if n and "open" in n} == {"open_%02d" % s for s in OPENS}, "OPENS nobody uses"

# all the others start and end on the idle's first frame, his sleep's on each other's
there = alpha[np.minimum(art_y, SIZE - 1).astype(int), np.minimum(art_x, SIZE - 1).astype(int)] > 0
arm_there = arm_alpha[np.minimum(fine_lines[fine_j], SIZE - 1).astype(int), np.minimum(fine_lines[fine_i], SIZE - 1).astype(int)] > 0
for animation, i, other in [(a, i, "idle") for a in ("tongue", "win", "sad") for i in (0, -1)] + [
        ("fall_asleep", 0, "idle"), ("fall_asleep", -1, "asleep"), ("asleep", -1, "asleep"), ("wake_up", 0, "asleep"), ("wake_up", -1, "idle")]:
    # (the win's arm has no share in his feet, as his body has under his hand: 0.13 px there)
    for part, on, most in (("body", there, 0.05), ("arm_at", arm_there[arm_ids], 0.2)):
        off = np.hypot(*(runs[animation][part][i] - runs[other][part][0]).T)[on].max()
        assert off < most, "%s isn't on %s's first frame where it should be: his %s %.3f px off" % (animation, other, part, off)
    assert all((runs[animation][s][i] or "").removesuffix("_win") == (runs[other][s][0] or "").removesuffix("_win") for s in ("mouth", "glum", "lid", "eye_top", "wide_top", "wide_white", "gulp")), \
        "%s and %s show other pictures where they meet" % (animation, other)

# ---------------------------------------------------------------- how far it is from Blender's
for animation, run in runs.items():
    worst_ = {}
    for n, i in enumerate(run["frames"]):
        for part, now in run["blend"].seen.get(i, {}).items():
            if part == "grass":
                mine = bent(grass["rest"], grass["weights"], {k: run["moves"][k][n:n + 1] for k in grass["weights"]})[0]
            elif part in ("body", "knee"):
                ids = run["blend"].places[part]
                mine, now = run[part][n][ids][there[ids]], now[there[ids]]
            elif part == "arm":
                at_ = np.searchsorted(arm_ids, arm_points)
                on = (at_ < len(arm_ids)) & (arm_ids[np.minimum(at_, len(arm_ids) - 1)] == arm_points) & arm_there[arm_points]
                assert on.sum() == arm_there[arm_points].sum()
                mine, now = run["arm_at"][n][at_[on]], now[on]
            else:
                continue
            worst_[part] = max(worst_.get(part, 0), np.hypot(*(mine - now).T).max())
    print("AGAINST BLENDER %-7s %s" % (animation, ", ".join("%s %.3f px" % q for q in worst_.items())))
    assert max(worst_.values()) < 0.3
# ... and the tongue's place from what the .blend's own scripts wrote
told = json.load(open(os.path.join(STUFF, "folders", "frog_tongue", "export", "frog_tongue_tongue_point.json")))["frames"]
mine = blends["tongue"].moves["tongue"][:, :2, 2]
off = np.hypot(*(np.array([[f["x"] - 334 - ORIGIN[0], ORIGIN[1] - f["y"]] for f in told]) - mine).T).max()
print("THE TONGUE'S PLACE %.2f px from frog_tongue_tongue_point.json; from x %.0f to %.0f, y %.0f to %.0f" % (off, *(v for a in mine.T for v in (a.min(), a.max()))))
assert off < 0.2
for animation in runs:
    run = runs[animation]
    reach = np.concatenate([run["body"][:, there].reshape(-1, 2), run["arm_at"][:, arm_there[arm_ids]].reshape(-1, 2), bent(grass["rest"], grass["weights"], run["moves"]).reshape(-1, 2)])
    print("HE REACHES x %.0f .. %.0f, y %.0f .. %.0f in %s" % (reach[:, 0].min(), reach[:, 0].max(), reach[:, 1].min(), reach[:, 1].max(), animation))

# ---------------------------------------------------------------- where the pictures go on the page, then what's written
pages = []                                                                    # (file, picture -> x, y, w, h, how high)
for file, names in (("frog.webp", set(regions) - more), ("frog-more.webp", more)):
    orders = [sorted(names, key=key) for key in (
        lambda n: (-regions[n].shape[0], n), lambda n: (-regions[n].shape[1], n), lambda n: (-regions[n].shape[0] * regions[n].shape[1], n))]
    placed, height = min((skyline_pack([(n, regions[n]) for n in o], PAGE_W) for o in orders), key=lambda p: p[1])
    assert height <= PAGE_MOST, "%s's pictures don't fit it: %d px high" % (file, height)
    pages.append((file, placed, -(-height // 4) * 4))

left, bottom = from_art(body_box[0], body_box[3])
skeleton = {
    "skeleton": {"spine": "4.2.40", "x": float(left), "y": float(bottom), "width": body_box[2] - body_box[0], "height": body_box[3] - body_box[1], "fps": 60},
    "bones": bones, "slots": slots, "skins": [{"name": "default", "attachments": skin}], "animations": animations}
os.makedirs(OUT, exist_ok=True)
path = os.path.join(OUT, "frog.json")
with open(path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(skeleton, f, separators=(",", ":"))
print("FROG %d bones, %d slots, %d + %d + %d + %d points of Blender's %d (within %.2f, %.2f, %.2f, %.2f px), %d KB; %s" % (
    len(bones), len(slots), len(kept_at), len(knee_kept), len(arm_kept), len(stalk_kept), len(rest) + len(arm_points) + len(grass["rest"]), worst, knee_worst, arm_worst, stalk_worst,
    os.path.getsize(path) // 1024, "; ".join(notes)))

# ---------------------------------------------------------------- the page
atlas = []
for file, placed, page_h in pages:
    page = np.zeros((page_h, PAGE_W, 4))
    for name, (x, y, w, h) in placed.items():
        page[y:y + h, x:x + w] = regions[name]
    spec = oiio.ImageSpec(PAGE_W, page_h, 4, oiio.UINT8)
    spec.attribute("oiio:UnassociatedAlpha", 1)
    spec.attribute("compression", "webp:%d" % QUALITY)
    out = oiio.ImageOutput.create(os.path.join(OUT, file))
    assert out.open(os.path.join(OUT, file), spec), out.geterror()
    out.write_image(np.clip(np.round(page * 255), 0, 255).astype(np.uint8).copy())
    out.close()
    where = dict(placed) | {n: (placed[whole][0] + x, placed[whole][1] + y, w, h) for n, (whole, x, y, w, h) in inside_of.items() if whole in placed}
    atlas.append("%s\n\tsize: %d, %d\n\tfilter: Linear, Linear\n" % (file, PAGE_W, page_h) + "".join("%s\n\tbounds: %d, %d, %d, %d\n" % ((n,) + where[n]) for n in sorted(where)))
    print("PAGE %s %d x %d, %d pictures, %.2f of it used, %.0f KB" % (
        file, PAGE_W, page_h, len(placed), sum(regions[n].shape[0] * regions[n].shape[1] for n in placed) / PAGE_W / page_h, os.path.getsize(os.path.join(OUT, file)) / 1024))
# (all of him, and just what `tongue` shows)
of_tongue = {s: {k.get("name") for k in v["attachment"]} for s, v in animations["tongue"]["slots"].items()}
peek_skin = {}
for s in slots:
    has = skin[s["name"]]
    names = of_tongue.get(s["name"], {s.get("attachment")}) & set(has)
    names |= {has[n]["parent"] for n in names if "parent" in has[n]}
    peek_skin[s["name"]] = {n: has[n] for n in has if n in names}
shown_ = {a.get("path", n) for v in peek_skin.values() for n, a in v.items()}
assert shown_ <= set(pages[0][1]) | set(inside_of), "the tongue shot shows some of the second page: %s" % sorted(shown_ - set(pages[0][1]))
peek = skeleton | {"slots": [{k: v for k, v in s.items() if k != "attachment" or v in peek_skin[s["name"]]} for s in slots],
                   "skins": [{"name": "default", "attachments": peek_skin}], "animations": {"tongue": animations["tongue"]}}
with open(os.path.join(OUT, "frog-peek.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(peek, f, separators=(",", ":"))
for name, of in (("frog.atlas", atlas), ("frog-peek.atlas", atlas[:1])):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(of))
print("FOR THE TONGUE SHOT ALONE %d KB, %d of %d pictures" % (os.path.getsize(os.path.join(OUT, "frog-peek.json")) // 1024, len(shown_), sum(len(v) for v in skin.values())))

if args:                                                                      # Blender's own, at the points Spine has
    check = {}
    for animation, run in runs.items():
        out = check[animation] = {}
        for n in range(0, len(run["frames"]), CHECK_EVERY):
            now = {}
            for name, d in drawn.items():
                if "ids" in d:
                    where = run[d["of"]][n][d["ids"]]
                elif "stalk" in d:
                    where = bent(grass["rest"][d["stalk"]], {b: w[d["stalk"]] for b, w in grass["weights"].items()}, {b: run["moves"][b][n:n + 1] for b in grass["weights"]})[0]
                else:
                    where = bent(d["corners"], {d["bone"]: np.ones(4)}, {d["bone"]: run["moves"][d["bone"]][n:n + 1]})[0]
                now[name] = np.round(where, 3).ravel().tolist()
            if run["gulp"][n]:
                (w, h), m = fold.shape[1::-1], run["moves"]["gulp"][n]
                now["gulp"] = np.round((np.array([[-w, -h, 2], [-w, h, 2], [w, h, 2], [w, -h, 2]]) / 2 @ m.T)[:, :2], 3).ravel().tolist()
            shows = {s: run[k][n] for s, k in SHOWN.items()}
            shows |= {k: k for k in ("knee", "grass", "pupil_L", "pupil_R")}
            tongue_ = run["moves"]["tongue"][n] if "tongue" in run["moves"] else None
            out[round(float(run["times"][n]), 5)] = {"points": now, "shows": shows, "tongue": None if tongue_ is None else np.round(tongue_, 5).tolist()}
    json.dump(check, open(args[0], "w"))
    print("CHECK", args[0])
