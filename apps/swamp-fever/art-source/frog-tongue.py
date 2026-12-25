"""The frogs' tongue (FrogWildTongue, FrogTongue): the user's (2026-12-23: "use this as the frogs tongue"), a long even strip with a round tip
at its right end.

  frog-tongue-source.png (this folder: the chat copy, 512 x 48, real alpha)  ->  static/assets/frog-tongue.webp (the WILD's)
                                                                                static/assets/mascot-tongue.webp (the one by
                                                                                the board)

The game stretches it to wherever the fly is: only its strip, never its ends. So of the strip, the same all along, a root and
MIDDLE px are kept. Its other end is cut off square in the picture, which looked like a plank stuck on his mouth. Both frogs
have a tongue drawn in their mouths, and theirs grow out of that one instead. The picture is smaller than the game draws it,
so it is made bigger first with its edges kept sharp (enlarge.py), TIMES its size.

The WILD's (the user, 2026-12-24: "can u make the tongue blend in the mouth better"): over ROOT px it turns from the drawn
one's colour (WILD_DRAWN) into its own, and its outline (LINE) and its light (LIGHT) start as points and get thicker, each from
one share of the ROOT to another. Its first FADE px come up from nothing, on the drawn one. The game gives it its shape there
(FrogWildTongue), which only makes the plain pink between its light and its lower outline wider.

The mascot's, as in the user's own preview (blender stuff/folders/frog_tongue/preview/frog_tongue_with_test_tongue.gif): over
GROWN px it gets FLARE times as thick, loses its light and its outline, and turns into the drawn one's colour (DRAWN, between
the two in their README.md), and its end, CAP px of it, is round.

Run from apps/swamp-fever (a second), then copy what it prints to FROG_WILD.tongue and FROG_STEAL.tongue (constants.ts):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/frog-tongue.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from enlarge import enlarge, load, resize, save  # noqa: E402

TIMES = 2
STRIP, TIP = 20, 422        # in the source's px: where its even strip and its tip start
ROOT, MIDDLE = 56, 8
WILD_DRAWN, LINE, LIGHT, FADE = (248, 113, 131), (0.12, 0.45), (0.42, 1), 4
GROWN, FLARE, CAP, DRAWN = 64, 1.1, 40, (238, 102, 120)
SOFT = 5                    # px (of the picture) its edge there is soft


def ease(share):
    share = np.clip(share, 0, 1)
    return share * share * (3 - 2 * share)


source = load(os.path.join(HERE, "frog-tongue-source.png"))
height, width, _ = source.shape
even = np.median(source[:, STRIP:TIP], axis=1)
assert np.abs(source[:, STRIP:TIP] - even[:, None]).max() < 0.06, "the strip isn't even"

pixels = resize(enlarge(source), width * TIMES, height * TIMES)
tip = pixels[:, TIP * TIMES :]
# (the middle one of each row's colours along it)
row = np.median(pixels[:, STRIP * TIMES : TIP * TIMES], axis=1)[:, None]
strip = row.repeat((ROOT + MIDDLE) * TIMES, axis=1)
along = (np.arange(strip.shape[1]) + 0.5) / (ROOT * TIMES)
down = np.arange(height * TIMES)[:, None] + 0.5


def grows(between):
    return ease((along - between[0]) / (between[1] - between[0]))


# its edges, how thick its outline is above and below, and where its light starts and ends (from its plain pink up), all in px
# down it
first, last = np.nonzero(row[:, 0, 3] > 0.5)[0][[0, -1]]
top, bottom = first + 1 - row[first, 0, 3], last + row[last, 0, 3]
pink = row[round((top + bottom) / 2) + 4, 0]
green = row[:, 0, 1]
lit = np.nonzero(green > (pink[1] + green.max()) / 2)[0]
dark = np.nonzero(green[lit[-1]:] < pink[1] / 2)[0][0] + lit[-1]
light, outline = row[(lit[0] + lit[-1]) // 2, 0], row[first + 4, 0]

wild = np.array([*WILD_DRAWN, 255]) / 255
wild = (wild + (pink - wild) * grows((0.3, 1))[:, None])[None].repeat(height * TIMES, axis=0)
for colour, edge in (
    (light, (lit[0] + (lit[-1] + 1 - lit[0]) * grows(LIGHT) ** 0.6 - down + 0.5) * (grows(LIGHT) > 0)),
    (outline, top + (lit[0] - top) * grows(LINE) - down + 0.5),
    (outline, down - bottom + (bottom - dark) * grows(LINE) + 0.5),
):
    wild += (colour - wild) * np.clip(edge, 0, 1)[..., None]
wild *= (np.clip(down - top + 0.5, 0, 1) * np.clip(bottom - down + 0.5, 0, 1))[..., None]
# (as the picture has it where the root ends)
strip = (wild + (strip - wild) * grows((0.9, 1))[None, :, None]) * ease(along * ROOT / FADE)[None, :, None]
ASSETS = os.path.join(os.path.dirname(HERE), "static", "assets")
save(np.concatenate([strip, tip], axis=1), os.path.join(ASSETS, "frog-tongue.webp"))

# how thick the strip is, and where the tip is thickest
rows = np.nonzero(row[:, 0, 3] > 0.5)[0]
thick = (tip[..., 3] > 0.5).sum(axis=0)
past = tip.shape[1] - round(np.nonzero(thick == thick.max())[0].mean())

# the mascot's root
middle = (rows.min() + rows.max() + 1) / 2
along = (np.arange((GROWN + MIDDLE) * TIMES) + 0.5) / (GROWN * TIMES)
flare = 1 + (FLARE - 1) * (1 - ease(along))
down = (np.arange(height * TIMES)[:, None] + 0.5 - middle) / flare + middle - 0.5
grown = np.stack([np.stack([np.interp(down[:, x], np.arange(height * TIMES), row[:, 0, c]) for x in range(len(along))], 1)
                  for c in range(4)], 2)
drawn = np.array(DRAWN) / 255
grown[..., :3] = drawn * grown[..., 3:] + (grown[..., :3] - drawn * grown[..., 3:]) * ease((along - 0.3) / 0.7)[None, :, None]
# (how far inside its round end each px is)
x, y = np.arange(len(along)) + 0.5, np.arange(height * TIMES)[:, None] + 0.5 - middle
long, half = CAP * TIMES, len(rows) / 2 * FLARE
off = np.hypot(np.maximum(long - x, 0) / long, y / half)
inside = (1 - off) * half
grown *= np.where(x < long, ease(inside / SOFT + 0.5), 1)[..., None]
save(np.concatenate([grown.astype(tip.dtype), tip], axis=1), os.path.join(ASSETS, "mascot-tongue.webp"))
print(
    "root: %d (the mascot's: %d), tip: %d, past: %d (from the tip's thickest to its end), thick: %d, middle: %.1f / %d; the WILD's "
    "plain pink from %d to %d"
    % (ROOT * TIMES, GROWN * TIMES, tip.shape[1], past, len(rows), middle, height * TIMES, lit[-1] + 2, dark - 4)
)
