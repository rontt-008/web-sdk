"""The start screen's cards (LoadingScreen, InfoCard): the user's sandstone slab with a starfish, corals and seaweed on it (the user,
2026-12-25: "this is the card for the beginning to advertise the slot").

  info-card-source.png (this folder: the chat copy, 1024 x 1536, clear outside)  ->  static/assets/info-card.webp,
  WIDTH px wide (its size on a 1440p screen, side by side; more than a phone needs)

The chat copy is a hair see-through all over (its solid parts 250 to 254 of 255) and has faint coloured specks round it: its alpha is
stretched so solid is solid and the specks are gone, and it is cropped to what is left.

Run from apps/bubble-trouble (a second), then copy what it prints to INFO_CARD_ART (InfoCard.svelte):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/info-card.py
"""
import os

import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "static", "assets", "info-card.webp")
WIDTH = 640
CLEAR, SOLID = 40, 248                  # alpha at or under and at or over these is 0 and 255
PANEL = (64, 112, 954, 1470)            # the slab's flat face in the source's px: left, top, right, bottom

config = oiio.ImageSpec()
config.attribute("oiio:UnassociatedAlpha", 1)
source = np.asarray(oiio.ImageInput.open(os.path.join(HERE, "info-card-source.png"), config).read_image(oiio.UINT8)).astype(np.float32)
alpha = np.clip((source[..., 3:] - CLEAR) / (SOLID - CLEAR), 0, 1)

# (its box: rows and columns with more than a speck or two in them)
rows, cols = (np.nonzero((alpha[..., 0] > 0.5).sum(axis) > 12)[0] for axis in (1, 0))
y0, y1, x0, x1 = max(0, rows[0] - 2), min(len(alpha), rows[-1] + 3), max(0, cols[0] - 2), min(alpha.shape[1], cols[-1] + 3)
card = np.concatenate([source[..., :3] / 255 * alpha, alpha], 2)[y0:y1, x0:x1]
height, width = card.shape[:2]

size = (WIDTH, round(height * WIDTH / width))
card = oiio.ImageBufAlgo.resize(oiio.ImageBuf(np.ascontiguousarray(card)), roi=oiio.ROI(0, size[0], 0, size[1], 0, 1, 0, 4)).get_pixels(oiio.FLOAT)
alpha = np.clip(card[..., 3:], 0, 1)
card = np.concatenate([np.clip(card[..., :3] / np.maximum(alpha, 1e-4), 0, 1), alpha], 2)
spec = oiio.ImageSpec(size[0], size[1], 4, oiio.UINT8)
spec.attribute("compression", "webp:92")
spec.attribute("oiio:UnassociatedAlpha", 1)
out = oiio.ImageOutput.create(OUT)
assert out.open(OUT, spec) and out.write_image(np.ascontiguousarray(np.round(card * 255), np.uint8)) and out.close(), oiio.geterror()
print("WROTE info-card.webp", *size, os.path.getsize(OUT) // 1024, "kB")
left, top, right, bottom = PANEL
print("aspect: %.4f, panel: { x: %.4f, y: %.4f, width: %.4f, height: %.4f }" % (
    height / width, (left - x0) / width, (top - y0) / height, (right - left) / width, (bottom - top) / height))
