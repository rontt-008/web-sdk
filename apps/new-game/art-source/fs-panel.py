# The free spins counter's panel (FreeSpinCounter.svelte): the sign from the top of the board's frame (the
# user, 2026-12-16, chose "its own stone panel" for the count when the sign got the multiplier), cut out of
# the frame and made taller so the count fits on two lines:
#
#   "<Blender>/5.3/python/bin/python.exe" -I art-source/fs-panel.py
#
# It reads static/assets/board-wood.webp (board-frame.py's, so the stone has the board's colour) and
# writes static/assets/fs-panel.webp. The sign is found by filling out from its stone rim over everything
# but the dark outlines (so not into the branches it sits on, nor into its slot), then its slot and the
# outlines round both are added. Its middle rows (BAND, where its sides run straight up and down) are
# stretched by EXTRA px. Prints the picture's size and the slot's box in it for FreeSpinCounter.svelte.

import os
from collections import deque

import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'static', 'assets')
SOURCE = os.path.join(ASSETS, 'board-wood.webp')

# the part of board-wood.webp with the sign (rows, columns); a point on its rim and one in its slot (y, x)
AREA = (slice(0, 230), slice(420, 1000))
RIM_POINT = (50, 300)
SLOT_POINT = (110, 300)
# the outlines are darker than this (brightness), the slot isn't; how thick they are (px)
OUTLINE = 0.05
OUTLINE_WIDTH = 8
# the rows stretched (in AREA), and by how much
BAND = (100, 120)
EXTRA = 80

LUM = np.array([0.2126, 0.7152, 0.0722])


def dilate(mask, steps):
	out = mask.copy()
	for _ in range(steps):
		grown = out.copy()
		grown[1:] |= out[:-1]
		grown[:-1] |= out[1:]
		grown[:, 1:] |= out[:, :-1]
		grown[:, :-1] |= out[:, 1:]
		out = grown
	return out


def flood(ok, start):
	h, w = ok.shape
	seen = np.zeros((h, w), bool)
	seen[start] = True
	queue = deque([start])
	while queue:
		y, x = queue.popleft()
		for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
			if 0 <= ny < h and 0 <= nx < w and ok[ny, nx] and not seen[ny, nx]:
				seen[ny, nx] = True
				queue.append((ny, nx))
	return seen


def fill_holes(mask):
	# everything not reachable from the edge outside the mask
	outside = np.zeros_like(mask)
	h, w = mask.shape
	queue = deque()
	for y in range(h):
		for x in (0, w - 1):
			if not mask[y, x] and not outside[y, x]:
				outside[y, x] = True
				queue.append((y, x))
	for x in range(w):
		for y in (0, h - 1):
			if not mask[y, x] and not outside[y, x]:
				outside[y, x] = True
				queue.append((y, x))
	while queue:
		y, x = queue.popleft()
		for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
			if 0 <= ny < h and 0 <= nx < w and not mask[ny, nx] and not outside[ny, nx]:
				outside[ny, nx] = True
				queue.append((ny, nx))
	return ~outside


def write(px, name):
	px = px.copy()
	px[..., :3] *= px[..., 3:4]  # premultiplied, as OIIO writes
	buf = oiio.ImageBuf(oiio.ImageSpec(px.shape[1], px.shape[0], 4, oiio.FLOAT))
	buf.set_pixels(oiio.ROI(), np.ascontiguousarray(px))
	buf.set_write_format(oiio.UINT8)
	buf.specmod().attribute('compression', 'webp:92')
	dst = os.path.join(ASSETS, name)
	if not buf.write(dst):
		raise RuntimeError(buf.geterror())
	print(f'{name}: {px.shape[1]} x {px.shape[0]} ({os.path.getsize(dst) // 1024} KB)')


buf = oiio.ImageBuf(SOURCE)
buf.specmod().attribute('oiio:UnassociatedAlpha', 1)
px = buf.get_pixels(oiio.FLOAT)[AREA].copy()
lum = px[..., :3] @ LUM
solid = px[..., 3] > 0.5
dark = lum < OUTLINE

rim = flood(solid & ~dark, RIM_POINT)
slot = flood(solid & ~dark, SLOT_POINT)
assert not (rim & slot).any(), 'the slot leaked into the rim'
sign = fill_holes(rim | slot)
# the outline round it: dark pixels next to it
sign |= dilate(sign, OUTLINE_WIDTH) & dark & solid
sign = fill_holes(sign)

out = px.copy()
out[~sign] = 0
# (soft edge: the outline's last px half see-through)
edge = sign & ~(np.roll(sign, 1, 0) & np.roll(sign, -1, 0) & np.roll(sign, 1, 1) & np.roll(sign, -1, 1))
out[edge, 3] *= 0.5

ys, xs = np.nonzero(sign)
top, bottom, left, right = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
out = out[top:bottom, left:right]
slot = slot[top:bottom, left:right]
band = (BAND[0] - top, BAND[1] - top)

# the middle rows stretched: band rows resampled to their height + EXTRA
rows = np.linspace(band[0], band[1] - 1, band[1] - band[0] + EXTRA)
lo = np.floor(rows).astype(int)
hi = np.minimum(lo + 1, band[1] - 1)
t = (rows - lo)[:, None, None]
stretched = out[lo] * (1 - t) + out[hi] * t
out = np.concatenate([out[: band[0]], stretched, out[band[1]:]])
slot = np.concatenate([slot[: band[0]], slot[lo], slot[band[1]:]])

write(out, 'fs-panel.webp')
sy, sx = np.nonzero(slot)
h, w = out.shape[:2]
print(f'FS_PANEL = {{ width: {w}, height: {h} }}')
print(f'FS_PANEL_SLOT = {{ x: {(sx.min() + sx.max() + 1) / 2}, y: {(sy.min() + sy.max() + 1) / 2}, '
      f'width: {sx.max() + 1 - sx.min()}, height: {sy.max() + 1 - sy.min()} }}')
