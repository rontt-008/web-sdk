"""LSD Bunny's bunny riding on its cloud in the free spins, as a Spine 4.2 skeleton, from the user's drawing
(cloudbunny.png). Writes static/assets/spines/cloud-bunny/cloud-bunny.json, cloud-bunny.atlas and cloud-bunny.webp. What
it does is worked out in cloud-bunny-motion.py. It is the standing bunny's (bunny-spine.py) other shape, so its slots
(`held`, `thrown`), its `grip` bone, its `release` event and its `throw`, `glow`, `bite`, dances and cheers have the same
names, and the game plays them the same way.

The rig (places in source px of the drawing, 1145x1374, y down; Spine's units are source px too, y up, from ORIGIN, under
the middle of the cloud). It faces right, as drawn; the game mirrors it.
- The drawing's ink closes it off into areas of colour. Each part is the areas its points are in (PARTS) and the ink round
  them, so every part has its whole outline to itself; only the head (HEAD_EDGE, under its chin), the ears' floppy ends
  (FLAPS), the arm's shoulder (FLUFF) and the far paw's wrist (FAR_PAW) are cut through fur. The loose sliver under the
  cloud and the pale fleck at its left end, left over from the cutting out, are gone.
- The layers, back to front (GRIDS): two puffs of smoke, the tail, the far arm, the body, the cloud, the leg, the far paw,
  the throwing arm, the jaw and the teeth (cut along its MOUTH as the standing one's), the head, the ears' floppy ends and
  the tongue with its drool. What a layer hides is painted in behind
  it, in the drawing's own crayon: the cloud goes on under the bunny (CLOUD_LINES: its top's outline there), whole, so it
  can be seen without it; the belly and the chest's fluff behind the arm, the mouth behind the tongue, the ears' insides,
  the tail and the far arm behind what is in front of them.
- The bunny is in the light of the game's room, as the standing one is (bunny-spine.py's lit); the cloud keeps the
  drawing's own colours, those of the smoke it comes from.
- Each layer is a weighted grid mesh. `float` carries it all; the cloud's points are on `cloud` and the bones of its lobes
  and swirls (LOBES, SWIRLS). The foot is on `cloud` and the far paw on `far_paw`, on it, so they stay where they are on it
  while the body moves over them; the throwing paw is held there by the motion. The body goes up and down with the cloud
  but isn't squashed with it (`hips` doesn't inherit its scale).
- The eyes, their glow and how they pop out are made as the standing bunny's are.

Run with any Python with numpy and Pillow (e.g. math-sdk's env): python cloud-bunny-spine.py
"""
import importlib.util, json, math, os
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "cloudbunny.png")
OUT_DIR = os.path.join(HERE, "..", "static", "assets", "spines", "cloud-bunny")
NAME = "cloud-bunny"


def load(file):
    """A script beside this one (their names aren't Python's)."""
    spec = importlib.util.spec_from_file_location(file.replace("-", "_"), os.path.join(HERE, file + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


rig, logo, motion = load("bunny-spine"), load("logo-spine"), load("cloud-bunny-motion")
blur, dilate, erode, opened, smooth, curve, drawn_in = (
    rig.blur, rig.dilate, rig.erode, rig.opened, rig.smooth, rig.curve, rig.drawn_in)

ORIGIN = (580, 1340)
ATLAS_SCALE = 0.7       # the drawing's size in the atlas (it shows at about a third of its size, twice that on a sharp screen)
EYE_SCALE = 0.9
PAGE_W = 1400
PAD = 4
WEBP_METHOD = 6
# The layers that are meshes, back to front: their cells, in source px
GRIDS = {"tail": 26, "far_arm": 18, "body": 24, "cloud": 27, "leg": 26, "far_paw": 40, "arm": 12, "jaw": 11, "head": 25,
         "flap_L": 22, "flap_R": 22, "tongue": 12}
INKED = 18              # how wide the drawing's outlines are, at most, px

# The parts, front to back: points in the areas of colour that are theirs. (The rest of the picture is the head's and the
# cloud's.)
PARTS = {
    "tongue": [(550, 650)],
    "arm": [(560, 840)],
    "leg": [(360, 880)],
    "far": [(700, 780)],
    "torso": [(440, 790), (500, 930)],
    "tail": [(260, 770)],
    "fluff": [(620, 760)],
    "puff_1": [(130, 680)],
    "puff_2": [(45, 820)],
    "cloud": [(110, 1000), (240, 1020), (700, 1150), (540, 1000), (240, 1200)],
}

# The head is all above this line, under its chin's outline
HEAD_EDGE = [(0, 650), (330, 665), (370, 640), (384, 644), (395, 650), (410, 658), (425, 665), (440, 670), (452, 672),
             (461, 673), (470, 675), (480, 678), (490, 682), (500, 686), (510, 692), (520, 699), (530, 705), (540, 709),
             (560, 712), (580, 712), (598, 709), (610, 706), (622, 704), (640, 703), (655, 703), (670, 702), (690, 700),
             (704, 702), (712, 711), (722, 712), (745, 706), (790, 714), (830, 690), (900, 650), (1144, 640)]
# The ears' floppy ends, from the fold down, with the outline between them and the ear
FLAPS = {
    "flap_L": [(584, 62), (577, 85), (569, 98), (554.5, 111.5), (538.5, 126.5), (523.5, 141.5), (508.5, 156.5), (493.5, 170.5),
               (478.5, 185.5), (467.5, 198.5), (455.5, 209.5), (443.5, 222.5), (433, 234), (423, 246.5), (405, 288), (370, 330), (310, 368), (230, 340),
               (215, 200), (320, 50), (480, -5), (600, -5), (604, 40)],
    "flap_R": [(803, 196), (804.5, 215), (804, 240), (805, 262), (808, 290), (811, 318), (813.5, 340), (815.5, 362), (815.5, 381),
               (808, 388), (806, 412), (808, 442), (816, 470), (850, 520), (930, 590), (1060, 595), (1062, 350), (960, 240),
               (890, 170), (850, 130), (815, 122), (780, 128), (780, 165)],
}
# What goes on behind each flap: the ear's inside, up to `outline` (see bunny-spine.py's)
BEHIND_FLAPS = {
    "flap_L": {"outline": [(440, 240), (426, 206), (422, 166), (432, 126), (458, 88), (500, 56)],
               "closed": [(620, 20), (640, 300), (450, 300)], "deep": 95, "box": (395, 5, 640, 300),
               "fold": [(584, 104), (556, 70), (545, -5), (720, -5), (720, 180), (630, 180)]},
    "flap_R": {"outline": [(812, 371), (838, 354), (856, 326), (864, 290), (858, 246), (842, 206)],
               "closed": [(790, 180), (790, 380)], "deep": 80, "box": (760, 120, 900, 420),
               "fold": [(806, 236), (745, 205), (690, 110), (870, 110), (870, 205)]},
}

# Behind the arm: the chest's fluff down to the line FLUFF, the belly down to BELLY's edge (its outline from the fluff on
# the right, going in under the cloud), and the far arm's lower outline, where the arm's paw covers it
FLUFF = [(462, 750), (474, 784), (489, 764), (504, 796), (521, 768), (540, 794), (556, 772)]
SHOULDER = [(380, 655), (380, 768), (418, 768), (430, 800), (446, 798), (455, 766), *FLUFF, (600, 772), (600, 655)]
BELLY = [(606, 824), (600, 846), (588, 868), (573, 890), (557, 910), (538, 940)]
TORSO = [(350, 800), (470, 750), (556, 772), (606, 822), (600, 846), (588, 868), (573, 890), (557, 910), (538, 945),
         (520, 1040), (400, 1040), (370, 990), (380, 880)]
FAR_LINE = [(636, 784), (662, 804), (690, 826), (715, 848), (735, 871), (748, 892)]
FAR_BEHIND = [(630, 780), (700, 770), (790, 860), (770, 900), (748, 892), (735, 871), (715, 848), (690, 826), (662, 804)]
BELLY_COLOURS = ((0.90, 0.79, 0.85), (0.72, 0.61, 0.72))   # at its top and lower down
# The arm's own top, a round end in the shoulder's fur (softly: ARM_FEATHER px)
ARM_TOP = [(380, 655), (380, 790), (420, 812), (452, 808), (454, 768), (462, 744), (476, 722), (498, 710), (521, 714),
           (538, 730), (549, 750), (562, 772), (640, 772), (640, 655)]
ARM_FEATHER = 5
# Behind the tongue: the mouth above LIP, the chin above JAW, the chest under it
LIP = [(482, 577), (494, 598), (507, 617), (522, 634), (542, 648), (566, 657), (590, 660), (612, 656)]
JAW = [(512, 692), (530, 702), (552, 707), (576, 708), (602, 705)]
ARM_SIDE = [(534, 746), (545, 761), (560, 778)]         # the arm's outline behind the drool
TEETH = [(572, 540), (668, 540), (668, 575), (650, 628), (640, 632), (612, 625), (590, 617), (578, 612), (572, 610)]
# The far paw, cut from its arm across the wrist
FAR_PAW = [(740, 846), (748, 828), (770, 803), (792, 786), (830, 774), (885, 785), (925, 825), (925, 872), (908, 900),
           (880, 914), (830, 924), (792, 916), (778, 894), (774, 872), (770, 856)]

# The cloud without the bunny: the outline of its top where the bunny is on it (places, how wide at its start, middle and
# end), the areas under those lines, and where it is in shade there
CLOUD_LINES = [
    ([(222, 916), (240, 928), (256, 941), (272, 955), (290, 971), (304, 985)], (13, 14, 14)),
    ([(240, 978), (256, 975), (273, 975), (290, 980), (306, 989)], (14, 15, 14)),
    ([(308, 994), (314, 976), (334, 953), (361, 943), (388, 948), (411, 966), (431, 988), (453, 1005), (474, 1022),
      (487, 1040)], (14, 15, 12)),
    ([(486, 975), (480, 992), (480, 1010), (484, 1030), (493, 1050)], (15, 15, 11)),
    ([(374, 1141), (386, 1126), (402, 1110), (426, 1094), (450, 1081), (476, 1069), (500, 1062), (514, 1061)], (3, 15, 14)),
    ([(505, 943), (515, 933), (526, 925), (540, 916), (556, 910), (573, 908), (590, 910), (605, 917), (618, 928),
      (629, 943)], (14, 15, 13)),
    ([(572, 973), (590, 961), (606, 953), (630, 938), (658, 922), (692, 905), (726, 890), (745, 882.5), (765, 876.5),
      (784, 872.5), (825, 867), (855, 864), (885, 862), (920, 861), (945, 860.5)], (15, 15, 14)),
]
CLOUD_UNDER = [
    [(215, 1045), (235, 985), (256, 975), (273, 975), (290, 980), (306, 989), (314, 976), (334, 953), (361, 943), (388, 948),
     (411, 966), (431, 988), (453, 1005), (474, 1022), (482, 1020), (493, 1050), (512, 1062), (500, 1160), (360, 1170),
     (280, 1140), (205, 1105)],
    [(496, 955), (515, 933), (526, 925), (540, 916), (556, 910), (573, 908), (590, 910), (605, 917), (618, 928), (627, 941),
     (658, 922), (692, 905), (726, 890), (745, 883), (765, 877), (784, 873), (825, 867), (855, 864), (885, 862), (930, 861),
     (930, 930), (770, 930), (750, 970), (560, 985)],
    [(200, 905), (240, 928), (256, 941), (272, 955), (296, 976), (290, 1000), (200, 990)],
    [(478, 985), (506, 985), (510, 1045), (492, 1045)],
]
CLOUD_SHADE = [(392, 1118), (412, 1078), (440, 1046), (470, 1030), (500, 1030), (520, 1070), (440, 1100)]
CLOUD_CLEAR = [(650, 830), (650, 918), (692, 896), (726, 881), (745, 873), (765, 867), (784, 863), (825, 858), (880, 853),
               (880, 830)]
# What the cutting out left over: a sliver under the cloud, a fleck at its left end (between its line, the tail and the leg)
LEFTOVERS = [
    [(90, 1196), (130, 1214), (180, 1225), (200, 1226), (230, 1226), (258, 1228), (271, 1237), (284, 1251), (296, 1266),
     (290, 1285), (90, 1285)],
    [(236, 914), (256, 933), (273, 934), (281, 937), (281, 957), (279, 961), (279, 965), (272, 955), (256, 941)],
]

# The neck behind the chin, in its shadow: its two sides (their outlines) and its colours, at the chest and up behind it
NECK = ([(436, 682), (456, 668), (474, 640), (484, 600)], [(662, 712), (656, 690), (646, 650), (640, 600)])
NECK_COLOURS = ((0.34, 0.24, 0.55), (0.20, 0.12, 0.34))
FAR_UNDER = [(735, 826), (772, 806), (786, 846), (780, 884), (740, 884)]        # how far the arm goes on under the far paw
# Each ear's outline where it goes on behind its floppy end, and what is outside it there: nothing
EAR_JOINTS = [
    ([(429, 213), (434, 228), (440, 242), (448, 256)],
     [(420, 215), (426, 232), (432.5, 246), (440.5, 260), (430, 275), (400, 250)]),
    ([(800, 378.5), (810, 374), (818, 368.5), (828, 361)],
     [(806, 385), (812, 381.5), (820, 376), (830, 370.5), (842, 366), (852, 362), (852, 480), (806, 480)]),
]
NOSE = (640, 512)

# For lit (see bunny-spine.py's LAMP...): the lines only drawn on the head, where it ends over the chest, the tongue
SHAPES = {
    "FACE": [(446, 470), (462, 410), (505, 372), (560, 362), (612, 376), (645, 410), (700, 412), (752, 450), (772, 540),
             (806, 585), (752, 606), (700, 652), (640, 672), (612, 700), (590, 738), (566, 782), (534, 782), (524, 712),
             (496, 640), (464, 566), (446, 520), (404, 512), (420, 478)],
    "CHIN": [(452, 664), (478, 673), (500, 682), (522, 698), (560, 706), (602, 705), (652, 702)],
    "TONGUE_FORM": [(490, 592), (516, 580), (548, 584), (568, 606), (596, 622), (608, 650), (600, 690), (572, 714),
                    (540, 706), (518, 682), (516, 650), (508, 620)],
    "RIM_WIDTH": 13,
}

# where to look for each eye's spiral
EYES = {"eye_L": (540, 447), "eye_R": (697, 492)}

# The bones: name, parent, where (source px). The cloud's lobes and swirls, the eyes' and the arm's come after them.
BONES = [
    ("root", None, ORIGIN),
    ("float", "root", (580, 1130)),
    ("cloud", "float", (590, 1190)),
    ("far_paw", "cloud", (840, 880)),
    ("hips", "cloud", (345, 935)),
    ("tail", "hips", (352, 825)),
    ("tail_tip", "tail", (262, 765)),
    ("chest", "hips", (480, 800)),
    ("head", "chest", (522, 690)),
    ("jaw", "head", (595, 630)),
    ("shut", "jaw", (595, 630)),
    ("teeth", "head", (623, 547)),
    ("tongue_root", "jaw", (500, 604)),
    ("tongue", "tongue_root", (522, 603)),
    ("tongue_tip", "tongue", (560, 662)),
    ("drool", "tongue_tip", (548, 712)),
    ("brow", "head", (545, 365)),
    ("tuft", "head", (645, 350)),
    ("cheek_L", "head", (370, 535)),
    ("cheek_R", "head", (785, 565)),
    ("ear_L", "head", (530, 345)),
    ("ear_L2", "ear_L", (592, 200)),
    ("ear_L3", "ear_L2", (585, 55)),
    ("ear_L4", "ear_L3", (425, 165)),
    ("ear_R", "head", (712, 375)),
    ("ear_R2", "ear_R", (755, 270)),
    ("ear_R3", "ear_R2", (825, 165)),
    ("ear_R4", "ear_R3", (925, 330)),
    ("puff_1", "root", (125, 678)),
    ("puff_2", "root", (45, 819)),
]
TIPS = {"L": (295, 310), "R": (980, 545)}            # where the ears' ends are
SLOT_BONES = {"far_arm": "chest", "body": "chest", "leg": "hips", "flap_L": "ear_L3", "flap_R": "ear_R3"}
# The cloud's lobes: the middle of each and how far round it goes (across, down); its swirls: their middle and reach. None
# of it moves where he sits and leans on it (SITS: places, how far round).
LOBES = {"lobe_tip": ((115, 900), (120, 55)), "lobe_left": ((80, 1035), (100, 85)), "lobe_low": ((175, 1140), (120, 90)),
         "lobe_under": ((400, 1240), (140, 80)), "lobe_mid": ((640, 1290), (190, 80)), "lobe_right": ((890, 1190), (140, 90)),
         "lobe_end": ((1075, 1070), (110, 120)), "lobe_top": ((985, 905), (90, 80))}
SWIRLS = {"swirl_1": ((655, 1047), 112), "swirl_2": ((930, 1008), 108), "swirl_3": ((575, 1214), 92)}
SITS = [((365, 1050), (190, 110)), ((655, 900), (120, 80)), ((845, 860), (110, 70))]

# The arm's joints; each point of its mesh is on the part of it that it is nearest to (bunny-spine.py's arm_shares). What
# it throws has its middle at `grip`, past its fingertips, so that most of it shows (it is behind the paw).
ARM_JOINTS = {"shoulder": (500, 742), "elbow": (548, 812), "wrist": (602, 864), "fist": (655, 893), "grip": (736, 930)}
rig.ORIGIN, rig.FIST_RADIUS, rig.JOINT_BLEND, rig.SHOULDER_STAY = ORIGIN, 58, 16, 0

# where on the head each ear stands; the mouth, as in bunny-spine.py
EARS = {"L": [(380, 0), (670, 0), (665, 140), (640, 262), (604, 312), (560, 330), (520, 345), (492, 372), (450, 340), (420, 250)],
        "R": [(664, 304), (690, 220), (750, 110), (900, 110), (900, 420), (770, 440), (724, 424), (702, 398), (694, 356),
              (714, 346), (704, 318)]}
MOUTH = {
    "upper": [(460, 504), (467, 512), (480, 523), (500, 537), (520, 546), (540, 550), (560, 553), (580, 552), (600, 549),
              (620, 546), (635, 543), (646, 552), (660, 565), (670, 574), (680, 582), (690, 587), (700, 590), (712, 591),
              (724, 590), (734, 586), (750, 576)],
    "lower": [(460, 504), (463, 520), (468, 540), (473, 560), (480, 580), (489, 599), (502, 616), (515, 629), (530, 641),
              (543, 648), (566, 656), (590, 659), (610, 657), (630, 653), (650, 647), (670, 637), (690, 625), (710, 609),
              (730, 592), (742, 582), (750, 576)],
    "teeth": [(580, 552), (581, 609), (612, 621), (643, 627), (667, 577)],
}


def grown(area, other, solid, steps):
    """The area gone on over what is solid and nobody else's (other), up to `steps` px."""
    ys, xs = np.nonzero(area)
    box = np.s_[max(0, ys.min() - steps - 2):ys.max() + steps + 3, max(0, xs.min() - steps - 2):xs.max() + steps + 3]
    m, may = area[box].copy(), (solid & ~other)[box]
    for k in range(steps):
        near = m.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)) + (((1, 1), (1, -1), (-1, 1), (-1, -1)) if k % 2 else ()):
            near |= rig.shifted(m, dy, dx)
        m |= near & may
    out = np.zeros_like(area)
    out[box] = m
    return out


def soft(m, r=1):
    """A mask's edge softened over ~r px."""
    return np.clip(blur(m.astype(float), r), 0, 1)


def only(pic, m):
    return np.dstack([pic[..., :3], pic[..., 3] * (soft(m) if m.dtype == bool else m)])


def healed(rgb, known, hole):
    """The colours in the hole, going on smoothly from the known px round it."""
    out, todo = rgb.copy(), hole.copy()
    for r in (3, 6, 12, 24, 48, 96):
        w = blur(known.astype(float), r)
        new = todo & (w > 0.08)
        for c in range(3):
            out[..., c][new] = (blur(rgb[..., c] * known, r)[new] / w[new])
        todo &= ~new
    for r in (12, 8, 5, 3, 3):                           # and no edges in it
        w = np.maximum(blur((known | hole).astype(float), r), 1e-3)
        for c in range(3):
            out[..., c][hole] = (blur(out[..., c] * (known | hole), r) / w)[hole]
    return out


def quilted(rgb, clean, shape, seed, block=72, lap=26, tries=220):
    """A picture of this shape pieced together out of rgb where it is clean: each next piece the best match to those
    beside it, out of `tries`, its edges faded into them."""
    rng = np.random.default_rng(seed)
    count = np.pad(np.cumsum(np.cumsum(clean, 0), 1), ((1, 0), (1, 0)))
    full = count[block:, block:] - count[:-block, block:] - count[block:, :-block] + count[:-block, :-block]
    ys, xs = np.nonzero(full >= 0.985 * block * block)
    step = block - lap
    rows, cols = (math.ceil(max(1, n - lap) / step) for n in shape)
    out, have = np.zeros((rows * step + lap, cols * step + lap, 3)), np.zeros((rows * step + lap, cols * step + lap))
    ramp = np.ones(block)
    ramp[:lap] = smooth(0, 1, (np.arange(lap) + 0.5) / lap)
    for j in range(rows):
        for i in range(cols):
            at = np.s_[j * step:j * step + block, i * step:i * step + block]
            pick = rng.integers(len(ys), size=tries)
            pieces = np.stack([rgb[ys[n]:ys[n] + block, xs[n]:xs[n] + block] for n in pick])
            best = pieces[np.argmin((((pieces - out[at]) ** 2).sum(3) * have[at]).sum((1, 2)))]
            keep = (ramp[:, None] if j else 1) * (ramp if i else 1) * np.ones((block, block))
            keep = np.where(have[at] > 0, keep, 1)[..., None]
            out[at] = out[at] * (1 - keep) + best * keep
            have[at] = 1
    return out[:shape[0], :shape[1]]


def stroke(points, widths, size):
    """A pen's line through the points, as wide as `widths` at its start, its middle and its end: 0..1, smooth-edged."""
    line = np.array(curve(points, 16))
    along = np.append(0, np.cumsum(np.hypot(*np.diff(line, axis=0).T)))
    along /= along[-1]
    r = np.interp(along, [0, 0.35, 0.65, 1], [widths[0], widths[1], widths[1], widths[2]]) / 2
    x0, y0 = np.floor(line.min(0) - 14).astype(int)
    x1, y1 = np.ceil(line.max(0) + 14).astype(int)
    k = 4
    img = Image.new("L", ((x1 - x0) * k, (y1 - y0) * k), 0)
    draw = ImageDraw.Draw(img)
    at = np.arange(0, 1, 0.5 / max(1, np.hypot(*(line[-1] - line[0]))))
    for x, y, w in zip(np.interp(at, along, line[:, 0]), np.interp(at, along, line[:, 1]), np.interp(at, along, r)):
        draw.ellipse(((x - x0 - w) * k, (y - y0 - w) * k, (x - x0 + w) * k, (y - y0 + w) * k), fill=255)
    out = np.zeros((size[1], size[0]))
    part = np.asarray(img.resize((x1 - x0, y1 - y0), Image.LANCZOS), float) / 255
    a, b = max(0, y0), max(0, x0)
    part = part[a - y0:size[1] - y0, b - x0:size[0] - x0]
    out[a:a + part.shape[0], b:b + part.shape[1]] = part
    return out


class Drawing:
    """The user's drawing: its picture, its ink, whose each px of it is, and its crayon's grain."""

    def __init__(self):
        self.rgba = np.asarray(Image.open(SOURCE).convert("RGBA"), float) / 255
        alpha = self.rgba[..., 3]
        alpha /= alpha.max()
        self.size = self.rgba.shape[1::-1]
        for polygon in LEFTOVERS:
            alpha[drawn_in(polygon, self.size)] = 0
        self.lum = self.rgba[..., :3] @ np.array([0.3, 0.59, 0.11])
        colour = self.rgba[..., :3].max(2) - self.rgba[..., :3].min(2)
        grey = blur((self.lum + 1.2 * np.maximum(colour - 0.12, 0)) * alpha, 1) / np.maximum(blur(alpha, 1), 1e-3)
        self.ink = (grey < 0.52) & (alpha > 0.4)
        number = logo.numbered((alpha > 0.5) & ~dilate(self.ink, 1))
        self.area = {name: np.isin(number, [number[y, x] for x, y in points if number[y, x]])
                     for name, points in PARTS.items()}
        self.anyones = number > 0
        self.masks = self.whose()
        plain = opened((alpha > 0.95) & ~dilate(self.ink, 3), 6)
        near = np.maximum(blur(plain.astype(float), 7), 1e-3)
        self.bumps, self.plain = (self.lum - blur(self.lum * plain, 7) / near) * plain, plain

    def whose(self):
        """Each part's px: its areas with the ink round them, those in front taking theirs first."""
        solid = self.rgba[..., 3] > 0.02
        above = drawn_in(HEAD_EDGE + [(1144, 0), (0, 0)], self.size)
        area = {**self.area, "arm": self.area["arm"] & ~above, "fluff": self.area["fluff"] & ~above}
        out, taken = {}, np.zeros_like(solid)

        def take(name, steps=INKED, limit=None):
            mine = area[name]
            other = (self.anyones & ~mine) | taken
            m = grown(mine & ~taken, other, solid if limit is None else solid & limit, steps)
            out[name] = m & ~taken
            np.logical_or(taken, m, out=taken)

        take("tongue", 13, ~drawn_in(TEETH, self.size))
        for name in ("puff_1", "puff_2"):
            take(name, 40)
        out["head"] = above & solid & ~taken
        taken |= out["head"]
        take("arm")
        take("leg")
        paw = drawn_in(FAR_PAW, self.size)
        area["far_paw"], area["far_arm"] = self.area["far"] & paw, self.area["far"] & ~paw
        take("far_paw", limit=paw)
        take("cloud", 30)
        take("fluff")
        take("torso", 20)
        take("far_arm", 30)
        take("tail", 40)
        for name in ("arm", "leg", "fluff", "far_arm"): # the tips of their fur
            m = grown(out[name], taken & ~out[name], solid, 14)
            taken |= m
            out[name] |= m
        return out

    def grain(self, shape, seed):
        """Crayon grain over a picture of this shape: how much lighter or darker each px is."""
        return logo.grain(self.bumps, self.plain, shape, seed) * self.bumps[erode(self.plain, 3)].std()

    def ink_paint(self, seed):
        """The drawing's ink, all over."""
        sure = erode(self.ink & (self.rgba[..., 3] > 0.98), 3)
        mean, spread = np.median(self.rgba[sure][:, :3], 0), self.lum[sure].std()
        grain = logo.grain(self.bumps, self.plain, self.lum.shape, seed)
        return np.clip(mean + 0.6 * spread * np.clip(grain, -1.5, 1.5)[..., None], 0, 1)


def whole_cloud(d):
    """The cloud without the bunny: what it hides of it painted in, and the outline of its top drawn on."""
    size, mine = d.size, d.masks["cloud"]
    pic = only(d.rgba, mine)
    calm = opened(d.area["cloud"] & ~dilate(d.ink, 3), 8)
    level = blur(d.lum * calm, 6) / np.maximum(blur(calm.astype(float), 6), 1e-3)
    bunny = d.masks["leg"] | d.masks["arm"] | d.masks["far_paw"] | d.masks["far_arm"] | d.masks["torso"]
    kept = mine & ~dilate(bunny, 5)

    def patch(polygon, clean, seed, block, lap):
        """The area painted with pieces of the cloud where it is clean."""
        (x0, y0), (x1, y1) = np.min(polygon, axis=0) - 4, np.max(polygon, axis=0) + 5
        box = np.s_[y0:y1, x0:x1]
        fresh = soft(drawn_in(polygon, size)[box] & ~kept[box])[..., None]
        paint = quilted(d.rgba[..., :3], clean, (y1 - y0, x1 - x0), seed, block, lap)
        pic[box][..., :3] += (paint - pic[box][..., :3]) * fresh
        pic[box][..., 3] = np.maximum(pic[box][..., 3], fresh[..., 0])

    for seed, polygon in enumerate(CLOUD_UNDER):
        patch(polygon, calm & (level > 0.905), 2 + seed, 72, 26)
    patch(CLOUD_SHADE, calm & (level > 0.7) & (level < 0.86), 9, 44, 16)
    pic[..., 3][drawn_in(CLOUD_CLEAR, size)] = 0
    ink = d.ink_paint(8)
    for points, widths in CLOUD_LINES:
        m = stroke(points, widths, size)[..., None]
        pic[..., :3] += (ink - pic[..., :3]) * m
        pic[..., 3] = np.maximum(pic[..., 3], m[..., 0])
    return pic


def bare(d):
    """The head and the body (the chest, the belly and the far arm; without the cloud, the leg and the paws) without the
    throwing arm and the tongue, what those hide painted in."""
    size, masks = d.size, d.masks
    x, yy = np.arange(size[0]), np.arange(size[1])[:, None]
    xx = np.broadcast_to(x, d.lum.shape)
    solid = (masks["head"] | masks["fluff"] | masks["torso"] | masks["far_arm"] | masks["far_paw"]
             | (masks["arm"] & drawn_in(SHOULDER, size)))
    pic = only(d.rgba, solid)
    rgb, alpha = pic[..., :3], pic[..., 3]
    ink, grain = d.ink_paint(9), d.grain(d.lum.shape, 4)[..., None]
    calm = d.anyones & ~dilate(d.ink, 2)

    def paint(where, colours):
        """The area `where` painted in: these colours, or going on from those of the px `colours` of the drawing."""
        ys, xs = np.nonzero(where)
        b = np.s_[max(0, ys.min() - 60):ys.max() + 61, max(0, xs.min() - 60):xs.max() + 61]
        if colours.dtype == bool:
            fill = healed(d.rgba[b][..., :3], (colours & calm)[b], where[b])
        else:
            fill = np.broadcast_to(colours, rgb.shape)[b]
        m = soft(where[b])[..., None]
        rgb[b] += (np.clip(fill + grain[b], 0, 1) - rgb[b]) * m
        alpha[b] = np.maximum(alpha[b], m[..., 0])

    def draw(points, widths):
        m = stroke(points, widths, size)[..., None]
        rgb[:] += (ink - rgb) * m
        alpha[:] = np.maximum(alpha, m[..., 0])

    # behind the arm, the leg and the cloud: the belly; behind the arm's paw, the far arm
    down = smooth(0, 1, ((xx - 440) * 0.35 + (yy - 805)) / 175)[..., None]
    colour = np.array(BELLY_COLOURS[0]) * (1 - down) + np.array(BELLY_COLOURS[1]) * down
    paint(drawn_in(TORSO, size) & ~drawn_in(SHOULDER, size) & ~erode(masks["torso"], 2), colour)
    paint(drawn_in(FAR_BEHIND, size) & dilate(masks["arm"], 2) & ~erode(masks["far_arm"], 2), d.area["far"])
    draw(FAR_LINE, (13, 14, 14))
    draw(BELLY, (12, 15, 15))
    draw(FLUFF, (3, 10, 6))
    # behind the tongue and its drool: the chest, the chin, the mouth
    tongue = dilate(masks["tongue"], 3) & ~drawn_in(TEETH, size)
    lip, jaw = (np.interp(x, *zip(*curve(line))) for line in (LIP, JAW))
    paint(tongue & (yy > jaw), (d.area["fluff"] | d.area["arm"]) & (yy > jaw) & (xx > 500) & (yy < 790))
    paint(tongue & (yy <= jaw) & (yy > lip), d.area["fluff"] & (yy <= jaw) & (yy > lip) & (xx > 470) & (xx < 660))
    dark = erode((d.lum < 0.45) & (d.rgba[..., 0] - d.rgba[..., 1] > 0.12) & drawn_in(SHAPES["FACE"], size) & ~tongue, 1)
    paint(tongue & (yy <= lip) & (xx > 480), d.rgba[dark][:, :3].mean(0))
    draw(LIP, (11, 12, 12))
    draw(JAW, (5, 9, 5))
    draw(ARM_SIDE, (7, 10, 13))
    return pic


def layers(d, eyes):
    """The drawing cut into its layers (see GRIDS): pictures its size, the bunny's in the room's light."""
    size, masks = d.size, d.masks
    for name, value in {**SHAPES, "HEAD_EDGE": HEAD_EDGE, "BEHIND_FLAPS": BEHIND_FLAPS}.items():
        setattr(rig, name, value)
    bunny = d.rgba[..., 3] > 0.02
    for name in ("cloud", "puff_1", "puff_2"):
        bunny &= ~masks[name]
    without = bare(d)
    with ThreadPoolExecutor(3) as pool:
        whole, clean, cloud = (task.result() for task in (
            pool.submit(rig.lit, only(d.rgba, bunny)), pool.submit(rig.lit, without), pool.submit(whole_cloud, d)))

    flaps = {name: drawn_in(p, size) for name, p in FLAPS.items()}
    head = drawn_in(HEAD_EDGE + [(1144, 0), (0, 0)], size)
    fluff, far = masks["fluff"], np.zeros_like(head)
    far[690:, 618:] = True
    far &= ~head & ~fluff

    def going_on(pic, mine, front, box, deep, dark):
        """What pic shows of `mine`, going on behind what is in front of it."""
        out = rig.behind(only(pic, mine | front), front, box, deep, dark)
        under = np.zeros_like(front)
        under[box[1]:box[3], box[0]:box[2]] = True
        out[..., 3] *= soft(mine | (front & under & ~dilate(~(mine | front), 4)))
        return out

    # the body, and its neck behind the chin
    body = only(clean, ~head & ~far)
    ys = np.arange(size[1])[:, None]
    sides = [np.interp(ys, *zip(*((y, x) for x, y in reversed(curve(side))))) for side in NECK]
    neck = soft((np.arange(size[0]) > sides[0]) & (np.arange(size[0]) < sides[1]) & (ys > 606) & dilate(head, 3) & (ys < 716))
    up = smooth(712, 660, ys)[..., None]
    colour = np.array(NECK_COLOURS[0]) * (1 - up) + np.array(NECK_COLOURS[1]) * up
    colour = np.clip(colour * (1 + 3 * d.grain(d.lum.shape, 11)[..., None]), 0, 1)
    under = np.dstack([colour + 0 * body[..., :3], neck])
    for side in NECK:
        m = stroke(side, (12, 12, 12), size) * dilate(head, 3)
        under[..., :3] += (np.array(rig.INK) - under[..., :3]) * m[..., None]
        under[..., 3] = np.maximum(under[..., 3], m)
    body = rig.stacked(under, body)

    paw = drawn_in(FAR_PAW, size)
    far_arm = going_on(clean, far & (~paw | drawn_in(FAR_UNDER, size)), fluff | head, (560, 670, 760, 850), 45, 0.5)
    front = masks["leg"] | masks["torso"] | fluff | masks["arm"]
    tail = going_on(whole, masks["tail"], front, (200, 680, 460, 920), 70, 0.5)
    arm = only(whole, masks["arm"])
    arm[..., 3] *= 1 - soft(drawn_in(ARM_TOP, size), ARM_FEATHER)
    wide = {name: dilate(m, 3) for name, m in flaps.items()}     # with all of their ink, for what goes on behind them
    face = rig.cut_head(clean, eyes, wide)
    for name, b in BEHIND_FLAPS.items():                 # the ear is whole where its floppy end folds over
        fold = drawn_in(b["fold"], size) & dilate(wide[name], 5)
        face[fold] = clean[fold]
    for line, outside in EAR_JOINTS:
        face[..., 3][drawn_in(outside, size)] = 0
        m = stroke(line, (14, 14, 14), size)
        face[..., :3] += (np.array(rig.INK) - face[..., :3]) * m[..., None]
        face[..., 3] = np.maximum(face[..., 3], m)
    return {"puff_1": only(d.rgba, masks["puff_1"]), "puff_2": only(d.rgba, masks["puff_2"]), "tail": tail,
            "far_arm": far_arm, "body": body, "cloud": cloud, "leg": only(whole, masks["leg"]),
            "far_paw": only(whole, masks["far_paw"]), "arm": arm, **rig.cut_mouth(face, clean, MOUTH),
            **{name: only(clean, m) for name, m in flaps.items()}, "tongue": only(whole, masks["tongue"])}, whole


def measure_eyes(d):
    """The eyes' spirals (bunny-spine.py's measure_eye), the nose, as pink as they are, left out."""
    pic, nose = d.rgba.copy(), logo.numbered((d.rgba[..., 3] > 0.5) & ~dilate(d.ink, 1))
    pic[..., 3][dilate(nose == nose[NOSE[1], NOSE[0]], 7)] = 0
    return {name: rig.measure_eye(pic, guess) for name, guess in EYES.items()}


def shares(layer, px, py, eyes, joint):
    """Which bones the points (source px) of a layer follow, and how much: {bone: 0..1}."""
    at = {name: p for name, _, p in BONES}

    def give(w, bone, k):
        """The bone takes k (0..1) of every other bone's share."""
        return {**{b: v * (1 - k) for b, v in w.items()}, bone: k}

    def round_(p, r):
        return np.exp(-((px - p[0]) / r[0]) ** 2 - ((py - p[1]) / r[1]) ** 2)

    def way(a, b):
        """How far along from a to b, 0..1 between them."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        return ((px - a[0]) * dx + (py - a[1]) * dy) / (dx * dx + dy * dy)

    ones = np.ones(len(px))
    if layer == "cloud":
        still = np.clip(sum(round_(*s) for s in SITS), 0, 1)
        parts = {name: 0.95 * round_(p, r) * (1 - still) for name, (p, r) in LOBES.items()}
        most = np.maximum(sum(parts.values()), 1e-6)
        w = {"cloud": 1 - np.minimum(most, 0.95), **{n: v * np.minimum(most, 0.95) / most for n, v in parts.items()}}
        for name, (p, r) in SWIRLS.items():
            w = give(w, name, smooth(r, 0.2 * r, np.hypot(px - p[0], py - p[1])))
        return w
    if layer == "far_paw":
        return {"far_paw": ones}
    if layer == "far_arm":
        low = smooth(0.2, 0.95, way((640, 742), (768, 852)))
        return {"chest": 1 - low, "far_paw": low}
    if layer == "leg":
        low = smooth(925, 1010, py)
        return {"hips": 1 - low, "cloud": low}
    if layer == "tail":
        out = way((372, 838), (215, 735))
        base, tip = smooth(0.0, 0.3, out), smooth(0.45, 1.0, out)
        return {"hips": 1 - base, "tail": base * (1 - tip), "tail_tip": base * tip}
    if layer == "body":
        up = smooth(0.15, 0.85, way(at["hips"], at["chest"]))
        return give({"hips": 1 - up, "chest": up}, "head", 0.6 * smooth(690, 630, py))
    if layer == "arm":
        return rig.arm_shares(px, py, joint, motion.HALVES)
    if layer in ("head", "jaw"):
        w = give({"head": ones}, "brow", 0.9 * round_((548, 360), (78, 24)))
        for name, eye in eyes.items():
            w = give(w, "pop" + name[-2:], smooth(1.6, 1.1, np.hypot(*rig.to_spin(eye, px, py)) / eye["a"]))
        w = give(w, "tuft", smooth(400, 315, py) * smooth(588, 622, px) * smooth(735, 705, px))
        w = give(w, "cheek_L", 0.85 * smooth(430, 320, px) * smooth(395, 440, py))
        w = give(w, "cheek_R", 0.85 * smooth(765, 845, px) * smooth(480, 520, py))
        for s, (root, fold) in {"L": (60, (75, 200)), "R": (50, (55, 160))}.items():
            up = rig.along(px, py, [at["ear_" + s], at["ear_" + s + "2"], at["ear_" + s + "3"]])
            ear = rig.sample(rig.soft_mask([EARS[s]], (1145, 1374)), px, py) * smooth(-5, root, up)
            second = ear * smooth(*fold, up)
            w = give(w, "ear_" + s, ear)
            w["ear_" + s + "2"] = w["ear_" + s] * second
            w["ear_" + s] = w["ear_" + s] * (1 - second)
        if layer == "jaw":
            down, up = rig.jaw_shares(px, py, MOUTH, HEAD_EDGE, motion.SHUT)
            w = {**give(w, "jaw", down), "jaw": down - up, "shut": up}
        return w
    if layer == "tongue":
        down = rig.along(px, py, [(508, 596), at["tongue_tip"], (552, 712)])
        one, two = smooth(5, 55, down), smooth(50, 105, down)
        drop = smooth(706, 722, py) * smooth(528, 538, px) * smooth(572, 562, px)
        return give({"tongue_root": 1 - one, "tongue": one * (1 - two), "tongue_tip": one * two}, "drool", drop)
    s = layer[-1]                                        # an ear's floppy end
    out = rig.along(px, py, [at["ear_" + s + "3"], at["ear_" + s + "4"], TIPS[s]])
    first, tip = smooth(5, 145, out), smooth(130, 320, out)
    return {"ear_" + s + "2": 1 - first, "ear_" + s + "3": first * (1 - tip), "ear_" + s + "4": first * tip}


def skeleton_bones(eyes):
    """The skeleton's bones, as in the drawing."""
    where = {name: rig.skel(p) for name, _, p in BONES}
    bones = []

    def bone_at(name, parent, at, **more):
        bones.append({"name": name, "parent": parent, "x": round(at[0], 2), "y": round(at[1], 2), **more})

    def beside(p, parent):
        return [rig.skel(p)[i] - where[parent][i] for i in (0, 1)]

    for name, parent, p in BONES:
        if parent:
            bone_at(name, parent, beside(p, parent))
        else:
            bones.append({"name": name})
    # he goes up and down with the cloud he sits on, but isn't squashed with it
    next(b for b in bones if b["name"] == "hips")["inherit"] = "noScale"
    for name, (p, _) in {**LOBES, **SWIRLS}.items():
        bone_at(name, "cloud", beside(p, "cloud"))
    for name, eye in eyes.items():
        bone_at("pop" + name[-2:], "head", beside(eye["centre"], "head"))
        bones.append({"name": name, "parent": "pop" + name[-2:], "rotation": round(eye["angle"], 2),
                      "scaleY": round(eye["b"] / eye["a"], 4)})
        bones.append({"name": name + "_spin", "parent": name})
        bones += rig.popping_bones(name, eye, beside(eye["centre"], "head"))
    j = ARM_JOINTS
    turn = {name: math.degrees(math.atan2(j[a][1] - j[b][1], j[b][0] - j[a][0])) for name, a, b in (
        ("arm", "shoulder", "elbow"), ("forearm", "elbow", "wrist"), ("hand", "wrist", "fist"), ("grip", "wrist", "grip"))}
    for name, parent, joint, up in (("arm", "chest", "shoulder", None), ("forearm", "arm", "elbow", "shoulder"),
                                    ("hand", "forearm", "wrist", "elbow"), ("grip", "hand", "grip", "wrist")):
        base, turned = (where["chest"], 0.0) if up is None else (rig.skel(j[up]), turn[parent])
        c, s = math.cos(math.radians(turned)), math.sin(math.radians(turned))
        dx, dy = rig.skel(j[joint])[0] - base[0], rig.skel(j[joint])[1] - base[1]
        bone_at(name, parent, (c * dx + s * dy, -s * dx + c * dy), rotation=round(turn[name] - turned, 2))
        if name in motion.HALVES:
            bones.append({**bones[-1], "name": motion.HALVES[name]})
    bones.append({"name": "flight", "parent": "root"})
    return bones


def write_atlas(pictures):
    """The pictures on one page, in rows, the tallest first: cloud-bunny.webp and cloud-bunny.atlas."""
    place, x, y, row = {}, PAD, PAD, 0
    for name in sorted(pictures, key=lambda n: -pictures[n].height):
        w, h = pictures[name].size
        if x + w + PAD > PAGE_W:
            x, y, row = PAD, y + row + PAD, 0
        place[name] = (x, y)
        x, row = x + w + PAD, max(row, h)
    page = Image.new("RGBA", (PAGE_W, -(-(y + row + PAD) // 4) * 4), (0, 0, 0, 0))
    for name, at in place.items():
        page.paste(pictures[name], at)
    os.makedirs(OUT_DIR, exist_ok=True)
    file = os.path.join(OUT_DIR, NAME)
    page.save(file + ".webp", quality=92, alpha_quality=100, method=WEBP_METHOD)
    lines = [NAME + ".webp", "\tsize: %d, %d" % page.size, "\tfilter: MipMapLinearLinear, Linear"]
    for name, at in place.items():
        lines += [name, "\tbounds: %d, %d, %d, %d" % (*at, *pictures[name].size)]
    with open(file + ".atlas", "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("atlas %dx%d, %d KB" % (*page.size, os.path.getsize(file + ".webp") // 1024))


def build(d, eyes, cut):
    """Writes the atlas and the skeleton of the layers `cut`."""
    for eye in eyes.values():                            # the spiral's circle reaches in under the ink round the eye
        ys, xs = np.nonzero(eye["mask"])
        eye["radius"] = np.hypot(*rig.to_spin(eye, eye["corner"][0] + xs + 0.5, eye["corner"][1] + ys + 0.5)).max() + 8
    bones = skeleton_bones(eyes)
    index, setup = {bone["name"]: i for i, bone in enumerate(bones)}, rig.posed(bones, {})
    pictures, attachments = {}, {}

    def framed(name):
        ys, xs = np.nonzero(cut[name][..., 3] > 0.01)
        x0, y0 = max(0, xs.min() - 2), max(0, ys.min() - 2)
        x1, y1 = min(d.size[0], xs.max() + 3), min(d.size[1], ys.max() + 3)
        pictures[name] = rig.resized(rig.bleed(cut[name][y0:y1, x0:x1]), ATLAS_SCALE)
        return x0, y0, x1, y1

    for name in ("puff_1", "puff_2", "teeth"):
        x0, y0, x1, y1 = framed(name)
        x, y = rig.skel(((x0 + x1) / 2, (y0 + y1) / 2))
        attachments[name] = {name: {"x": round(x - setup[name][0], 2), "y": round(y - setup[name][1], 2),
                                    "width": int(x1 - x0), "height": int(y1 - y0)}}
    for name, grid in GRIDS.items():
        pts, triangles, (x0, y0, x1, y1) = rig.grid_mesh(cut[name][..., 3], grid)
        px, py = pts[:, 0], pts[:, 1]
        weights = np.zeros((len(pts), len(bones)))
        for bone, w in shares(name, px, py, eyes, ARM_JOINTS).items():
            weights[:, index[bone]] = w
        uvs = [round(v, 5) for x, y in pts for v in ((x - x0) / (x1 - x0), (y - y0) / (y1 - y0))]
        attachments[name] = {name: {
            "type": "mesh", "uvs": uvs, "triangles": triangles, "hull": 0, "width": float(x1 - x0),
            "height": float(y1 - y0), "vertices": rig.weighted([rig.skel(p) for p in pts], weights, bones, setup)}}
        pictures[name] = rig.resized(rig.bleed(cut[name][y0:y1, x0:x1]), ATLAS_SCALE)

    def square(size, **more):
        return {**more, "width": round(float(size), 2), "height": round(float(size), 2)}

    for seed, (name, eye) in enumerate(eyes.items()):
        for part, one in ((name, eye), (name + "_lit", {**eye, "colours": [np.array(c) for c in rig.LIT_EYE]})):
            pic, n = rig.spiral_picture(one, one["radius"], seed)
            pictures[part] = rig.resized(rig.bleed(pic), EYE_SCALE)
            attachments[part] = {part: square(n)}
        for part, size in (("halo", rig.HALO), ("bloom", rig.BLOOM)):
            attachments[f"{name}_{part}"] = {f"{name}_{part}": square(2 * eye["a"] * size, path=part)}
    pictures["halo"], pictures["bloom"] = rig.resized(rig.glow_picture(rig.HALO), 1), rig.resized(rig.glow_picture(), 1)
    more, meant = rig.popped_out(eyes, index)
    pictures.update(more)
    for name in eyes:
        attachments[name].update(meant.pop(name))
    attachments.update(meant)
    write_atlas(pictures)

    # the slots, back to front
    slots = [{"name": name, "bone": name, "attachment": name} for name in ("puff_2", "puff_1")]
    for name in GRIDS:
        if name == "arm":
            slots.append({"name": "held", "bone": "grip"})
        if name == "head":
            for eye in eyes:
                slots += [{"name": eye, "bone": eye + "_spin", "attachment": eye},
                          {"name": eye + "_lit", "bone": eye + "_spin", "color": "ffffff00"}]
        slots.append({"name": name, "bone": SLOT_BONES.get(name, name), "attachment": name})
        if name == "jaw":
            slots.append({"name": "teeth", "bone": "teeth", "attachment": "teeth"})
    slots += rig.popping_slots()
    slots += [{"name": name + "_halo", "bone": name, "color": rig.HALO_COLOUR + "00"} for name in eyes]
    slots += [{"name": name + "_bloom", "bone": name, "color": rig.BLOOM_COLOUR + "00", "blend": "additive"} for name in eyes]
    slots.append({"name": "thrown", "bone": "flight"})
    attachments["held"], attachments["thrown"] = {"held": {"type": "point"}}, {"thrown": {"type": "point"}}
    his = [slot["name"] for slot in slots if "attachment" in slot and slot["name"] not in ("cloud", "puff_1", "puff_2")]

    ys, xs = np.nonzero(sum(cut[name][..., 3] for name in ("tail", "leg", "cloud", "head", "flap_L", "flap_R")) > 0.01)
    file = os.path.join(OUT_DIR, NAME + ".json")
    with open(file, "w", newline="\n") as f:
        json.dump({
            "skeleton": {"spine": rig.SPINE_VERSION, "x": float(xs.min() - ORIGIN[0]), "y": float(ORIGIN[1] - ys.max()),
                         "width": float(xs.max() - xs.min()), "height": float(ys.max() - ys.min()), "fps": 30, "images": "",
                         "audio": ""},
            "bones": bones,
            "slots": slots,
            "skins": [{"name": "default", "attachments": attachments}],
            "events": {"release": {}},
            "animations": motion.animations(bones, setup, his),
        }, f, separators=(",", ":"))
    print("%d bones, %d points; %d KB" % (len(bones), sum(len(a[n]["uvs"]) // 2 for n, a in attachments.items()
                                                          if "uvs" in a.get(n, {})), os.path.getsize(file) // 1024))


def main():
    d = Drawing()
    eyes = measure_eyes(d)
    cut, _ = layers(d, eyes)
    build(d, eyes, cut)


if __name__ == "__main__":
    main()
