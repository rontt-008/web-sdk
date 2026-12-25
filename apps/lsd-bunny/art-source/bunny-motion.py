"""What the bunny does: the animations of bunny-spine.py's skeleton (which loads this and writes them into bunny.json).

- `idle` (IDLE s, looping): it sways from the hips and breathes, its chest and head following a little later, its fists
  staying on its hips; one ear flicks once a loop, the drop of drool stretches and springs back, the spirals turn.
- `throw` (THROW s): its arm leaves the hip and folds across its chest as it sinks and turns away, what it throws
  popping up in its fist (POP_IN); then the hips, the chest and the arm unwind one after another and it is flung out
  backhand, let go of at RELEASE (the event `release`) while the fist goes flat and fastest towards the board (the
  drawing's right); the arm swings on out and comes back to the hip.
- `glow` (GLOW s): its eyes swell and light up violet, twice, their spirals spinning faster, and it perks up with them.
- `jump` (JUMP s): as the free spins start it crouches (CROUCH s) and springs up and over onto its cloud (AIR s), its arm
  up, and is still sinking into it as the game changes it for the cloud bunny. The way it goes the game moves it (its
  constants CLOUD_BUNNY, which OVER and HIGH follow); here that way only throws its ears about.
- `land` (LAND s): the free spins over, it falls back to the floor from there (OFF, FALL s) and lands with a bounce.
- `bite` (BITE s): it leans back with its mouth wide open, lunges at the board and snaps it shut at SNAP, just as the big
  teeth shut on a reel there (teeth-spine.py's SHUT), chews twice in time with them (CHEWS), gulps, and is back to its
  grin, its tongue flopping out again. `eat` is its head's part of it, the cloud bunny's too.
- `groove` and `rave` (DANCE beats of BEAT s, looping): how it dances while a win counts up. groove: it rocks from side to
  side, giving in the knees, and pumps its fist on every beat; rave: it hops on every beat, kicking its legs out, its fists
  going up in turn, its ears flying. Both are to the same beat, so the game can go from one to the other as they play.
- `yes` (YES s), `flip` (FLIP s) and `wow` (WOW s): how it takes what the win has come to, the more the wilder. yes: it leaps
  with its fist punched up, and pulls it down again; flip: a somersault, and both arms up as it has landed; wow: its eyes shoot
  out of its head on their stalks towards the board, its jaw drops to its chest, its arms fly up, and it all snaps back,
  leaving it dizzy.
- `armUp`, `armsUp`: the arm (or both) that is up in the dances drawn as raised (bunny-spine.py's RAISED_HALF). Apart from them,
  as a picture can't come in bit by bit: the game shows them while more than half of a dance is in.

They hold only what they add to the idle, from nothing to nothing (`jump` to where it is changed; the dances go round: the
game fades them in and out). The game plays them on tracks of their own over it, added on (Spine's MixBlend.add, not mixed
in), so it never stops swaying and nothing jumps as they start or end. What is added has to have a key in the idle to be added to, or it would pile up frame after frame (see animations).

What keeps them smooth: every move is worked out RATE times a second, as curves through a few keys (ease_curve), and
what hangs off it (the ears, the fur, the tongue and its drool) isn't keyed: it swings after what it hangs on by springs
(hang). They go to Spine as few keys, joined by curves that keep each move's speed (Take.timeline).
"""
import math

import numpy as np

RATE = 240                  # steps a second everything is worked out in
ROUGH = 3.0                 # the big moves' keys may be this much further off than the others', which nobody sees
KEY_GAPS = (0.025, 0.2)     # s between two keys: at least, at most

IDLE = 6.0
EYE_TURNS = 5               # turns each spiral makes in the idle (clockwise)

THROW = 1.95
RELEASE = 0.745
POP_IN = 0.17
# On its own (in the stories: in the game the board takes it on from the fist) what it threw flies FLIGHT (x, y units)
# in FLIGHT_SECONDS, fastest at first, ARC units high, spinning FLIGHT_TURN degrees and growing to FLIGHT_GROWS its size
FLIGHT = (1300, -40)
FLIGHT_SECONDS = 0.55
ARC = 180
FLIGHT_TURN = -540
FLIGHT_GROWS = 1.4

GLOW = 1.35

JUMP, CROUCH, AIR = 1.2, 0.30, 0.60
OVER, HIGH = (-430, 351), 330       # where it comes down (px of the drawing, y up; the board's side is +x), how high it goes
LAND, FALL, OFF = 1.15, 0.34, (145, 391)

BITE, SNAP, CHEWS = 1.8, 0.52, (0.67, 0.87)
SHUT = 146                  # how far the bone `shut` goes up to shut its mouth, px
TONGUE_IN, TONGUE_OUT = 0.29, 1.2       # between them its tongue is in its mouth, out of sight

BEAT = 0.46                 # s between two beats of its dances, `groove` and `rave`: DANCE beats long
DANCE = 4
YES, FLIP, WOW = 1.05, 1.7, 2.2

# How its arms are drawn when raised (bunny-spine.py's `raised`): between the poses UP and LOW, as below
RAISED = (31, 188, -73, 12, 26)
# How far the parts of an arm turn from the hip to these poses (degrees: the arm, the forearm, the hand) and how much
# longer the upper arm and the forearm get (px): the throwing one's, the other's are mirrored
HIP, UP, LOW, TUCK, WIDE, BACK = (
    (0, 0, 0, 0, 0), (66, 150, -62, 24, 44), (-4, 226, -84, 0, 6), (-30, 150, -30, -10, -10), (34, 126, -40, 24, 30),
    (-26, 40, -30, 0, 0))

# the bones at the arms' joints (`_L`: the other one's, not the throwing one's) that turn (and move) half as far as the one after the joint, so the arm bends
# round there and doesn't pinch
HALVES = {"arm": "shoulder", "forearm": "elbow", "hand": "wrist",
          "arm_L": "shoulder_L", "forearm_L": "elbow_L", "hand_L": "wrist_L"}


def smoothed(v, seconds, mode="edge"):
    """v (RATE a second) softened over ~seconds; mode: how it goes on past its ends (numpy's pad)."""
    n = int(3 * seconds * RATE)
    g = np.exp(-0.5 * (np.arange(-n, n + 1) / (seconds * RATE)) ** 2)
    return np.convolve(np.pad(v, n, mode=mode), g / g.sum(), "valid")


def ease_curve(t, keys, soft=0.03):
    """The value over the times t of a curve through keys [(time, value)]: level where it turns back, never overshooting
    in between, its corners rounded over ~soft s."""
    at, v = (np.array(c, float) for c in zip(*keys))
    h = np.diff(at)
    d = np.diff(v) / h
    slope = np.zeros(len(at))
    for i in range(1, len(at) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            slope[i] = (a + b) / (a / d[i - 1] + b / d[i])
    i = np.clip(np.searchsorted(at, t, side="right") - 1, 0, len(h) - 1)
    u = np.clip((t - at[i]) / h[i], 0, 1)
    return smoothed(between(u, h[i], v[i], v[i + 1], slope[i], slope[i + 1]), soft)


def between(u, h, v0, v1, s0, s1):
    """The curve (a cubic) from v0 to v1, h s apart, that leaves at the speed s0 and arrives at s1, at u (0 to 1)."""
    return (v0 * (1 + 2 * u) * (1 - u) ** 2 + h * s0 * u * (1 - u) ** 2
            + v1 * u * u * (3 - 2 * u) + h * s1 * u * u * (u - 1))


def joined(names, times, values, slopes, digits):
    """Spine's keys for these values (one list for each name) at these times, joined by curves (Beziers) that keep the
    speeds the values have there (slopes)."""
    keys = []
    for k, t in enumerate(times):
        key = {"time": round(float(t), 4), **{n: round(float(v[k]), digits) for n, v in zip(names, values)}}
        if k + 1 < len(times):
            h = times[k + 1] - t
            key["curve"] = [q for v, s in zip(values, slopes) for q in (
                round(float(t + h / 3), 4), round(float(v[k] + s[k] * h / 3), digits),
                round(float(times[k + 1] - h / 3), 4), round(float(v[k + 1] - s[k + 1] * h / 3), digits))]
        keys.append(key)
    return keys


class Take:
    """One animation being worked out: each bone's turn (degrees), move (x, y: px, y up) and scale (x, y) over the times
    t, from the setup pose."""

    def __init__(self, bones, seconds, loop):
        self.bones, self.seconds, self.loop = bones, seconds, loop
        self.t = np.arange(int(round(seconds * RATE)) + 1) / RATE
        self.turn, self.move, self.scale = {}, {}, {}
        self.springs = {}
        self.rough = 1.0                            # how much further than usual its keys may be off (see timeline)
        self.at, self.angle = {}, {}                # where each bone is and how it is turned (radians): work_out's

    def slope(self, v):
        """How fast v changes (a second)."""
        if not self.loop:
            return np.gradient(v, 1 / RATE)
        once = v[:-1]                                # its end is its start
        d = (np.roll(once, -1) - np.roll(once, 1)) * RATE / 2
        return np.append(d, d[0])

    def spring(self, bone, hz, damping, length, pull, way, most):
        """The bone swings after its parent: `hz` how quickly, `damping` how soon it stops (0 never, 1 at once), like a
        weight `length` px out the way `way` (degrees) thrown about by `pull` of its parent's jolts. It never turns more
        than `most` degrees from it, easing up to that."""
        self.springs[bone] = (hz, damping, length, pull, math.radians(way), math.radians(most))

    def swing(self, name, goal, at, parent_angle):
        """The turn (radians, from its parent) of a bone on a spring that would be at the angle `goal`."""
        hz, damping, length, pull, way, most = self.springs[name]
        w = 2 * math.pi * hz
        goal, ax, ay = (v.tolist() for v in (goal, *(self.slope(self.slope(v)) for v in at)))
        steps, parts = len(self.t) - 1, 4
        dt = 1 / RATE / parts
        out = np.empty(steps + 1)
        angle, speed = goal[0], 0.0
        for lap in range(4 if self.loop else 1):     # a loop is gone round until it swings the same every time
            for i in range(steps):
                out[i] = angle
                for part in range(parts):
                    f = part / parts
                    g = goal[i] + (goal[i + 1] - goal[i]) * f
                    jolt_x, jolt_y = (a[i] + (a[i + 1] - a[i]) * f for a in (ax, ay))
                    push = -pull * (math.cos(angle + way) * jolt_y - math.sin(angle + way) * jolt_x) / length
                    speed += (w * w * (g - angle) - 2 * damping * w * speed + push) * dt
                    angle += speed * dt
        out[steps] = out[0] if self.loop else angle
        return most * np.tanh((out - parent_angle) / most)

    def work_out(self):
        """Where every bone is over the times, the ones on springs swinging after the others."""
        still = np.zeros(len(self.t))
        for bone in self.bones:
            name, parent = bone["name"], bone.get("parent")
            turn = np.radians(self.turn.get(name, still))
            dx, dy = self.move.get(name, (still, still))
            x, y = bone.get("x", 0) + dx, bone.get("y", 0) + dy
            (px, py), pa = (self.at[parent], self.angle[parent]) if parent else ((still, still), still)
            at = (px + np.cos(pa) * x - np.sin(pa) * y, py + np.sin(pa) * x + np.cos(pa) * y)
            if name in self.springs:
                turn = self.swing(name, pa + turn, at, pa)
                self.turn[name] = np.degrees(turn)
            self.at[name], self.angle[name] = at, pa + math.radians(bone.get("rotation", 0)) + turn
        return self

    def settle(self, seconds):
        """Everything eased to nothing over its last `seconds`."""
        k = np.clip((self.seconds - self.t) / seconds, 0, 1)
        k = k * k * k * (k * (6 * k - 15) + 10)
        self.turn = {n: v * k for n, v in self.turn.items()}
        self.move = {n: (x * k, y * k) for n, (x, y) in self.move.items()}
        self.scale = {n: (1 + (x - 1) * k, 1 + (y - 1) * k) for n, (x, y) in self.scale.items()}
        return self

    def timeline(self, names, values, tol, digits):
        """Spine's keys for these values over t: as few as stay within tol of them."""
        slopes = [self.slope(v) for v in values]
        last = len(self.t) - 1
        keep, todo = {0, last}, [(0, last)]
        while todo:
            i, j = todo.pop()
            h = (j - i) / RATE
            split = h > KEY_GAPS[1]
            if not split and h > 2 * KEY_GAPS[0]:
                u = np.arange(j - i + 1) / (j - i)
                split = any(np.abs(between(u, h, v[i], v[j], s[i], s[j]) - v[i:j + 1]).max() > tol
                            for v, s in zip(values, slopes))
            if split:
                keep.add((i + j) // 2)
                todo += [(i, (i + j) // 2), ((i + j) // 2, j)]
        at = sorted(keep)
        return joined(names, self.t[at], [v[at] for v in values], [s[at] for s in slopes], digits)

    def spine(self):
        """Spine's timelines of the bones that move."""
        for whole, half in HALVES.items():
            if whole in self.turn:
                self.turn[half] = self.turn[whole] / 2
            if whole in self.move:
                self.move[half] = tuple(v / 2 for v in self.move[whole])
        out, rough = {}, int(self.rough > 1)
        for n, v in self.turn.items():
            if np.abs(v).max() > 0.02:
                out.setdefault(n, {})["rotate"] = self.timeline(["value"], [v], 0.04 * self.rough, 3 - rough)
        for n, xy in self.move.items():
            if np.abs(xy).max() > 0.05:
                out.setdefault(n, {})["translate"] = self.timeline(["x", "y"], xy, 0.06 * self.rough, 2 - rough)
        for n, xy in self.scale.items():
            if np.abs(np.array(xy) - 1).max() > 0.0005:
                out.setdefault(n, {})["scale"] = self.timeline(["x", "y"], xy, 0.0006 * self.rough, 4)
        return out


def hang(take, k=1.0):
    """What hangs off it, on springs: the ears (their flaps the loosest), its fur, the tongue and its drool. k: how hard
    they are thrown about."""
    ways = {"L": (80, 95, 215, 235), "R": (60, 55, 290, 285)}                # which way each part of the ears points
    for s, (ear, fold, flap, tip) in ways.items():
        loose = 1.9 if s == "L" else 1.8
        take.spring(f"ear_{s}", 2.6, 0.5, 420, 0.5 * k, ear, 13)
        take.spring(f"ear_{s}2", 2.4, 0.46, 330, 0.45 * k, fold, 12)
        take.spring(f"ear_{s}3", loose, 0.36, 340, 0.55 * k, flap, 30)
        take.spring(f"ear_{s}4", loose + 0.1, 0.36, 250, 0.42 * k, tip, 20)
    take.spring("tuft", 3.2, 0.34, 200, 0.6 * k, 80, 16)
    take.spring("cheek_L", 3.4, 0.34, 230, 0.5 * k, 200, 9)
    take.spring("cheek_R", 3.4, 0.34, 230, 0.5 * k, 350, 9)
    take.spring("tongue", 2.8, 0.34, 190, 0.7 * k, 290, 20)
    take.spring("tongue_tip", 2.5, 0.3, 150, 0.7 * k, 270, 24)
    take.spring("drool", 2.1, 0.24, 170, 0.8 * k, 270, 45)


def swing_arm(take, keys, arm="", late=0.0, soft=0.02):
    """The throwing arm (or the other: arm "_L") going through poses: keys [(time, pose)], `late` s behind."""
    way = -1 if arm else 1
    turned = [np.interp(take.t - late, take.t, ease_curve(take.t, [(at, pose[k]) for at, pose in keys], soft)) for k in range(5)]
    for bone, v in zip(("arm", "forearm", "hand"), turned):
        take.turn[bone + arm] = take.turn.get(bone + arm, 0) + way * v
    for bone, v in zip(("forearm", "hand"), turned[3:]):
        take.move[bone + arm] = (v, 0 * v)


def step(take, foot, x, y, toes=0.0):
    """A foot ("_L" or "_R") off its place by x (outwards) and y, its toes turned up by `toes` degrees; the knee after it."""
    way = -1 if foot == "_L" else 1
    take.move["foot" + foot] = (way * x + 0 * take.t, y + 0 * take.t)
    take.turn["foot" + foot] = way * toes + 0 * take.t
    kx, ky = take.move.get("knee" + foot, (0 * take.t, 0 * take.t))
    take.move["knee" + foot] = (kx + 0.55 * way * x, ky + 0.5 * y)


def crouch(take, x, y):
    """The hips off their place, the feet staying: the knees give way, outwards as it goes down."""
    take.move["hips"] = (x, y)
    take.move["knee_L"], take.move["knee_R"] = (0.55 * x + 0.5 * y, 0.4 * y), (0.55 * x - 0.5 * y, 0.4 * y)


def shown(*slots, start=0.0, end=None):
    """Slots' timelines: what they are named after, from `start` to `end`."""
    return {name: {"attachment": ([{"time": 0, "name": None}] if start else []) + [{"time": start, "name": name}]
                   + ([{"time": end, "name": None}] if end else [])} for name in slots}


def raising(start, end=None, arm=""):
    """The slots of an arm that is raised from `start` (to `end`): its pictures for that, not the ones for the hip. Before
    that they are left as what is under this has them."""
    keys = [(start, True)] + ([(end, False)] if end else [])
    return {slot + arm: {"attachment": [{"time": round(float(at), 4), "name": slot + arm if up == (slot != "arm") else None}
                                        for at, up in keys]} for slot in ("arm", "raised", "fist")}


def shade(take, high):
    """The slots' part of the shade on the floor between its feet: fading as it is `high` px (over t) off it."""
    k = np.clip(1 - high / 60, 0, 1)
    return {"floor": {"alpha": take.timeline(["value"], [k * k * (3 - 2 * k)], 0.01, 3)}}


def pin_fist(take, setup, rest, arm="", hold=1.0):
    """Turns the throwing arm (or the other: arm "_L") so that its fist stays where it is on the hip as the chest moves,
    the elbow giving way; hold: how much (0 to 1, over t). setup: each bone's place in the setup pose; rest: the arms'
    turns there."""
    base = Take(take.bones, take.seconds, take.loop)
    base.turn, base.move = dict(take.turn), dict(take.move)
    base.work_out()
    names = [bone + arm for bone in ("arm", "forearm", "hand")]
    shoulder, elbow, wrist, hips = (np.array(setup[n][:2]) for n in (*names, "hips"))
    upper, lower = np.hypot(*(elbow - shoulder)), np.hypot(*(wrist - elbow))
    # where the wrist has to be: with the hips
    (hx, hy), turned, off = base.at["hips"], base.angle["hips"], wrist - hips
    x = hx + np.cos(turned) * off[0] - np.sin(turned) * off[1]
    y = hy + np.sin(turned) * off[0] + np.cos(turned) * off[1]
    # the two bones' ways there from the shoulder, bent the way they are drawn
    sx, sy = base.at[names[0]]
    far = np.clip(np.hypot(x - sx, y - sy), abs(upper - lower) + 1, upper + lower - 1)
    bend = np.arccos((upper ** 2 + far ** 2 - lower ** 2) / (2 * upper * far))
    (wx, wy), (ex, ey) = wrist - shoulder, elbow - shoulder
    up = np.arctan2(y - sy, x - sx) + np.sign(wx * ey - wy * ex) * bend
    low = np.arctan2(y - sy - upper * np.sin(up), x - sx - upper * np.cos(up))
    fist = turned + math.radians(sum(rest[name] for name in names))
    for name, way, parent in zip(names, (up, low, fist), (base.angle["chest"], up, low)):
        turn = np.degrees((way - parent - math.radians(rest[name]) + np.pi) % (2 * np.pi) - np.pi)
        take.turn[name] = take.turn.get(name, 0) + hold * turn


def idle(bones, setup, rest):
    take = Take(bones, IDLE, loop=True)
    t, w = take.t, 2 * math.pi / IDLE
    sin, cos = np.sin, np.cos
    turn, move, scale = take.turn, take.move, take.scale
    still = 0 * t
    more = 1 + 0.22 * sin(w * t + 0.6)                                       # no two sways are quite as wide
    sway = 11 * more * sin(2 * w * t)
    breath = 0.5 - 0.5 * cos(2 * w * t + 0.45 * sin(2 * w * t))              # in quicker than out
    dip = 5 * (0.5 - 0.5 * cos(4 * w * t - 0.5)) - 3 * breath
    move["hips"], turn["hips"] = (sway, -dip), -1.3 * more * sin(2 * w * t - 0.1)
    move["knee_L"], move["knee_R"] = (0.55 * sway - 0.5 * dip, -0.4 * dip), (0.55 * sway + 0.5 * dip, -0.4 * dip)
    turn["chest"], scale["chest"] = 2.3 * more * sin(2 * w * t - 0.55), (1 + 0.016 * breath, 1 + 0.011 * breath)
    turn["head"] = 3.1 * more * sin(2 * w * t - 1.05) + 1.3 * sin(w * t + 0.4)
    move["head"] = (5 * more * sin(2 * w * t - 0.8), 4 * sin(4 * w * t - 1.5))
    scale["head"] = (1 - 0.013 * breath, 1 - 0.008 * breath)                 # the chest's swelling, taken back
    move["jaw"], move["brow"] = (still, -5 * breath ** 1.5), (still, 3.5 * sin(w * t + 1.1))

    def beat(at, wide):
        return np.exp(-(((t - at + IDLE / 2) % IDLE - IDLE / 2) / wide) ** 2)

    flick = 9 * beat(4.15, 0.07) - 7 * beat(4.32, 0.07) + 6 * beat(4.47, 0.07)
    turn["ear_L"], turn["ear_R"] = 2.2 * sin(2 * w * t - 1.5), 2.4 * sin(2 * w * t - 1.7) - flick
    turn["ear_L3"], turn["ear_R3"] = 2.6 * sin(2 * w * t - 2.0), 2.8 * sin(2 * w * t - 2.2) - 0.8 * flick
    turn["tongue"], turn["tongue_tip"] = 3.2 * sin(4 * w * t - 0.6), 3.0 * sin(4 * w * t - 1.3)
    hang(take)
    for arm in ("", "_L"):
        pin_fist(take, setup, rest, arm)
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
    out = take.spine()
    quarters = EYE_TURNS * 4                         # Spine turns the shorter way round: a quarter at a time
    spin = [{"time": round(IDLE * k / quarters, 4), "value": -90 * k} for k in range(quarters + 1)]
    for bone in ("eye_L_spin", "eye_R_spin", "ball_L_spin", "ball_R_spin"):
        out[bone] = {"rotate": spin}
    return {"bones": out}


def throw(bones, setup, rest):
    take = Take(bones, THROW, loop=False)
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    still = 0 * t

    def keyed(*keys, soft=0.03):
        return ease_curve(t, keys, soft)

    # the arm: off the hip, folded across the chest, flung out, on up under the chin, and back
    turn["arm"] = keyed((0, 0), (0.09, 5), (0.40, -72), (0.57, -86), (0.64, -80), (0.70, -36), (0.76, 8), (0.85, 28),
                        (1.00, 34), (1.15, 27), (1.45, -6), (1.62, 2.5), (1.82, 0), soft=0.02)
    turn["forearm"] = keyed((0, 0), (0.12, 8), (0.40, 6), (0.57, -7), (0.67, 4), (0.73, 44), (0.79, 88), (0.88, 112),
                            (1.02, 109), (1.18, 82), (1.47, 10), (1.65, -6), (1.85, 0), soft=0.02)
    turn["hand"] = keyed((0, 0), (0.40, -26), (0.57, -16), (0.69, -30), (0.76, -64), (0.84, -98), (0.97, -117),
                         (1.14, -100), (1.47, -17), (1.67, 7), (1.88, 0), soft=0.02)
    # it stretches as it is flung
    move["forearm"] = (keyed((0, 0), (0.62, 0), (0.75, 16), (0.90, 3), (1.05, 0)), still)
    move["hand"] = (keyed((0, 0), (0.64, 0), (0.77, 14), (0.92, 2), (1.05, 0)), still)

    # the body: sinks and turns away, then swings through, the hips first and the chest after them
    x = keyed((0, 0), (0.12, 4), (0.50, -22), (0.58, -21), (0.80, 38), (0.98, 31), (1.36, -6), (1.74, 0))
    y = keyed((0, 0), (0.10, 4), (0.46, -30), (0.59, -31), (0.77, 13), (0.97, -13), (1.28, 3), (1.6, 0))
    move["hips"] = (x, y)
    move["knee_L"], move["knee_R"] = (0.55 * x + 0.5 * y, 0.4 * y), (0.55 * x - 0.5 * y, 0.4 * y)
    turn["hips"] = keyed((0, 0), (0.10, -1), (0.50, 5.5), (0.57, 5.5), (0.78, -7.5), (0.96, -7), (1.35, 1.7), (1.72, 0))
    turn["chest"] = keyed((0, 0), (0.12, -1), (0.50, 8), (0.61, 8.8), (0.81, -10), (0.99, -9), (1.38, 2.6), (1.76, 0))
    squash = keyed((0, 0), (0.10, -0.01), (0.52, 0.04), (0.60, 0.04), (0.76, -0.035), (0.96, 0.03), (1.22, -0.008),
                   (1.5, 0))
    scale["hips"] = (1 + squash, 1 - squash)

    # the head stays level, its eyes on the board: they narrow as it takes aim and go wide as it throws
    turn["head"] = keyed((0, 0), (0.14, 2), (0.46, -6), (0.61, -7.5), (0.79, 7), (0.97, 6), (1.18, 1.5), (1.48, -1.5),
                         (1.80, 0))
    move["head"] = (keyed((0, 0), (0.5, -6), (0.62, -8), (0.82, 14), (1.02, 10), (1.42, -3), (1.76, 0)),
                    keyed((0, 0), (0.50, -8), (0.61, -8), (0.77, 10), (0.97, -2), (1.28, 2), (1.6, 0)))
    move["jaw"] = (still, keyed((0, 0), (0.44, 4), (0.62, 4), (0.78, -22), (0.98, -17), (1.32, 0)))
    move["brow"] = (still, keyed((0, 0), (0.42, -8), (0.62, -9), (0.78, 15), (1.08, 11), (1.5, 0)))
    scale["pop_L"] = scale["pop_R"] = (keyed((0, 1), (0.42, 1.02), (0.62, 1.03), (0.79, 1.12), (0.98, 1.05), (1.3, 1)),
                                       keyed((0, 1), (0.42, 0.89), (0.62, 0.85), (0.79, 1.14), (0.98, 1.06), (1.3, 1)))
    hang(take)
    pin_fist(take, setup, rest, "_L")
    take.work_out().settle(0.45)
    grown = keyed((0, 1), (POP_IN - 0.06, 0), (POP_IN, 0), (POP_IN + 0.17, 1.17), (POP_IN + 0.28, 0.95),
                  (POP_IN + 0.38, 1), soft=0.012)
    scale["grip"] = (grown, grown)
    out = take.spine()

    # what it threw, flying off from the fist
    go = int(round(RELEASE * RATE))
    (x0, y0), turned = (v[go] for v in take.at["grip"]), math.degrees(take.angle["grip"][go])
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
    land = round(RELEASE + FLIGHT_SECONDS, 4)
    held = [{"time": POP_IN, "name": "held"}, {"time": RELEASE, "name": None}]
    thrown = [{"time": RELEASE, "name": "thrown"}, {"time": land, "name": None}]
    fades = [{"time": RELEASE, "value": 1}, {"time": round(land - 0.12, 4), "value": 1}, {"time": land, "value": 0}]
    return {"bones": out, "events": [{"time": RELEASE, "name": "release"}],
            "slots": {"held": {"attachment": held}, "thrown": {"attachment": thrown, "alpha": fades}}}


def glow(bones, setup, rest):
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
    move["head"] = (still, keyed((0, 0), (0.07, -7), (0.18, 14), (0.35, 4), (0.52, 10), (0.9, -1), (1.2, 0)))
    turn["chest"] = keyed((0, 0), (0.08, -0.8), (0.2, 1.8), (0.36, 0.7), (0.54, 1.5), (0.95, -0.4), (1.25, 0))
    y = keyed((0, 0), (0.07, -9), (0.2, 7), (0.36, -1), (0.54, 4), (0.9, 0))
    move["hips"], move["knee_L"], move["knee_R"] = (still, y), (0.5 * y, 0.4 * y), (-0.5 * y, 0.4 * y)
    move["jaw"] = (still, keyed((0, 0), (0.07, 3), (0.18, -17), (0.35, -7), (0.52, -14), (0.95, 0)))
    move["brow"] = (still, keyed((0, 0), (0.07, -5), (0.17, 19), (0.35, 8), (0.52, 16), (1.0, 0)))
    up = keyed((0, 0), (0.08, -0.25), (0.2, 1), (0.36, 0.45), (0.54, 0.85), (1.0, 0))
    turn["ear_L"], turn["ear_R"], turn["ear_L3"], turn["ear_R3"] = -3 * up, 3 * up, -15 * up, 14 * up
    hang(take, 0.9)
    for arm in ("", "_L"):
        pin_fist(take, setup, rest, arm)
    take.work_out().settle(0.35)
    u = np.clip(t / 1.2, 0, 1)
    turn["eye_L_spin"] = turn["eye_R_spin"] = -720 * (u * u * u * (u * (6 * u - 15) + 10)) ** 0.8
    slots = {}
    for eye in ("eye_L", "eye_R"):
        for part, most, quicker in (("lit", 1.0, 1.35), ("halo", 0.85, 1.0), ("bloom", 0.8, 1.0)):
            alpha = np.clip(smoothed(most * np.clip(light * quicker, 0, 1), 0.012), 0, 1)
            name = f"{eye}_{part}"
            slots[name] = {"attachment": [{"time": 0, "name": name}, {"time": GLOW, "name": None}],
                           "alpha": take.timeline(["value"], [alpha], 0.006, 4)}
    return {"bones": take.spine(), "slots": slots}


def jump(bones, setup, rest):
    take = Take(bones, JUMP, loop=False)
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    still = 0 * t
    off, down = CROUCH, CROUCH + AIR

    def keyed(*keys, soft=0.02):
        return ease_curve(t, keys, soft)

    # the way it goes, for what hangs off it (the game moves it: taken out again below)
    u = np.clip((t - off) / AIR, 0, 1)
    way = (smoothed(-OVER[0] * u, 0.01), smoothed(OVER[1] * u + HIGH * 4 * u * (1 - u), 0.01))
    move["root"] = way

    # down, up off its toes, its legs drawn up on the way over and out again to land, and into the cloud
    y = keyed((0, 0), (0.06, 6), (0.21, -118), (0.25, -118), (off + 0.03, 78), (0.44, 26), (0.62, -34), (0.80, 14),
              (down, 20), (down + 0.09, -120), (JUMP, -120))
    x = keyed((0, 0), (0.21, -14), (0.25, -12), (off + 0.04, 34), (0.55, 12), (down, 0), (JUMP, 0))
    move["hips"] = (x, y)
    move["knee_L"] = (0.5 * x + 0.42 * np.minimum(y, 0), -0.1 * y)
    move["knee_R"] = (0.5 * x - 0.42 * np.minimum(y, 0), -0.1 * y)
    turn["hips"] = keyed((0, 0), (0.21, 4), (0.25, 3.5), (off + 0.05, -9), (0.55, -5), (0.78, 5), (down, 6), (JUMP, 0))
    turn["chest"] = keyed((0, 0), (0.22, -9), (0.26, -8), (off + 0.07, 4), (0.58, 1), (0.82, 5), (down + 0.08, -9),
                          (JUMP, -9))
    tall = keyed((0, 0), (0.21, -0.07), (0.25, -0.07), (off + 0.04, 0.085), (0.50, 0.02), (0.72, 0.0), (down, 0.045),
                 (down + 0.09, -0.08), (JUMP, -0.08))
    scale["hips"] = (1 - 0.8 * tall, 1 + tall)

    # its arms off the hips, back as it crouches and thrown up over its head as it goes, the other one after it
    turn["arm"] = keyed((0, 0), (0.12, 6), (0.24, -16), (off + 0.10, 52), (0.56, 66), (0.80, 58), (down, 50), (JUMP, 40))
    turn["forearm"] = keyed((0, 0), (0.22, 20), (off + 0.08, 98), (0.54, 128), (0.78, 118), (down, 104), (JUMP, 90))
    turn["hand"] = keyed((0, 0), (0.24, -30), (off + 0.12, -86), (0.58, -62), (0.80, -78), (JUMP, -70))
    for bone in ("arm", "forearm", "hand"):
        turn[bone + "_L"] = -0.92 * np.interp(t - 0.03, t, turn[bone])

    # its eyes on the cloud: down, then wide as it goes, and its mouth open
    turn["head"] = keyed((0, 0), (0.21, -7), (0.25, -7), (off + 0.08, 6), (0.58, 1), (0.82, -6), (down + 0.07, 4), (JUMP, 4))
    move["head"] = (still, keyed((0, 0), (0.21, -22), (0.26, -20), (off + 0.05, 20), (0.56, 4), (0.84, 2),
                                 (down + 0.09, -30), (JUMP, -30)))
    move["jaw"] = (still, keyed((0, 0), (0.20, 4), (0.26, 3), (off + 0.08, -26), (0.70, -20), (down, -24), (JUMP, -10)))
    move["brow"] = (still, keyed((0, 0), (0.20, -10), (0.26, -9), (off + 0.07, 18), (0.76, 14), (down, 16), (JUMP, 0)))
    wide = keyed((0, 0), (0.21, -0.10), (0.26, -0.08), (off + 0.06, 0.14), (0.70, 0.09), (down, 0.12), (JUMP, 0))
    scale["pop_L"] = scale["pop_R"] = (1 + 0.8 * wide, 1 + wide)
    hang(take, 0.55)
    take.work_out()
    del move["root"]
    return {"bones": take.spine(), "slots": shade(take, 60 * keyed((0, 0), (off, 0), (off + 0.07, 1), (JUMP, 1)))}


def land(bones, setup, rest):
    take = Take(bones, LAND, loop=False)
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    still = 0 * t

    def keyed(*keys, soft=0.02):
        return ease_curve(t, keys, soft)

    u = np.clip(t / FALL, 0, 1)
    move["root"] = (smoothed(OFF[0] * (u - 1), 0.01), smoothed(OFF[1] * (1 - u * u), 0.01))
    # legs out for the floor, down on them, up again a little too far, and still
    y = keyed((0, 10), (0.20, 24), (FALL, 14), (FALL + 0.10, -112), (FALL + 0.15, -108), (FALL + 0.36, 24),
              (FALL + 0.54, -7), (LAND - 0.1, 0), (LAND, 0))
    move["hips"] = (still, y)
    move["knee_L"], move["knee_R"] = (0.42 * np.minimum(y, 0), -0.1 * y), (-0.42 * np.minimum(y, 0), -0.1 * y)
    turn["hips"] = keyed((0, 4), (FALL, 2), (FALL + 0.12, -3), (FALL + 0.40, 1.2), (LAND, 0))
    turn["chest"] = keyed((0, 5), (FALL, 3), (FALL + 0.13, -8), (FALL + 0.42, 2.4), (LAND, 0))
    tall = keyed((0, 0.03), (0.22, 0.06), (FALL, 0.05), (FALL + 0.10, -0.075), (FALL + 0.36, 0.035), (FALL + 0.56, -0.008),
                 (LAND, 0))
    scale["hips"] = (1 - 0.8 * tall, 1 + tall)
    # the arm up as it falls, down onto the hip after it
    turn["arm"] = keyed((0, 58), (0.18, 62), (FALL, 48), (FALL + 0.18, -4), (FALL + 0.40, 4), (LAND, 0))
    turn["forearm"] = keyed((0, 118), (0.18, 122), (FALL, 100), (FALL + 0.22, 14), (FALL + 0.44, -4), (LAND, 0))
    turn["hand"] = keyed((0, -70), (0.18, -66), (FALL, -78), (FALL + 0.24, -16), (FALL + 0.46, 4), (LAND, 0))
    for bone in ("arm", "forearm", "hand"):
        turn[bone + "_L"] = -0.92 * np.interp(t - 0.03, t, turn[bone])
    turn["head"] = keyed((0, -5), (FALL, -4), (FALL + 0.12, 5), (FALL + 0.42, -1.6), (LAND, 0))
    move["head"] = (still, keyed((0, 6), (FALL, 8), (FALL + 0.12, -28), (FALL + 0.38, 9), (FALL + 0.6, -2), (LAND, 0)))
    move["jaw"] = (still, keyed((0, -22), (FALL, -22), (FALL + 0.12, 4), (FALL + 0.36, -14), (LAND, 0)))
    move["brow"] = (still, keyed((0, 15), (FALL, 14), (FALL + 0.12, -9), (FALL + 0.38, 8), (LAND, 0)))
    wide = keyed((0, 0.12), (FALL, 0.10), (FALL + 0.11, -0.12), (FALL + 0.36, 0.07), (LAND, 0))
    scale["pop_L"] = scale["pop_R"] = (1 + 0.8 * wide, 1 + wide)
    hang(take, 0.55)
    take.work_out().settle(0.35)
    del move["root"]
    return {"bones": take.spine(), "slots": shade(take, 60 * keyed((0, 1), (FALL - 0.06, 1), (FALL + 0.03, 0), (LAND, 0)))}


def eat(take, shut, size=1.0):
    """The bite, its face's part (see `bite`): the jaw, the teeth, the tongue, the eyes, the brow and the cheeks of the
    animation being worked out. shut: how far the bone `shut` goes up to shut its mouth, px; size: how big its head is,
    1 the standing one's. Gives the slots' part: the tongue, out of sight while the mouth is shut."""
    t, move, scale = take.t, take.move, take.scale
    still = 0 * t

    def keyed(*keys, soft=0.014):
        return ease_curve(t, keys, soft)

    one, two = CHEWS
    move["jaw"] = (size * keyed((0, 0), (SNAP + 0.06, 0), (one + 0.07, 9), (one + 0.15, -2), (two + 0.07, -9),
                                (two + 0.16, 2), (1.18, 0), (BITE, 0)),
                   size * keyed((0, 0), (0.10, 5), (0.33, -38), (0.42, -42), (SNAP, 0), (1.18, 0), (1.32, -20), (1.44, -8),
                                (1.7, 0)))
    closed = keyed((0, 0), (0.415, 0), (SNAP, 1), (one, 1), (one + 0.09, 0.74), (one + 0.185, 1), (two + 0.095, 0.76),
                   (two + 0.19, 1), (1.17, 1), (1.32, 0), (BITE, 0), soft=0.009)
    move["shut"] = (still, shut * closed)
    longer = keyed((0, 1), (0.40, 1), (SNAP, 0.8), (1.15, 0.8), (1.32, 1.03), (1.45, 1))
    scale["teeth"] = (still + 1, longer)
    # the tongue slips in as the mouth opens, and springs out again with the grin
    tongue = keyed((0, 1), (0.07, 1.03), (TONGUE_IN, 0.1), (TONGUE_OUT, 0.1), (1.35, 1.15), (1.46, 0.95), (1.57, 1.03),
                   (1.68, 1))
    inside = keyed((0, 0), (0.09, 0), (TONGUE_IN - 0.02, 1), (TONGUE_OUT, 1), (1.33, 0), (BITE, 0))
    scale["tongue_root"] = (tongue, tongue)
    move["tongue_root"] = (size * 48 * inside, size * -8 * inside + 0.9 * shut * closed)        # on the lower lip
    # its eyes and brow: wide at what it is about to bite, squeezed as it does, and wide again at how good it was
    wide = keyed((0, 0), (0.09, -0.04), (0.32, 0.14), (0.42, 0.15), (SNAP + 0.03, -0.17), (one, -0.07), (one + 0.1, -0.03),
                 (two, -0.09), (two + 0.1, -0.04), (1.12, -0.11), (1.31, 0.13), (1.46, 0.03), (1.7, 0), soft=0.02)
    scale["pop_L"] = scale["pop_R"] = (1 + 0.8 * wide, 1 + wide)
    move["brow"] = (still, size * keyed((0, 0), (0.09, -4), (0.32, 18), (0.42, 19), (SNAP + 0.03, -13), (one, -5),
                                        (1.12, -8), (1.31, 15), (1.7, 0), soft=0.02))
    # its cheeks: full, the food going from one to the other
    left = keyed((0, 0), (SNAP - 0.02, 0), (SNAP + 0.09, 0.13), (one + 0.07, 0.04), (two + 0.02, 0.2), (two + 0.2, 0.13),
                 (1.2, 0), (BITE, 0), soft=0.02)
    right = keyed((0, 0), (SNAP - 0.02, 0), (SNAP + 0.09, 0.13), (one + 0.09, 0.2), (two + 0.02, 0.04), (two + 0.12, 0.17),
                  (1.2, 0), (BITE, 0), soft=0.02)
    scale["cheek_L"], scale["cheek_R"] = (1 + left, 1 + 0.7 * left), (1 + right, 1 + 0.7 * right)
    return {"tongue": {"attachment": [{"time": TONGUE_IN, "name": None}, {"time": TONGUE_OUT, "name": "tongue"}]}}


def bite(bones, setup, rest):
    take = Take(bones, BITE, loop=False)
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    one, two = CHEWS

    def keyed(*keys, soft=0.02):
        return ease_curve(t, keys, soft)

    slots = eat(take, SHUT)
    # back, away from the board, and at it
    x = keyed((0, 0), (0.09, 2), (0.34, -19), (0.415, -18), (SNAP + 0.015, 22), (0.68, 14), (1.10, 5), (1.45, -2), (1.7, 0))
    y = keyed((0, 0), (0.08, 3), (0.32, -13), (0.42, -10), (SNAP, 9), (SNAP + 0.10, -12), (0.78, -3), (1.13, -7), (1.32, 7),
              (1.6, 0))
    move["hips"] = (x, y)
    move["knee_L"], move["knee_R"] = (0.55 * x + 0.5 * y, 0.4 * y), (0.55 * x - 0.5 * y, 0.4 * y)
    turn["hips"] = keyed((0, 0), (0.34, 3.6), (0.415, 3.4), (SNAP + 0.02, -5.4), (0.70, -3.6), (1.12, -1), (1.5, 0))
    turn["chest"] = keyed((0, 0), (0.09, -0.8), (0.35, 5.4), (0.42, 5.4), (SNAP + 0.03, -7.4), (0.70, -5), (1.13, -2.4),
                          (1.33, 1.2), (1.65, 0))
    # the head: tipped back, thrown at it, nodding as it chews, and down and up again with the gulp
    turn["head"] = keyed((0, 0), (0.09, -1.6), (0.34, 8), (0.42, 8), (SNAP + 0.03, -8.5), (one, -5), (one + 0.1, -2.6),
                         (two, -5.6), (two + 0.1, -2.6), (1.12, -5), (1.32, 3.6), (1.5, -0.8), (1.7, 0))
    move["head"] = (keyed((0, 0), (0.34, -12), (0.42, -11), (SNAP + 0.02, 18), (0.69, 10), (1.12, 4), (1.45, 0)),
                    keyed((0, 0), (0.09, -5), (0.33, 15), (0.42, 13), (SNAP + 0.02, -17), (one, -3), (one + 0.1, 5),
                          (two, -6), (two + 0.1, 4), (1.12, -14), (1.31, 13), (1.48, -2), (1.7, 0)))
    tall = keyed((0, 0), (0.09, -0.012), (0.33, 0.04), (0.42, 0.045), (SNAP + 0.02, -0.075), (one, 0.004), (one + 0.1, 0.014),
                 (two, -0.024), (two + 0.1, 0.012), (1.11, -0.034), (1.31, 0.034), (1.47, -0.008), (1.7, 0))
    scale["head"] = (1 - 0.8 * tall, 1 + tall)
    # its ears laid back by the lunge
    back = keyed((0, 0), (0.33, -0.35), (0.42, -0.2), (SNAP, 1), (0.72, 0.4), (1.1, 0.15), (1.35, -0.2), (1.65, 0))
    turn["ear_L"], turn["ear_R"], turn["ear_L3"], turn["ear_R3"] = 6 * back, 6 * back, 9 * back, 9 * back
    hang(take, 0.7)
    for arm in ("", "_L"):
        pin_fist(take, setup, rest, arm)
    take.work_out().settle(0.35)
    return {"bones": take.spine(), "slots": slots}


def groove(bones, setup, rest):
    take = Take(bones, DANCE * BEAT, loop=True)
    take.rough = ROUGH
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    still, two, one = 0 * t, math.pi * t / BEAT, 2 * math.pi * t / BEAT          # once every two beats, once a beat
    sin, cos = np.sin, np.cos
    down = 0.5 + 0.5 * cos(one)                                                 # 1 on the beat
    crouch(take, 34 * cos(two), -36 * down ** 1.4)
    turn["hips"], turn["chest"] = -4.5 * cos(two), 6 * cos(two - 0.5) + 1.5 * cos(one - 0.4)
    tall = -0.035 * cos(one - 0.15)
    scale["hips"] = (1 - 0.8 * tall, 1 + tall)
    turn["head"] = 7.5 * cos(two - 1.0) - 2.5 * cos(one - 0.9)
    move["head"] = (10 * cos(two - 0.8), -17 * cos(one - 0.75))
    scale["head"] = (1 + 0.02 * cos(one - 0.75), 1 - 0.026 * cos(one - 0.75))
    # the fist goes up on each beat, the other stays on the hip; the toes on its side tap along
    up = (0.5 + 0.5 * cos(one - 0.2)) ** 0.9
    for k, (bone, a, b) in enumerate(zip(("arm", "forearm", "hand"), LOW, UP)):
        turn[bone] = a + (b - a) * np.roll(up[:-1], 5 * k)[np.arange(len(t)) % (len(t) - 1)]
    move["forearm"], move["hand"] = (LOW[3] + (UP[3] - LOW[3]) * up, still), (LOW[4] + (UP[4] - LOW[4]) * up, still)
    tap = (0.5 - 0.5 * cos(one + 0.25)) ** 1.5
    step(take, "_R", -10 * tap, 14 * tap, 17 * tap)
    move["jaw"], move["brow"] = (still, -9 - 15 * cos(one - 0.3)), (still, 6 + 8 * cos(one - 0.2))
    pop = 0.045 * cos(one - 0.35)
    scale["pop_L"], scale["pop_R"] = (1 + pop, 1 + pop), (1 + pop, 1 + pop)
    for s, way in (("_L", 1), ("_R", -1)):
        turn["ear" + s] = 4 * cos(two - 1.6) + 3 * way * cos(one - 1.9)
        turn["ear" + s + "3"] = 6 * cos(two - 2.0) + 11 * way * cos(one - 2.3) - 9 * way
        turn["ear" + s + "4"] = 5 * cos(two - 2.4) + 9 * way * cos(one - 2.9) - 3 * way
    turn["tongue"], turn["tongue_tip"] = 9 * cos(two - 1.5), 10 * cos(two - 2.1)
    hang(take, 0.8)
    pin_fist(take, setup, rest, "_L")
    take.work_out()
    turn["eye_L_spin"] = turn["eye_R_spin"] = -360 * t / take.seconds
    return {"bones": take.spine()}


def rave(bones, setup, rest):
    take = Take(bones, DANCE * BEAT, loop=True)
    take.rough = ROUGH
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    still, two, one = 0 * t, math.pi * t / BEAT, 2 * math.pi * t / BEAT
    sin, cos = np.sin, np.cos

    def looped(v, soft):
        return np.append(smoothed(v[:-1], soft, "wrap"), smoothed(v[:-1], soft, "wrap")[0])

    # it hops on every beat: on the floor for FLOOR of it, down in the knees, then up in the air
    floor = 0.30
    c = (t / BEAT + floor / 2) % 1
    u = np.clip((c - floor) / (1 - floor), 0, 1)
    high = looped(105 * 4 * u * (1 - u), 0.010)
    give = looped(np.where(c < floor, np.sin(np.pi * np.clip(c / floor, 0, 1)) ** 1.2, 0), 0.016)
    side = cos(two)                                                              # 1 on even beats, -1 on odd ones
    move["root"] = (14 * side, high)
    crouch(take, 22 * cos(two - 0.3), -78 * give + 10 * np.sin(np.pi * u))
    tall = looped(-0.075 * give + 0.05 * np.clip(1 - np.abs(u - 0.16) / 0.16, 0, 1) * (c > floor), 0.014)
    scale["hips"] = (1 - 0.8 * tall, 1 + tall)
    turn["hips"], turn["chest"] = 6 * cos(two - 0.2), 8 * cos(two - 0.6)
    turn["head"] = 9 * cos(two - 1.1) - 4 * cos(one - 1.0)
    move["head"] = (13 * cos(two - 0.9), -20 * cos(one - 0.8))
    scale["head"] = (1 + 0.03 * cos(one - 0.8), 1 - 0.04 * cos(one - 0.8))
    # a leg kicks out in every hop, now this one, now that
    air = np.sin(np.pi * u) ** 1.1
    even = 0.5 + 0.5 * np.tanh(5 * cos(two - math.pi / 2)) / math.tanh(5)
    for foot, on in (("_R", even), ("_L", 1 - even)):
        on = looped(air * on, 0.012)
        both = looped(air, 0.012)
        step(take, foot, 62 * on, 58 * on + 16 * both, 20 * on - 13 * (both - on))
    # both fists in the air, one up as the other comes down
    for arm, way in (("", 1), ("_L", -1)):
        for k, (bone, a, b) in enumerate(zip(("arm", "forearm", "hand"), LOW, UP)):
            p = 0.5 + 0.5 * way * cos(two - 0.12 * k - 0.1)
            turn[bone + arm] = way * (a + (b - a) * (0.15 + 0.92 * p))
        p = 0.5 + 0.5 * way * cos(two - 0.1)
        move["forearm" + arm], move["hand" + arm] = (30 * p, still), (52 * p, still)
    move["jaw"], move["brow"] = (still, -26 - 18 * cos(one - 0.3)), (still, 11 + 9 * cos(one - 0.2))
    pop = 0.07 + 0.07 * cos(one - 0.35)
    scale["pop_L"], scale["pop_R"] = (1 + 0.8 * pop, 1 + pop), (1 + 0.8 * pop, 1 + pop)
    for s, way in (("_L", 1), ("_R", -1)):
        turn["ear" + s] = 5 * cos(two - 1.7) + 4 * way * cos(one - 2.2)
        turn["ear" + s + "3"] = 6 * cos(two - 2.1) - 24 * way + 20 * way * cos(one - 2.7)
        turn["ear" + s + "4"] = 5 * cos(two - 2.6) - 10 * way + 16 * way * cos(one - 3.4)
    turn["tongue"], turn["tongue_tip"] = 15 * cos(two - 1.6), 17 * cos(two - 2.3)
    hang(take, 0.45)
    take.work_out()
    turn["eye_L_spin"] = turn["eye_R_spin"] = -720 * t / take.seconds
    return {"bones": take.spine(), "slots": shade(take, high)}


def pop_out(take, out, back, eyes, tremble):
    """Its eyes jump out of its head on their stalks at `out` (s), throb there three times and are back in at `back`,
    with a bump. eyes: for each ("_L", "_R") how far from its head it gets (x, y), how much later than `out` it goes, how
    much bigger and how much rounder it is there, and how far its stalk sags (px up). tremble: a shaking to go with (-1
    to 1, over t). Gives the slots' part: the balls, their stalks and the dark sockets while they are out."""
    t, turn, move, scale = take.t, take.turn, take.move, take.scale
    squeeze = ease_curve(t, [(0, 0), (0.12, -0.34), (out - 0.01, -0.34), (out + 0.03, 0.12), (out + 0.1, 0.16),
                             (back - 0.02, 0.12), (back + 0.04, 0.30), (back + 0.15, -0.08), (back + 0.27, 0.06),
                             (back + 0.4, 0), (take.seconds, 0)], 0.016)
    scale["pop_L"] = scale["pop_R"] = (1 + 0.6 * squeeze, 1 + squeeze)
    beats = sum(np.exp(-((t - out - at) / 0.055) ** 2) for at in (0.45, 0.69, 0.93))
    slots = {}
    for s, ((x, y), late, grown, rounder, sag) in eyes.items():
        far = ease_curve(t, [(0, 0), (out + late, 0), (out + 0.11 + late, 1.2), (out + 0.21 + late, 0.9),
                             (out + 0.31 + late, 1.05), (out + 0.42 + late, 1.0), (back - 0.17 + late, 1.0),
                             (back - 0.11 + late, 1.09), (back, 0), (take.seconds, 0)], 0.010)
        near = np.clip(far, 0, 1)
        stretch = np.clip(0.028 * np.abs(take.slope(far)), 0, 0.24)
        bob = near * np.exp(-1.2 * np.maximum(t - out - 0.2, 0)) * np.sin(2 * math.pi * 3.4 * (t - out) + (1.7 if s == "_L" else 0))
        bx, by = x * far, y * far + 34 * bob + 5 * near * tremble
        size, way = 1 + near * (grown + 0.17 * beats), np.degrees(np.arctan2(by, np.maximum(bx, 1)))
        move["ball" + s], scale["ball" + s] = (bx, by), (size * (1 + stretch), size * (1 - 0.7 * stretch))
        scale["ball" + s + "_eye"] = (1 + 0 * t, 1 + rounder * near)
        turn["stalk" + s], turn["bend" + s] = 0.6 * way * near, way * near
        move["bend" + s] = (0.5 * bx, 0.5 * by - 44 * bob + sag * near)
        thin = np.clip(1 - 0.35 * near - 0.4 * stretch, 0.35, 1)
        scale["stalk" + s], scale["bend" + s] = (1 + 0 * t, 0.94 * thin), (1 + 0 * t, 0.7 * thin)
        slots.update(shown(*(n + s for n in ("stalk", "ball", "rim")), start=out, end=back))
        slots["eye" + s] = {"attachment": [{"time": 0, "name": "eye" + s}, {"time": out, "name": "socket" + s},
                                           {"time": back, "name": "eye" + s}]}
        # (if they were lit up (`glow`) it goes out with them: what is under this has them before that)
        slots.update({"eye" + s + light: {"attachment": [{"time": out, "name": None}]} for light in ("_lit", "_halo", "_bloom")})
    return slots


def spinning(take, *keys, soft=0.02):
    """Its eyes' spirals, in its head and popped out of it, turned through keys (degrees), besides what the idle does."""
    turned = ease_curve(take.t, keys, soft)
    for bone in ("eye_L_spin", "eye_R_spin", *(b for b in ("ball_L_spin", "ball_R_spin") if any(o["name"] == b for o in take.bones))):
        take.turn[bone] = turned


def ears_up(take, up, tremble=0.0):
    """Its ears standing on end: up (1: quite), over t."""
    for s, way in (("_L", -1), ("_R", 1)):
        for part, by in (("", 2), ("2", 13), ("3", 56), ("4", 30)):
            was = take.turn.get("ear" + s + part, 0)
            take.turn["ear" + s + part] = was + way * by * up + way * (part == "4") * 3 * tremble


def yes(bones, setup, rest):
    take = Take(bones, YES, loop=False)
    take.rough = ROUGH
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    still = 0 * t

    def keyed(*keys, soft=0.018):
        return ease_curve(t, keys, soft)

    # down as it winds up, a hop as the fist goes up, and down again as it pulls it back in
    off, down = 0.21, 0.53
    u = np.clip((t - off) / (down - off), 0, 1)
    move["root"] = (still, smoothed(130 * 4 * u * (1 - u), 0.008))
    y = keyed((0, 0), (0.05, 5), (0.16, -84), (0.20, -84), (off + 0.05, 34), (0.40, -8), (down, 14), (down + 0.09, -74),
              (0.78, 12), (0.90, -3), (YES, 0))
    crouch(take, keyed((0, 0), (0.16, -16), (0.30, 16), (0.62, 20), (0.95, 0)), y)
    tall = keyed((0, 0), (0.16, -0.065), (0.20, -0.065), (off + 0.05, 0.085), (0.42, 0.01), (down, 0.03), (down + 0.09, -0.07),
                 (0.78, 0.022), (0.95, 0))
    scale["hips"] = (1 - 0.8 * tall, 1 + tall)
    turn["hips"] = keyed((0, 0), (0.17, 3), (0.32, -4), (0.62, -4), (0.95, 0))
    turn["chest"] = keyed((0, 0), (0.17, -8), (0.32, 9), (0.44, 7), (0.62, -9), (0.80, 2), (YES, 0))
    turn["head"] = keyed((0, 0), (0.17, -9), (0.21, -9), (0.33, 10), (0.46, 7), (0.63, -10), (0.82, 3), (YES, 0))
    move["head"] = (still, keyed((0, 0), (0.17, -24), (0.21, -22), (0.31, 20), (0.46, 4), (0.63, -26), (0.80, 8), (0.98, 0)))
    in_air = np.sin(np.pi * u) ** 1.1
    step(take, "_R", 22 * in_air, 40 * in_air, -8 * in_air)
    step(take, "_L", 14 * in_air, 70 * in_air, -18 * in_air)
    most = (76, 148, -58, 60, 74)
    swing_arm(take, [(0, HIP), (0.17, LOW), (0.20, LOW), (0.29, most), (0.42, UP), (0.47, UP), (0.61, LOW), (0.78, LOW),
                     (YES, HIP)], soft=0.014)
    move["jaw"] = (still, keyed((0, 0), (0.17, 6), (0.21, 6), (0.30, -42), (0.47, -30), (0.62, 3), (0.72, -20), (0.98, 0)))
    move["brow"] = (still, keyed((0, 0), (0.17, -11), (0.21, -11), (0.31, 19), (0.48, 12), (0.62, -11), (0.78, 9), (YES, 0)))
    wide = keyed((0, 0), (0.17, -0.13), (0.21, -0.13), (0.31, 0.17), (0.48, 0.08), (0.62, -0.13), (0.78, 0.07), (YES, 0))
    scale["pop_L"] = scale["pop_R"] = (1 + 0.8 * wide, 1 + wide)
    ears_up(take, keyed((0, 0), (0.17, 0.05), (0.30, 0.25), (0.62, 0.3), (0.85, 0.1), (YES, 0)))
    hang(take, 0.5)
    for arm in ("", "_L"):
        pin_fist(take, setup, rest, arm, 1 if arm else keyed((0, 1), (0.10, 0), (YES - 0.12, 0), (YES, 1)))
    take.work_out().settle(0.25)
    spinning(take, (0, 0), (0.15, 0), (0.95, -540), (YES, -540))
    return {"bones": take.spine(), "slots": {**raising(0.10, YES - 0.15), **shade(take, take.move["root"][1])}}


def flip(bones, setup, rest):
    take = Take(bones, FLIP, loop=False)
    take.rough = ROUGH
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    still = 0 * t
    off, down, middle = 0.27, 0.89, (-40, 650)          # off the floor and on it again, and what it turns round

    def keyed(*keys, soft=0.02):
        return ease_curve(t, keys, soft)

    u = np.clip((t - off) / (down - off), 0, 1)
    round_ = keyed((0, 0), (off - 0.01, 0), (off + 0.13, 48), (down - 0.17, 318), (down + 0.01, 360), (FLIP, 360), soft=0.025)
    a = np.radians(round_)
    high = smoothed(330 * 4 * u * (1 - u), 0.008)
    whole = (middle[0] - np.cos(a) * middle[0] + np.sin(a) * middle[1],
             middle[1] - np.sin(a) * middle[0] - np.cos(a) * middle[1] + high)
    move["root"] = (still, high)                        # for what hangs off it only the hop: the way round comes last
    y = keyed((0, 0), (0.05, 6), (0.20, -138), (0.25, -138), (off + 0.04, 60), (0.46, -10), (0.70, -10), (down, 18),
              (down + 0.10, -132), (down + 0.14, -128), (down + 0.32, 26), (down + 0.48, -8), (FLIP - 0.1, 0))
    crouch(take, keyed((0, 0), (0.20, 14), (0.25, 14), (off + 0.08, -12), (0.6, 0)), y)
    tall = keyed((0, 0), (0.20, -0.085), (0.25, -0.085), (off + 0.05, 0.10), (0.46, -0.05), (0.68, -0.05), (down, 0.05),
                 (down + 0.10, -0.09), (down + 0.32, 0.035), (down + 0.5, 0), (FLIP, 0))
    scale["hips"] = (1 - 0.8 * tall, 1 + tall)
    turn["chest"] = keyed((0, 0), (0.20, -9), (0.25, -9), (off + 0.08, 6), (0.55, 3), (down, 0), (down + 0.11, -9),
                          (down + 0.32, 4), (down + 0.55, 0))
    turn["head"] = keyed((0, 0), (0.20, -8), (0.25, -8), (off + 0.08, 8), (0.55, -6), (down, 2), (down + 0.12, 7),
                         (down + 0.34, -4), (down + 0.6, 0))
    move["head"] = (still, keyed((0, 0), (0.20, -26), (0.25, -26), (off + 0.06, 20), (0.46, -14), (0.7, -14), (down, 6),
                                 (down + 0.12, -36), (down + 0.34, 14), (down + 0.52, -2), (FLIP - 0.1, 0)))
    # its legs drawn up as it goes round
    tuck = keyed((0, 0), (off + 0.04, 0), (0.48, 1), (0.66, 1), (down - 0.04, 0), (FLIP, 0))
    step(take, "_R", -46 * tuck, 190 * tuck, -22 * tuck)
    step(take, "_L", -40 * tuck, 178 * tuck, -22 * tuck)
    # its arms: back, up, in, out as it lands, and both up
    keys = [(0, HIP), (0.19, BACK), (0.24, BACK), (off + 0.09, UP), (0.50, TUCK), (0.64, TUCK), (down - 0.04, WIDE),
            (down + 0.11, WIDE), (down + 0.30, UP), (FLIP - 0.36, UP), (FLIP, HIP)]
    for arm in ("", "_L"):
        swing_arm(take, keys, arm, 0.02 if arm else 0, soft=0.02)
    move["jaw"] = (still, keyed((0, 0), (0.20, 5), (0.25, 5), (off + 0.07, -36), (0.7, -26), (down, -24), (down + 0.11, 4),
                                (down + 0.30, -44), (FLIP - 0.4, -34), (FLIP - 0.08, 0)))
    move["brow"] = (still, keyed((0, 0), (0.20, -10), (0.25, -10), (off + 0.07, 18), (0.7, 10), (down + 0.11, -10),
                                 (down + 0.32, 19), (FLIP - 0.4, 13), (FLIP - 0.05, 0)))
    wide = keyed((0, 0), (0.20, -0.13), (0.25, -0.13), (off + 0.06, 0.16), (0.7, 0.08), (down + 0.11, -0.15), (down + 0.30, 0.16),
                 (FLIP - 0.4, 0.08), (FLIP - 0.05, 0))
    scale["pop_L"] = scale["pop_R"] = (1 + 0.8 * wide, 1 + wide)
    # its ears thrown out by the turn, and trailing after it
    ears_up(take, keyed((0, 0), (off + 0.02, 0), (off + 0.16, 0.95), (down - 0.12, 0.8), (down + 0.14, 0.2), (down + 0.5, 0.12),
                        (FLIP, 0)))
    trail = take.slope(round_) / 700
    for s in ("_L", "_R"):
        for part, by in (("", 3), ("2", 4), ("3", 14), ("4", 12)):
            turn["ear" + s + part] = turn["ear" + s + part] - by * trail
    hang(take, 0.35)
    for arm in ("", "_L"):
        pin_fist(take, setup, rest, arm, keyed((0, 1), (0.08, 0), (FLIP - 0.12, 0), (FLIP, 1)))
    take.work_out().settle(0.3)
    take.turn["root"], take.move["root"] = round_, whole
    spinning(take, (0, 0), (0.2, 0), (FLIP - 0.2, -1080), (FLIP, -1080))
    return {"bones": take.spine(), "slots": {**raising(off + 0.04, FLIP - 0.19), **raising(off + 0.06, FLIP - 0.17, "_L"),
                                             **shade(take, high)}}


def wow(bones, setup, rest):
    take = Take(bones, WOW, loop=False)
    take.rough = ROUGH
    t = take.t
    turn, move, scale = take.turn, take.move, take.scale
    still = 0 * t
    out, back = 0.17, 1.42                               # its eyes jump out, and are back in

    def keyed(*keys, soft=0.016):
        return ease_curve(t, keys, soft)

    shake = keyed((0, 0), (out + 0.08, 0), (out + 0.2, 1), (back - 0.2, 0.7), (back, 0), (WOW, 0))
    tremble = shake * np.sin(2 * math.pi * 13 * t)
    # it shrinks, and is blown up off its feet
    u = np.clip((t - out - 0.02) / 0.26, 0, 1)
    move["root"] = (still, smoothed(85 * 4 * u * (1 - u), 0.008))
    y = keyed((0, 0), (0.13, -92), (out, -92), (out + 0.08, 44), (out + 0.28, 6), (out + 0.36, -34), (0.72, 8), (back - 0.1, 14),
              (back + 0.03, -58), (back + 0.2, 12), (back + 0.36, -4), (WOW - 0.15, 0))
    crouch(take, keyed((0, 0), (0.13, -20), (out + 0.10, 24), (0.7, 14), (back - 0.08, 20), (back + 0.05, -30), (back + 0.3, 5),
                       (WOW - 0.2, 0)) + 3 * tremble, y)
    tall = keyed((0, 0), (0.13, -0.09), (out, -0.09), (out + 0.08, 0.13), (out + 0.3, 0.05), (0.8, 0.055), (back - 0.08, 0.07),
                 (back + 0.04, -0.08), (back + 0.22, 0.025), (WOW - 0.2, 0))
    scale["hips"] = (1 - 0.8 * tall, 1 + tall)
    turn["hips"] = keyed((0, 0), (0.13, 4), (out + 0.1, -5), (back - 0.1, -5), (back + 0.05, 5), (back + 0.35, 0), (WOW, 0))
    turn["chest"] = keyed((0, 0), (0.13, 7), (out, 7), (out + 0.10, -9), (0.7, -6), (back - 0.08, -9), (back + 0.05, 9),
                          (back + 0.25, -2), (WOW - 0.2, 0)) + 0.7 * tremble
    dizzy = keyed((0, 0), (back + 0.02, 0), (back + 0.08, 1), (WOW - 0.4, 0.5), (WOW - 0.05, 0), (WOW, 0))
    turn["head"] = (keyed((0, 0), (0.13, 8), (out, 8), (out + 0.09, -9), (0.7, -5), (back - 0.08, -8), (back + 0.04, 13),
                          (back + 0.2, 2), (WOW - 0.2, 0)) - 0.9 * tremble
                    - 9 * dizzy * np.sin(2 * math.pi * 3.1 * (t - back - 0.08)) * (t > back + 0.08))
    move["head"] = (keyed((0, 0), (0.13, -14), (out + 0.09, 18), (back - 0.08, 20), (back + 0.04, -30), (back + 0.3, 0), (WOW, 0)),
                    keyed((0, 0), (0.13, -30), (out, -30), (out + 0.08, 34), (out + 0.3, 8), (back - 0.08, 12), (back + 0.04, -8),
                          (back + 0.2, 6), (WOW - 0.2, 0)))
    # the jaw drops to its chest, and snaps back
    drop = keyed((0, 0), (0.13, -0.07), (out, -0.07), (out + 0.13, 1.12), (out + 0.24, 0.88), (out + 0.36, 1.0), (back - 0.12, 0.95),
                 (back - 0.01, -0.04), (back + 0.1, 0.2), (back + 0.4, 0.08), (WOW - 0.15, 0)) + 0.012 * tremble
    move["jaw"] = (still, -140 * drop)
    scale["jaw"] = (1 + 0.05 * np.maximum(drop, 0), 1 + 0.85 * np.maximum(drop, 0))
    long = keyed((0, 0), (out + 0.05, 0), (out + 0.22, 1), (back - 0.15, 0.9), (back, 0), (WOW, 0))
    move["tongue_tip"] = (10 * long, -34 * long)
    turn["tongue"] = 9 * shake * np.sin(2 * math.pi * 3.2 * t)
    turn["tongue_tip"] = 14 * shake * np.sin(2 * math.pi * 3.2 * t - 0.9)
    move["brow"] = (still, keyed((0, 0), (0.13, -14), (out, -14), (out + 0.08, 30), (0.6, 22), (back - 0.08, 24), (back + 0.03, -12),
                                 (back + 0.25, 10), (WOW - 0.1, 0)))
    # its ears stand on end
    ears_up(take, keyed((0, 0), (0.13, -0.2), (out, -0.2), (out + 0.10, 1.15), (out + 0.24, 0.9), (0.7, 0.95), (back - 0.1, 0.85),
                        (back + 0.12, 0.3), (back + 0.4, 0.2), (WOW - 0.1, 0)), tremble)
    # its arms fly up and shake
    keys = [(0, HIP), (0.13, HIP), (out + 0.12, (72, 146, -56, 44, 60)), (0.6, UP), (back - 0.06, UP), (back + 0.12, WIDE), (WOW - 0.18, HIP),
            (WOW, HIP)]
    for arm in ("", "_L"):
        swing_arm(take, keys, arm, 0.015 if arm else 0, soft=0.016)
        turn["forearm" + arm] = turn["forearm" + arm] + (-1 if arm else 1) * 3.5 * tremble
    slots = pop_out(take, out, back, {"_R": ((455, -62), 0.0, 0.62, 0.34, -30), "_L": ((395, 118), 0.022, 0.56, 0.12, 24)},
                    tremble)
    hang(take, 0.35)
    for arm in ("", "_L"):
        pin_fist(take, setup, rest, arm, keyed((0, 1), (0.14, 1), (out + 0.04, 0), (WOW - 0.24, 0), (WOW - 0.1, 1), (WOW, 1)))
    take.work_out()
    take.settle(0.2)
    spinning(take, (0, 0), (0.1, 0), (0.5, -520), (back, -1500), (WOW, -1800), soft=0.05)
    slots.update({**raising(out + 0.045, WOW - 0.33), **raising(out + 0.06, WOW - 0.31, "_L"), **shade(take, take.move["root"][1])})
    return {"bones": take.spine(), "slots": slots}


CHEERS = (groove, rave, yes, flip, wow)


def animations(bones, setup, rest):
    """All of them, for the skeleton's JSON. bones: its bones there; setup: where each is in the setup pose (x, y,
    turn); rest: the throwing arm's turns in it."""
    made = {f.__name__: f(bones, setup, rest) for f in (idle, throw, glow, jump, land, bite, *CHEERS)}
    made["armUp"], made["armsUp"] = {"slots": raising(0)}, {"slots": {**raising(0), **raising(0, arm="_L")}}
    for name in [name for name in made if "bones" in made[name] and name != "idle"]:
        for bone, lines in made[name]["bones"].items():
            for kind in lines:
                made["idle"]["bones"].setdefault(bone, {}).setdefault(kind, [{"time": 0}])
    # as drawn, but as its moves have it
    seen = {slot: slot for slot in ("tongue", "eye_L", "eye_R", "arm", "arm_L")}
    seen.update({slot + s: None for slot in ("raised", "fist") for s in ("", "_L")})
    seen.update({slot + s: None for slot in ("stalk", "ball", "rim") for s in ("_L", "_R")})
    made["idle"]["slots"] = {slot: {"attachment": [{"time": 0, "name": name}]} for slot, name in seen.items()}
    made["idle"]["slots"]["floor"] = {"alpha": [{"time": 0, "value": 1}]}
    return made
