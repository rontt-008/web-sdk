"""LSD Bunny's paper tabs, what the smoke tells of a bonus under its name (BonusTabs.svelte): each a tab of perforated paper,
as the blotter symbol's, with the wild reel's purple smoke (wildreel.png) printed on it, darker towards its foot, where its
words go. And the torn sign its "PRESS ANYWHERE TO START" stands on, in the colours of the wild's.

Writes static/assets/tabs/:
- tab1.webp ... tab4.webp: the tabs of a row, from its left (so no two beside each other have the same smoke), without a
  picture or words: the game puts those on (constants TABS).
- shadow.webp: a tab's soft shadow.
- sign.webp: the sign, its shadow on it.
Places and sizes are in the game's units of them (constants TABS: a tab's paper is WIDTH x HEIGHT); the pictures have SCALE
px to a unit, and round the paper PAD units for its outline (the shadow: SHADOW_PAD, 1 px to a unit; the sign: SIGN_PAD).

Run with math-sdk's env python (numpy, Pillow): python tabs-art.py
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "..", "static", "assets", "tabs")

SCALE = 2
WIDTH, HEIGHT = 228, 240
PAD = 6
INK = (38, 14, 52)

# the paper: its colours from the bottom left to the top right (the blotter symbol's), the bites along its edges, its outline
PAPER = ((255, 205, 130), (250, 176, 196), (205, 150, 235))
BITE, PITCH, OUTLINE = 7, 19, 4
# the picture printed on it: how far in from the paper's edge, its corners, its own outline; how it darkens (to DARK, by
# DEPTH of it) between these shares of its height
MARGIN, CORNER, INNER_OUTLINE = 15, 10, 3
DARK, DEPTH, FADE = (44, 14, 74), 0.72, (0.38, 0.68)
# the clean parts of the wild reel's smoke (px of wildreel.png), one for each tab; mirrored or not
SMOKE = [((108, 1560, 618, 2050), False), ((108, 1500, 618, 1990), False), ((108, 92, 618, 492), False), ((108, 1560, 618, 2050), True)]

SHADOW_PAD, SHADOW_BLUR = 30, 9

SIGN = (508, 43)
SIGN_PAD = 24
SIGN_COLOURS = ((74, 22, 122), (98, 32, 150), (120, 44, 172))
GOLD = (250, 186, 40)


def grain(width, height, seed, strength):
    """Crayon hatch: noise drawn out along a slant."""
    noise = np.random.default_rng(seed).normal(size=(height, width))
    drawn = sum(np.roll(np.roll(noise, i * 2, 1), -i, 0) for i in range(-9, 10))
    return drawn / drawn.std() * strength


def blend(width, height, colours, seed, strength):
    """Colours into one another from the bottom left to the top right, with crayon grain."""
    y, x = np.mgrid[0:height, 0:width]
    along = (x / width + (height - y) / height) / 2
    stops = np.linspace(0, 1, len(colours))
    rgb = np.stack([np.interp(along, stops, [c[i] for c in colours]) for i in range(3)], axis=-1)
    rgb = np.clip(rgb + grain(width, height, seed, strength)[..., None], 0, 255)
    return Image.fromarray(rgb.astype(np.uint8), "RGB").convert("RGBA")


def outlined(image, px, colour=INK):
    """It with an even outline of px round it (and 2 px more room than that)."""
    room = px + 2
    alpha = Image.new("L", (image.width + 2 * room, image.height + 2 * room))
    alpha.paste(image.getchannel("A"), (room, room))
    for _ in range(px):
        alpha = alpha.filter(ImageFilter.MaxFilter(3))
    out = Image.new("RGBA", alpha.size, colour + (0,))
    out.putalpha(alpha.filter(ImageFilter.GaussianBlur(1)))
    out.alpha_composite(image, (room, room))
    return out


def centred(image, size):
    out = Image.new("RGBA", size)
    out.alpha_composite(image, ((size[0] - image.width) // 2, (size[1] - image.height) // 2))
    return out


def shadow(alpha, pad, blur, strength):
    """The soft shadow of what has this alpha, with pad px of room round it."""
    grown = Image.new("L", (alpha.width + 2 * pad, alpha.height + 2 * pad))
    grown.paste(alpha, (pad, pad))
    out = Image.new("RGBA", grown.size, (40, 12, 60, 0))
    out.putalpha(grown.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: round(v * strength)))
    return out


def paper(seed):
    """The perforated paper: bites out of its edges, evenly from corner to corner."""
    width, height, fine = WIDTH * SCALE, HEIGHT * SCALE, 2
    mask = Image.new("L", (width * fine, height * fine), 255)
    draw = ImageDraw.Draw(mask)
    bite = BITE * SCALE
    for length, sides in ((width, ("top", "bottom")), (height, ("left", "right"))):
        count = round(length / (PITCH * SCALE))
        for i in range(count + 1):
            along = i * length / count
            for side in sides:
                x, y = {"top": (along, 0), "bottom": (along, height), "left": (0, along), "right": (width, along)}[side]
                draw.ellipse([(x - bite) * fine, (y - bite) * fine, (x + bite) * fine, (y + bite) * fine], fill=0)
    out = blend(width, height, PAPER, seed, 8)
    out.putalpha(mask.resize((width, height), Image.LANCZOS))
    return out


def printed(smoke, mirrored):
    """The picture on it: the wild reel's smoke, darker towards the words."""
    width, height = (WIDTH - 2 * MARGIN) * SCALE, (HEIGHT - 2 * MARGIN) * SCALE
    with Image.open(os.path.join(HERE, "wildreel.png")) as reel:
        part = reel.convert("RGBA").crop(smoke)
    fit = max(width / part.width, height / part.height)
    part = part.resize((round(part.width * fit) + 1, round(part.height * fit) + 1), Image.LANCZOS)
    left, top = (part.width - width) // 2, (part.height - height) // 2
    part = part.crop((left, top, left + width, top + height))
    if mirrored:
        part = part.transpose(Image.FLIP_LEFT_RIGHT)
    down = np.clip((np.linspace(0, 1, height) - FADE[0]) / (FADE[1] - FADE[0]), 0, 1)[:, None, None] * DEPTH
    rgb = np.asarray(part, dtype=np.float32)[..., :3] * 0.92
    out = Image.fromarray((rgb * (1 - down) + np.array(DARK) * down).astype(np.uint8), "RGB").convert("RGBA")
    corners = Image.new("L", (width * 2, height * 2))
    ImageDraw.Draw(corners).rounded_rectangle((0, 0, 2 * width - 1, 2 * height - 1), 2 * CORNER * SCALE, fill=255)
    out.putalpha(corners.resize((width, height), Image.LANCZOS))
    return out


def sign():
    """A strip torn all round, edged in gold and ink."""
    fine = 2 * SCALE
    width, height = SIGN[0] * fine, SIGN[1] * fine
    rng = np.random.default_rng(5)
    long_side = lambda: rng.uniform(0, 4) * fine
    # (its ends are torn deeper)
    end = lambda i: rng.uniform(3, 7) * fine * (1 if i % 2 else 0.25)
    points = [(width * i / 14, 2 * fine + long_side()) for i in range(15)]
    points += [(width - end(i), height * i / 4) for i in range(1, 4)]
    points += [(width - width * i / 14, height - 2 * fine - long_side()) for i in range(15)]
    points += [(end(i), height - height * i / 4) for i in range(1, 4)]
    mask = Image.new("L", (width, height))
    ImageDraw.Draw(mask).polygon(points, fill=255)
    size = (SIGN[0] * SCALE, SIGN[1] * SCALE)
    face = blend(*size, SIGN_COLOURS, 4, 6)
    face.putalpha(mask.resize(size, Image.LANCZOS))
    face = outlined(outlined(face, 6, GOLD), 5)
    full = (size[0] + 2 * SIGN_PAD * SCALE, size[1] + 2 * SIGN_PAD * SCALE)
    face = centred(face, full)
    out = Image.new("RGBA", full)
    out.alpha_composite(shadow(face.getchannel("A"), 0, 6 * SCALE, 0.45).transform(full, Image.AFFINE, (1, 0, -3 * SCALE, 0, 1, -6 * SCALE)))
    out.alpha_composite(face)
    return out


def save(image, name, quality=90):
    path = os.path.join(OUT_DIR, name + ".webp")
    image.save(path, quality=quality, method=6)
    print("%s %dx%d, %d KB" % (name, *image.size, os.path.getsize(path) // 1024))


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    full = ((WIDTH + 2 * PAD) * SCALE, (HEIGHT + 2 * PAD) * SCALE)
    for i, (smoke, mirrored) in enumerate(SMOKE):
        tab = centred(outlined(paper(i + 1), OUTLINE * SCALE), full)
        tab.alpha_composite(centred(outlined(printed(smoke, mirrored), INNER_OUTLINE * SCALE), full))
        save(tab, f"tab{i + 1}")
    save(shadow(tab.getchannel("A").resize((WIDTH + 2 * PAD, HEIGHT + 2 * PAD), Image.LANCZOS), SHADOW_PAD - PAD, SHADOW_BLUR, 1), "shadow", 80)
    save(sign(), "sign")


if __name__ == "__main__":
    main()
