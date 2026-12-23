"""LSD Bunny's room (background.png, the user's picture) cut into the layers its animation moves (BackgroundFx).
Writes static/assets/background/*: the still picture with the lamp taken out (plate.webp), and:

- the window: what shows of its sky, filled out past its edges so it can drift sideways (sky.webp), its mountains
  as they are (mountains.webp), the pane they show through (pane-mask.png, white, its alpha the pane), a warm glow
  rising from the horizon to brighten the pane by (horizon.webp), and the window's frame and sill where the sunset
  lights them (window-light.webp, added on when it brightens);
- the lamp, cord to bulb (lamp.webp), to swing from above the picture's top; the wall behind it painted in;
- a soft round glow (glow.webp, white) for the lamp's light, and a puff of smoke (smoke.webp, white) for the bong.

Places are in the picture's px (1670 x 941, y down). It prints the placements BackgroundFx needs (constants BG_FX).
Run with any Python with numpy and Pillow (e.g. math-sdk's env): python background-layers.py
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "background.png")
OUT_DIR = os.path.join(HERE, "..", "static", "assets", "background")

# the window's pane: just inside its frame's ink; its sky ends at the mountains' ridge (the first px below RIDGE_FROM
# darker than RIDGE, its dark purple line)
PANE = [(1493, 166), (1615, 120), (1615, 414), (1493, 414)]
RIDGE_FROM = 255
RIDGE = 0.2
INK = 0.09              # darker than this (luminance) is ink (the sky's darkest clouds are ~0.1-0.14)
SKY_PAD = 18            # px the sky is filled out past the pane on each side (it drifts less than this)
# where the window's frame and sill are (the sunset lights them)
WINDOW_AREA = (1395, 40, 1662, 452)
# the lamp: its cord, socket and bulb (rect, rounded rect, ellipse), inked edges and all
CORD = (394, 0, 411, 46)
SOCKET = (380, 42, 428, 84)
BULB = (402.5, 119, 38.5, 43)    # centre x, y, radius x, y


def lum(rgb):
    return rgb @ np.array([0.3, 0.59, 0.11])


def save(rgba, name, lossless=False):
    img = Image.fromarray((np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA" if rgba.shape[2] == 4 else "RGB")
    path = os.path.join(OUT_DIR, name)
    if name.endswith(".png"):
        img.save(path, optimize=True)
    else:
        img.save(path, quality=92, alpha_quality=100, method=6, lossless=lossless, exact=True)
    return img.size


def polygon_mask(points, size, w, h):
    img = Image.new("L", size, 0)
    ImageDraw.Draw(img).polygon(points, fill=255)
    return np.asarray(img, float)[:h, :w] / 255 > 0.5


def fill(rgb, known, iterations=1500):
    """rgb with the px not known painted in from the known ones round them (each the average of its neighbours,
    over and over: smooth, like the wall's own blur)."""
    out = rgb.copy()
    out[~known] = rgb[known].mean(axis=0)
    for _ in range(iterations):
        avg = sum(np.roll(np.roll(out, dy, 0), dx, 1) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))) / 4
        out[~known] = avg[~known]
    return out


def blur(a, r):
    """a softened over ~r px (three box blurs), its edges carried on past the picture's."""
    for axis in (0, 1):
        for _ in range(3):
            pad = [(0, 0), (0, 0)]
            pad[axis] = (r + 1, r)
            c = np.cumsum(np.pad(a, pad, mode="edge"), axis=axis)
            hi = np.take(c, np.arange(2 * r + 1, c.shape[axis]), axis=axis)
            lo = np.take(c, np.arange(0, c.shape[axis] - 2 * r - 1), axis=axis)
            a = (hi - lo) / (2 * r + 1)
    return a


def soft_round(n, falloff, seed=None):
    """A white n x n picture, its alpha a soft round (gaussian, falloff of the radius), broken up by noise if seed."""
    yy, xx = np.mgrid[0:n, 0:n]
    r = np.hypot(xx + 0.5 - n / 2, yy + 0.5 - n / 2) / (n / 2)
    alpha = np.exp(-(r / falloff) ** 2) * np.clip((1 - r) * 6, 0, 1)
    if seed is not None:
        rng = np.random.default_rng(seed)
        noise = sum(blur(rng.random((n, n)), s) * w for s, w in ((3, 0.5), (8, 0.35), (16, 0.15)))
        noise = (noise - noise.min()) / (noise.max() - noise.min())
        alpha *= np.clip(0.25 + 1.1 * noise, 0, 1)
    return np.dstack([np.ones((n, n, 3)), alpha])


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rgb = np.asarray(Image.open(SOURCE).convert("RGB"), float) / 255
    H, W = rgb.shape[:2]
    ink = lum(rgb) < INK
    yy, xx = np.mgrid[0:H, 0:W]

    # --- the window
    pane = polygon_mask(PANE, (W, H), W, H)
    x0, y0 = min(p[0] for p in PANE), min(p[1] for p in PANE)
    x1, y1 = max(p[0] for p in PANE) + 1, max(p[1] for p in PANE) + 1
    ridge = np.full(W, y1)
    for x in range(x0, x1):
        below = np.nonzero(lum(rgb[RIDGE_FROM:y1, x]) < RIDGE)[0]
        if len(below):
            ridge[x] = RIDGE_FROM + below[0]
    ridge[x0:x1] = np.array([np.median(ridge[max(x0, x - 2):min(x1, x + 3)]) for x in range(x0, x1)])
    sky = pane & (yy < ridge[None, :]) & ~ink
    mountains = pane & ~sky
    # the sky, filled out past the pane (and under the mountains) from what shows of it
    sx0, sx1 = x0 - SKY_PAD, x1 + SKY_PAD
    crop = rgb[y0:y1, sx0:sx1]
    known = sky[y0:y1, sx0:sx1]
    sky_size = save(fill(crop, known), "sky.webp")
    m = mountains[y0:y1, x0:x1]
    save(np.dstack([rgb[y0:y1, x0:x1], m]), "mountains.webp", lossless=True)
    save(np.dstack([np.ones((y1 - y0, x1 - x0, 3)), pane[y0:y1, x0:x1]]), "pane-mask.png")
    # the horizon's glow: warm, strongest just over the ridge, fading up the sky and down the mountains
    ry = ridge[None, x0:x1]
    t = (yy[y0:y1, x0:x1] - (ry - 40)) / 90
    glow = np.exp(-t ** 2 * 2.2) * pane[y0:y1, x0:x1] * ~ink[y0:y1, x0:x1]
    warm = np.array([1.0, 0.62, 0.35])
    save(np.dstack([np.broadcast_to(warm, glow.shape + (3,)), glow]), "horizon.webp", lossless=True)
    # the frame and sill where the sunset lights them (orange-pink and bright), not the pane
    wx0, wy0, wx1, wy1 = WINDOW_AREA
    w = rgb[wy0:wy1, wx0:wx1]
    lit = np.clip((w[..., 0] - w[..., 2] - 0.08) * 3, 0, 1) * np.clip((w[..., 0] - 0.45) * 3, 0, 1)
    lit *= ~pane[wy0:wy1, wx0:wx1]
    save(np.dstack([w, lit]), "window-light.webp")

    # --- the lamp, and the wall behind it painted in
    img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    d.rectangle(CORD, fill=255)
    d.rounded_rectangle(SOCKET, radius=7, fill=255)
    bx, by, brx, bry = BULB
    d.ellipse((bx - brx, by - bry, bx + brx, by + bry), fill=255)
    lamp = np.asarray(img.filter(ImageFilter.GaussianBlur(0.7)), float) / 255
    lx0, ly0 = int(bx - brx) - 2, 0
    lx1, ly1 = int(bx + brx) + 3, int(by + bry) + 3
    save(np.dstack([rgb[ly0:ly1, lx0:lx1], lamp[ly0:ly1, lx0:lx1]]), "lamp.webp", lossless=True)
    hole = np.asarray(img.filter(ImageFilter.MaxFilter(9)), float) > 0
    px0, py0, px1, py1 = lx0 - 30, 0, lx1 + 30, ly1 + 30
    area = rgb[py0:py1, px0:px1]
    plate_area = fill(area, ~hole[py0:py1, px0:px1], 2500)
    # the wall's grain, from the bare wall right of the hole, on the paint (only its fine grain, not its lines)
    beside = rgb[py0:py1, px0 + 110:px1 + 110]
    grain = np.clip(beside - np.dstack([blur(beside[..., c], 3) for c in range(3)]), -0.04, 0.04)
    plate_area[hole[py0:py1, px0:px1]] += grain[hole[py0:py1, px0:px1]]
    plate = rgb.copy()
    plate[py0:py1, px0:px1] = plate_area
    # the ceiling's edge, a dark line behind the bulb, drawn on across the hole from where it goes in to where it
    # comes out (its darkest px in the column just outside the hole on each side, as thick and dark as it is there)
    cols = np.nonzero(hole.any(axis=0))[0]
    ends, widths, colours = [], [], []
    for x in (cols.min() - 3, cols.max() + 3):
        column = lum(rgb[40:130, x])
        y = 40 + int(column.argmin())
        dark = np.nonzero(column < column.min() + 0.06)[0] + 40
        dark = dark[np.abs(dark - y) <= 6]
        ends.append((x, dark.mean()))
        widths.append(len(dark))
        colours.append(rgb[dark, x].mean(axis=0))
    line = Image.new("L", (W, H), 0)
    ImageDraw.Draw(line).line(ends, fill=255, width=max(2, round(np.mean(widths))))
    a = (np.asarray(line.filter(ImageFilter.GaussianBlur(0.7)), float) / 255 * hole)[..., None]
    plate = plate * (1 - a) + np.mean(colours, axis=0) * a
    print("ceiling line behind the lamp from (%d, %.1f) to (%d, %.1f), %.0f px thick" % (
        ends[0] + ends[1] + (np.mean(widths),)))
    save(plate, "plate.webp")

    # --- the glow and the smoke
    save(soft_round(128, 0.55), "glow.webp", lossless=True)
    save(soft_round(128, 0.5, seed=3), "smoke.webp", lossless=True)

    print("sky: %d x %d, pane at (%d, %d) %d x %d, sky drawn from x %d" % (
        sky_size[0], sky_size[1], x0, y0, x1 - x0, y1 - y0, sx0))
    print("window light at (%d, %d); lamp at (%d, %d) %d x %d, bulb at (%.1f, %.1f)" % (
        wx0, wy0, lx0, ly0, lx1 - lx0, ly1 - ly0, bx, by))
    print("ridge from %d to %d" % (ridge[x0:x1].min(), ridge[x0:x1].max()))


if __name__ == "__main__":
    main()
