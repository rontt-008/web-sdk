"""LSD Bunny's bunny as a Spine 4.2 skeleton, from the user's drawing (bunny.webp, a lossless copy of their bunny.png,
already cut out). Writes static/assets/spines/bunny/bunny.json, bunny.atlas and bunny.webp. What it does, its animations,
is worked out in bunny-motion.py.

The rig (places in source px of the drawing, 1024x1536, y down; Spine's units are source px too, y up, from ORIGIN):
- The drawing, in the light of the game's room (LAMP...), is cut into layers that hang over each other, back to front:
  the shade on the floor between its feet (FLOOR), the body, its other arm, the throwing arm, the jaw, the teeth, the head,
  the ears' floppy ends (flap_L, flap_R) and the tongue with its drool. What a layer hides is painted in behind it (the ears' insides, the mouth behind the teeth and the tongue,
  the neck behind the chin), so the parts swing about without tearing or smearing.
- The jaw is all of the head that is under the upper lip, between the mouth's corners (MOUTH), with the mouth's inside.
  It shuts by going up behind the muzzle (the bone `shut`), the two big teeth staying out over it.
- Each layer is a weighted grid mesh (GRIDS): its points follow the bones they are near (shares), blended softly, so it
  bends without seams. The bones (BONES): the legs are on `root` but for their knees and feet (`foot_*`); the body's on
  `hips` and `chest`, the head's on `head`, `jaw`, `shut`, `teeth`, `brow`, `tuft`, `cheek_*` and `pop_*` (the eyes,
  swelling), and a chain each up the ears, over their folds to the tips (`ear_*`, `ear_*2` ... `ear_*4`), and down the
  tongue to the drool.
- The spiral eyes are holes in the head, their edge the inside of the drawn outline (found from the spirals' colours).
  Under each turns a new spiral in the drawing's own two colours with a pencil grain (the drawn one can't turn: it is no
  circle), on `eye_*_spin`, whose parent `eye_*` is turned to the eye's ellipse and squashed to it (scaleY =
  minor/major), so the spiral winds and turns oval, as drawn. For the glow, see-through at rest: the same spiral alight
  over it (`eye_*_lit`), violet light on the fur round the eye (`eye_*_halo`) and a bloom over it all (`eye_*_bloom`).
  And for when they pop out of its head: the dark socket in the eye's place, and the eye as a ball with its spiral
  (`ball_*`) and its ink (`rim_*`) on a stalk that bends (`stalk_*`; popped_out).
- The throwing arm (its right, the board's side in the game): the body has it taken out (from the user's redrawing
  without it, bunny-no-arm.png, patched in where it was), and in its place is its other arm, cut out of the drawing and
  mirrored, so the two match: on `arm`, `forearm` and `hand`, and a bone at each joint that turns half as far
  (`shoulder`, `elbow`, `wrist`); at rest on its hip as drawn. What it throws is the game's to draw: the slot `held` (on
  the bone `grip`, in its fist, behind it) has a point attachment while it holds it, and `thrown` (on `flight`) while it
  flies off after it lets go; the game puts its picture there.
- Its other arm is a part of its own too, on `arm_L`, `forearm_L` and `hand_L`. Raised, both arms are other pictures (see
  RAISED_HALF): `raised` behind the body and, from the elbow on, `fist` over everything (and those with `_L`).

Run with any Python with numpy and Pillow (e.g. math-sdk's env): python bunny-spine.py
"""
import importlib.util, json, math, os
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "bunny.webp")
OUT_DIR = os.path.join(HERE, "..", "static", "assets", "spines", "bunny")
NAME = "bunny"

SPINE_VERSION = "4.2.40"
ORIGIN = (512, 1500)   # the skeleton's root, in source px: between the feet, on the ground
BODY_SCALE = 0.6       # the drawing's size in the atlas (it shows at ~0.3-0.45 of its source size in the game)
EYE_SCALE = 0.8        # the eyes' size in the atlas
PAD = 4                # px between the atlas's pictures
PAGE_W = 1024
SPIRAL_TURNS = 3.2     # how many times each spiral's bands wind from its middle to the ellipse's edge

# The bones: name, parent, where (source px). The eyes' and the throwing arm's come after them, once they are measured.
BONES = [
    ("root", None, ORIGIN),
    ("foot_L", "root", (275, 1350)),
    ("foot_R", "root", (560, 1350)),
    ("hips", "root", (505, 1190)),
    ("knee_L", "root", (290, 1255)),
    ("knee_R", "root", (565, 1262)),
    ("chest", "hips", (490, 1010)),
    ("head", "chest", (470, 805)),
    ("jaw", "head", (470, 740)),
    ("shut", "jaw", (470, 740)),
    ("teeth", "head", (526, 634)),
    ("tongue_root", "jaw", (395, 702)),
    ("tongue", "tongue_root", (415, 700)),
    ("tongue_tip", "tongue", (452, 752)),
    ("drool", "tongue_tip", (434, 812)),
    ("brow", "head", (445, 415)),
    ("tuft", "head", (585, 455)),
    ("cheek_L", "head", (265, 620)),
    ("cheek_R", "head", (700, 680)),
    ("ear_L", "head", (440, 405)),
    ("ear_L2", "ear_L", (462, 235)),
    ("ear_L3", "ear_L2", (452, 80)),
    ("ear_L4", "ear_L3", (300, 190)),
    ("ear_R", "head", (625, 440)),
    ("ear_R2", "ear_R", (690, 325)),
    ("ear_R3", "ear_R2", (775, 215)),
    ("ear_R4", "ear_R3", (855, 400)),
]
# where each flap's tip is: its bones run from the fold (ear_*3) through ear_*4 to there
TIPS = {"L": (160, 380), "R": (930, 620)}

# The layers, back to front: the cells of their meshes, in source px
GRIDS = {"body": 24, "arm": 10, "arm_L": 10, "jaw": 12, "head": 24, "flap_L": 20, "flap_R": 20, "tongue": 12, "raised": 18,
         "raised_L": 18, "fist": 18, "fist_L": 18}
# Where they are cut (source px): the ears' floppy ends inside FLAPS, the head everything above HEAD_EDGE (the line of
# its chin), the tongue with its drool inside TONGUE, all along the middle of the drawing's ink
FLAPS = {
    "flap_L": [(449, 82), (447, 90), (441, 108), (437, 121), (432, 127), (420, 141), (405, 158), (390, 176), (378, 191),
               (365, 207), (352, 223), (343, 235), (338, 238), (334, 227), (330, 222), (325, 229), (315, 241),
               (305, 256), (300, 264), (285, 284), (285, 425), (110, 430), (55, 310), (60, 230), (190, 60), (330, -5),
               (470, -5), (530, 50), (535, 95), (500, 92)],
    "flap_R": [(752, 218), (748, 232), (748, 262), (749, 276), (752, 300), (755, 340), (757, 362), (757, 400),
               (758, 428), (752, 440), (750, 470), (752, 520), (780, 620), (900, 690), (1015, 690), (1023, 500),
               (1015, 380), (900, 250), (850, 170), (810, 135), (700, 135), (690, 150), (745, 205)],
}
HEAD_EDGE = [(0, 770), (225, 770), (262, 779), (290, 783), (303, 781), (320, 783), (345, 782), (362, 785), (380, 795),
             (392, 803), (402, 811), (420, 818), (450, 821), (480, 821), (500, 819), (520, 819), (540, 822), (560, 825),
             (580, 820), (601, 813), (620, 805), (633, 800), (636, 817), (641, 820), (650, 812), (672, 802), (700, 785),
             (760, 760), (1023, 760)]
TONGUE = [(372, 690), (380, 703), (390, 719), (400, 730), (403, 740), (399, 748), (396, 772), (400, 792), (411, 808),
          (424, 816), (424, 830), (418, 850), (413, 868), (418, 885), (433, 895), (447, 886), (452, 868), (447, 845),
          (447, 826), (470, 824), (492, 809), (504, 786), (507, 760), (502, 734), (489, 714), (470, 704), (456, 697),
          (439, 679), (410, 671), (385, 675), (370, 685)]
# What goes on behind each flap: the ear's inside, up to `outline` (drawn there in ink; `closed` round to the fold),
# `deep` px in from its edge at most. At its `fold` the ear is the same fur as the flap. All of it is inside `box`.
BEHIND_FLAPS = {
    "flap_L": {"outline": [(296, 266), (312, 214), (342, 158), (382, 108), (430, 66)],
               "closed": [(470, 40), (470, 300), (300, 300)], "deep": 110, "box": (230, 20, 560, 330),
               "fold": [(449, 100), (425, 60), (420, -5), (560, -5), (560, 140), (500, 140)]},
    "flap_R": {"outline": [(752, 424), (790, 398), (812, 352), (818, 296), (806, 240), (786, 200)],
               "closed": [(740, 180), (740, 440)], "deep": 90, "box": (690, 130, 900, 480),
               "fold": [(752, 235), (690, 215), (640, 130), (800, 130), (800, 200)]},
}
# The neck goes on NECK_DEEP px behind the chin, inside NECK_BOX (right of NO_NECK's x and above its y there is none)
# and between its two sides (NECK, from the shoulders up: their outlines), in the chin's shadow: its colours just under
# it and up behind it
NECK_BOX = (180, 690, 720, 850)
NECK_DEEP = 100
NO_NECK = (588, 850)
NECK = ([(314, 786), (330, 772), (343, 750), (350, 725), (353, 690)],
        [(548, 826), (536, 806), (527, 780), (522, 745), (520, 690)])
NECK_COLOURS = ((0.36, 0.25, 0.55), (0.17, 0.10, 0.30))
# Behind the tongue, inside TONGUE_BOX, in the drawing's colours: the chest, the chin, the line under it (the jaw's),
# the inside of the mouth, in pencil strokes like the rest of it (where it shows, in MOUTH_BOX), and the lower lip's
# line
TONGUE_BOX = (350, 650, 530, 910)
CHEST_COLOUR = (0.80, 0.71, 0.76)
CHIN_BEHIND = [(350, 650), (530, 650), (530, 812), (480, 815), (450, 813), (420, 806), (395, 798), (350, 780)]
CHIN_COLOUR = (0.86, 0.78, 0.82)
JAW_LINE = [(390, 799), (404, 806), (425, 813), (450, 816), (480, 816), (505, 814)]
LIP_LINE = [(364, 681), (375, 701), (388, 721), (402, 737), (418, 754), (445, 767), (475, 770), (503, 764), (516, 761)]
LINE_WIDTH = 13
LINE_COLOUR = (0.27, 0.21, 0.22)
MOUTH_BEHIND = [(350, 650), (530, 650), (530, 762), (505, 766), (475, 771), (445, 768), (415, 755), (395, 738),
                (372, 700)]
MOUTH_BOX = (340, 600, 640, 760)

# where on the head each ear stands (polygons in source px, softened by FEATHER px)
EARS = {
    "L": [(300, 0), (560, 0), (535, 200), (505, 330), (497, 372), (440, 402), (385, 425), (270, 330), (270, 0)],
    "R": [(585, 335), (600, 250), (690, 130), (830, 130), (830, 470), (700, 500), (655, 500), (630, 470), (604, 440),
          (625, 395), (640, 375), (610, 350)],
}
FEATHER = 6
# The mouth (source px): the middle of its upper and of its lower lip's line, from corner to corner, and of the ink
# round its two big teeth, down from the lip and back up to it. The jaw is what is under the upper lip's line, from its
# corners down to the chin, JAW_WIDER px further out for each px down; the mouth's inside goes on BEHIND_LIP px up behind
# the lip, and all of it JAW_LAP px under the head beside it.
MOUTH = {
    "upper": [(337, 592), (345, 599), (364, 613), (380, 624), (400, 633), (420, 639), (440, 641), (460, 641), (480, 639),
              (500, 636), (520, 632), (538, 628), (550, 639), (564, 652), (580, 666), (600, 678), (620, 685), (640, 682),
              (656, 675), (668, 668)],
    "lower": [(337, 592), (342, 609), (350, 640), (364, 680), (375, 701), (390, 722), (402, 736), (420, 756), (440, 766),
              (475, 770), (503, 763), (520, 760), (548, 756), (580, 741), (600, 730), (620, 715), (645, 694), (668, 668)],
    "teeth": [(475, 640), (472, 708), (512, 725), (549, 731), (576, 668)],
}
BEHIND_LIP = 62
JAW_WIDER = 0.3
JAW_LAP = 8
CHIN_RISES = 0.35      # as it shuts, how far the chin's edge goes up for each px the lower lip does

# where to look for each eye's spiral (source px), and how far round
EYES = {"eye_L": (430, 518), "eye_R": (612, 568)}
EYE_SEARCH = 115
# Its glow: the lit spiral's two colours; the light on the fur, HALO times the eye's size, clear inside it, and the
# bloom over it all, BLOOM times its size and added on (soft round lights GLOW_SIZE px big in the atlas); their colours
LIT_EYE = ((0.50, 0.08, 1.0), (0.97, 0.90, 1.0))
GLOW_SIZE = 192
HALO, HALO_COLOUR = 2.7, "8a22ff"
BLOOM, BLOOM_COLOUR = 1.9, "7a2cff"
# The eyes popping out of its head (only in the moves that show them): each is a ball, the same spiral with its own ink
# round it (BALL_INK px wide), shaded round and with a glint on the lamp's side (its place and size, shares of the eye's),
# at the end of a stalk (STALK: how long and how wide it is drawn, its ink, px) that comes out of the dark socket and
# bends: its points go along a curve from the bone `stalk_*` past `bend_*` to `ball_*`, all three at the eye when it is in.
BALL_INK = 13
GLINT = ((0.36, 0.5), (0.24, 0.13))
STALK = (240, 74, 10)
STALK_COLOURS = ((0.99, 0.86, 0.84), (0.66, 0.42, 0.70))
SOCKET = (0.07, 0.015, 0.10)

# The throwing arm (the drawing's right arm, on the board's side when mirrored in the game) is its own part. The body
# without it: the user's redrawing of the bunny with it taken out (bunny-no-arm.png, ChatGPT, every line ~1-2 px off
# the original), used only where the arm was: where its picture differs from the drawing inside PATCH_AREA, grown by
# PATCH_GROW px and softened, shifted PATCH_SHIFT px across to sit on the drawing, and at the hip leaning over by
# PATCH_LEAN's px more (from none to all of it, down its rows), so its outline runs on into the drawing's below it.
# Everywhere else (the face and its eyes) stays the drawing.
NO_ARM = os.path.join(HERE, "bunny-no-arm.png")
PATCH_AREA = (470, 760, 820, 1122)
ARM_WAS = [(538, 805), (548, 772), (640, 766), (720, 762), (752, 790), (745, 870), (745, 960), (720, 1040),
           (700, 1125), (630, 1130), (590, 1090), (560, 1000), (525, 900)]
PATCH_GROW = 8
PATCH_SHIFT = -2
PATCH_LEAN = (9, 1000, 1104)
# The arm put in its place: the drawing's other arm (its left, hand on hip), cut out along OTHER_ARM (source px; soft
# by ARM_FEATHER px where it is cut through fur, below the chin and across the chest) and mirrored round x =
# ARM_MIRROR_X onto the right, so the two arms match: in front of the body, but down to ARM_TUCKED (y) it comes out from
# behind the chest's fur, as the other does. What the cut took along of the body outside the arm's own ink is taken off
# again, up to ARM_SLIVER px of it, right of ARM_INKED's x and below its y (above it there is no ink to stop at). Lit
# with the body, as it is there at rest.
# Its joints (in the left arm, before mirroring): the shoulder, the elbow, the wrist, the middle of the fist. Each point
# of its mesh is on the bones arm (shoulder to elbow), forearm (elbow to wrist) and hand (wrist to fist, and the fist
# round it) by how near it is to each (blended over ~JOINT_BLEND px round the joints), and where two meet on the bone
# that turns half as far; the top of the shoulder SHOULDER_STAY on the body too, so it stays tucked under the chin.
OTHER_ARM = [(322, 768), (345, 788), (385, 800), (392, 830), (385, 865), (365, 882), (348, 890), (343, 920),
             (340, 948), (348, 956), (366, 972), (373, 1000), (371, 1035), (357, 1066), (330, 1092), (265, 1102),
             (215, 1100), (185, 1075), (175, 1040), (160, 990), (148, 950), (150, 912), (160, 882), (182, 845),
             (208, 818), (245, 798), (288, 780)]
ARM_FEATHER = 2
ARM_MIRROR_X = 457.5
ARM_TUCKED = 870
ARM_INKED = (640, 905)
ARM_SLIVER = 26
ARM_JOINTS = {"shoulder": (340, 830), "elbow": (205, 915), "wrist": (320, 975), "fist": (285, 1045)}
FIST_RADIUS = 50
JOINT_BLEND = 24
SHOULDER_STAY = 0.7
# Where what it throws is held: in the fist (behind it, poking out), its middle half way from GRIP_IN_FIST[0] to [1]
# and turned that way (in the left arm's fist).
GRIP_IN_FIST = ((232, 1062), (176, 1116))
# The shade on the floor between its feet is a picture of its own (`floor`, the backmost): it fades as it jumps
FLOOR = [(363, 1452), (402, 1433), (474, 1442), (474, 1456), (490, 1463), (520, 1469), (550, 1475), (580, 1485), (608, 1492),
         (608, 1501), (540, 1505), (455, 1507), (392, 1497), (379, 1489), (363, 1482)]
# The other arm is a part of its own too, as it is drawn: cut out along OTHER_ARM, OTHER_GROW px wider for all of its ink.
# Where it was the body goes on as its other side does there, mirrored (without_other_arm): leaning out by OTHER_LEAN's px
# (from none to all of it, down its rows), so its outline runs on into the hip's drawn below it; under the chin, above
# OTHER_FROM (a line, by its ends), there is none.
OTHER_GROW = 5
OTHER_LEAN = (-24, 980, 1106)
OTHER_FROM = ((330, 842), (396, 806))
# Its arms raised (bunny-motion.py's RAISED: how they are turned then) are other pictures, `raised` and `raised_L`, shown by
# the moves that raise them instead of the ones above from where they are straight: bent the other way round, those have
# no elbow. They are drawn anew (raised_arm): the wrist and the fist are the drawing's, from FIST_FROM on (how far down the
# forearm, from none to all of it), at the end of a tube RAISED_HALF px wide each way from its middle to that of its ink,
# RAISED_INK px wide, with tufts at the elbow (where: degrees from straight out; how far out, px), filled with fur from FUR
# (a box in the drawing). They are behind the body, the shoulder's round end with them, but from the elbow on over
# everything, the head too: `fist` and `fist_L`.
FIST_FROM = (0.66, 0.86)
RAISED_HALF, RAISED_INK = 45, 13
TUFTS = ((-58, 20), (-14, 27), (30, 18))
FUR = (829, 372, 939, 482)

# The light of the game's room (art-source/background.png) on the bunny, baked into its drawing (not its eyes, which
# keep their colours and seem to glow): it stands right of the board, mirrored (MIRRORED), with the room's lamp up to
# its left on screen and the sunset window behind it to its right. The room is painted in clean shapes of light and
# shade, so the bunny is too:
# - It is swollen up into smooth round forms, one for each part of it: they end at its ink outlines and at CHIN, where
#   its head ends over its chest; the lines inside FACE are only drawn on the head; the tongue (the pink in TONGUE_FORM)
#   is a form of its own.
# - A form is lit where it faces LAMP (towards the lamp on screen: x right, y down, z at the viewer) by more than
#   LIT_FROM, in shade where it doesn't, and in deep shade past DEEP_FROM; (where, how softly). The shade painted in the
#   drawing (fur darker than PAINTED, from all to none of it, its pencil grain smoothed out) is PAINTED_SHADE as dark.
# - LIGHT multiplies the drawing's colours: `lit`, turning `warm` where it faces the lamp most (WARM_FROM, from none to
#   all of it) and stands nearest it; `shade` and `deep`, the room's violet. It dims by up to FAR_DARK away from the
#   lamp. The drawing's grey ink turns into the room's, INK.
# - The window lights the outline's edges facing WINDOW (on screen): RIM, a crisp band RIM_WIDTH px wide inside the ink.
MIRRORED = True
LAMP = (-0.62, -0.55, 0.56)
WINDOW = (1.0, -0.3)
FACE = [(300, 560), (330, 450), (380, 380), (512, 384), (535, 450), (566, 474), (650, 476), (704, 560), (712, 650),
        (690, 690), (640, 740), (560, 772), (512, 800), (500, 870), (455, 900), (405, 890), (392, 800), (355, 730),
        (318, 640), (270, 596), (282, 548)]
CHIN = [(350, 776), (370, 784), (390, 795), (404, 806), (425, 813), (450, 816), (480, 816), (505, 814), (530, 812)]
TONGUE_FORM = [(388, 684), (420, 670), (456, 684), (476, 704), (508, 740), (510, 800), (474, 822), (450, 822),
               (412, 816), (392, 770)]
LIT_FROM = (0.36, 0.05)
DEEP_FROM = (0.0, 0.08)
PAINTED = (0.775, 0.825)
PAINTED_SHADE = 0.7
WARM_FROM = (0.45, 1.0)
LIGHT = {"lit": (1.05, 0.97, 1.02), "warm": (1.12, 0.96, 0.76), "shade": (0.56, 0.42, 0.82),
         "deep": (0.4, 0.28, 0.66)}
FAR_DARK = 0.18
INK = (0.085, 0.03, 0.13)
RIM = (1.0, 0.47, 0.42)
RIM_WIDTH = 15


def smooth(e0, e1, v):
    """0 at e0, 1 at e1 (either way round), smooth in between."""
    t = np.clip((np.asarray(v, float) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def skel(p):
    """Source px -> Spine units (from ORIGIN, y up)."""
    return (p[0] - ORIGIN[0], ORIGIN[1] - p[1])


def soft_mask(polygons, size):
    """1 inside any of the polygons, 0 outside, softened over ~FEATHER px."""
    img = Image.new("L", size, 0)
    draw = ImageDraw.Draw(img)
    for poly in polygons:
        draw.polygon(poly, fill=255)
    return np.asarray(img.filter(ImageFilter.GaussianBlur(FEATHER)), float) / 255


def sample(mask, xs, ys):
    h, w = mask.shape
    return mask[np.clip(np.round(ys).astype(int), 0, h - 1), np.clip(np.round(xs).astype(int), 0, w - 1)]


def dilate(m, r):
    """m grown by r px all round (going on round the picture's edges)."""
    H, W = m.shape
    count = np.cumsum(np.pad(np.pad(m, r, mode="wrap"), ((0, 0), (1, 0))), axis=1, dtype=np.int32)
    out = np.zeros_like(m)
    for dy in range(-r, r + 1):                                   # row by row of the disc
        w = math.isqrt(r * r - dy * dy)
        rows = count[r + dy:r + dy + H]
        out |= rows[:, r + w + 1:r + w + 1 + W] > rows[:, r - w:r - w + W]
    return out


def erode(m, r):
    return ~dilate(~m, r)


def spread(m, seeds):
    """All of the mask m that the seeds (px of it) are joined to, side by side."""
    # stretches of m along the rows and down the columns, numbered: a stretch with a px of it in is all in
    runs = [np.cumsum(~way, axis=1) + np.arange(len(way))[:, None] * (way.shape[1] + 1) for way in (m, m.T)]
    out, size = seeds & m, 0
    while out.sum() != size:
        size = out.sum()
        for k, run in enumerate(runs):
            on = out.T if k else out
            hit = np.zeros(run.max() + 1, bool)
            hit[run[on]] = True
            on |= hit[run] & (m.T if k else m)
    return out


def fill_holes(m):
    """The mask with everything not reachable from its border filled in."""
    border = np.ones_like(m)
    border[1:-1, 1:-1] = False
    return ~spread(~m, border)


def component(m, start):
    """The part of the mask joined to start (y, x)."""
    seed = np.zeros_like(m)
    seed[start] = True
    return spread(m, seed)


def measure_eye(rgba, guess):
    """An eye's spiral: what shows of it inside its outline (a mask of the search box, the nose's bite left out), the
    ellipse that fits it (centre in source px, semi-axes a >= b, angle of a in degrees, y up) and its two colours."""
    gx, gy = guess
    box = rgba[gy - EYE_SEARCH:gy + EYE_SEARCH, gx - EYE_SEARCH:gx + EYE_SEARCH] * 255
    r, g, b, al = box[..., 0], box[..., 1], box[..., 2], box[..., 3]
    yellow = (r > 190) & (g > 140) & (b < 120) & (al > 200)
    magenta = (r > 140) & (b > 90) & (g < 110) & (r - g > 60) & (al > 200)
    # the spiral's own blob (the one round the guess), its pencil gaps closed and holes filled
    m = fill_holes(erode(dilate(yellow | magenta, 4), 4))
    m = component(m, (EYE_SEARCH, EYE_SEARCH))
    ys, xs = np.nonzero(m)
    cx, cy = xs.mean(), ys.mean()
    cov = np.cov(np.stack([xs - cx, ys - cy]))
    evals, evecs = np.linalg.eigh(cov)
    a, b = 2 * math.sqrt(evals[1]), 2 * math.sqrt(evals[0])
    vx, vy = evecs[:, 1]
    angle = math.degrees(math.atan2(-vy, vx))          # y up
    colours = [np.median(box[sel & m][:, :3], axis=0) / 255 for sel in (magenta, yellow)]
    return dict(mask=m, corner=(gx - EYE_SEARCH, gy - EYE_SEARCH), centre=(gx - EYE_SEARCH + cx, gy - EYE_SEARCH + cy),
                a=a, b=b, angle=angle, colours=colours)


def to_spin(eye, x, y):
    """Source px -> the spin bone's units: from the eye's centre, turned to its ellipse, its minor axis stretched to
    the major's (the eye's bone squashes it back)."""
    t = math.radians(eye["angle"])
    dx, dy = x - eye["centre"][0], eye["centre"][1] - y
    return math.cos(t) * dx + math.sin(t) * dy, (-math.sin(t) * dx + math.cos(t) * dy) * eye["a"] / eye["b"]


def eye_outline(eye, rays=120, tol=0.6):
    """The edge of what shows of the spiral (source px): from its centre out along each ray to where the mask ends,
    thinned to the fewest points within tol px. (For a clip round it: symbols-spine.py's.)"""
    m = eye["mask"]
    cx, cy = eye["centre"][0] - eye["corner"][0], eye["centre"][1] - eye["corner"][1]
    pts = []
    for k in range(rays):
        t = 2 * math.pi * k / rays
        d = 0.0
        while True:
            x, y = cx + math.cos(t) * (d + 0.25), cy + math.sin(t) * (d + 0.25)
            if not (0 <= int(y) < m.shape[0] and 0 <= int(x) < m.shape[1]) or not m[int(y), int(x)]:
                break
            d += 0.25
        pts.append((eye["corner"][0] + cx + math.cos(t) * d, eye["corner"][1] + cy + math.sin(t) * d))
    pts = np.array(pts)
    loop = np.vstack([pts, pts[:1]])
    keep = rdp(np.arange(len(loop), dtype=float), loop, tol)
    return [tuple(loop[k]) for k in keep[:-1]]


def rdp(times, vals, tol):
    """Keep the fewest points such that straight lines between them stay within tol of every point (a closed loop,
    first point = last, is split at its middle first)."""
    mid = (len(times) - 1) // 2
    keep = {0, mid, len(times) - 1}
    stack = [(0, mid), (mid, len(times) - 1)]
    while stack:
        i0, i1 = stack.pop()
        if i1 - i0 < 2:
            continue
        p0, p1 = vals[i0], vals[i1]
        seg = p1 - p0
        rel = vals[i0 + 1:i1] - p0
        length = max(np.linalg.norm(seg), 1e-9)
        err = np.abs(rel[:, 0] * seg[1] - rel[:, 1] * seg[0]) / length
        k = int(np.argmax(err))
        if err[k] > tol:
            keep.add(i0 + 1 + k)
            stack += [(i0, i0 + 1 + k), (i0 + 1 + k, i1)]
    return sorted(keep)


def spiral_picture(eye, radius, seed):
    """A new spiral in the eye's two colours with a pencil grain, a circle of `radius` in the spin bone's units (only
    what is inside the eye's outline shows): two bands winding SPIRAL_TURNS times out to the ellipse's edge."""
    n = int(math.ceil(radius * 2))
    pitch = eye["a"] / SPIRAL_TURNS
    rng = np.random.default_rng(seed)
    acc = np.zeros((n, n))
    for sy in range(3):                                           # 3x3 samples a px, for smooth band edges
        for sx in range(3):
            j, i = np.mgrid[0:n, 0:n]
            u = i + (sx + 0.5) / 3 - n / 2
            v = n / 2 - (j + (sy + 0.5) / 3)
            s = np.hypot(u, v) / pitch + np.arctan2(v, u) / (2 * math.pi)
            acc += (np.mod(s, 1) < 0.5)
    band = acc / 9
    c1, c2 = eye["colours"]
    rgb = band[..., None] * c1 + (1 - band[..., None]) * c2
    # the pencil's grain: fine noise and faint diagonal strokes, as in the drawing
    noise = Image.fromarray((rng.random((n, n)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    noise = np.asarray(noise, float) / 255 - 0.5
    j, i = np.mgrid[0:n, 0:n]
    strokes = np.sin((i + j) * 0.9 + rng.random() * 6) * 0.5
    rgb = np.clip(rgb * (1 + 0.22 * noise[..., None] - 0.04 * strokes[..., None]), 0, 1)
    u, v = i + 0.5 - n / 2, n / 2 - (j + 0.5)
    alpha = np.clip(radius + 0.5 - np.hypot(u, v), 0, 1)
    return np.dstack([rgb, alpha]), n


def bleed(rgba, steps=8):
    """Colour under the see-through px from the nearest picture, so the edges don't darken when filtered."""
    out = rgba.copy()
    known = out[..., 3] > 0.01
    for _ in range(steps):
        acc = np.zeros(out.shape[:2] + (3,))
        cnt = np.zeros(out.shape[:2])
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = np.roll(np.roll(known, dy, 0), dx, 1)
            acc += np.roll(np.roll(out[..., :3], dy, 0), dx, 1) * k[..., None]
            cnt += k
        new = ~known & (cnt > 0)
        out[new, :3] = acc[new] / cnt[new, None]
        known |= new
    return out


def blur(a, r):
    """a softened over ~r px (three box blurs, ~ a Gaussian), with nothing (0) beyond its edges."""
    r = max(1, int(round(r)))
    for axis in (0, 1):
        for _ in range(3):
            pad = [(0, 0), (0, 0)]
            pad[axis] = (r + 1, r)
            c = np.cumsum(np.pad(a, pad), axis=axis)
            hi = np.take(c, np.arange(2 * r + 1, c.shape[axis]), axis=axis)
            lo = np.take(c, np.arange(0, c.shape[axis] - 2 * r - 1), axis=axis)
            a = (hi - lo) / (2 * r + 1)
    return a


def opened(m, r):
    """m without what is thinner than ~2*r px."""
    return dilate(erode(m, r), r) & m


def drawn_in(polygon, size):
    """The px inside the polygon."""
    img = Image.new("L", size, 0)
    ImageDraw.Draw(img).polygon(polygon, fill=255)
    return np.asarray(img) > 0


def halved(m):
    """m at half its size, on where all of its 2 x 2 px are."""
    m = np.pad(m, [(0, n % 2) for n in m.shape], mode="edge")
    return m[::2, ::2] & m[1::2, ::2] & m[::2, 1::2] & m[1::2, 1::2]


def doubled(a, shape):
    out = np.kron(a, np.ones((2, 2)))[:shape[0], :shape[1]]
    return np.pad(out, [(0, shape[k] - out.shape[k]) for k in (0, 1)], mode="edge")


def swollen(mask, levels=5, sweeps=60):
    """Each patch of mask swollen up like a balloon held down at its edges, with no creases: each px's normal (x right,
    y down, z at the viewer). The height squared is the even solution of laplacian = -1 (a tube comes out as a round
    one), worked out at half size, from coarse to fine."""
    masks = [halved(mask)]
    while len(masks) < levels:
        masks.append(halved(masks[-1]))
    u = np.zeros(masks[-1].shape)
    for k in range(levels - 1, -1, -1):
        m = masks[k]
        u = (u if u.shape == m.shape else doubled(u, m.shape)) * m
        yy, xx = np.indices(m.shape)
        turns = [((yy + xx) % 2 == odd) & m for odd in (0, 1)]
        for _ in range(sweeps * (6 if k == levels - 1 else 1)):
            for turn in turns:
                p = np.pad(u, 1)
                near = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 4.0 ** k) / 4
                u = np.where(turn, u + 1.8 * (near - u), u)
    u = blur(doubled(u * 4, mask.shape), 2)
    gy, gx = np.gradient(u)
    n = np.dstack([-gx, -gy, np.sqrt(np.maximum(2 * u, 0)) + 1e-3])
    return n / np.linalg.norm(n, axis=2, keepdims=True)


def reach(wall, way, far):
    """How many px it is from each px, going the way `way`, to the first wall (far + 1 if there is none that near)."""
    way = np.array(way, float) / math.hypot(*way)
    out = np.full(wall.shape, far + 1.0)
    H, W = wall.shape
    for k in range(far, -1, -1):
        dx, dy = (int(round(c * k)) for c in way)
        there = np.zeros_like(wall)
        there[max(0, -dy):min(H, H - dy), max(0, -dx):min(W, W - dx)] = wall[max(0, dy):min(H, H + dy),
                                                                              max(0, dx):min(W, W + dx)]
        out[there] = k
    return out


def lit(rgba):
    """The drawing in the room's light (see LAMP...)."""
    def mix(p, q, k):
        return p + (q - p) * k[..., None]

    alpha, solid = rgba[..., 3], rgba[..., 3] > 0.5
    H, W = alpha.shape
    flip = -1.0 if MIRRORED else 1.0          # screen x -> the drawing's x
    lum = rgba[..., :3] @ np.array([0.3, 0.59, 0.11])
    colour = rgba[..., :3].max(2) - rgba[..., :3].min(2)
    pink = smooth(0.14, 0.24, blur(colour, 3))
    # the ink: the drawing's dark greys (its dark reds, in the mouth and the ears, aren't), its pencil grain smoothed
    grey = blur((lum + 2 * np.maximum(colour - 0.08, 0)) * alpha, 2) / np.maximum(blur(alpha, 2), 1e-3)
    lines = opened((grey < 0.5) & (alpha > 0.35), 2)
    inside = opened(solid & ~lines, 3)
    slivers = blur((solid & ~lines & ~inside).astype(float), 1)          # between two lines: ink too
    ink = np.maximum(smooth(0.54, 0.34, grey), 0.85 * slivers)

    # its forms, and how much each px of them faces the lamp
    chin = Image.new("L", (W, H), 0)
    ImageDraw.Draw(chin).line(CHIN, fill=255, width=8)
    n = swollen(opened(solid & ~(lines & ~drawn_in(FACE, (W, H))) & (np.asarray(chin) == 0), 3))
    tongue = dilate(opened(drawn_in(TONGUE_FORM, (W, H)) & inside & (pink > 0.5), 2), 3)
    (x0, y0), (x1, y1) = np.min(TONGUE_FORM, axis=0) - 20, np.max(TONGUE_FORM, axis=0) + 20
    box = np.s_[y0:y1, x0:x1]
    n[box] = np.where(tongue[box][..., None], swollen((tongue & inside)[box]), n[box])
    lamp = np.array([LAMP[0] * flip, LAMP[1], LAMP[2]])
    key = n @ (lamp / np.linalg.norm(lamp))

    # lit or in shade, by its forms and by the shade painted on its fur
    fur = Image.fromarray((lum * alpha * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(13))
    painted = blur(smooth(PAINTED[1], PAINTED[0], blur(np.asarray(fur, float) / 255, 2)) * inside * (1 - pink), 1)
    on = np.minimum(smooth(LIT_FROM[0] - LIT_FROM[1], LIT_FROM[0] + LIT_FROM[1], key), 1 - PAINTED_SHADE * painted)
    # the inside of the mouth, its dark reds, gets none of the lamp
    mouth = opened(drawn_in(FACE, (W, H)) & inside & (blur(lum, 2) < 0.5), 3)
    on = on * (1 - np.clip(blur(dilate(mouth, 2).astype(float), 1), 0, 1))
    deep = smooth(DEEP_FROM[0] + DEEP_FROM[1], DEEP_FROM[0] - DEEP_FROM[1], key)
    ys, xs = np.nonzero(solid)
    yy, xx = np.mgrid[0:H, 0:W]
    across = (xx - xs.min()) / (xs.max() - xs.min())
    down = (yy - ys.min()) / (ys.max() - ys.min())
    away = np.clip(0.45 * (1 - across if lamp[0] > 0 else across) + 0.55 * down, 0, 1)
    c = {name: np.array(v) for name, v in LIGHT.items()}
    light = mix(mix(c["shade"], c["deep"], deep), mix(c["lit"], c["warm"], smooth(*WARM_FROM, key) * (1 - away)), on)
    rgb = rgba[..., :3] * light * (1 - FAR_DARK * smooth(0.25, 1, away))[..., None]
    rgb = mix(rgb, np.array(INK) + (lum[..., None] - 0.23) * 0.35 * c["shade"], ink)

    # the window's light on the edges facing it, thinning out to a point where the outline goes in behind another part
    window = (WINDOW[0] * flip, WINDOW[1])
    outer = blur((reach(~fill_holes(solid), window, 4 * RIM_WIDTH) <= 4 * RIM_WIDTH).astype(float), 10)
    width = RIM_WIDTH * smooth(0.45, 1, outer)
    rim = np.clip(width - reach(~inside, window, RIM_WIDTH + 2) + 1, 0, 1) * inside * (width > 0.5)
    rgb = mix(rgb, np.array(RIM) * (0.55 + 0.45 * lum[..., None]), blur(rim, 1) * (1 - ink))
    return np.dstack([np.clip(rgb, 0, 1), alpha])


def resized(rgba, scale):
    img = Image.fromarray((np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
    size = (max(1, round(img.width * scale)), max(1, round(img.height * scale)))
    return img.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")


def over(under, top, m):
    """top over under where m (0..1), mixed with their colours weighted by their alphas."""
    a = under[..., 3] * (1 - m) + top[..., 3] * m
    pm = under[..., :3] * (under[..., 3] * (1 - m))[..., None] + top[..., :3] * (top[..., 3] * m)[..., None]
    rgb = np.where(a[..., None] > 1e-6, pm / np.maximum(a, 1e-6)[..., None], under[..., :3])
    return np.dstack([rgb, a])


def without_arm(rgba):
    """The drawing with its right arm taken out: inside PATCH_AREA, the user's redrawing without it (NO_ARM, PATCH_SHIFT
    px across) where the arm was (ARM_WAS) and where the redrawing's outline moved by more than a line's width, grown
    PATCH_GROW px and softened; the rest of it the drawing."""
    H, W = rgba.shape[:2]
    src = np.asarray(Image.open(NO_ARM).convert("RGBA"), float) / 255
    new = np.zeros_like(rgba)
    h, w = min(H, src.shape[0]), min(W, src.shape[1])
    new[:h, :w] = src[:h, :w]
    lean = PATCH_SHIFT + PATCH_LEAN[0] * smooth(PATCH_LEAN[1], PATCH_LEAN[2], np.arange(H))[:, None]
    yy, xx = np.mgrid[0:H, 0:W]
    left = np.floor(xx - lean).astype(int)
    part = (xx - lean - left)[..., None]
    new = new[yy, np.clip(left, 0, W - 1)] * (1 - part) + new[yy, np.clip(left + 1, 0, W - 1)] * part
    was = drawn_in(ARM_WAS, (W, H))
    changed = np.abs(new[..., 3] - rgba[..., 3]) > 0.5
    x0, y0, x1, y1 = PATCH_AREA
    m = np.zeros((H, W), bool)
    m[y0:y1, x0:x1] = (was | dilate(erode(changed, 3), 3))[y0:y1, x0:x1]
    m = dilate(m, PATCH_GROW)
    m = np.clip(blur(m.astype(float), 3), 0, 1)
    return over(rgba, new, m)


def stacked(under, top):
    """top over under, as painted."""
    a = top[..., 3] + under[..., 3] * (1 - top[..., 3])
    pm = top[..., :3] * top[..., 3:] + under[..., :3] * (under[..., 3] * (1 - top[..., 3]))[..., None]
    return np.dstack([np.where(a[..., None] > 1e-6, pm / np.maximum(a, 1e-6)[..., None], 0), a])


def mirrored(p):
    return 2 * ARM_MIRROR_X - p[0], p[1]


def flipped(pic):
    """The picture mirrored round ARM_MIRROR_X."""
    out, xs = np.zeros_like(pic), np.arange(pic.shape[1])
    src = np.round(2 * ARM_MIRROR_X - xs).astype(int)
    ok = (src >= 0) & (src < pic.shape[1])
    out[:, xs[ok]] = pic[:, src[ok]]
    return out


def cut_arm(rgba):
    """The drawing's left arm cut out (OTHER_ARM, softened ARM_FEATHER px) and mirrored onto the right, in place (a
    picture the drawing's size)."""
    H, W = rgba.shape[:2]
    img = Image.new("L", (W, H), 0)
    ImageDraw.Draw(img).polygon(OTHER_ARM, fill=255)
    mask = np.asarray(img.filter(ImageFilter.GaussianBlur(ARM_FEATHER)), float) / 255
    arm = rgba.copy()
    arm[..., 3] *= mask
    return flipped(arm)


def other_arm(pic, rgba):
    """The drawing's left arm, all of its ink, out of pic (the drawing rgba, or that lit)."""
    H, W = rgba.shape[:2]
    out = pic.copy()
    out[..., 3] *= np.clip(blur(dilate(drawn_in(OTHER_ARM, (W, H)), OTHER_GROW).astype(float), 1), 0, 1)
    return inked(out, np.dstack([rgba[..., :3], out[..., 3]]), np.arange(W) < 2 * ARM_MIRROR_X - ARM_INKED[0])


def without_other_arm(body):
    """The body without the drawing's left arm either: where that was, the other side of it mirrored (see OTHER_LEAN...).
    Gives the picture and how much of each px is new."""
    H, W = body.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    at = 2 * ARM_MIRROR_X - xx + OTHER_LEAN[0] * smooth(*OTHER_LEAN[1:], yy)
    left = np.floor(at).astype(int)
    part = (at - left)[..., None]
    solid = np.dstack([body[..., :3] * body[..., 3:], body[..., 3]])
    side = solid[yy, np.clip(left, 0, W - 1)] * (1 - part) + solid[yy, np.clip(left + 1, 0, W - 1)] * part
    (x0, y0), (x1, y1) = OTHER_FROM
    side = np.dstack([side[..., :3] / np.maximum(side[..., 3:], 1e-6),
                      side[..., 3] * smooth(-3, 3, yy - y0 - (y1 - y0) * (xx - x0) / (x1 - x0))])
    m = np.clip(blur(dilate(drawn_in(OTHER_ARM, (W, H)), OTHER_GROW + 3).astype(float), 2), 0, 1)
    return over(body, side, m), m


def arm_poses(turn, more):
    """The drawing's left arm (ARM_JOINTS) with its parts turned (degrees: the arm, the forearm, the hand) and the upper
    arm and the forearm `more` px longer: its joints then, and each of its bones' place and turn, before and after."""
    at = {k: np.array(p, float) for k, p in ARM_JOINTS.items()}

    def on(start, a, b, longer, by):
        """From start on as from a to b, turned, `longer` px further."""
        way = math.atan2(a[1] - b[1], b[0] - a[0]) + math.radians(by)
        far = np.hypot(*(b - a)) + longer
        return start + far * np.array([math.cos(way), -math.sin(way)])

    shoulder, elbow, wrist, fist = at["shoulder"], at["elbow"], at["wrist"], at["fist"]
    one, two, three = np.cumsum(turn)
    new = {"shoulder": shoulder, "elbow": on(shoulder, shoulder, elbow, more[0], one)}
    new["wrist"] = on(new["elbow"], elbow, wrist, more[1], two)
    new["fist"] = on(new["wrist"], wrist, fist, 0, three)
    return new, {"chest": (shoulder, shoulder, 0), "shoulder": (shoulder, shoulder, one / 2), "arm": (shoulder, shoulder, one),
                 "elbow": (elbow, on(shoulder, shoulder, elbow, more[0] / 2, one), (one + two) / 2),
                 "forearm": (elbow, new["elbow"], two),
                 "wrist": (wrist, on(new["elbow"], elbow, wrist, more[1] / 2, two), (two + three) / 2),
                 "hand": (wrist, new["wrist"], three)}


def raised_arm(rgba, turn, more):
    """The drawing's left arm raised (turn, more: as for arm_poses), see RAISED_HALF...: a picture the drawing's size, and
    its joints there."""
    H, W = rgba.shape[:2]
    joint, moves = arm_poses(turn, more)
    shoulder, elbow, wrist, fist = (joint[k] for k in ("shoulder", "elbow", "wrist", "fist"))
    corners = np.array(list(joint.values()))
    (x0, y0), (x1, y1) = np.maximum(corners.min(0) - 100, 0).astype(int), corners.max(0).astype(int) + 100
    yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5
    size = xx.shape

    def turned(x, y, start, to, by):
        c, s = math.cos(math.radians(by)), math.sin(math.radians(by))
        return to[0] + c * (x - start[0]) + s * (y - start[1]), to[1] - s * (x - start[0]) + c * (y - start[1])

    def there(x, y):
        """Where the drawn arm's points go."""
        share = arm_shares(x, y, ARM_JOINTS, {"arm": "shoulder", "forearm": "elbow", "hand": "wrist"})
        ends = [(w, turned(x, y, *moves[bone])) for bone, w in share.items()]
        return *(sum(w * end[i] for w, end in ends) for i in (0, 1)), share

    # the fist: where in the drawing each px of it comes from, found step by step from where the hand alone would have it
    near = np.nonzero(to_segment(xx, yy, wrist + 0.45 * (elbow - wrist), fist) < 95)
    qx, qy = xx[near], yy[near]
    x, y = turned(qx, qy, moves["hand"][1], moves["hand"][0], -moves["hand"][2])
    for _ in range(12):
        (ax, ay, _), (bx, by, _), (cx, cy, share) = there(x + 0.5, y), there(x, y + 0.5), there(x, y)
        a, b, c, d = 2 * (ax - cx), 2 * (bx - cx), 2 * (ay - cy), 2 * (by - cy)
        area = a * d - b * c
        area = np.where(np.abs(area) < 0.2, 0.2, area)
        dx, dy = (d * (qx - cx) - b * (qy - cy)) / area, (a * (qy - cy) - c * (qx - cx)) / area
        most = np.maximum(1, np.hypot(dx, dy) / 25)
        x, y = x + dx / most, y + dy / most
    cx, cy, share = there(x, y)
    (ex, ey), (wx, wy) = ARM_JOINTS["elbow"], ARM_JOINTS["wrist"]
    down = ((x - ex) * (wx - ex) + (y - ey) * (wy - ey)) / ((wx - ex) ** 2 + (wy - ey) ** 2)
    keep = np.clip(share["hand"] + share["wrist"] + share["forearm"] * smooth(*FIST_FROM, down), 0, 1)
    keep = keep * (np.hypot(cx - qx, cy - qy) < 1.5)
    drawn = other_arm(rgba, rgba)
    drawn = np.dstack([drawn[..., :3] * drawn[..., 3:], drawn[..., 3]])
    left, top = np.floor(x - 0.5).astype(int), np.floor(y - 0.5).astype(int)
    u, v = (x - 0.5 - left)[:, None], (y - 0.5 - top)[:, None]
    left, top = np.clip(left, 0, W - 2), np.clip(top, 0, H - 2)
    hand = np.zeros(size + (4,))
    hand[near] = ((drawn[top, left] * (1 - u) + drawn[top, left + 1] * u) * (1 - v)
                  + (drawn[top + 1, left] * (1 - u) + drawn[top + 1, left + 1] * u) * v) * keep[:, None]

    # the tube, its edges a little rough
    rng = np.random.default_rng(3)
    rough = blur(rng.normal(size=size), 3)
    far = np.minimum(to_segment(xx, yy, shoulder, elbow), to_segment(xx, yy, elbow, wrist + 0.1 * (fist - wrist)))
    far = far + 1.3 * rough / rough.std()
    inner, outer = far < RAISED_HALF - RAISED_INK / 2, far < RAISED_HALF + RAISED_INK / 2
    out = elbow - (shoulder + wrist) / 2
    for lean, long in TUFTS:
        way = math.atan2(out[1], out[0]) + math.radians(lean)
        c, s = np.array([math.cos(way), math.sin(way)]), np.array([-math.sin(way), math.cos(way)])
        for m, wide, tip in ((inner, 17, long - 6), (outer, 27, long + 14)):
            m |= drawn_in([tuple(elbow - (x0, y0) + p) for p in (
                (RAISED_HALF - 24) * c + wide * s, (RAISED_HALF + tip) * c + 9 * s, (RAISED_HALF - 24) * c - wide * s)], size[::-1])
    a, b, c, d = FUR
    fur = rgba[b:d, a:c, :3]
    fur = fur.mean((0, 1)) + fur - np.dstack([blur(np.pad(fur[..., k], 40, mode="symmetric"), 7)[40:-40, 40:-40] for k in range(3)])
    fur = np.pad(fur, ((0, size[0]), (0, size[1]), (0, 0)), mode="symmetric")[:size[0], :size[1]]
    palm = hand[near][keep > 0.95]
    light = palm[(palm[:, 3] > 0.95) & (palm[:, :3].min(1) > 0.8)][:, :3].mean(0)       # as light as the fist is
    fur = np.clip(fur * light / rgba[b:d, a:c, :3].mean((0, 1)), 0, 1)
    ink = np.array(LINE_COLOUR) * (1 + 0.1 * strokes(rng, *size))
    k = np.clip(blur(inner.astype(float), 1), 0, 1)[..., None]
    tube = np.dstack([ink * (1 - k) + fur * k, np.clip(blur(outer.astype(float), 1), 0, 1)])
    pic = np.zeros_like(rgba)
    pic[y0:y1, x0:x1] = stacked(tube, np.dstack([hand[..., :3] / np.maximum(hand[..., 3:], 1e-6), hand[..., 3]]))
    return pic, {k: tuple(p) for k, p in joint.items()}


def curve(points, steps=12):
    """A smooth line through the points."""
    p = [points[0], *points, points[-1]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for u in (k / steps for k in range(steps)):
            out.append(tuple(0.5 * (2 * b[i] + (c[i] - a[i]) * u + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * u * u
                                    + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * u ** 3) for i in (0, 1)))
    return out + [tuple(points[-1])]


def shape(points, box, width=None):
    """The polygon, or the line through the points `width` px wide with round ends, in the box: 0..1, smooth-edged."""
    x0, y0, x1, y1 = box
    k = 4
    img = Image.new("L", ((x1 - x0) * k, (y1 - y0) * k), 0)
    draw = ImageDraw.Draw(img)
    at = [((x - x0) * k, (y - y0) * k) for x, y in points]
    if width is None:
        draw.polygon(at, fill=255)
    else:
        draw.line(at, fill=255, width=width * k, joint="curve")
        r = width * k / 2
        for x, y in at:
            draw.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return np.asarray(img.resize((x1 - x0, y1 - y0), Image.LANCZOS), float) / 255


def strokes(rng, h, w):
    """Pencil strokes like those in the drawing's mouth, how much lighter or darker they make each px (about -1 to 1):
    noise drawn out along their way, and some of it left as it is."""
    more = 20
    noise = rng.normal(size=(h + 2 * more, w + 2 * more))
    out = sum(np.roll(noise, (int(round(-0.8 * k)), int(round(0.6 * k))), (0, 1)) for k in range(-9, 10))
    out = blur(out, 1)[more:-more, more:-more]
    return (0.75 * out / out.std() + 0.45 * rng.normal(size=out.shape))[..., None]


def without_tongue(rgba):
    """The drawing with the tongue and its drool taken out and what is behind them painted in (see TONGUE_BOX...)."""
    H, W = rgba.shape[:2]
    x0, y0, x1, y1 = TONGUE_BOX
    h, w = y1 - y0, x1 - x0
    rng = np.random.default_rng(4)
    # the mouth's own colour where it shows, and how much its pencil strokes stand out from it
    cut = drawn_in(TONGUE, (W, H))
    mx0, my0, mx1, my1 = MOUTH_BOX
    shows = rgba[my0:my1, mx0:mx1, :3]
    lum, red = blur(shows @ np.array([0.3, 0.59, 0.11]), 2), blur(shows[..., 0] - shows[..., 1], 2)
    real = erode((lum < 0.42) & (red > 0.13) & (red < 0.34), 4) & ~dilate(cut[my0:my1, mx0:mx1], 3)
    mouth = np.clip(shows[real].mean(0) + shows[real].std(0) * strokes(rng, h, w), 0, 1)

    paint = np.zeros((h, w, 3)) + np.array(CHEST_COLOUR)
    for points, width, colour in ((CHIN_BEHIND, None, CHIN_COLOUR), (curve(JAW_LINE), LINE_WIDTH, LINE_COLOUR),
                                  (MOUTH_BEHIND, None, mouth), (curve(LIP_LINE), LINE_WIDTH, LINE_COLOUR)):
        paint += (np.array(colour) - paint) * shape(points, TONGUE_BOX, width)[..., None]
    paper = Image.fromarray((rng.random((h, w)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    paint = np.clip(paint + 0.22 * (np.asarray(paper, float)[..., None] / 255 - 0.5), 0, 1)

    out = rgba.copy()
    m = np.clip(blur(dilate(cut, 6).astype(float), 1), 0, 1)[y0:y1, x0:x1, None]     # with all of its outline
    out[y0:y1, x0:x1, :3] += (paint - out[y0:y1, x0:x1, :3]) * m
    out[..., 3] = np.where(cut, 1, out[..., 3])
    return out


def shifted(a, dy, dx):
    """a moved dy px down and dx px across, nothing (0) coming in."""
    out = np.zeros_like(a)
    H, W = a.shape[:2]
    out[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = a[max(0, -dy):H + min(0, -dy),
                                                                  max(0, -dx):W + min(0, -dx)]
    return out


def behind(rgba, front, box, deep, dark, outline=None, closed=()):
    """rgba without what `front` (a mask) covers, going on up to `deep` px behind it: the colours nearest to its edge,
    darkening to `dark` in its shade. Only inside `box`, and inside `outline` (closed round by the points `closed`), its
    edge there, drawn in ink."""
    H, W = front.shape
    x0, y0, x1, y1 = box
    pic, f = rgba[y0:y1, x0:x1], front[y0:y1, x0:x1]

    def wider(m, r):
        return dilate(np.pad(m, r + 1), r)[r + 1:-r - 1, r + 1:-r - 1]

    def narrower(m, r):
        return erode(np.pad(m, r + 1), r)[r + 1:-r - 1, r + 1:-r - 1]

    near = wider(f, 3)                                   # the front with its edge
    cover = near & narrower(pic[..., 3] > 0.95, 3)       # where it hides what is behind it
    if outline:
        cover &= drawn_in(curve(outline) + list(closed), (W, H))[y0:y1, x0:x1]
    known = (pic[..., 3] > 0.9) & ~near
    drawn = known.copy()
    rgb = np.where(known[..., None], pic[..., :3], 0.0)
    step = np.zeros(f.shape)
    sides, corners = ((1, 0), (-1, 0), (0, 1), (0, -1)), ((1, 1), (1, -1), (-1, 1), (-1, -1))
    for k in range(1, deep + 4):                         # in from the edge, px by px
        total, count = np.zeros(rgb.shape), np.zeros(f.shape)
        for dy, dx in sides + (corners if k % 2 else ()):
            count += shifted(known, dy, dx)
            total += shifted(rgb, dy, dx)
        new = ~known & (count > 0) & cover
        rgb[new] = total[new] / count[new, None]
        step[new] = k
        known |= new
    added = known & ~drawn
    even = np.dstack([blur(rgb[..., i] * known, 2) for i in range(3)])
    even /= np.maximum(blur(known.astype(float), 2), 1e-3)[..., None]
    shade = 1 - (1 - dark) * smooth(2, 26, step)
    solid = np.clip(blur((added | (pic[..., 3] > 0.9) & ~f).astype(float), 1), 0, 1)

    out = rgba.copy()
    out[..., 3] *= 1 - np.clip(blur(front.astype(float), 1), 0, 1)
    part = out[y0:y1, x0:x1]
    part[..., :3] = np.where(added[..., None], even * shade[..., None] * np.array([0.92, 0.88, 1.0]), part[..., :3])
    part[..., 3] = np.where(added, np.maximum(solid, part[..., 3]), part[..., 3])
    if outline:
        m = shape(curve(outline), box, LINE_WIDTH) * near
        part[..., :3] += (np.array(INK) - part[..., :3]) * m[..., None]
        part[..., 3] = np.maximum(part[..., 3], m * narrower(f, 2))
    return out


def cut_head(clean, eyes, flaps):
    """The head without the flaps, what is behind them painted in, the eyes holes in it. clean: the lit drawing without
    the arm and the tongue; flaps: where they are (masks)."""
    H, W = clean.shape[:2]
    head = clean.copy()
    head[..., 3] *= np.clip(blur(drawn_in(HEAD_EDGE + [(1023, 0), (0, 0)], (W, H)).astype(float), 1), 0, 1)
    out = head.copy()
    for name, b in BEHIND_FLAPS.items():
        flap = flaps[name]
        on = behind(head, flap, b["box"], b["deep"], 0.55, b["outline"], b["closed"])
        x0, y0, x1, y1 = np.nonzero(flap.any(0))[0][0], np.nonzero(flap.any(1))[0][0], *(
            np.nonzero(flap.any(a))[0][-1] + 1 for a in (0, 1))
        area = np.s_[max(0, y0 - 5):y1 + 5, max(0, x0 - 5):x1 + 5]
        out[area] = np.where(dilate(flap, 4)[area][..., None], on[area], out[area])
        fold = drawn_in(b["fold"], (W, H)) & flap
        out[fold] = head[fold]
    for eye in eyes.values():
        x, y = eye["corner"]
        h, w = eye["mask"].shape
        part = out[y:y + h, x:x + w]
        part[..., :3] = np.where(dilate(eye["mask"], 4)[..., None], np.array(INK), part[..., :3])
        part[..., 3] *= 1 - np.clip(blur(dilate(eye["mask"], 1).astype(float), 1), 0, 1)
    return out


def lips(mouth, at):
    """The heights of the upper and the lower lip's lines (mouth: MOUTH) at the x's `at`; beyond the corners, theirs."""
    lines = [np.array(curve(mouth[name])).T for name in ("upper", "lower")]
    return [np.interp(at, np.maximum.accumulate(x), y) for x, y in lines]


def cut_mouth(head, clean, mouth):
    """The head cut up along its mouth (MOUTH): the head without the jaw, the jaw with the inside of the mouth, painted in
    behind the teeth and the upper lip, and the teeth, their ink all round them. clean: as for cut_head, whose `head` is."""
    H, W = head.shape[:2]
    xs, yy = np.arange(W), np.arange(H)[:, None]
    upper, lower = lips(mouth, xs)
    (x0, _), (x1, _) = mouth["upper"][0], mouth["upper"][-1]
    between, deep = (xs >= x0) & (xs <= x1), np.maximum(lower - upper, 0)
    edge = upper + LINE_WIDTH / 2 * smooth(0, 30, deep)              # the lower edge of the upper lip's ink
    out = JAW_WIDER * np.maximum(yy - upper, 0)

    def soft(m):
        return np.clip(blur(m.astype(float), 1), 0, 1)

    rest = head.copy()
    rest[..., 3] *= 1 - soft((yy > edge) & (xs >= x0 - out) & (xs <= x1 + out))

    top = upper - BEHIND_LIP * smooth(0, 45, deep)
    under = between & (yy > top) & (yy < edge + 2)                   # what shows only as it opens wider
    beside = (xs >= x0 - out - JAW_LAP) & (xs <= x1 + out + JAW_LAP) & (yy > upper)
    line = mouth["teeth"]
    lip = [(x, y) for x, y in reversed(curve(mouth["upper"])) if line[0][0] < x < line[-1][0]]
    teeth = drawn_in(line + lip, (W, H))
    inside = between & (yy > upper + 14) & (yy < lower - 14) & ~dilate(teeth, 10)
    colours = clean[inside][:, :3]
    dark = np.clip(colours.mean(0) + colours.std(0) * strokes(np.random.default_rng(6), H, W), 0, 1)
    jaw = head.copy()
    jaw[..., :3] += (dark - jaw[..., :3]) * soft(under | dilate(teeth, LINE_WIDTH) & (yy < lower - LINE_WIDTH))[..., None]
    # what there is of the chest under the chin's line isn't its
    ends = H - 1 - np.argmax(jaw[::-1, :, 3] > 0.5, axis=0)
    ink = (jaw[..., :3] @ np.array([0.3, 0.59, 0.11]) < 0.17) & (yy > ends - 16) & (yy <= ends) & (jaw[..., 3] > 0.5)
    low = np.where(ink.any(0), H - 1 - np.argmax(ink[::-1], axis=0), H)
    jaw[..., 3] = np.where(under, 1, jaw[..., 3] * soft(yy <= low)) * soft(between & (yy > top) | beside)

    ink = np.zeros((H, W))
    (a, b), (c, d) = np.min(line, axis=0) - 20, np.max(line, axis=0) + 20
    ink[b:d, a:c] = shape(curve(line[:2]) + curve(line[1:4]) + curve(line[3:]), (a, b, c, d), LINE_WIDTH - 2)
    pic = np.dstack([clean[..., :3] + (np.array(INK) - clean[..., :3]) * ink[..., None], np.maximum(soft(teeth), ink)])
    return {"head": rest, "jaw": jaw, "teeth": pic}


def jaw_shares(px, py, mouth, chin, shut):
    """Of the way the bone `jaw` goes, how much the jaw's points go with it, and how much of the way `shut` does: when that
    has gone up by `shut` px the lower lip is behind the upper one's line, all along it, and the chin's edge (`chin`: its
    line) CHIN_RISES as far up."""
    (x0, _), (x1, _) = mouth["upper"][0], mouth["upper"][-1]
    _, lower = lips(mouth, px)
    down = np.maximum(py - lower, 0)
    # further down it is wider: how far it goes there is how far the lip does nearer the middle
    x = px + JAW_WIDER * down * np.clip(1 - 2 * (px - x0) / (x1 - x0), -1, 1)
    at = np.arange(x0, x1 + 1.0)
    top, low = lips(mouth, at)
    steep = blur(np.abs(np.gradient(low))[None], 4)[0]
    thick = 0.55 * LINE_WIDTH * np.hypot(1, np.minimum(steep, 4))    # how far under its middle the lip's ink reaches
    up = np.interp(x, at, (low - top + thick + 5) * smooth(0, 9, np.minimum(at - x0, x1 - at)) / shut)
    return up ** 0.6, up * (1 - (1 - CHIN_RISES) * smooth(0, 1, down / np.maximum(np.interp(px, *zip(*chin)) - lower, 1)))


def tucked(arm, drawn, chest):
    """The throwing arm, its shoulder coming out from behind the chest's fur (chest: a mask of the body below the chin),
    without what the cut took along of the body. drawn: the arm as drawn, unlit."""
    H, W = arm.shape[:2]
    out = arm.copy()
    out[..., 3] *= 1 - blur(erode(chest, 4).astype(float), 1) * smooth(ARM_TUCKED + 20, ARM_TUCKED, np.arange(H))[:, None]
    return inked(out, drawn, np.arange(W) > ARM_INKED[0])


def inked(arm, drawn, side):
    """An arm without what its cut took along of the body outside its own ink (see ARM_INKED; side: the columns that are
    beyond that). drawn: the arm as drawn, unlit."""
    out = arm.copy()
    yy = np.arange(arm.shape[0])[:, None]
    lum = blur(drawn[..., :3] @ np.array([0.3, 0.59, 0.11]) * drawn[..., 3], 1)
    ink = lum / np.maximum(blur(drawn[..., 3], 1), 1e-3) < 0.55
    free = ~ink & (side | (yy > ARM_INKED[1]))
    outside = out[..., 3] < 0.4
    was = outside.copy()
    for _ in range(ARM_SLIVER):
        outside |= dilate(outside, 1) & free
    gone = outside & ~was
    out[..., 3] *= 1 - np.clip(blur(gone.astype(float), 1) * 1.6, 0, 1)
    out[..., 3][dilate(gone, 6) & outside] = 0
    return out


def layers(rgba, eyes, turn, more):
    """The drawing cut into its layers (see GRIDS), in the room's light: pictures its size. turn, more: how its arms are
    when raised (arm_poses; the left one)."""
    H, W = rgba.shape[:2]
    body, arm = without_arm(rgba), cut_arm(rgba)
    armless, new = without_other_arm(body)
    raised, _ = raised_arm(rgba, turn, more)
    arms = {"raised": flipped(raised), "raised_L": raised}
    with ThreadPoolExecutor(5) as pool:
        whole, clean, both, armless, cheering = pool.map(lit, (
            body, without_tongue(body), stacked(body, arm), without_tongue(armless), stacked(stacked(armless, raised), arms["raised"])))
    flaps = {name: drawn_in(p, (W, H)) for name, p in FLAPS.items()}
    above_chin = drawn_in(HEAD_EDGE + [(1023, 0), (0, 0)], (W, H))

    def only(pic, m):
        return np.dstack([pic[..., :3], pic[..., 3] * np.clip(blur(m.astype(float), 1), 0, 1)])

    neck = behind(over(clean, armless, new), above_chin, NECK_BOX, NECK_DEEP, 0.35)
    up = np.interp(np.arange(W), *zip(*HEAD_EDGE)) - np.arange(H)[:, None]        # how far up behind the chin's line
    k = smooth(0, 45, up)[..., None]
    shadow = (np.array(NECK_COLOURS[0]) * (1 - k) + np.array(NECK_COLOURS[1]) * k) * (1 + 0.05 * strokes(
        np.random.default_rng(9), H, W))
    neck[..., :3] += (shadow - neck[..., :3]) * smooth(-1, 2, up)[..., None]
    across, down = np.arange(W), np.arange(H)[:, None]
    left, right = (np.interp(down, *zip(*((y, x) for x, y in reversed(curve(side))))) for side in NECK)
    neck[..., 3][(up > 0) & ((across < left) | (across > right)) | (up > -7) & (across > NECK[1][0][0] + 5)] = 0
    for side in NECK:
        m = shape(curve(side), (0, 0, W, H), LINE_WIDTH) * (up > -4)
        neck[..., :3] += (np.array(INK) - neck[..., :3]) * m[..., None]
        neck[..., 3] = np.maximum(neck[..., 3], m)
    neck[:NECK_BOX[1] + 11, :, 3] = 0
    neck[:NO_NECK[1], NO_NECK[0] + 1:, 3] = 0
    arms = {name: np.dstack([cheering[..., :3], pic[..., 3]]) for name, pic in arms.items()}
    fists = {name.replace("raised", "fist"): below_elbow(pic, raised_joints(name, turn, more)) for name, pic in arms.items()}
    floor = drawn_in(FLOOR, (W, H))
    shade = only(neck, dilate(floor, 2))
    neck[..., 3] *= 1 - np.clip(blur(floor.astype(float), 1), 0, 1)
    return {"floor": shade, "body": neck, "arm_L": other_arm(whole, rgba), **arms, **fists,
            "arm": tucked(np.dstack([both[..., :3], arm[..., 3]]), arm, (whole[..., 3] > 0.5) & ~above_chin),
            **cut_mouth(cut_head(clean, eyes, flaps), clean, MOUTH),
            **{name: only(clean, m) for name, m in flaps.items()},
            "tongue": only(whole, drawn_in(TONGUE, (W, H)))}


def joints(arm, left=ARM_JOINTS):
    """An arm's joints (source px): the left one's (its name ends in "_L"), or mirrored the throwing one's."""
    return dict(left) if arm.endswith("_L") else {k: mirrored(p) for k, p in left.items()}


def raised_joints(arm, turn, more):
    return joints(arm, arm_poses(turn, more)[0])


def below_elbow(pic, joint):
    """An arm's picture from the elbow on. joint: its joints."""
    yy, xx = np.nonzero(pic[..., 3] > 0)
    w = arm_shares(xx + 0.5, yy + 0.5, joint, {"arm": "shoulder", "forearm": "elbow", "hand": "wrist"}, 0)
    out = pic.copy()
    out[yy, xx, 3] *= smooth(0.60, 0.80, w["forearm"] + w["hand"] + w["wrist"] + 0.5 * w["elbow"])
    return out


def to_segment(px, py, a, b):
    """Each point's distance (px) from the segment a-b."""
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    t = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(px - ax - t * dx, py - ay - t * dy)


def grid_mesh(alpha, grid):
    """A mesh over the picture (alpha > 0.01): its bounding box in grid px cells, those with any picture within 3 px.
    Its points (px), triangles and box (x0, y0, x1, y1)."""
    H, W = alpha.shape
    ys, xs = np.nonzero(alpha > 0.01)
    x0, x1 = max(0, xs.min() - 2), min(W, xs.max() + 3)
    y0, y1 = max(0, ys.min() - 2), min(H, ys.max() + 3)
    gx = np.unique(np.append(np.arange(x0, x1, grid), x1))
    gy = np.unique(np.append(np.arange(y0, y1, grid), y1))
    filled = alpha > 0.01
    used, points, triangles = {}, [], []

    def point(i, j):
        if (i, j) not in used:
            used[(i, j)] = len(points)
            points.append((gx[i], gy[j]))
        return used[(i, j)]

    for j in range(len(gy) - 1):
        for i in range(len(gx) - 1):
            if not filled[max(0, gy[j] - 3):gy[j + 1] + 3, max(0, gx[i] - 3):gx[i + 1] + 3].any():
                continue
            tl, tr, bl, br = point(i, j), point(i + 1, j), point(i, j + 1), point(i + 1, j + 1)
            triangles += [tl, tr, bl, tr, br, bl]
    return np.array(points, float), triangles, (x0, y0, x1, y1)


def weighted(at, weights, bones_json, setup):
    """Spine's weighted vertices: each point (at: Spine units) on up to 4 bones, by its weights, in each bone's own
    frame in the setup pose (setup: from posed)."""
    vertices = []
    for k in range(len(at)):
        w = weights[k].copy()
        w[w < 0.01] = 0
        top = [t for t in np.argsort(-w)[:4] if w[t] > 0]
        total = sum(w[t] for t in top)
        vertices.append(len(top))
        for t in top:
            bx, by, rot = setup[bones_json[t]["name"]]
            c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
            dx, dy = at[k][0] - bx, at[k][1] - by
            vertices += [int(t), round(c * dx + s * dy, 2), round(-s * dx + c * dy, 2), round(w[t] / total, 4)]
    return vertices


EASE = {"lin": lambda u: u, "io": lambda u: u * u * (3 - 2 * u), "in": lambda u: u * u,
        "out": lambda u: 1 - (1 - u) * (1 - u)}


def eased(keys, t):
    """The value at t from keys [(time, value[, ease into it])], eased between them (default "io").
    (symbols-spine.py uses this.)"""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0, *_), (t1, v1, *e) in zip(keys, keys[1:]):
        if t <= t1:
            u = EASE[e[0] if e else "io"]((t - t0) / (t1 - t0))
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def posed(bones_json, turns, moves={}):
    """Each bone's place and turn on the skeleton (Spine units, degrees) with these turns (degrees, from the setup
    pose) and moves (x, y) added, not scaled."""
    out = {}
    for bone in bones_json:
        rot = bone.get("rotation", 0) + turns.get(bone["name"], 0)
        if "parent" not in bone:
            out[bone["name"]] = (0.0, 0.0, rot)
            continue
        px, py, pr = out[bone["parent"]]
        c, s = math.cos(math.radians(pr)), math.sin(math.radians(pr))
        dx, dy = moves.get(bone["name"], (0, 0))
        x, y = bone.get("x", 0) + dx, bone.get("y", 0) + dy
        out[bone["name"]] = (px + c * x - s * y, py + s * x + c * y, pr + rot)
    return out


def along(px, py, line):
    """How far along the line (places joined up, going straight on past its ends) each point is, px."""
    out, best, done = np.zeros(len(px)), np.full(len(px), np.inf), 0.0
    for k, ((ax, ay), (bx, by)) in enumerate(zip(line, line[1:])):
        length = math.hypot(bx - ax, by - ay)
        u = ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / length
        far = to_segment(px, py, (ax, ay), (bx, by))
        on = np.clip(u, 0 if k else -np.inf, length if k < len(line) - 2 else np.inf)
        out = np.where(far < best, done + on, out)
        best = np.minimum(best, far)
        done += length
    return out


def shares(layer, px, py, eyes, shut):
    """Which bones the points (source px) of a layer follow, and how much: {bone: 0..1}. (The arm: arm_shares.) shut: how
    far the bone `shut` goes up to shut the mouth."""
    at = {name: p for name, _, p in BONES}

    def give(w, bone, k):
        """The bone takes k (0..1) of every other bone's share."""
        return {**{b: v * (1 - k) for b, v in w.items()}, bone: k}

    def round_(p, rx, ry):
        return np.exp(-((px - p[0]) / rx) ** 2 - ((py - p[1]) / ry) ** 2)

    if layer == "body":
        up, chest, left = smooth(1345, 1175, py), smooth(1130, 930, py), px < 430
        w = {"foot_L": (1 - up) * left, "foot_R": (1 - up) * ~left, "hips": up * (1 - chest), "chest": up * chest}
        w = give(w, "knee_L", 0.6 * round_(at["knee_L"], 95, 62) * left)
        return give(w, "knee_R", 0.6 * round_(at["knee_R"], 95, 62) * ~left)
    if layer in ("head", "jaw"):
        w = give({"head": np.ones(len(px))}, "brow", 0.9 * round_((443, 415), 95, 24))
        for name, eye in eyes.items():
            w = give(w, "pop" + name[-2:], smooth(1.6, 1.1, np.hypot(*to_spin(eye, px, py)) / eye["a"]))
        w = give(w, "tuft", smooth(455, 340, py) * smooth(300, 330, py) * smooth(505, 530, px) * smooth(690, 655, px))
        w = give(w, "cheek_L", 0.85 * smooth(275, 170, px) * smooth(460, 500, py))
        w = give(w, "cheek_R", 0.85 * smooth(690, 775, px) * smooth(545, 580, py))
        for s, (root, fold) in {"L": (75, (95, 235)), "R": (70, (70, 190))}.items():
            up = along(px, py, [at["ear_" + s], at["ear_" + s + "2"], at["ear_" + s + "3"]])
            ear = sample(soft_mask([EARS[s]], (1024, 1536)), px, py) * smooth(-5, root, up)
            second = ear * smooth(*fold, up)
            w = give(w, "ear_" + s, ear)
            w["ear_" + s + "2"] = w["ear_" + s] * second
            w["ear_" + s] = w["ear_" + s] * (1 - second)
        if layer == "jaw":
            down, up = jaw_shares(px, py, MOUTH, HEAD_EDGE, shut)
            w = {**give(w, "jaw", down), "jaw": down - up, "shut": up}
        return w
    if layer == "tongue":
        down = along(px, py, [(400, 690), at["tongue_tip"], (456, 815)])
        one, two = smooth(5, 60, down), smooth(55, 120, down)
        drop = smooth(806, 822, py) * smooth(395, 412, px) * smooth(456, 446, px)
        return give({"tongue_root": 1 - one, "tongue": one * (1 - two), "tongue_tip": one * two}, "drool", drop)
    s = layer[-1]                                       # a flap
    out = along(px, py, [at["ear_" + s + "3"], at["ear_" + s + "4"], TIPS[s]])
    first, tip = smooth(5, 150, out), smooth(130, 330, out)
    return {"ear_" + s + "2": 1 - first, "ear_" + s + "3": first * (1 - tip), "ear_" + s + "4": first * tip}


def arm_shares(px, py, joint, halves, stays=None):
    """The same for the throwing arm's points: each on the part it is nearest, softly, and where two parts meet on the
    bone that turns half as far as the second (halves); stays: as SHOULDER_STAY."""
    hand = np.minimum(to_segment(px, py, joint["wrist"], joint["fist"]),
                      np.maximum(np.hypot(px - joint["fist"][0], py - joint["fist"][1]) - FIST_RADIUS, 0))
    near = np.stack([to_segment(px, py, joint["shoulder"], joint["elbow"]),
                     to_segment(px, py, joint["elbow"], joint["wrist"]), hand])
    soft = np.exp(-(near - near.min(axis=0)) / JOINT_BLEND)
    soft /= soft.sum(axis=0)
    top = joint["shoulder"][1]
    stay = (SHOULDER_STAY if stays is None else stays) * smooth(top + 10, top - 40, py) * soft[0]
    w = {"chest": stay, "arm": soft[0] - stay, "forearm": soft[1], "hand": soft[2]}
    for up, low in (("chest", "arm"), ("arm", "forearm"), ("forearm", "hand")):
        both = np.minimum(w[up], w[low])
        w[up], w[low], w[halves[low]] = w[up] - both, w[low] - both, 2 * both
    return w


def glow_picture(hole=0):
    """A soft round white light, fading out to the picture's edge; clear inside the eye when that is 1/hole its size."""
    n = GLOW_SIZE
    yy, xx = np.mgrid[0:n, 0:n] + 0.5
    r = np.hypot(xx - n / 2, yy - n / 2) / (n / 2)
    a = np.clip(1 - r, 0, 1) ** 2 * (1 + 2 * r) * smooth(1, 0.8, r)
    if hole:
        a = a * smooth(0.86 / hole, 1.06 / hole, r)
    return np.dstack([np.ones((n, n, 3)), a])


def ball_rim(eye):
    """What is round and over a popped eye's spiral, in the spin bone's units (a circle there, the eye's ellipse as it is
    drawn): its ink, its shade and its glint. The picture and how big it is."""
    a, squash = eye["a"], eye["b"] / eye["a"]
    n = int(math.ceil(2 * (a + (BALL_INK + 2) / squash)))
    yy, xx = np.mgrid[0:n, 0:n] + 0.5
    u, v = (xx - n / 2) / a, (n / 2 - yy) / a                     # 1 at the eye's edge
    r = np.hypot(u, v)
    out = (r - 1) * a / np.maximum(np.hypot(u, v / squash) / np.maximum(r, 1e-6), 1e-6)     # px past it, as drawn
    ink = np.clip(BALL_INK - 2 - out + 0.5, 0, 1) * np.clip(out + 2.5, 0, 1)
    # the lamp's side of it, as drawn (the picture is turned by the eye's angle and squashed)
    t = math.radians(eye["angle"])
    x, y = math.cos(t) * u - math.sin(t) * v * squash, math.sin(t) * u + math.cos(t) * v * squash
    lx, ly = (-1 if MIRRORED else 1) * LAMP[0], -LAMP[1]
    lx, ly = lx / math.hypot(lx, ly), ly / math.hypot(lx, ly)
    shade = 0.62 * smooth(0.55, 1.1, np.hypot(x + 0.34 * lx, y + 0.34 * ly) ** 1.0) * smooth(1.04, 0.98, r)
    (gx, gy), (wide, high) = GLINT
    side = ((x - gx) * ly - (y - gy) * lx) / wide, ((x - gx) * lx + (y - gy) * ly) / high
    glint = 0.92 * smooth(1.12, 0.88, np.hypot(*side)) * smooth(1, 0.95, r)
    rgb = np.zeros((n, n, 3)) + np.array(LIGHT["deep"]) * 0.45
    rgb += (1 - rgb) * (glint / np.maximum(glint + shade * (1 - glint), 1e-6))[..., None]
    rgb += (np.array(INK) - rgb) * ink[..., None]
    return np.dstack([rgb, np.maximum(ink, 1 - (1 - shade) * (1 - glint))]), n


def stalk_picture():
    """A popped eye's stalk lying down, its socket's end at the left, dark."""
    length, wide, ink = STALK
    yy, xx = np.mgrid[0:wide, 0:length] + 0.5
    v = 2 * yy / wide - 1
    rng = np.random.default_rng(12)
    k = smooth(-0.55, 0.75, v + 0.05 * strokes(rng, wide, length)[..., 0])
    rgb = np.array(STALK_COLOURS[0]) * (1 - k[..., None]) + np.array(STALK_COLOURS[1]) * k[..., None]
    rgb = rgb * (1 + 0.035 * strokes(rng, wide, length))
    rgb = rgb * (1 - 0.95 * smooth(0.30, 0.04, xx / length)[..., None]) + np.array(SOCKET) * 0.95 * smooth(0.30, 0.04, xx / length)[..., None]
    line = smooth(ink + 1.5, ink - 0.5, np.minimum(yy, wide - yy))
    rgb += (np.array(INK) - rgb) * line[..., None]
    return np.dstack([np.clip(rgb, 0, 1), smooth(0, 1.5, np.minimum(yy, wide - yy))])


def popping_bones(name, eye, at):
    """The bones of an eye that pops out (see BALL_INK...), on the head at `at` (from it)."""
    s = name[-2:]
    here = {"parent": "head", "x": round(at[0], 2), "y": round(at[1], 2)}
    return [*({"name": bone + s, **here} for bone in ("stalk", "bend", "ball")),
            {"name": f"ball{s}_eye", "parent": "ball" + s, "rotation": round(eye["angle"], 2), "scaleY": round(eye["b"] / eye["a"], 4)},
            {"name": f"ball{s}_spin", "parent": f"ball{s}_eye"}]


def popping_slots():
    """Their slots, over everything of it, the one further from the board first: empty but while they are out."""
    return [{"name": part + s, "bone": bone % s} for s in ("_L", "_R") for part, bone in (
        ("stalk", "stalk%s"), ("ball", "ball%s_spin"), ("rim", "ball%s_eye"))]


def popped_out(eyes, index):
    """The eyes popped out: the pictures and the attachments of their balls, stalks and sockets (these for the eyes' own
    slots). index: each bone's number."""
    n = 32
    yy, xx = np.mgrid[0:n, 0:n] + 0.5
    dark = np.dstack([np.zeros((n, n, 3)) + np.array(SOCKET), np.clip(n / 2 - np.hypot(xx - n / 2, yy - n / 2), 0, 1)])
    pictures, attachments = {"stalk": resized(bleed(stalk_picture()), BODY_SCALE), "socket": resized(dark, 1)}, {}

    def square(size, **more):
        return {**more, "width": round(float(size), 2), "height": round(float(size), 2)}

    for name, eye in eyes.items():
        s = name[-2:]
        pic, size = ball_rim(eye)
        pictures["rim" + s] = resized(bleed(pic), EYE_SCALE)
        attachments[name] = {"socket" + s: square(2 * eye["radius"], path="socket")}
        attachments["ball" + s] = {"ball" + s: square(2 * (eye["a"] + 5), path=name)}
        attachments["rim" + s] = {"rim" + s: square(size)}
        cells, uvs, vertices, triangles = 14, [], [], []
        for k in range(cells + 1):
            u = k / cells
            for j, v in enumerate((0, 0.5, 1)):
                uvs += [round(u, 4), v]
                at = [(b, w) for b, w in (("stalk" + s, (1 - u) ** 2), ("bend" + s, 2 * u * (1 - u)), ("ball" + s, u * u)) if w > 0]
                vertices.append(len(at))
                for b, w in at:
                    vertices += [index[b], 0, round((0.5 - v) * STALK[1], 2), round(w, 4)]
                if k < cells and j < 2:
                    i = 3 * k + j
                    triangles += [i, i + 3, i + 1, i + 3, i + 4, i + 1]
        attachments["stalk" + s] = {"stalk" + s: {"type": "mesh", "path": "stalk", "uvs": uvs, "triangles": triangles, "hull": 0,
                                                  "vertices": vertices, "width": STALK[0], "height": STALK[1]}}
    return pictures, attachments


def write_atlas(pictures):
    """The pictures on one page, the tallest first, in rows: bunny.webp and bunny.atlas."""
    names = sorted(pictures, key=lambda n: -pictures[n].height)
    place, x, y, shelf = {}, PAD, PAD, 0
    for name in names:
        w, h = pictures[name].size
        if x + w + PAD > PAGE_W:
            x, y, shelf = PAD, y + shelf + PAD, 0
        place[name] = (x, y)
        x += w + PAD
        shelf = max(shelf, h)
    page_h = -(-(y + shelf + PAD) // 4) * 4
    page = Image.new("RGBA", (PAGE_W, page_h), (0, 0, 0, 0))
    for name in names:
        page.paste(pictures[name], place[name])
    os.makedirs(OUT_DIR, exist_ok=True)
    page.save(os.path.join(OUT_DIR, NAME + ".webp"), quality=92, alpha_quality=100, method=6)
    lines = [NAME + ".webp", "\tsize: %d, %d" % (PAGE_W, page_h), "\tfilter: MipMapLinearLinear, Linear"]
    for name in names:
        lines += [name, "\tbounds: %d, %d, %d, %d" % (*place[name], *pictures[name].size)]
    with open(os.path.join(OUT_DIR, NAME + ".atlas"), "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("atlas %dx%d, %s.webp %d KB" % (PAGE_W, page_h, NAME, size_of(".webp")))


def size_of(ending):
    return os.path.getsize(os.path.join(OUT_DIR, NAME + ending)) // 1024


def load_motion():
    """bunny-motion.py, beside this."""
    spec = importlib.util.spec_from_file_location("bunny_motion", os.path.join(HERE, "bunny-motion.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    motion = load_motion()
    rgba = np.asarray(Image.open(SOURCE).convert("RGBA"), float) / 255
    rgba[..., 3] = np.clip(rgba[..., 3] / rgba[..., 3].max(), 0, 1)   # the drawing's alpha tops out at 254

    # --- the eyes
    eyes = {}
    for name, guess in EYES.items():
        eye = eyes[name] = measure_eye(rgba, guess)
        # the spiral's circle reaches in under the ink all round the eye (in the spin bone's units)
        ys, xs = np.nonzero(eye["mask"])
        x, y = eye["corner"]
        eye["radius"] = np.hypot(*to_spin(eye, x + xs + 0.5, y + ys + 0.5)).max() + 8
        print("%s: centre (%.1f, %.1f), semi-axes %.1f x %.1f, angle %.1f, spiral radius %.1f" % (
            name, *eye["centre"], eye["a"], eye["b"], eye["angle"], eye["radius"]))

    # --- the bones (none turned or scaled in the setup pose but the eyes' and the arm's, which are as drawn)
    where = {name: skel(p) for name, _, p in BONES}
    bones = []

    def bone_at(name, parent, at, **more):
        bones.append({"name": name, "parent": parent, "x": round(at[0], 2), "y": round(at[1], 2), **more})

    for name, parent, _ in BONES:
        if parent:
            bone_at(name, parent, [where[name][i] - where[parent][i] for i in (0, 1)])
        else:
            bones.append({"name": name})
    for name, eye in eyes.items():
        at = skel(eye["centre"])
        bone_at("pop" + name[-2:], "head", [at[i] - where["head"][i] for i in (0, 1)])
        bones.append({"name": name, "parent": "pop" + name[-2:], "rotation": round(eye["angle"], 2),
                      "scaleY": round(eye["b"] / eye["a"], 4)})
        bones.append({"name": name + "_spin", "parent": name})
        bones += popping_bones(name, eye, [at[i] - where["head"][i] for i in (0, 1)])

    grip_in = [mirrored(p) for p in GRIP_IN_FIST]

    def angle(a, b):
        """The way from a to b (source px) in Spine's degrees (y up)."""
        return math.degrees(math.atan2(a[1] - b[1], b[0] - a[0]))

    rest = {}                                            # each arm bone's turn in the setup pose, from its parent
    for s in ("", "_L"):
        joint, line = joints("arm" + s), [("arm", "shoulder", "elbow"), ("forearm", "elbow", "wrist"), ("hand", "wrist", "fist")]
        if not s:                                        # what it throws, in the throwing one's fist
            joint["grip"] = tuple((grip_in[0][i] + grip_in[1][i]) / 2 for i in (0, 1))
        parent, base, up_turn = "chest", where["chest"], 0.0
        for name, a, b in line + ([] if s else [("grip", "grip", None)]):
            at, turned = skel(joint[a]), angle(joint[a], joint[b]) if b else angle(*grip_in)
            cos, sin = math.cos(math.radians(up_turn)), math.sin(math.radians(up_turn))
            dx, dy = at[0] - base[0], at[1] - base[1]
            rest[name + s] = turned - up_turn
            bone_at(name + s, parent, (cos * dx + sin * dy, -sin * dx + cos * dy), rotation=round(rest[name + s], 2))
            if name + s in motion.HALVES:
                bones.append({**bones[-1], "name": motion.HALVES[name + s]})
            parent, base, up_turn = name + s, at, turned
    bones.append({"name": "flight", "parent": "root"})
    index = {bone["name"]: i for i, bone in enumerate(bones)}
    setup = posed(bones, {})
    print("at rest: " + ", ".join("%s %.1f" % one for one in rest.items()) + " degrees")

    # --- the layers' pictures and meshes, and each point's weights
    up_turn, up_more = [-v for v in motion.RAISED[:3]], motion.RAISED[3:]                # the left arm's
    cut = layers(rgba, eyes, up_turn, up_more)
    # where the bones are with the arms raised: their pictures are drawn that way
    turns, moves = {}, {}
    for k, name in enumerate(("arm", "forearm", "hand")):
        for s, way in (("", 1), ("_L", -1)):
            turns[name + s], turns[motion.HALVES[name + s]] = way * motion.RAISED[k], way * motion.RAISED[k] / 2
            if k:
                more = motion.RAISED[2 + k]
                moves[name + s], moves[motion.HALVES[name + s]] = (more, 0), (more / 2, 0)
    raised = posed(bones, turns, moves)
    pictures, attachments, boxes = {}, {}, []
    for name, grid in GRIDS.items():
        pts, triangles, (x0, y0, x1, y1) = grid_mesh(cut[name][..., 3], grid)
        px, py = pts[:, 0], pts[:, 1]
        up = name.startswith(("raised", "fist"))
        if up or name in ("arm", "arm_L"):
            s = "_L" if name.endswith("_L") else ""
            share = arm_shares(px, py, raised_joints(name, up_turn, up_more) if up else joints(name),
                               {k: motion.HALVES[k + s] for k in ("arm", "forearm", "hand")}, 0 if up else None)
            share = {bone + s if bone in ("arm", "forearm", "hand") else bone: w for bone, w in share.items()}
        else:
            share = shares(name, px, py, eyes, motion.SHUT)
        weights = np.zeros((len(pts), len(bones)))
        for bone, w in share.items():
            weights[:, index[bone]] = w
        uvs = [round(v, 5) for x, y in pts for v in ((x - x0) / (x1 - x0), (y - y0) / (y1 - y0))]
        attachments[name] = {name: {
            "type": "mesh", "uvs": uvs, "triangles": triangles, "hull": 0, "width": float(x1 - x0),
            "height": float(y1 - y0), "vertices": weighted([skel(p) for p in pts], weights, bones, raised if up else setup)}}
        pictures[name] = resized(bleed(cut[name][y0:y1, x0:x1]), BODY_SCALE)
        if not up:
            boxes.append((x0, y0, x1, y1))
        print("%s: %d points, %d triangles" % (name, len(pts), len(triangles) // 3))
    for name, bone in (("teeth", "teeth"), ("floor", "root")):
        ys, xs = np.nonzero(cut[name][..., 3] > 0.01)
        x0, y0, x1, y1 = xs.min() - 2, ys.min() - 2, xs.max() + 3, ys.max() + 3
        x, y = skel(((x0 + x1) / 2, (y0 + y1) / 2))
        attachments[name] = {name: {"x": round(x - setup[bone][0], 2), "y": round(y - setup[bone][1], 2),
                                    "width": int(x1 - x0), "height": int(y1 - y0)}}
        pictures[name] = resized(bleed(cut[name][y0:y1, x0:x1]), BODY_SCALE)

    # --- the eyes' pictures: the spirals, turning, and their glow
    def square(size, **more):
        return {**more, "width": round(float(size), 2), "height": round(float(size), 2)}

    for seed, (name, eye) in enumerate(eyes.items()):
        for part, one in ((name, eye), (name + "_lit", {**eye, "colours": [np.array(c) for c in LIT_EYE]})):
            pic, n = spiral_picture(one, one["radius"], seed)
            pictures[part] = resized(bleed(pic), EYE_SCALE)
            attachments[part] = {part: square(n)}
        for part, size in (("halo", HALO), ("bloom", BLOOM)):
            attachments[f"{name}_{part}"] = {f"{name}_{part}": square(2 * eye["a"] * size, path=part)}
    pictures["halo"], pictures["bloom"] = resized(glow_picture(HALO), 1), resized(glow_picture(), 1)

    more, meant = popped_out(eyes, index)
    pictures.update(more)
    for name, eye in eyes.items():
        attachments[name].update(meant.pop(name))
    attachments.update(meant)
    write_atlas(pictures)

    # --- the slots, back to front: what it holds behind the arm, the spirals behind the head's eye holes, and what it
    # threw, in flight, in front of all
    slots = [{"name": "floor", "bone": "root", "attachment": "floor"},
             {"name": "raised", "bone": "arm"}, {"name": "raised_L", "bone": "arm_L"},
             {"name": "body", "bone": "root", "attachment": "body"}, {"name": "arm_L", "bone": "arm_L", "attachment": "arm_L"},
             {"name": "held", "bone": "grip"}, {"name": "arm", "bone": "arm", "attachment": "arm"},
             {"name": "jaw", "bone": "jaw", "attachment": "jaw"},
             {"name": "teeth", "bone": "teeth", "attachment": "teeth"}]
    for name in eyes:
        slots += [{"name": name, "bone": name + "_spin", "attachment": name},
                  {"name": name + "_lit", "bone": name + "_spin", "color": "ffffff00"}]
    slots += [{"name": name, "bone": bone, "attachment": name} for name, bone in (
        ("head", "head"), ("flap_L", "ear_L3"), ("flap_R", "ear_R3"), ("tongue", "tongue"))]
    slots += [{"name": "fist", "bone": "forearm"}, {"name": "fist_L", "bone": "forearm_L"}]
    slots += popping_slots()
    slots += [{"name": name + "_halo", "bone": name, "color": HALO_COLOUR + "00"} for name in eyes]
    slots += [{"name": name + "_bloom", "bone": name, "color": BLOOM_COLOUR + "00", "blend": "additive"}
              for name in eyes]
    slots.append({"name": "thrown", "bone": "flight"})
    attachments["held"], attachments["thrown"] = {"held": {"type": "point"}}, {"thrown": {"type": "point"}}

    (x0, y0), (x1, y1) = np.min(boxes, axis=0)[:2], np.max(boxes, axis=0)[2:]
    skeleton = {
        "skeleton": {"spine": SPINE_VERSION, "x": float(x0 - ORIGIN[0]), "y": float(ORIGIN[1] - y1),
                     "width": float(x1 - x0), "height": float(y1 - y0), "fps": 30, "images": "", "audio": ""},
        "bones": bones,
        "slots": slots,
        "skins": [{"name": "default", "attachments": attachments}],
        "events": {"release": {}},
        "animations": motion.animations(bones, setup, rest),
    }
    with open(os.path.join(OUT_DIR, NAME + ".json"), "w", newline="\n") as f:
        json.dump(skeleton, f, separators=(",", ":"))
    print("%d bones; %s.json %d KB" % (len(bones), NAME, size_of(".json")))


if __name__ == "__main__":
    main()
