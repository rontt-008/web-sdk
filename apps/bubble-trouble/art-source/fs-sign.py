"""The free spins count's sign (FreeSpinCounter): the user's driftwood board with brass nails (2026-12-25: "heres the spin counter for
the bonus").

  fs-sign-source.png (this folder: the chat copy, 1024 x 512, clear outside)  ->  static/assets/fs-sign.webp, at its own size (twice
  as wide as the game draws it at the most, for sharp screens)

The chat copy is a hair see-through all over (its solid parts 250 to 253 of 255): its alpha is stretched so solid is solid, and it is
cropped to what is left.

Run from apps/bubble-trouble (a second), then copy what it prints to FS_SIGN (constants.ts):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/fs-sign.py
"""
import os

import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "static", "assets", "fs-sign.webp")
CLEAR, SOLID = 24, 248                  # alpha at or under and at or over these is 0 and 255
PLANK = (112, 84, 912, 428)             # the room for the text, between the nails and inside the rim, in the source's px: left, top, right, bottom

config = oiio.ImageSpec()
config.attribute("oiio:UnassociatedAlpha", 1)
source = np.asarray(oiio.ImageInput.open(os.path.join(HERE, "fs-sign-source.png"), config).read_image(oiio.UINT8)).copy()
alpha = np.clip((source[..., 3].astype(np.float32) - CLEAR) / (SOLID - CLEAR), 0, 1)
source[..., 3] = np.round(alpha * 255)

# (its box: rows and columns with more than a speck or two in them)
rows, cols = (np.nonzero((alpha > 0.5).sum(axis) > 12)[0] for axis in (1, 0))
y0, y1, x0, x1 = max(0, rows[0] - 2), min(len(alpha), rows[-1] + 3), max(0, cols[0] - 2), min(alpha.shape[1], cols[-1] + 3)
sign = np.ascontiguousarray(source[y0:y1, x0:x1])
height, width = sign.shape[:2]

spec = oiio.ImageSpec(width, height, 4, oiio.UINT8)
spec.attribute("compression", "webp:92")
spec.attribute("oiio:UnassociatedAlpha", 1)
out = oiio.ImageOutput.create(OUT)
assert out.open(OUT, spec) and out.write_image(sign) and out.close(), oiio.geterror()
print("WROTE fs-sign.webp", os.path.getsize(OUT) // 1024, "kB")
left, top, right, bottom = PLANK
print("width: %d, height: %d, plank: { x: %g, y: %g, width: %d, height: %d }" % (
    width, height, (left + right - x0 - x1) / 2, (top + bottom - y0 - y1) / 2, right - left, bottom - top))
