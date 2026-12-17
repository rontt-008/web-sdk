# The free spins counter's panel (FreeSpinCounter.svelte; the user, 2026-12-03: "add this, in the bonus
# this has the free spin counter"): their ice frame round a blue panel (fs-counter-source.png), cleared of
# near-transparent specks, cropped to it and made smaller (WIDTH px wide: the game draws it about 210 units
# wide, ~3x that on a big screen):
#
#   "<Blender>/5.3/python/bin/python.exe" -I art-source/fs-counter.py
#
# - static/assets/fs-counter.webp
#
# Prints the picture's size and where its blue inside is (fractions of the picture: filled out from its
# middle up to the navy line round it), for FreeSpinCounter's FS_COUNTER_INSIDE.

import os
from collections import deque

import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, 'fs-counter-source.png')
OUT = os.path.join(HERE, '..', 'static', 'assets', 'fs-counter.webp')
SPECK = 8
MARGIN = 2
WIDTH = 640
QUALITY = 92
# the navy line round the panel: dark and solid
DARK = 70


def read(path):
	config = oiio.ImageSpec()
	config.attribute('oiio:UnassociatedAlpha', 1)
	return oiio.ImageBuf(path, 0, 0, config).get_pixels(oiio.UINT8)


img = read(SOURCE)
assert img.ndim == 3 and img.shape[2] == 4, 'not RGBA'
img = img.copy()
img[img[..., 3] <= SPECK] = 0
ys, xs = np.nonzero(img[..., 3])
x0, y0 = max(0, xs.min() - MARGIN), max(0, ys.min() - MARGIN)
x1, y1 = min(img.shape[1], xs.max() + 1 + MARGIN), min(img.shape[0], ys.max() + 1 + MARGIN)
img = img[y0:y1, x0:x1]
h, w = img.shape[:2]

# the blue inside: from the middle over everything but the navy line
dark = (img[..., :3].max(axis=2) < DARK) & (img[..., 3] > 200)
seen = np.zeros((h, w), bool)
start = (h // 2, w // 2)
assert not dark[start], 'the middle is dark'
queue = deque([start])
seen[start] = True
while queue:
	y, x = queue.popleft()
	for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
		if 0 <= ny < h and 0 <= nx < w and not seen[ny, nx] and not dark[ny, nx]:
			seen[ny, nx] = True
			queue.append((ny, nx))
iy, ix = np.nonzero(seen)
assert ix.min() > 0 and iy.min() > 0 and ix.max() < w - 1 and iy.max() < h - 1, 'the fill got out'

# smaller (premultiplied, so the soft edge doesn't darken), back to straight alpha
height = round(h * WIDTH / w)
buf = oiio.ImageBuf(oiio.ImageSpec(w, h, 4, oiio.FLOAT))
buf.set_pixels(oiio.ROI(0, w, 0, h, 0, 1, 0, 4), img.astype(np.float32) / 255)
buf = oiio.ImageBufAlgo.premult(buf)
small = oiio.ImageBufAlgo.resize(buf, roi=oiio.ROI(0, WIDTH, 0, height, 0, 1, 0, 4))
px = small.get_pixels(oiio.FLOAT)
alpha = px[..., 3:4]
px[..., :3] = np.where(alpha > 0, px[..., :3] / np.maximum(alpha, 1e-6), 0)
px = np.clip(np.round(px * 255), 0, 255).astype(np.uint8)

spec = oiio.ImageSpec(WIDTH, height, 4, oiio.UINT8)
spec.attribute('oiio:UnassociatedAlpha', 1)
spec.attribute('compression', 'webp:%d' % QUALITY)
out = oiio.ImageOutput.create(OUT)
out.open(OUT, spec)
out.write_image(np.ascontiguousarray(px))
out.close()

print('source %dx%d cropped to %dx%d at %d,%d -> fs-counter.webp %dx%d, %d KB' % (
	read(SOURCE).shape[1], read(SOURCE).shape[0], w, h, x0, y0, WIDTH, height, os.path.getsize(OUT) // 1024))
print('picture aspect %.4f; inside: left %.4f top %.4f right %.4f bottom %.4f' % (
	w / h, ix.min() / w, iy.min() / h, (ix.max() + 1) / w, (iy.max() + 1) / h))
