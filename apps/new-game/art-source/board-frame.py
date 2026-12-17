# The board: the user's frame (board-frame-source.png, 2026-12-16: "replace board with this and make board
# and symbols bigger": pink stone branches tied round a dark brown panel, a sign in the middle of its top,
# 1479 x 1064; it replaced their pink one "with the inside exactly 1600x960" and before that a brown
# wooden one, both of the same day), split in two so the symbols go between them (BoardFrame.svelte):
#
#   "<Blender>/5.3/python/bin/python.exe" -I art-source/board-frame.py
#
# - static/assets/board-panel.webp: the brown panel, drawn behind the symbols (grown a few px under the
#   frame, so no gap shows where the two meet);
# - static/assets/board-wood.webp: the frame with the panel cut out, drawn over them, so spinning symbols
#   slip under the branches that reach over the panel's bottom edge.
# Both are the same size and drawn at the same place. The picture is cleaned first: specks apart from
# the frame cleared, its nearly solid pixels made solid (the picture's panel is 99% opaque) and it is
# cropped to the frame.
#
# The panel is found by filling out from its middle over its brown (not into the dark of its shadowed
# edge, which touches the frame's dark outlines), then grown over that edge up to the pink lip round it.
# Its inside is ~1214 x 712 px, the branches along its bottom waving up to ~25 px into it; the 5 x 3 cells
# (GRID) are as big as fit: 232 px each, from just under its top edge (to y ~918, where the highest waves
# reach only into the symbols' margin), centred side to side. The sign's dark slot (where the free spins
# count goes) is found the same way. Prints the picture's size, GRID and the slot in it
# for stateGame.svelte.ts.

import os
from collections import deque

import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'static', 'assets')
SOURCE = os.path.join(HERE, 'board-frame-source.png')

# the cells, in the source's px (placed in the panel below: TOP_GAP under its top edge, in its middle side
# to side)
CELL = 232
COLUMNS, ROWS = 5, 3
TOP_GAP = 3
# how far the panel picture reaches under the frame; how far the panel's dark edge is grown over
UNDER_WOOD = 4
EDGE = 14
# a point in the sign's slot, in the source's px (y, x)
SLOT_POINT = (130, 735)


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

# the frame, found at a quarter of the size (quick), grown back over its soft edge
q = 4
hq, wq = h // q, w // q
small = a[: hq * q, : wq * q].reshape(hq, q, wq, q).max(axis=(1, 3)) > 0.5
keep_small = dilate(biggest_shape(small), 2)
keep = np.zeros((h, w), bool)
keep[: hq * q, : wq * q] = np.repeat(np.repeat(keep_small, q, 0), q, 1)
a[~keep] = 0
a[a < 0.02] = 0
a[a > 0.9] = 1
print(f'cleared {int((before & (a == 0)).sum())} speck px')

# the panel (and the sign's slot): brown, out to the pink lip round it
rgb = px[..., :3]
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
dark = (b < 0.62 * np.maximum(r, 1e-3)) & (r < 0.32) & (a > 0.9)
brown = dark & (r > 0.12)


def out_to_lip(core):
	out = core.copy()
	for _ in range(EDGE):
		out = dilate(out, 1) & dark
	return out


panel_core = flood(brown, (h // 2, w // 2))
panel = out_to_lip(panel_core)
ys, xs = np.nonzero(panel_core)
print(f'panel inside: x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}')
mid_x = (xs.min() + xs.max() + 1) // 2
GRID = {'left': mid_x - CELL * COLUMNS // 2, 'top': ys.min() + TOP_GAP}
GRID['right'] = GRID['left'] + CELL * COLUMNS
GRID['bottom'] = GRID['top'] + CELL * ROWS

# the slot: the rows and columns mostly in it (its fill slips out a little through a gap at its corner)
slot_core = flood(brown, SLOT_POINT)
rows, cols = slot_core.sum(1), slot_core.sum(0)
slot_rows = np.nonzero(rows > rows.max() / 2)[0]
slot_cols = np.nonzero(cols > cols.max() / 2)[0]
SLOT = {
	'left': slot_cols.min(),
	'right': slot_cols.max() + 1,
	'top': slot_rows.min(),
	'bottom': slot_rows.max() + 1,
}

# The frame's pink stone made the grey of the background's rocks (2026-12-16: "can u make the baord same
# shade of gray as the stones in the background"), its shading kept: each pink pixel's brightness moved so
# the pink's average lands a little above the rocks' (~0.27 beside the mascot, lit faces ~0.33-0.37), its
# contrast a little softer (STONE_CONTRAST), in the rocks' warm grey (STONE_TINT, over its brightness).
# The user, 2026-12-16: first the rocks' average colour from static/assets/background.webp, (1.28, 0.92,
# 0.93), at 0.33: "make it a bit lighter, it still has some purple hue to it" (its blue was a little over
# its green); then a nearly neutral grey (1.06, 0.985, 0.975) at 0.40: "it has to be a warm gray like these
# rocks" (the rock beside the mascot on their screen: (88, 64, 62), (1.276, 0.927, 0.908)); then the rocks'
# warmth with its blue well under its green (1.22, 0.96, 0.86): "all very slight purple hue like in the
# rocks". So between: the rocks' warmth, its blue a little nearer its green (0.96 of it; the rocks' 0.98). Pink = blue over red like the stone's (not the brown
# panel's, ~0.45) and blue not below green (not the moss); the panel and moss are left as they are.
LUM = np.array([0.2126, 0.7152, 0.0722])
STONE_LUM = 0.36
STONE_TINT = np.array([1.24, 0.94, 0.905])
STONE_CONTRAST = 0.8
pink = np.clip((b / np.maximum(r, 1e-3) - 0.55) / 0.1, 0, 1) * np.clip((b - g + 0.04) / 0.06, 0, 1)
lum = rgb @ LUM
pink_lum = lum[(pink > 0.99) & (a > 0.5)].mean()
stone = np.clip((STONE_LUM + (lum - pink_lum) * STONE_CONTRAST)[..., None] * STONE_TINT, 0, 1)
px[..., :3] = rgb * (1 - pink[..., None]) + stone * pink[..., None]
print(f'pink stone (average brightness {pink_lum:.3f}) made the rocks\' grey')

# cropped to the frame
ys, xs = np.nonzero(a > 0)
y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
px, panel = px[y0:y1, x0:x1], panel[y0:y1, x0:x1]

wood = px.copy()
wood[panel, 3] = 0
back = px.copy()
back[..., 3] = np.where(dilate(panel, UNDER_WOOD), 1, 0)
write(back, 'board-panel.webp')
write(wood, 'board-wood.webp')

print(f'FRAME_PICTURE = {{ width: {x1 - x0}, height: {y1 - y0} }}')
print(
	f'FRAME_GRID = {{ x: {GRID["left"] - x0}, y: {GRID["top"] - y0}, '
	f'width: {GRID["right"] - GRID["left"]}, height: {GRID["bottom"] - GRID["top"]} }}'
)
print(
	f'FRAME_SLOT = {{ x: {(SLOT["left"] + SLOT["right"]) / 2 - x0:.1f}, '
	f'y: {(SLOT["top"] + SLOT["bottom"]) / 2 - y0:.1f}, '
	f'width: {SLOT["right"] - SLOT["left"]}, height: {SLOT["bottom"] - SLOT["top"]} }}'
)
