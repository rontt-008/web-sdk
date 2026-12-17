# SUPERSEDED 2026-12-03 by premiums-spine.py, which cuts the same squares from the user's <name>_land.blends
# (their true pictures; these chat copies have recompressed colours) and writes the lands. Don't run this:
# it would put the chat copies' colours back in the stills, so the lands would no longer end on them.
#
# The high symbols: the user's four snowy premiums (2026-12-02: "add these premium symbols theres only 4"),
# 256 px pictures with real alpha, kept as art-source/premiums/<name>-source.png:
#
#   "<Blender>/5.3/python/bin/python.exe" -I art-source/premium-symbols.py
#
# Each still (static/assets/symbols/<name>.webp) is an exact pixel crop of its picture (no resampling): a
# square round the symbol's middle, sized so the four look the same size. Their size is measured as the
# mean of the biggest side and the square root of the area (so the tall tree and the wide antlers are not
# made smaller than the round berries and pine cone for their reach alone), and each square is that
# size / FILL. The game draws every square at constants SYMBOL_ART size (PREMIUM_SIZE rows), so each
# premium's measure is FILL * PREMIUM_SIZE rows (0.88: a little more than the letters' ~0.84). FILL is
# as big as lets every symbol's whole box fit in its square. Near-transparent haze (alpha <= 8/255) is
# cleared and near-solid pixels (>= 240/255) made solid, as for the letters.
#
# Prints each square's side and how big each symbol is drawn, in rows.

import os

import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
SYMBOLS = os.path.join(HERE, '..', 'static', 'assets', 'symbols')
NAMES = ['tree', 'antlers', 'berries', 'pinecone']
FILL = 0.81
# (constants.ts PREMIUM_SIZE: the squares' size on the board, rows)
PREMIUM_SIZE = 1.086


def read(name):
	buf = oiio.ImageBuf(os.path.join(HERE, 'premiums', f'{name}-source.png'))
	buf.specmod().attribute('oiio:UnassociatedAlpha', 1)
	px = buf.get_pixels(oiio.FLOAT)
	a = px[..., 3]
	a[a <= 8 / 255] = 0
	a[a >= 240 / 255] = 1
	px[a == 0, :3] = 0
	return px


def write(px, name):
	px = px.copy()
	px[..., :3] *= px[..., 3:4]  # premultiplied, as OIIO writes
	buf = oiio.ImageBuf(oiio.ImageSpec(px.shape[1], px.shape[0], 4, oiio.FLOAT))
	buf.set_pixels(oiio.ROI(), np.ascontiguousarray(px))
	buf.set_write_format(oiio.UINT8)
	buf.specmod().attribute('compression', 'webp:92')
	dst = os.path.join(SYMBOLS, f'{name}.webp')
	if not buf.write(dst):
		raise RuntimeError(buf.geterror())
	return os.path.getsize(dst) // 1024


for name in NAMES:
	px = read(name)
	solid = px[..., 3] > 0.5
	ys, xs = np.nonzero(px[..., 3] > 0)
	box_w, box_h = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
	sy, sx = np.nonzero(solid)
	measure = (max(sx.max() - sx.min() + 1, sy.max() - sy.min() + 1) + np.sqrt(solid.sum())) / 2
	side = int(round(measure / FILL))
	assert side >= max(box_w, box_h) + 2, f'{name}: its box {box_w} x {box_h} does not fit a square of {side}'
	# the square round the middle of the symbol's box, padded with clear pixels where it leaves the picture
	cx, cy = (xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2
	x0, y0 = int(round(cx - side / 2)), int(round(cy - side / 2))
	out = np.zeros((side, side, 4), np.float32)
	h, w = px.shape[:2]
	sx0, sy0, sx1, sy1 = max(0, x0), max(0, y0), min(w, x0 + side), min(h, y0 + side)
	out[sy0 - y0 : sy1 - y0, sx0 - x0 : sx1 - x0] = px[sy0:sy1, sx0:sx1]
	kb = write(out, name)
	rows = PREMIUM_SIZE / side
	print(
		f'{name:9s} square {side} px ({kb} KB): drawn {box_w * rows:.3f} x {box_h * rows:.3f} rows, '
		f'measure {measure * rows:.3f} rows'
	)
