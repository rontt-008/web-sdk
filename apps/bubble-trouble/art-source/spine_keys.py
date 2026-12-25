"""What fs-spine.py and wild-spine.py turn the user's .blend cards into Spine 4.2 keys and pictures with: 2 x 3 matrices (a b x / c d y,
px, y up) and a bone's pose from one, timelines thinned to the keys a straight line can't do without, pictures averaged down, webp,
and the draw order's smallest change."""
import math

import numpy as np
import OpenImageIO as oiio


# ---------------------------------------------------------------- matrices
def times_(a, b):
    """a after b (frames, 2, 3)"""
    out = np.empty(np.broadcast(a, b).shape)
    out[..., :2] = a[..., :2] @ b[..., :2]
    out[..., 2] = (a[..., :2] @ b[..., 2:])[..., 0] + a[..., 2]
    return out


def undone(a):
    back = np.linalg.inv(a[..., :2])
    return np.concatenate([back, -(back @ a[..., 2:])], -1)


def pose_of(a):
    """(x, y, turn, wide, tall, skew) a frame, as Spine has them: degrees anticlockwise"""
    turn = np.unwrap(np.arctan2(a[:, 1, 0], a[:, 0, 0]))
    turn -= 2 * math.pi * np.round(turn[np.argmin(np.abs(turn))] / 2 / math.pi)
    wide = np.hypot(a[:, 0, 0], a[:, 1, 0])
    up = np.arctan2(a[:, 1, 1], a[:, 0, 1])
    skew = np.angle(np.exp(1j * (up - turn - math.pi / 2)))
    over = np.abs(skew) > math.pi / 2                                       # (turned over: its height below 0)
    tall = np.hypot(a[:, 0, 1], a[:, 1, 1]) * np.where(over, -1, 1)
    skew = np.angle(np.exp(1j * (skew + np.where(over, math.pi, 0))))
    return np.column_stack([a[:, 0, 2], a[:, 1, 2], np.degrees(turn), wide, tall, np.degrees(skew)])


# ---------------------------------------------------------------- keys
def keep(times, values, tolerance):
    """The fewest of the frames such that straight lines between them stay within tolerance of all the others"""
    kept, stack = {0, len(times) - 1}, [(0, len(times) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        along = ((times[a + 1 : b] - times[a]) / (times[b] - times[a]))[:, None]
        off = np.abs(values[a + 1 : b] - (values[a] + (values[b] - values[a]) * along)).max(1)
        if off.max() > tolerance:
            middle = a + 1 + int(np.argmax(off))
            kept.add(middle)
            stack += [(a, middle), (middle, b)]
    return sorted(kept)


def at(time, **more):
    return ({"time": round(float(time), 4)} if time > 0 else {}) | more


def timeline(times, values, tolerance, names, digits=3):
    rows = keep(times, values, tolerance)
    if len(rows) == 2 and np.abs(values[0] - values[-1]).max() <= tolerance:
        rows = rows[:1]
    return [at(times[i], **{name: round(float(v), digits) or 0 for name, v in zip(names, values[i])}) for i in rows]


def pose_timelines(times, poses, reach, tolerance):
    """A bone's keys from its pose a frame, off its place at rest; reach: how far from it the furthest thing on it is"""
    out, angle = {}, math.degrees(tolerance / reach)
    if np.abs(poses[:, 2]).max() > angle / 2:
        out["rotate"] = timeline(times, poses[:, 2:3], angle, ["value"])
    if np.abs(poses[:, :2]).max() > tolerance / 2:
        out["translate"] = timeline(times, poses[:, :2], tolerance, ["x", "y"], 2)
    if np.abs(poses[:, 3:5] - 1).max() > tolerance / reach / 2:
        out["scale"] = timeline(times, poses[:, 3:5], tolerance / reach, ["x", "y"], 4)
    if np.abs(poses[:, 5]).max() > angle / 2:
        out["shear"] = timeline(times, np.column_stack([0 * poses[:, 5], poses[:, 5]]), angle, ["x", "y"])
    return out


def shown(times, names):
    """An attachment timeline: the picture shown at each frame (None: none), where it changes"""
    return [at(times[i], name=n) for i, n in enumerate(names) if i == 0 and n or i and n != names[i - 1]]


def held(values, seen):
    """What can't be seen stays as it was last, or will be first: no keys for it"""
    on = np.nonzero(seen)[0]
    if not len(on):
        return values
    before = np.searchsorted(on, np.arange(len(values)), "right") - 1
    return values[np.where(before < 0, on[0], on[np.maximum(before, 0)])]


def longest_rising(values):
    """Which of them (indices) make the longest rising row"""
    best, tails, links = [], [], [-1] * len(values)
    for i, v in enumerate(values):
        lo, hi = 0, len(tails)
        while lo < hi:
            mid = (lo + hi) // 2
            if values[tails[mid]] < v:
                lo = mid + 1
            else:
                hi = mid
        links[i] = tails[lo - 1] if lo else -1
        tails[lo : lo + 1] = [i]
    i = tails[-1] if tails else -1
    while i >= 0:
        best.append(i)
        i = links[i]
    return best[::-1]


# ---------------------------------------------------------------- pictures
def pixels_of(image):
    """A picture (float RGBA, straight, row 0 = top)"""
    width, height = image.size
    pixels = np.empty(width * height * 4, np.float32)
    image.pixels.foreach_get(pixels)
    return pixels.reshape(height, width, 4)[::-1].copy()


def smaller(pixels, times):
    """A picture averaged down (its edges with their own opacity)"""
    height, width = pixels.shape[:2]
    pre = np.zeros((math.ceil(height / times) * times, math.ceil(width / times) * times, 4))
    pre[:height, :width] = pixels
    pre[..., :3] *= pre[..., 3:]
    pre = pre.reshape(pre.shape[0] // times, times, pre.shape[1] // times, times, 4).mean((1, 3))
    return np.dstack([pre[..., :3] / np.maximum(pre[..., 3:], 1e-6), pre[..., 3]])


def write_webp(path, pixels, quality=95):
    height, width = pixels.shape[:2]
    spec = oiio.ImageSpec(width, height, 4, oiio.UINT8)
    spec.attribute("oiio:UnassociatedAlpha", 1)
    spec.attribute("compression", "webp:%d" % quality)
    out = oiio.ImageOutput.create(path)
    assert out.open(path, spec), out.geterror()
    out.write_image(np.ascontiguousarray(pixels))
    out.close()
