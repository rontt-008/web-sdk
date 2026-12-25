"""What the bunny on its cloud does: the animations of cloud-bunny-spine.py's skeleton (which loads this and writes them
into cloud-bunny.json).

- `idle` (IDLE s, looping): the cloud floats up and down and tilts, billowing, its swirls winding; the bunny on it gives
  way and sways after it, breathing, its tail wagging; an ear flicks once a loop, the drop of drool stretches and springs
  back, the eyes turn, and the puffs of smoke come off the cloud's end and drift away behind.
- `throw` (THROW s): its arm comes up off the cloud, what it throws popping up at its fingertips (POP_IN), and swings back
  past its hip as it leans away; then the hips, the chest and the arm unwind one after another and it is flung up and out
  underarm, let go of at RELEASE (the event `release`); the arm swings on and comes back down onto the cloud, which rocks
  under it all.
- `glow` (GLOW s): its eyes swell and light up violet, twice, their spirals spinning faster, as the standing one's.
- `land` (LAND s): how it comes down on the cloud: at 0 both are squashed low, its ears still up; the cloud springs back,
  carrying it up, its ears and cheeks whipping after it, and they bounce themselves out.
- `bite` (BITE s): it takes a bite at the board and chews, as the standing one does (`eat` in bunny-motion.py: its face's
  part), the cloud rocking under it.
- `groove` and `rave` (looping, to the standing bunny's beat): how it dances while a win counts up. groove: it sways on the
  cloud, which gives under it on every beat, and pats it with its paw; rave: a rodeo: the cloud bucks, up at the front,
  then up at the back, one paw holding on, the other swinging round over its head.
- `yes`, `flip`, `wow` (as long as the standing one's): how it takes what the win has come to, the more the wilder: the cloud
  rears up as its paw flies up, and gets a slap; they loop the loop; its eyes shoot out on their stalks, its jaw dropping
  onto the cloud (their part is the standing one's: pop_out).
- `cloud`: the cloud without it (everything of its is hidden while this is on).

All but `idle` and `cloud` hold only what they add to the idle, ending at nothing (the two dances go round: the game fades
them in and out): it plays them on tracks of their own over it, added on. What is added has a key in the idle to be added to, or it would pile up (see animations).

They are worked out as the standing bunny's are, with bunny-motion.py's Take: curves through a few keys, and springs for
all that hangs off it. Its paws and its foot are on the cloud's own bones, so they stay on it (pin_paw for the one that
throws).
"""
import importlib.util, math, os

import numpy as np

spec = importlib.util.spec_from_file_location("bunny_motion", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                           "bunny-motion.py"))
standing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(standing)
ease_curve, smoothed, joined, RATE, HALVES = (
    standing.ease_curve, standing.smoothed, standing.joined, standing.RATE, standing.HALVES)

IDLE = 6.0
EYE_TURNS = 5               # turns each spiral makes in the idle (clockwise)
THROW = 1.95
RELEASE = 0.745
POP_IN = 0.2
# On its own (in the game the board takes it on from the paw) what it threw flies FLIGHT (x, y units) in FLIGHT_SECONDS,
# fastest at first, ARC units high, spinning FLIGHT_TURN degrees and growing to FLIGHT_GROWS its size
FLIGHT = (1300, 60)
FLIGHT_SECONDS = 0.55
ARC = 170
FLIGHT_TURN = -540
FLIGHT_GROWS = 1.4
GLOW = 1.35
LAND = 1.1
BITE, SNAP, CHEWS = standing.BITE, standing.SNAP, standing.CHEWS
BEAT, DANCE, YES, FLIP, WOW = standing.BEAT, standing.DANCE, standing.YES, standing.FLIP, standing.WOW
SHUT = 124                  # how far the bone `shut` goes up to shut its mouth, px

# How far the parts of its throwing arm turn from the cloud to these poses (degrees: the arm, the forearm, the hand) and how
# much longer the upper arm and the forearm get (px): down on it, up behind its head (round the back), back past its hip
ON, UP, BACK = (0, 0, 0, 0, 0), (-160, -6, 4, 50, 72), (-96, 10, -20, 0, 0)

# the puffs: where each comes off the cloud and where it is gone (from where it is drawn: x, y), and when in the loop
PUFFS = {"puff_1": ((20, -190), (-95, 95), 0.15), "puff_2": ((85, -75), (-60, 75), 0.62)}


class Take(standing.Take):
    """An animation being worked out. What is on the cloud goes down and up with it as it is squashed."""

    def work_out(self):
        still = np.zeros(len(self.t))
        for bone in self.bones:
            name, parent = bone["name"], bone.get("parent")
            turn = np.radians(self.turn.get(name, still))
            dx, dy = self.move.get(name, (still, still))
            x, y = bone.get("x", 0) + dx, bone.get("y", 0) + dy
            if parent == "cloud" and parent in self.scale:
                x, y = x * self.scale[parent][0], y * self.scale[parent][1]
            (px, py), pa = (self.at[parent], self.angle[parent]) if parent else ((still, still), still)
            at = (px + np.cos(pa) * x - np.sin(pa) * y, py + np.sin(pa) * x + np.cos(pa) * y)
            if name in self.springs:
                turn = self.swing(name, pa + turn, at, pa)
                self.turn[name] = np.degrees(turn)
            self.at[name], self.angle[name] = at, pa + math.radians(bone.get("rotation", 0)) + turn
        return self


def hang(take, k=1.0):
    """What hangs off it, on springs: the ears (their ends the loosest), its fur, the tongue and its drool. k: how hard
    they are thrown about."""
    ways = {"L": (67, 93, 215, 228), "R": (67, 56, 301, 283)}               # which way each part of the ears points
    for s, (ear, fold, flap, tip) in ways.items():
        loose = 1.9 if s == "L" else 1.8
        take.spring(f"ear_{s}", 2.6, 0.5, 380, 0.5 * k, ear, 13)
        take.spring(f"ear_{s}2", 2.4, 0.46, 300, 0.45 * k, fold, 12)
        take.spring(f"ear_{s}3", loose, 0.36, 320, 0.55 * k, flap, 30)
        take.spring(f"ear_{s}4", loose + 0.1, 0.36, 240, 0.42 * k, tip, 20)
    take.spring("tuft", 3.2, 0.34, 180, 0.6 * k, 40, 14)
    take.spring("cheek_L", 3.4, 0.34, 210, 0.5 * k, 190, 9)
    take.spring("cheek_R", 3.4, 0.34, 210, 0.5 * k, 350, 9)
    take.spring("tail", 3.0, 0.4, 260, 0.5 * k, 146, 16)
    take.spring("tail_tip", 2.6, 0.34, 180, 0.5 * k, 150, 16)
    take.spring("tongue", 2.8, 0.34, 175, 0.7 * k, 303, 18)
    take.spring("tongue_tip", 2.5, 0.3, 140, 0.7 * k, 257, 20)
    take.spring("drool", 2.1, 0.24, 160, 0.8 * k, 270, 40)


def pin_paw(take, setup, hold=1.0):
    """Turns and stretches the throwing arm so that its paw stays where it is on the cloud as the chest moves over it;
    hold: how much (0 to 1, over t). setup: each bone's place in the setup pose."""
    base = Take(take.bones, take.seconds, take.loop)
    base.turn, base.move, base.scale = dict(take.turn), dict(take.move), dict(take.scale)
    base.work_out()
    arm, elbow, wrist, cloud = (np.array(setup[n][:2]) for n in ("arm", "forearm", "hand", "cloud"))
    (cx, cy), turned = base.at["cloud"], base.angle["cloud"]
    sx, sy = take.scale.get("cloud", (1, 1))
    x, y = (wrist[0] - cloud[0]) * sx, (wrist[1] - cloud[1]) * sy
    ax, ay = base.at["arm"]
    dx, dy = cx + np.cos(turned) * x - np.sin(turned) * y - ax, cy + np.sin(turned) * x + np.cos(turned) * y - ay
    far = wrist - arm
    turn = np.arctan2(dy, dx) - math.atan2(far[1], far[0])
    longer = np.hypot(dx, dy) / np.hypot(*far) - 1
    still = 0 * take.t

    def add(where, bone, value):
        where[bone] = where.get(bone, still) + hold * value

    add(take.turn, "arm", np.degrees(turn - base.angle["chest"]))
    add(take.turn, "hand", np.degrees(turned - turn))
    for bone, length in (("forearm", np.hypot(*(elbow - arm))), ("hand", np.hypot(*(wrist - elbow)))):
        x, y = take.move.get(bone, (still, still))
        take.move[bone] = (x + hold * length * longer, y)


def slide_far_paw(take, setup, share):
    """The far paw gives way: it slides on the cloud `share` of the way the chest over it moves, so its arm stretches less."""
    base = Take(take.bones, take.seconds, take.loop)
    base.turn, base.move, base.scale = dict(take.turn), dict(take.move), dict(take.scale)
    base.work_out()
    (x, y), turned, chest = base.at["chest"], base.angle["chest"], np.array(setup["chest"][:2])
    out = np.array(setup["far_paw"][:2]) - chest + (-200, 140)          # the far shoulder, from the chest
    moved = x + np.cos(turned) * out[0] - np.sin(turned) * out[1] - chest[0] - out[0]
    take.move["far_paw"] = (share * moved, 0 * moved)


def swing_arm(take, keys, soft=0.02):
    """The throwing arm going through poses, besides what holds its paw on the cloud: keys [(time, pose)]."""
    turned = [ease_curve(take.t, [(at, pose[k]) for at, pose in keys], soft) for k in range(5)]
    for bone, v in zip(("arm", "forearm", "hand"), turned):
        take.turn[bone] = take.turn.get(bone, 0) + v
    for bone, v in zip(("forearm", "hand"), turned[3:]):
        x, y = take.move.get(bone, (0 * take.t, 0 * take.t))
        take.move[bone] = (x + v, y)


def billow(take, by, late=0.12):
    """The cloud's lobes going up and down by `by` px (a function of the time), one after another."""
    for k, name in enumerate(("lobe_tip", "lobe_left", "lobe_low", "lobe_under", "lobe_mid", "lobe_right", "lobe_end",
                              "lobe_top")):
        take.move[name] = (0 * take.t, by(take.t - late - 0.02 * k))


def puff(place, gone, start):
    """A puff's keys: it comes off the cloud small, grows as it drifts out to where it is drawn and on, and fades away."""
    steps = [(0.0, place, 0.16, 0.0), (0.07, None, 0.34, 1.0), (0.45, (0, 0), 0.95, 1.0), (0.72, None, 1.06, 1.0),
             (1.0, gone, 0.72, 0.0)]
    way = {0.0: place, 0.07: (place[0] * 0.80, place[1] * 0.80), 0.45: (0.0, 0.0), 0.72: (gone[0] * 0.5, gone[1] * 0.5),
           1.0: gone}
    at = np.array([u for u, *_ in steps])
    fine = np.linspace(0, 1, 97)
    x, y = (ease_curve(fine, [(u, way[u][i]) for u in at], 0.0001) for i in (0, 1))
    size = ease_curve(fine, [(u, k) for u, _, k, _ in steps], 0.0001)
    seen = np.interp(fine, at, [a for *_, a in steps])
    turn = 14 * np.sin(2.2 * np.pi * fine)
    keys = {"translate": [], "scale": [], "rotate": [], "alpha": []}
    for k in range(0, 97, 4):
        time = (start + fine[k]) * IDLE
        keys["translate"].append((time, {"x": round(float(x[k]), 1), "y": round(float(y[k]), 1)}))
        keys["scale"].append((time, {"x": round(float(size[k]), 3), "y": round(float(size[k]), 3)}))
        keys["rotate"].append((time, {"value": round(float(turn[k]), 2)}))
        keys["alpha"].append((time, {"value": round(float(seen[k]), 3)}))
    out = {}
    for kind, line in keys.items():
        # the loop goes round while it is gone: it is put back to where it starts at once
        names = list(line[0][1])
        first = [(t, v) for t, v in line if t <= IDLE + 1e-9]
        after = [(t - IDLE, v) for t, v in line if t > IDLE + 1e-9]
        times, values = zip(*line)
        edge = {n: round(float(np.interp(IDLE, times, [v[n] for v in values])), 3) for n in names}
        out[kind] = ([{"time": 0, **edge}] + [{"time": round(t, 4), **v} for t, v in after]
                     + [{"time": round(t, 4), **v} for t, v in first])
        out[kind][len(after)]["curve"] = "stepped"
        if first[-1][0] < IDLE - 1e-6:
            out[kind].append({"time": IDLE, **edge})
    return out


def idle(bones, setup):
    take = Take(bones, IDLE, loop=True)
    t, w = take.t, 2 * math.pi / IDLE
    sin, cos = np.sin, np.cos
    turn, move, scale = take.turn, take.move, take.scale
    still = 0 * t
    more = 1 + 0.2 * sin(w * t + 0.6)                                        # no two sways are quite as wide
    move["float"] = (8 * sin(w * t + 0.6), 20 * more * sin(2 * w * t) + 4 * sin(w * t + 1))
    turn["float"] = 1.5 * more * sin(2 * w * t - 0.9) + 0.7 * sin(w * t + 0.3)
    # the cloud gives under it as it turns back up; its lobes swell one after another
    press = 0.016 * more * sin(2 * w * t - 0.35)
    scale["cloud"] = (1 - 0.7 * press, 1 + press)
    for k, name in enumerate(("lobe_tip", "lobe_left", "lobe_low", "lobe_under", "lobe_mid", "lobe_right", "lobe_end",
                              "lobe_top")):
        late = 0.85 * k
        move[name] = (5 * sin(2 * w * t - late), 4.5 * sin(w * t * (1 + k % 2) - late - 1.2))
        swell = 0.035 * sin(2 * w * t - late - 0.6)
        scale[name] = (1 + swell, 1 + swell)
    turn["lobe_tip"] = 5 * sin(2 * w * t - 1.9) + 2 * sin(w * t)
    for name, way, late in (("swirl_1", 1, 0.0), ("swirl_2", -1, 1.3), ("swirl_3", 1, 2.4)):
        turn[name] = way * (15 * sin(w * t - late) + 7 * sin(2 * w * t - late))

    # it: sinking as the cloud comes up under it, swaying after it, breathing
    breath = 0.5 - 0.5 * cos(2 * w * t + 0.9 + 0.45 * sin(2 * w * t + 0.9))   # in quicker than out
    sway = more * sin(2 * w * t - 1.3)
    move["hips"], turn["hips"] = (3 * sway, 5 * more * sin(2 * w * t - 0.6)), 1.0 * sway
    turn["chest"], scale["chest"] = 1.5 * more * sin(2 * w * t - 1.7), (1 + 0.012 * breath, 1 + 0.014 * breath)
    move["chest"] = (still, 4 * breath)
    turn["head"] = 2.9 * more * sin(2 * w * t - 2.2) + 1.4 * sin(w * t + 0.4)
    move["head"] = (4 * more * sin(2 * w * t - 1.9), 3.5 * sin(4 * w * t - 1.5))
    scale["head"] = (1 - 0.01 * breath, 1 - 0.011 * breath)                  # the chest's swelling, taken back
    move["jaw"], move["brow"] = (still, -4.5 * breath ** 1.5), (still, 3 * sin(w * t + 1.1))

    def beat(at, wide):
        return np.exp(-(((t - at + IDLE / 2) % IDLE - IDLE / 2) / wide) ** 2)

    flick = 9 * beat(4.15, 0.07) - 7 * beat(4.32, 0.07) + 6 * beat(4.47, 0.07)
    turn["ear_L"], turn["ear_R"] = 2.0 * sin(2 * w * t - 2.5), 2.2 * sin(2 * w * t - 2.7) - flick
    turn["ear_L3"], turn["ear_R3"] = 2.6 * sin(2 * w * t - 3.0), 2.8 * sin(2 * w * t - 3.2) - 0.8 * flick
    wag = (0.5 + 0.5 * sin(w * t - 0.8)) ** 1.5                               # now more, now less
    turn["tail"], turn["tail_tip"] = 9 * wag * sin(9 * w * t), 8 * wag * sin(9 * w * t - 0.8)
    turn["tongue"], turn["tongue_tip"] = 3.0 * sin(4 * w * t - 0.6), 3.0 * sin(4 * w * t - 1.3)
    slide_far_paw(take, setup, 0.3)
    pin_paw(take, setup)
    hang(take)
    take.work_out()

    # the drop of drool gets longer and longer, then springs back
    u = (t / IDLE + 0.12) % 1
    back = np.clip((u - 0.72) / 0.28, 0, 1) * 1.68
    longer = np.where(u < 0.72, 0.34 * (u / 0.72) ** 2.2, 0.34 * np.exp(-3.4 * back) * cos(2 * math.pi * 1.9 * back))
    longer = smoothed(longer[:-1], 0.025, "wrap")
    longer = np.append(longer, longer[0])
    scale["drool"] = (1 - 0.35 * longer, 1 + longer)
    pulse = 0.018 * sin(4 * w * t - 0.3)
    scale["pop_L"], scale["pop_R"] = (1 + pulse, 1 + pulse), (1 - pulse, 1 - pulse)
    out, slots = take.spine(), {}
    quarters = EYE_TURNS * 4                         # Spine turns the shorter way round: a quarter at a time
    spin = [{"time": round(IDLE * k / quarters, 4), "value": -90 * k} for k in range(quarters + 1)]
    for bone in ("eye_L_spin", "eye_R_spin", "ball_L_spin", "ball_R_spin"):
        out[bone] = {"rotate": spin}
    for name, (place, gone, start) in PUFFS.items():
        keys = puff(place, gone, start)
        slots[name] = {"alpha": keys.pop("alpha")}
        out[name] = keys
    return {"bones": out, "slots": slots}


def throw(bones, setup):
    take = Take(bones, THROW, loop=False)
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    still = 0 * t

    def keyed(*keys, soft=0.03):
        return ease_curve(t, keys, soft)

    # the cloud rocks and gives under it
    turn["float"] = keyed((0, 0), (0.12, -0.5), (0.50, 2.6), (0.60, 2.6), (0.84, -3.4), (1.06, -2.2), (1.42, 1.0), (1.8, 0))
    move["float"] = (keyed((0, 0), (0.50, -14), (0.61, -14), (0.86, 20), (1.22, -5), (1.7, 0)),
                     keyed((0, 0), (0.48, -12), (0.60, -12), (0.82, 9), (1.10, -5), (1.5, 0)))
    squash = keyed((0, 0), (0.10, 0.01), (0.50, -0.05), (0.60, -0.05), (0.77, 0.05), (0.98, -0.03), (1.24, 0.01),
                   (1.48, -0.018), (1.66, 0.008), (1.85, 0))
    scale["cloud"] = (1 - 0.7 * squash, 1 + squash)
    # the body: sinks and leans away, then swings through, the hips first and the chest after them
    move["hips"] = (keyed((0, 0), (0.12, 3), (0.50, -15), (0.58, -14), (0.80, 26), (0.98, 20), (1.36, -4), (1.74, 0)),
                    keyed((0, 0), (0.10, 3), (0.46, -14), (0.59, -15), (0.77, 13), (0.97, -6), (1.28, 3), (1.6, 0)))
    turn["hips"] = keyed((0, 0), (0.10, -1), (0.50, 4.5), (0.57, 4.5), (0.78, -5), (0.96, -4.5), (1.35, 1.2), (1.72, 0))
    turn["chest"] = keyed((0, 0), (0.12, -1), (0.50, 6.5), (0.61, 7), (0.81, -7.5), (0.99, -6.5), (1.38, 2), (1.76, 0))
    # the head stays level, its eyes on the board: they narrow as it takes aim and go wide as it throws
    turn["head"] = keyed((0, 0), (0.14, 2), (0.46, -6.5), (0.61, -7.5), (0.79, 8), (0.97, 7), (1.18, 2), (1.48, -1.5),
                         (1.80, 0))
    move["head"] = (keyed((0, 0), (0.5, -5), (0.62, -7), (0.82, 13), (1.02, 9), (1.42, -3), (1.76, 0)),
                    keyed((0, 0), (0.50, -7), (0.61, -7), (0.77, 9), (0.97, -2), (1.28, 2), (1.6, 0)))
    move["jaw"] = (still, keyed((0, 0), (0.44, 4), (0.62, 4), (0.78, -19), (0.98, -15), (1.32, 0)))
    move["brow"] = (still, keyed((0, 0), (0.42, -7), (0.62, -8), (0.78, 13), (1.08, 9), (1.5, 0)))
    scale["pop_L"] = scale["pop_R"] = (keyed((0, 1), (0.42, 1.02), (0.62, 1.03), (0.79, 1.12), (0.98, 1.05), (1.3, 1)),
                                       keyed((0, 1), (0.42, 0.89), (0.62, 0.85), (0.79, 1.14), (0.98, 1.06), (1.3, 1)))

    # the arm: held on the cloud till it leaves it; up off it, back past the hip, flung round under and up, and back down
    slide_far_paw(take, setup, 0.4)
    pin_paw(take, setup, keyed((0, 1), (0.05, 1), (0.2, 0), (1.36, 0), (1.58, 1), (1.95, 1)))
    turn["arm"] += keyed((0, 0), (0.04, 0), (0.13, 7), (0.40, -88), (0.56, -106), (0.63, -100), (0.70, -46), (0.75, 16),
                         (0.82, 54), (0.90, 70), (1.02, 74), (1.17, 60), (1.42, 11), (1.56, 0), soft=0.018)
    turn["forearm"] = keyed((0, 0), (0.04, 0), (0.15, 34), (0.28, 44), (0.44, 18), (0.57, 8), (0.66, 24), (0.73, 20),
                            (0.80, 2), (0.90, -6), (1.05, 6), (1.24, 34), (1.44, 20), (1.58, 0), soft=0.018)
    turn["hand"] += keyed((0, 0), (0.04, 0), (0.15, -26), (0.42, -26), (0.58, -34), (0.68, -44), (0.75, -4), (0.83, 38),
                          (0.97, 42), (1.16, 20), (1.42, -20), (1.58, 0), soft=0.018)
    for bone, far, late in (("forearm", 15, 0.0), ("hand", 13, 0.02)):        # it stretches as it is flung
        x, y = move.get(bone, (still, still))
        move[bone] = (x + keyed((0, 0), (0.62, 0), (0.745 + late, far), (0.90 + late, 3), (1.05, 0)), y)
    hang(take)
    take.work_out().settle(0.4)
    grown = keyed((0, 1), (POP_IN - 0.06, 0), (POP_IN, 0), (POP_IN + 0.17, 1.17), (POP_IN + 0.28, 0.95),
                  (POP_IN + 0.38, 1), soft=0.012)
    scale = take.scale
    scale["grip"] = (grown, grown)
    out = take.spine()

    # what it threw, flying off from the paw
    go = int(round(RELEASE * RATE))
    (x0, y0), turned = (v[go] for v in take.at["grip"]), math.degrees(take.angle["grip"][go])
    print("lets go at %.3f s, the paw at %.0f, %.0f" % (RELEASE, x0, y0))
    f = np.linspace(0, 1, 7)
    times = RELEASE + FLIGHT_SECONDS * f
    gone, speed = f * (1.7 - 0.7 * f), (1.7 - 1.4 * f) / FLIGHT_SECONDS      # how much of the way, and how fast
    ways = [x0 + FLIGHT[0] * gone, y0 + FLIGHT[1] * gone + ARC * 4 * gone * (1 - gone)]
    speeds = [FLIGHT[0] * speed, (FLIGHT[1] + ARC * 4 * (1 - 2 * gone)) * speed]
    ends = times[[0, -1]]
    out["flight"] = {
        "translate": joined(["x", "y"], times, ways, speeds, 2),
        "rotate": [{"time": round(k, 4), "value": round(turned + FLIGHT_TURN * u, 2)}
                   for k, u in zip(times.tolist(), f.tolist())],
        "scale": [{"time": round(k, 4), "x": s, "y": s} for k, s in zip(ends.tolist(), (1, FLIGHT_GROWS))]}
    land_at = round(RELEASE + FLIGHT_SECONDS, 4)
    held = [{"time": POP_IN, "name": "held"}, {"time": RELEASE, "name": None}]
    thrown = [{"time": RELEASE, "name": "thrown"}, {"time": land_at, "name": None}]
    fades = [{"time": RELEASE, "value": 1}, {"time": round(land_at - 0.12, 4), "value": 1}, {"time": land_at, "value": 0}]
    return {"bones": out, "events": [{"time": RELEASE, "name": "release"}],
            "slots": {"held": {"attachment": held}, "thrown": {"attachment": thrown, "alpha": fades}}}


def glow(bones, setup):
    take = Take(bones, GLOW, loop=False)
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    still = 0 * t

    def keyed(*keys, soft=0.025):
        return ease_curve(t, keys, soft)

    light = keyed((0, 0), (0.03, 0), (0.13, 1), (0.18, 1), (0.34, 0.45), (0.49, 0.96), (0.56, 0.96), (0.86, 0.4),
                  (1.22, 0), (1.35, 0), soft=0.022)
    pop = keyed((0, 0), (0.06, -0.05), (0.17, 0.19), (0.34, 0.05), (0.51, 0.15), (0.80, 0.03), (1.10, 0))
    scale["pop_L"], scale["pop_R"] = (1 + pop, 1 + pop), (1 + pop, 1 + 1.15 * pop)
    turn["head"] = keyed((0, 0), (0.07, -1.5), (0.18, 4), (0.35, 1.5), (0.52, 3.4), (0.92, -1), (1.25, 0))
    move["head"] = (still, keyed((0, 0), (0.07, -7), (0.18, 13), (0.35, 4), (0.52, 9), (0.9, -1), (1.2, 0)))
    turn["chest"] = keyed((0, 0), (0.08, -0.8), (0.2, 1.8), (0.36, 0.7), (0.54, 1.5), (0.95, -0.4), (1.25, 0))
    move["hips"] = (still, keyed((0, 0), (0.07, -8), (0.2, 7), (0.36, -1), (0.54, 4), (0.9, 0)))
    squash = keyed((0, 0), (0.08, -0.025), (0.22, 0.02), (0.38, -0.008), (0.56, 0.01), (0.9, 0))
    scale["cloud"] = (1 - 0.7 * squash, 1 + squash)
    move["jaw"] = (still, keyed((0, 0), (0.07, 3), (0.18, -15), (0.35, -6), (0.52, -12), (0.95, 0)))
    move["brow"] = (still, keyed((0, 0), (0.07, -5), (0.17, 17), (0.35, 7), (0.52, 14), (1.0, 0)))
    up = keyed((0, 0), (0.08, -0.25), (0.2, 1), (0.36, 0.45), (0.54, 0.85), (1.0, 0))
    turn["ear_L"], turn["ear_R"], turn["ear_L3"], turn["ear_R3"] = -3 * up, 3 * up, -15 * up, 14 * up
    slide_far_paw(take, setup, 0.3)
    pin_paw(take, setup)
    hang(take, 0.9)
    take.work_out().settle(0.35)
    u = np.clip(t / 1.2, 0, 1)
    take.turn["eye_L_spin"] = take.turn["eye_R_spin"] = -720 * (u * u * u * (u * (6 * u - 15) + 10)) ** 0.8
    slots = {}
    for eye in ("eye_L", "eye_R"):
        for part, most, quicker in (("lit", 1.0, 1.35), ("halo", 0.85, 1.0), ("bloom", 0.8, 1.0)):
            alpha = np.clip(smoothed(most * np.clip(light * quicker, 0, 1), 0.012), 0, 1)
            name = f"{eye}_{part}"
            slots[name] = {"attachment": [{"time": 0, "name": name}, {"time": GLOW, "name": None}],
                           "alpha": take.timeline(["value"], [alpha], 0.006, 4)}
    return {"bones": take.spine(), "slots": slots}


def land(bones, setup):
    take = Take(bones, LAND, loop=False)
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    still = 0 * t

    def bounce(late=0.0, hz=1.75, dies=4.4):
        """1 squashed, below 0 sprung past where it rests: bouncing itself out, `late` s behind."""
        late = np.exp(-dies * t) * np.cos(2 * math.pi * hz * (t - late)) / math.cos(2 * math.pi * hz * late)
        return late

    def keyed(*keys, soft=0.02):
        return ease_curve(t, keys, soft)

    low = bounce()
    scale["cloud"] = (1 + 0.17 * low, 1 - 0.30 * low)
    move["float"] = (still, keyed((0, -26), (0.09, -58), (0.36, 26), (0.62, -9), (0.86, 3), (1.05, 0), soft=0.012))
    turn["float"] = keyed((0, 1.5), (0.12, -2.4), (0.36, 1.8), (0.62, -0.8), (0.95, 0), soft=0.012)
    after, last = bounce(0.03), bounce(0.055)
    move["hips"], turn["hips"] = (still, -34 * after), 3 * after
    move["chest"], turn["chest"] = (still, -26 * after), -7 * after
    move["head"], turn["head"] = (6 * last, -26 * last), -5 * last
    squash = 0.07 * after
    scale["head"] = (1 + squash, 1 - squash)
    move["jaw"] = (still, keyed((0, -4), (0.16, -20), (0.4, -4), (0.7, 0)))
    move["brow"] = (still, keyed((0, -8), (0.14, 15), (0.45, 3), (0.8, 0)))
    pop = keyed((0, -0.12), (0.12, 0.14), (0.32, -0.02), (0.6, 0))
    scale["pop_L"], scale["pop_R"] = (1 + 0.6 * pop, 1 + pop), (1 + 0.6 * pop, 1 + pop)
    # its ears, its tail and its tongue are still up from the fall, and whip down
    down = keyed((0, 1), (0.05, 1), (0.16, 0), soft=0.012)
    for bone, up in (("ear_L", 7), ("ear_R", 4), ("ear_L2", -6), ("ear_R2", 7), ("ear_L3", -28), ("ear_R3", 28),
                     ("ear_L4", -18), ("ear_R4", 18), ("tail", -15), ("tail_tip", -14), ("tongue", 14), ("tongue_tip", 16)):
        turn[bone] = up * down
    slide_far_paw(take, setup, 0.3)
    pin_paw(take, setup)
    hang(take, 0.8)
    take.work_out().settle(0.35)
    return {"bones": take.spine()}


def bite(bones, setup):
    take = Take(bones, BITE, loop=False)
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    still = 0 * t
    one, two = CHEWS

    def keyed(*keys, soft=0.02):
        return ease_curve(t, keys, soft)

    slots = standing.eat(take, SHUT, 0.86)
    # the cloud goes back with it and at the board, and gives under it as it snaps
    turn["float"] = keyed((0, 0), (0.09, -0.4), (0.35, 2.3), (0.42, 2.3), (SNAP + 0.04, -3), (0.76, -1.6), (1.18, 0.8), (1.6, 0))
    move["float"] = (keyed((0, 0), (0.35, -13), (0.42, -13), (SNAP + 0.03, 24), (0.74, 15), (1.15, 2), (1.5, -2), (1.75, 0)),
                     keyed((0, 0), (0.35, 6), (0.42, 5), (SNAP + 0.05, -11), (0.80, 3), (1.13, -4), (1.36, 5), (1.7, 0)))
    squash = keyed((0, 0), (0.33, 0.02), (0.42, 0.02), (SNAP + 0.05, -0.045), (0.76, 0.02), (1.12, -0.018), (1.34, 0.016),
                   (1.6, 0))
    scale["cloud"] = (1 - 0.7 * squash, 1 + squash)
    move["hips"] = (keyed((0, 0), (0.09, 2), (0.34, -10), (0.415, -9), (SNAP + 0.015, 20), (0.68, 13), (1.10, 4), (1.6, 0)),
                    keyed((0, 0), (0.08, 3), (0.32, -8), (0.42, -6), (SNAP, 7), (SNAP + 0.10, -8), (0.78, -2), (1.13, -6),
                          (1.32, 6), (1.6, 0)))
    turn["hips"] = keyed((0, 0), (0.34, 2.8), (0.415, 2.6), (SNAP + 0.02, -4), (0.70, -2.6), (1.12, -0.6), (1.5, 0))
    turn["chest"] = keyed((0, 0), (0.09, -0.8), (0.35, 5), (0.42, 5), (SNAP + 0.03, -6.6), (0.70, -4.4), (1.13, -2.2),
                          (1.33, 1.2), (1.65, 0))
    turn["head"] = keyed((0, 0), (0.09, -1.6), (0.34, 7.5), (0.42, 7.5), (SNAP + 0.03, -8), (one, -4.6), (one + 0.1, -2.4),
                         (two, -5.2), (two + 0.1, -2.4), (1.12, -4.8), (1.32, 3.4), (1.5, -0.8), (1.7, 0))
    move["head"] = (keyed((0, 0), (0.34, -9), (0.42, -8), (SNAP + 0.02, 24), (0.69, 13), (1.12, 4), (1.45, 0)),
                    keyed((0, 0), (0.09, -4), (0.33, 13), (0.42, 11), (SNAP + 0.02, -14), (one, -3), (one + 0.1, 4),
                          (two, -5), (two + 0.1, 3), (1.12, -12), (1.31, 11), (1.48, -2), (1.7, 0)))
    tall = keyed((0, 0), (0.09, -0.012), (0.33, 0.04), (0.42, 0.045), (SNAP + 0.02, -0.07), (one, 0.004), (one + 0.1, 0.014),
                 (two, -0.024), (two + 0.1, 0.012), (1.11, -0.034), (1.31, 0.034), (1.47, -0.008), (1.7, 0))
    scale["head"] = (1 - 0.8 * tall, 1 + tall)
    back = keyed((0, 0), (0.33, -0.35), (0.42, -0.2), (SNAP, 1), (0.72, 0.4), (1.1, 0.15), (1.35, -0.2), (1.65, 0))
    turn["ear_L"], turn["ear_R"], turn["ear_L3"], turn["ear_R3"] = 6 * back, 6 * back, 9 * back, 9 * back
    turn["tail"], turn["tail_tip"] = 8 * back, 6 * back
    slide_far_paw(take, setup, 0.4)
    pin_paw(take, setup)
    hang(take, 0.7)
    take.work_out().settle(0.35)
    return {"bones": take.spine(), "slots": slots}


def groove(bones, setup):
    take = Take(bones, DANCE * BEAT, loop=True)
    take.rough = standing.ROUGH
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    two, one = math.pi * t / BEAT, 2 * math.pi * t / BEAT                        # once every two beats, once a beat
    sin, cos = np.sin, np.cos
    # the cloud rocks, and gives under it on every beat
    down = (0.5 + 0.5 * cos(one)) ** 1.5
    move["float"], turn["float"] = (11 * cos(two - 0.5), -15 * cos(one - 0.1)), 3.4 * cos(two - 0.2)
    press = 0.06 * down - 0.02
    scale["cloud"] = (1 + 0.7 * press, 1 - press)
    billow(take, lambda at: 7 * cos(2 * math.pi * at / BEAT))
    move["hips"], turn["hips"] = (5 * cos(two - 0.4), -10 * cos(one - 0.45)), 3 * cos(two - 0.4)
    move["chest"], turn["chest"] = (0 * t, -9 * cos(one - 0.6)), 5.5 * cos(two - 0.7)
    turn["head"] = 7.5 * cos(two - 1.15) - 3 * cos(one - 1.0)
    move["head"] = (9 * cos(two - 0.95), -15 * cos(one - 0.85))
    scale["head"] = (1 + 0.02 * cos(one - 0.85), 1 - 0.026 * cos(one - 0.85))
    move["jaw"], move["brow"] = (0 * t, -9 - 13 * cos(one - 0.35)), (0 * t, 6 + 8 * cos(one - 0.25))
    pop = 0.045 * cos(one - 0.4)
    scale["pop_L"], scale["pop_R"] = (1 + pop, 1 + pop), (1 + pop, 1 + pop)
    for s, way, out in (("_L", 1, 21), ("_R", -1, 23)):
        turn["ear" + s] = 4 * cos(two - 1.8) + 3 * way * cos(one - 2.1)
        turn["ear" + s + "3"] = 3 * cos(two - 2.2) + 9 * way * cos(one - 2.5) - out * way
        turn["ear" + s + "4"] = 3 * cos(two - 2.6) + 8 * way * cos(one - 3.1) - 7 * way
    turn["tail"], turn["tail_tip"] = 12 * sin(2 * one), 11 * sin(2 * one - 0.9)
    turn["tongue"], turn["tongue_tip"] = 9 * cos(two - 1.7), 10 * cos(two - 2.3)
    # its paw pats it, up between two beats
    slide_far_paw(take, setup, 0.3)
    pin_paw(take, setup)
    up = (0.5 - 0.5 * cos(one + 0.15)) ** 1.2
    turn["arm"], turn["forearm"], turn["hand"] = turn["arm"] - 14 * up, 48 * up, turn["hand"] - 4 * up
    hang(take, 0.8)
    take.work_out()
    turn["eye_L_spin"] = turn["eye_R_spin"] = -360 * t / take.seconds
    return {"bones": take.spine()}


def rave(bones, setup):
    take = Take(bones, DANCE * BEAT, loop=True)
    take.rough = standing.ROUGH
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    two, one = math.pi * t / BEAT, 2 * math.pi * t / BEAT
    sin, cos = np.sin, np.cos
    # the cloud bucks: up at the front, then up at the back, throwing it off its seat each time
    turn["float"] = 13 * cos(two - 0.3)
    move["float"] = (-30 * cos(two - 1.2), 16 - 38 * cos(one - 0.2))
    press = 0.075 * cos(one - 0.1)
    scale["cloud"] = (1 + 0.7 * press, 1 - press)
    billow(take, lambda at: 13 * cos(2 * math.pi * at / BEAT))
    off = (0.5 - 0.5 * cos(one - 0.7)) ** 1.3
    move["hips"], turn["hips"] = (-8 * cos(two - 0.8), 34 * off - 8), -5 * cos(two - 0.6)
    move["chest"], turn["chest"] = (0 * t, -15 * cos(one - 1.0)), 4 - 11 * cos(two - 0.9)
    turn["head"] = -6 + 11 * cos(two - 1.9) - 4 * cos(one - 1.4)
    move["head"] = (16 + 12 * cos(two - 1.7), -20 * cos(one - 1.25))
    scale["head"] = (1 + 0.03 * cos(one - 1.25), 1 - 0.04 * cos(one - 1.25))
    move["jaw"], move["brow"] = (0 * t, -27 - 13 * cos(one - 0.6)), (0 * t, 13 + 7 * cos(one - 0.5))
    pop = 0.07 + 0.07 * cos(one - 0.6)
    scale["pop_L"], scale["pop_R"] = (1 + 0.8 * pop, 1 + pop), (1 + 0.8 * pop, 1 + pop)
    for s, way in (("_L", 1), ("_R", -1)):
        turn["ear" + s] = 5 * cos(two - 2.2) + 4 * way * cos(one - 2.6)
        turn["ear" + s + "2"] = -4 * way
        turn["ear" + s + "3"] = 6 * cos(two - 2.6) - 15 * way + 14 * way * cos(one - 3.1)
        turn["ear" + s + "4"] = 6 * cos(two - 3.0) - 9 * way + 15 * way * cos(one - 3.8)
    turn["tail"], turn["tail_tip"] = -6 + 15 * cos(one - 2.2), -5 + 15 * cos(one - 3.0)
    turn["tongue"], turn["tongue_tip"] = 13 * cos(two - 2.2), 15 * cos(two - 2.9)
    # one paw holds on, the other swings round over its head
    slide_far_paw(take, setup, 0.3)
    turn["arm"] = UP[0] + 12 * sin(one)
    turn["forearm"], turn["hand"] = UP[1] + 24 * cos(one), UP[2] + 24 * cos(one - 0.6)
    move["forearm"], move["hand"] = (UP[3] + 8 * cos(one - 0.8), 0 * t), (UP[4] + 12 * cos(one - 0.8), 0 * t)
    hang(take, 0.4)
    take.work_out()
    turn["eye_L_spin"] = turn["eye_R_spin"] = -720 * t / take.seconds
    return {"bones": take.spine()}


def yes(bones, setup):
    take = Take(bones, YES, loop=False)
    take.rough = standing.ROUGH
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    still, slap = 0 * t, 0.60

    def keyed(*keys, soft=0.018):
        return ease_curve(t, keys, soft)

    # the cloud ducks and rears up as its paw goes up, and gives as the paw comes down on it
    move["float"] = (keyed((0, 0), (0.17, 12), (0.34, -18), (slap + 0.03, 10), (0.85, -2), (YES, 0)),
                     keyed((0, 0), (0.16, -34), (0.20, -34), (0.34, 62), (0.44, 48), (slap + 0.05, -30), (0.80, 12), (0.93, -3), (YES, 0)))
    turn["float"] = keyed((0, 0), (0.17, -4), (0.33, 10), (0.44, 8), (slap + 0.04, -4.5), (0.80, 1.6), (YES, 0))
    squash = keyed((0, 0), (0.16, -0.08), (0.20, -0.08), (0.28, 0.085), (0.44, 0.01), (slap - 0.01, 0.03), (slap + 0.06, -0.09), (0.78, 0.035),
                   (0.90, -0.01), (YES, 0))
    scale["cloud"] = (1 - 0.7 * squash, 1 + squash)
    billow(take, lambda at: 200 * np.interp(at, t, squash))
    move["hips"] = (keyed((0, 0), (0.17, -6), (0.34, 8), (slap, 6), (YES, 0)),
                    keyed((0, 0), (0.17, -16), (0.21, -16), (0.33, 24), (0.46, 8), (slap + 0.05, -20), (0.80, 6), (YES, 0)))
    turn["hips"] = keyed((0, 0), (0.17, 2), (0.34, -2), (slap, -4), (0.9, 0), (YES, 0))
    turn["chest"] = keyed((0, 0), (0.17, -7), (0.33, 9), (0.45, 8), (slap + 0.03, -9), (0.80, 2), (YES, 0))
    move["chest"] = (still, keyed((0, 0), (0.17, -12), (0.32, 16), (slap + 0.05, -14), (0.80, 4), (YES, 0)))
    turn["head"] = keyed((0, 0), (0.17, -9), (0.21, -9), (0.34, 6), (0.46, 4), (slap + 0.05, -9), (0.82, 3), (YES, 0))
    move["head"] = (keyed((0, 0), (0.33, 16), (0.46, 14), (0.8, 0), (YES, 0)),
                    keyed((0, 0), (0.17, -22), (0.21, -21), (0.32, 20), (0.46, 5), (slap + 0.05, -24), (0.80, 8), (0.98, 0)))
    move["jaw"] = (still, keyed((0, 0), (0.17, 5), (0.21, 5), (0.31, -38), (0.47, -30), (slap + 0.04, 2), (0.72, -18), (0.98, 0)))
    move["brow"] = (still, keyed((0, 0), (0.17, -10), (0.21, -10), (0.31, 17), (0.48, 11), (slap + 0.03, -10), (0.78, 8), (YES, 0)))
    wide = keyed((0, 0), (0.17, -0.13), (0.21, -0.13), (0.31, 0.17), (0.48, 0.08), (slap + 0.03, -0.13), (0.78, 0.07), (YES, 0))
    scale["pop_L"] = scale["pop_R"] = (1 + 0.8 * wide, 1 + wide)
    standing.ears_up(take, 0.55 * keyed((0, 0), (0.17, 0.05), (0.30, 0.4), (slap, 0.5), (0.85, 0.1), (YES, 0)))
    slide_far_paw(take, setup, 0.3)
    pin_paw(take, setup, keyed((0, 1), (0.05, 1), (0.17, 0), (slap - 0.12, 0), (slap - 0.01, 1), (YES, 1)))
    high = (-172, 0, 8, 62, 84)
    swing_arm(take, [(0, ON), (0.04, ON), (0.15, (-60, 24, -26, 0, 0)), (0.31, high), (0.44, UP), (slap - 0.07, (-60, 20, -10, 10, 14)),
                     (slap, ON), (YES, ON)], soft=0.014)
    hang(take, 0.45)
    take.work_out().settle(0.25)
    standing.spinning(take, (0, 0), (0.15, 0), (0.95, -540), (YES, -540))
    return {"bones": take.spine()}


def flip(bones, setup):
    take = Take(bones, FLIP, loop=False)
    take.rough = standing.ROUGH
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    still = 0 * t
    off, down, middle = 0.27, 1.02, (0, 470)             # it flies off and is back; what it goes round, from `float`

    def keyed(*keys, soft=0.02):
        return ease_curve(t, keys, soft)

    # back, and a loop forwards and up, over its back
    round_ = keyed((0, 0), (off - 0.06, 0), (off + 0.15, 62), (down - 0.20, 306), (down, 360), (FLIP, 360), soft=0.03)
    a = np.radians(round_)
    lean = keyed((0, 0), (0.19, -7), (0.24, -7), (off + 0.12, 5), (down - 0.1, 3), (down + 0.10, -5), (down + 0.32, 2.4), (down + 0.52, 0),
                 (FLIP, 0))
    x = keyed((0, 0), (0.19, -46), (0.24, -46), (off + 0.16, 26), (0.7, 0), (down, -10), (down + 0.12, 22), (down + 0.34, -6), (FLIP - 0.1, 0))
    y = keyed((0, 0), (0.19, -30), (0.24, -30), (0.62, 40), (down - 0.03, 0), (down + 0.09, -52), (down + 0.30, 22), (down + 0.50, -6),
              (FLIP - 0.08, 0))
    way = (np.sin(a) * middle[1] + x, middle[1] * (1 - np.cos(a)) + y)
    move["float"], turn["float"] = (x, y), lean            # for what hangs off it: the way round comes last
    squash = keyed((0, 0), (0.19, -0.07), (0.24, -0.07), (off + 0.10, 0.06), (0.62, -0.03), (down - 0.05, 0.02), (down + 0.09, -0.11),
                   (down + 0.28, 0.05), (down + 0.46, -0.015), (FLIP - 0.05, 0))
    scale["cloud"] = (1 - 0.7 * squash, 1 + squash)
    billow(take, lambda at: 170 * np.interp(at, t, squash))
    # it lies low on the way round and sits up as they are back
    low = keyed((0, 0), (0.22, 0.6), (off + 0.14, 1), (down - 0.12, 0.9), (down + 0.09, 0.7), (down + 0.30, -0.25), (down + 0.55, 0), (FLIP, 0))
    move["hips"], turn["hips"] = (5 * low, -14 * low), -3 * low
    move["chest"], turn["chest"] = (still, -14 * low), -8 * low
    turn["head"] = keyed((0, 0), (0.21, -7), (off + 0.10, 6), (0.62, 9), (down - 0.05, 4), (down + 0.10, -8), (down + 0.32, 4), (down + 0.55, 0),
                         (FLIP, 0))
    move["head"] = (6 * low, keyed((0, 0), (0.21, -20), (off + 0.10, 6), (0.62, -8), (down, 4), (down + 0.11, -32), (down + 0.32, 14),
                                   (down + 0.5, -2), (FLIP - 0.08, 0)))
    move["jaw"] = (still, keyed((0, 0), (0.20, 5), (0.25, 5), (off + 0.09, -34), (0.75, -28), (down, -24), (down + 0.11, 3),
                                (down + 0.30, -38), (FLIP - 0.32, -28), (FLIP - 0.06, 0)))
    move["brow"] = (still, keyed((0, 0), (0.20, -9), (0.25, -9), (off + 0.08, 17), (0.75, 12), (down + 0.11, -9), (down + 0.30, 17),
                                 (FLIP - 0.32, 11), (FLIP - 0.05, 0)))
    wide = keyed((0, 0), (0.20, -0.13), (0.25, -0.13), (off + 0.08, 0.16), (0.75, 0.10), (down + 0.11, -0.14), (down + 0.30, 0.16),
                 (FLIP - 0.32, 0.07), (FLIP - 0.05, 0))
    scale["pop_L"] = scale["pop_R"] = (1 + 0.8 * wide, 1 + wide)
    # its ears, its tail and its tongue trail after it
    standing.ears_up(take, 0.55 * keyed((0, 0), (off, 0), (off + 0.16, 1), (down - 0.12, 0.85), (down + 0.14, 0.3), (down + 0.5, 0.15), (FLIP, 0)))
    trail = take.slope(round_) / 620
    for bone, by in (("ear_L", 4), ("ear_R", 4), ("ear_L3", 12), ("ear_R3", 10), ("ear_L4", 12), ("ear_R4", 9), ("tail", 14), ("tail_tip", 14),
                     ("tongue", 13), ("tongue_tip", 14)):
        turn[bone] = turn.get(bone, still) - by * trail
    slide_far_paw(take, setup, 0.3)
    pin_paw(take, setup, keyed((0, 1), (down + 0.05, 1), (down + 0.17, 0), (FLIP - 0.24, 0), (FLIP - 0.10, 1), (FLIP, 1)))
    swing_arm(take, [(0, ON), (down + 0.03, ON), (down + 0.14, (-70, 20, -26, 0, 0)), (down + 0.30, (-172, 0, 8, 55, 76)), (FLIP - 0.30, UP),
                     (FLIP - 0.16, (-70, 16, -10, 8, 10)), (FLIP - 0.05, ON), (FLIP, ON)], soft=0.016)
    hang(take, 0.35)
    take.work_out().settle(0.22)
    take.turn["float"], take.move["float"] = round_ + take.turn["float"], way
    standing.spinning(take, (0, 0), (0.2, 0), (FLIP - 0.2, -1080), (FLIP, -1080))
    return {"bones": take.spine()}


def wow(bones, setup):
    take = Take(bones, WOW, loop=False)
    take.rough = standing.ROUGH
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    still = 0 * t
    out, back = 0.17, 1.42                               # its eyes jump out, and are back in

    def keyed(*keys, soft=0.016):
        return ease_curve(t, keys, soft)

    shake = keyed((0, 0), (out + 0.08, 0), (out + 0.2, 1), (back - 0.2, 0.7), (back, 0), (WOW, 0))
    tremble = shake * np.sin(2 * math.pi * 13 * t)
    # the cloud ducks with it, jumps, rears up and shivers, and drops as its eyes are back
    move["float"] = (keyed((0, 0), (0.13, 10), (out + 0.10, -26), (0.7, -18), (back - 0.08, -24), (back + 0.06, 20), (back + 0.3, -4), (WOW - 0.1, 0)),
                     keyed((0, 0), (0.13, -36), (out, -36), (out + 0.13, 78), (out + 0.32, 26), (0.8, 34), (back - 0.08, 40), (back + 0.08, -48),
                           (back + 0.28, 16), (back + 0.46, -5), (WOW - 0.1, 0)) + 2.5 * tremble)
    turn["float"] = keyed((0, 0), (0.13, -4), (out + 0.12, 9), (0.6, 6), (back - 0.08, 8), (back + 0.06, -6), (back + 0.28, 2.4),
                          (back + 0.5, 0), (WOW, 0)) + 0.5 * tremble
    squash = keyed((0, 0), (0.13, -0.10), (out, -0.10), (out + 0.09, 0.12), (out + 0.28, 0.0), (0.8, 0.02), (back - 0.08, 0.03),
                   (back + 0.08, -0.11), (back + 0.27, 0.05), (back + 0.45, -0.015), (WOW - 0.1, 0))
    scale["cloud"] = (1 - 0.7 * squash, 1 + squash)
    billow(take, lambda at: 170 * np.interp(at, t, squash) + 4 * np.interp(at, t, tremble), 0.03)
    move["hips"] = (still, keyed((0, 0), (0.13, -16), (out, -16), (out + 0.10, 26), (out + 0.32, 6), (back - 0.08, 8), (back + 0.06, -20),
                                 (back + 0.28, 5), (WOW - 0.2, 0)))
    turn["chest"] = keyed((0, 0), (0.13, 5), (out, 5), (out + 0.10, -5), (0.7, -3), (back - 0.08, -5), (back + 0.05, 9), (back + 0.25, -2),
                          (WOW - 0.2, 0)) + 0.7 * tremble
    move["chest"] = (still, keyed((0, 0), (0.13, -14), (out, -14), (out + 0.09, 26), (out + 0.3, 14), (back - 0.08, 16), (back + 0.06, -12),
                                  (back + 0.28, 3), (WOW - 0.2, 0)))
    dizzy = keyed((0, 0), (back + 0.02, 0), (back + 0.08, 1), (WOW - 0.4, 0.5), (WOW - 0.05, 0), (WOW, 0))
    turn["head"] = (keyed((0, 0), (0.13, 7), (out, 7), (out + 0.09, -8), (0.7, -5), (back - 0.08, -7), (back + 0.04, 12),
                          (back + 0.2, 2), (WOW - 0.2, 0)) - 0.9 * tremble
                    - 8 * dizzy * np.sin(2 * math.pi * 3.1 * (t - back - 0.08)) * (t > back + 0.08))
    move["head"] = (keyed((0, 0), (0.13, -12), (out + 0.09, 14), (back - 0.08, 16), (back + 0.04, -26), (back + 0.3, 0), (WOW, 0)),
                    keyed((0, 0), (0.13, -26), (out, -26), (out + 0.08, 44), (out + 0.3, 26), (back - 0.08, 30), (back + 0.04, -4),
                          (back + 0.2, 6), (WOW - 0.2, 0)))
    # the jaw drops on the cloud, and snaps back
    drop = keyed((0, 0), (0.13, -0.07), (out, -0.07), (out + 0.13, 1.12), (out + 0.24, 0.88), (out + 0.36, 1.0), (back - 0.12, 0.95),
                 (back - 0.01, -0.04), (back + 0.1, 0.2), (back + 0.4, 0.08), (WOW - 0.15, 0)) + 0.012 * tremble
    move["jaw"] = (still, -112 * drop)
    scale["jaw"] = (1 + 0.05 * np.maximum(drop, 0), 1 + 0.72 * np.maximum(drop, 0))
    long = keyed((0, 0), (out + 0.05, 0), (out + 0.22, 1), (back - 0.15, 0.9), (back, 0), (WOW, 0))
    move["tongue_tip"] = (6 * long, -26 * long)
    turn["tongue"] = 9 * shake * np.sin(2 * math.pi * 3.2 * t)
    turn["tongue_tip"] = 14 * shake * np.sin(2 * math.pi * 3.2 * t - 0.9)
    move["brow"] = (still, keyed((0, 0), (0.13, -12), (out, -12), (out + 0.08, 27), (0.6, 20), (back - 0.08, 22), (back + 0.03, -11),
                                 (back + 0.25, 9), (WOW - 0.1, 0)))
    standing.ears_up(take, 0.55 * keyed((0, 0), (0.13, -0.2), (out, -0.2), (out + 0.10, 1.2), (out + 0.24, 0.9), (0.7, 0.95), (back - 0.1, 0.85),
                                        (back + 0.12, 0.3), (back + 0.4, 0.2), (WOW - 0.1, 0)), tremble)
    turn["tail"] = 10 * shake * np.sin(2 * math.pi * 5 * t)
    slots = standing.pop_out(take, out, back, {"_R": ((400, -52), 0.0, 0.58, 0.28, -28), "_L": ((350, 104), 0.022, 0.52, 0.12, 22)},
                             tremble)
    # its paw flies up behind its head and shakes there
    slide_far_paw(take, setup, 0.3)
    pin_paw(take, setup, keyed((0, 1), (0.12, 1), (out + 0.05, 0), (back + 0.16, 0), (back + 0.32, 1), (WOW, 1)))
    swing_arm(take, [(0, ON), (0.13, ON), (out + 0.05, (-80, 16, -20, 10, 10)), (out + 0.15, (-174, -4, 8, 56, 80)), (0.6, UP), (back - 0.05, UP),
                     (back + 0.14, (-96, 10, -10, 20, 20)), (back + 0.30, ON), (WOW, ON)], soft=0.014)
    turn["forearm"] = turn["forearm"] + 6 * tremble
    hang(take, 0.35)
    take.work_out().settle(0.2)
    standing.spinning(take, (0, 0), (0.1, 0), (0.5, -520), (back, -1500), (WOW, -1800), soft=0.05)
    return {"bones": take.spine(), "slots": slots}


CHEERS = (groove, rave, yes, flip, wow)


def animations(bones, setup, his):
    """All of them, for the skeleton's JSON. bones: its bones there; setup: where each is in the setup pose (x, y, turn);
    his: the slots that are the bunny's, not the cloud's."""
    made = {f.__name__: f(bones, setup) for f in (idle, throw, glow, land, bite, *CHEERS)}
    for name in [name for name in made if name != "idle"]:
        for bone, lines in made[name]["bones"].items():
            for kind in lines:
                made["idle"]["bones"].setdefault(bone, {}).setdefault(kind, [{"time": 0}])
    # as drawn, but as its moves have it
    seen = {**{slot: slot for slot in ("tongue", "eye_L", "eye_R")}, **{slot + s: None for slot in ("stalk", "ball", "rim") for s in ("_L", "_R")}}
    made["idle"]["slots"].update({slot: {"attachment": [{"time": 0, "name": name}]} for slot, name in seen.items()})
    made["cloud"] = {"slots": {name: {"attachment": [{"time": 0, "name": None}]} for name in his}}
    return made
