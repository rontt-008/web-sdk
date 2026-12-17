# The board: the user's ice frame round a dark blue panel (board-frame-source.png; since 2026-12-02 their
# version with a darker, crisper outline round the ice and a slightly brighter panel, the same shape and
# cells as the ones before: board-frame-source-lilac.png of 2026-12-01 and board-frame-source-blue.png of
# 2026-11-26), split in two so the symbols go between them (BoardFrame.svelte):
#
#   "<Blender>/5.3/python/bin/python.exe" -I art-source/board-frame.py
#
# - static/assets/board-panel.webp: the panel, drawn behind the symbols (grown a few px under the ice,
#   so no gap shows where the two meet);
# - static/assets/board-ice.webp: the ice with the panel cut out, drawn over them, so spinning symbols
#   slip under its jagged edge.
# Both are the same size and drawn at the same place. Before the split, the picture's specks are
# cleared: near-transparent pixels and any small bits apart from the frame (a frame shape of solid
# pixels, kept with the soft edge and glow round it), and it is cropped to the frame.
#
# The panel is found by filling out from its middle over its blue (and its lighter streaks), up to the
# thin navy line round it (and the ice). Its top edge dips under the two slots in the top ice (y ~175
# there, ~120 at the sides), so the 5 x 5 cells (GRID, in the source's px: from just under the slots to
# the bottom ice, side to side) are a little wider than tall. Prints the picture's size and GRID in it
# for stateGame.svelte.ts (FRAME_PICTURE, FRAME_GRID).

import os
from collections import deque

import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'static', 'assets')
SOURCE = os.path.join(HERE, 'board-frame-source.png')

# the cells, in the source's px
GRID = {'left': 108, 'top': 178, 'right': 1146, 'bottom': 1068}
# how far the panel picture reaches under the ice
UNDER_ICE = 6


def biggest_shape(mask):
	# the biggest 4-connected shape in a (small) boolean mask
	h, w = mask.shape
	labels = np.zeros((h, w), np.int32)
	best, best_label, label = 0, 0, 0
	for y0, x0 in zip(*np.nonzero(mask)):
		if labels[y0, x0]:
			continue
		label += 1
		labels[y0, x0] = label
		size, queue = 0, deque([(y0, x0)])
		while queue:
			y, x = queue.popleft()
			size += 1
			for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
				if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not labels[ny, nx]:
					labels[ny, nx] = label
					queue.append((ny, nx))
		if size > best:
			best, best_label = size, label
	return labels == best_label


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
px = buf.get_pixels(oiio.FLOAT)
h, w, _ = px.shape
a = px[..., 3]
before = a > 0

# the frame, found at a quarter of the size (quick), grown back over its soft edge and glow
q = 4
hq, wq = h // q, w // q
small = a[: hq * q, : wq * q].reshape(hq, q, wq, q).max(axis=(1, 3)) > 0.5
keep_small = dilate(biggest_shape(small), 2)
keep = np.zeros((h, w), bool)
keep[: hq * q, : wq * q] = np.repeat(np.repeat(keep_small, q, 0), q, 1)
a[~keep] = 0
a[a < 0.02] = 0
print(f'cleared {int((before & (a == 0)).sum())} speck px')

# the panel: its blue and lighter streaks, inside the navy line
rgb = px[..., :3]
blue = (rgb[..., 2] >= 0.42) & (rgb[..., 2] < 0.9) & (rgb[..., 0] < 0.35) & (a > 0.9)
panel = flood(blue, (h // 2, w // 2))
ys, xs = np.nonzero(panel)
print(f'panel: x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}')

# cropped to the frame
ys, xs = np.nonzero(a > 0)
y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
px, panel = px[y0:y1, x0:x1], panel[y0:y1, x0:x1]

ice = px.copy()
ice[panel, 3] = 0
back = px.copy()
back[..., 3] = np.where(dilate(panel, UNDER_ICE), 1, 0)
write(back, 'board-panel.webp')
write(ice, 'board-ice.webp')

print(f'FRAME_PICTURE = {{ width: {x1 - x0}, height: {y1 - y0} }}')
print(
	f'FRAME_GRID = {{ x: {GRID["left"] - x0}, y: {GRID["top"] - y0}, '
	f'width: {GRID["right"] - GRID["left"]}, height: {GRID["bottom"] - GRID["top"]} }}'
)
