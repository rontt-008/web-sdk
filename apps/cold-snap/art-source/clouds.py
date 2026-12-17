# The sky's clouds (Clouds.svelte): the user's band of clouds (clouds/cloud-band-source.png, 2026-11-26,
# replacing three single clouds the same day), and the sky mask they drift behind the mountains with.
#
#   "<Blender>/5.2/python/bin/python.exe" -I art-source/clouds.py [preview.png]
#
# Band -> static/assets/clouds.webp:
# - the clouds' bodies have alpha 0.99 (compression), made 1;
# - the haze around them cleared: a quarter of a million near-transparent black pixels left over from
#   cutting the clouds out (alpha mostly under 0.01, up to 0.2; viewers show them as bright cyan and
#   blue noise), and any small bits not part of a cloud. Kept: every cloud (a solid shape of at least
#   MIN_CLOUD px) and its soft edge;
# - the soft edges given the clouds' own colour (they were black: a dark fringe), spread out from the
#   nearest solid pixels;
# - cropped to the clouds and shrunk to SCALE, in premultiplied colour.
# Sky mask -> static/assets/sky-mask.png: white where the background picture is sky, black below the
# skyline (mountains, rocks, snow), at half the picture's size with a soft 1-2 px edge. The sky is a
# smooth gradient (deep blue at the top, glowing lighter towards the horizon, as light as the mountains'
# shaded sides) and every ridge is a sharp edge, so each column's skyline is the first sharp change of
# colour from the top (over 2 px), or the first snow-white pixel. (Colour tests failed: by saturation
# some shaded ridges let clouds through in thin streaks; by redness the glow cut clouds off in clear sky.)
# Prints the band's size for constants.ts (CLOUD_BAND). With a path, also writes a preview: the
# background with the band over its sky as the game draws it (BAND_HEIGHT, BAND_TOP), behind the mountains.

import os
import sys
from collections import deque

import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'static', 'assets')
BAND = os.path.join(HERE, 'clouds', 'cloud-band-source.png')
BACKGROUND = os.path.join(HERE, 'background-source.png')

SCALE = 0.65
SOLID = 0.97
MIN_CLOUD = 2400  # px of solid cloud (at full size)
EDGE = 0.12  # the colour change over 2 px (summed over R, G, B) that is a ridge
SNOW_RED = 0.5
MASK_SCALE = 0.5
# for the preview: as Clouds.svelte draws it, in the background picture's px
BAND_HEIGHT = 330
BAND_TOP = -10
BAND_GAP = 40  # between one copy of the band and the next


def biggest_shapes(mask, min_size):
	# the 4-connected shapes of at least min_size px in a (small) boolean mask
	h, w = mask.shape
	labels = np.zeros((h, w), np.int32)
	keep = np.zeros((h, w), bool)
	label = 0
	for y0, x0 in zip(*np.nonzero(mask)):
		if labels[y0, x0]:
			continue
		label += 1
		labels[y0, x0] = label
		members, queue = [], deque([(y0, x0)])
		while queue:
			y, x = queue.popleft()
			members.append((y, x))
			for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
				if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not labels[ny, nx]:
					labels[ny, nx] = label
					queue.append((ny, nx))
		if len(members) >= min_size:
			ys, xs = zip(*members)
			keep[ys, xs] = True
	return keep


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


def bleed(rgb, known, steps):
	# give the unknown pixels near known ones the average colour of their known neighbours, outwards
	rgb, known = rgb.copy(), known.copy()
	for _ in range(steps):
		total = np.zeros_like(rgb)
		count = np.zeros(known.shape, np.float32)
		for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
			shifted_rgb = np.roll(rgb, (dy, dx), (0, 1))
			shifted_known = np.roll(known, (dy, dx), (0, 1))
			total += shifted_rgb * shifted_known[..., None]
			count += shifted_known
		fill = ~known & (count > 0)
		rgb[fill] = total[fill] / count[fill][:, None]
		known = known | fill
	return rgb


def image(px):
	buf = oiio.ImageBuf(oiio.ImageSpec(px.shape[1], px.shape[0], px.shape[2], oiio.FLOAT))
	buf.set_pixels(oiio.ROI(), np.ascontiguousarray(px))
	return buf


def resized(px, width, height):
	return oiio.ImageBufAlgo.resize(image(px), roi=oiio.ROI(0, width, 0, height, 0, 1, 0, px.shape[2]))


def make_band():
	buf = oiio.ImageBuf(BAND)
	buf.specmod().attribute('oiio:UnassociatedAlpha', 1)
	px = buf.get_pixels(oiio.FLOAT)
	a = px[..., 3]
	before = a > 0
	a[a >= SOLID] = 1

	# the clouds, found at a quarter of the size (quick), grown back over their soft edges
	q = 4
	h, w = a.shape
	hq, wq = h // q, w // q
	small = a[: hq * q, : wq * q].reshape(hq, q, wq, q).max(axis=(1, 3)) > 0.5
	keep_small = dilate(biggest_shapes(small, MIN_CLOUD // (q * q)), 2)
	keep = np.zeros((h, w), bool)
	keep[: hq * q, : wq * q] = np.repeat(np.repeat(keep_small, q, 0), q, 1)
	a[~keep] = 0
	a[a < 0.02] = 0
	print(f'cloud band: cleared {int((before & (a == 0)).sum())} haze px')

	# the soft edges in the clouds' colour
	px[..., :3] = bleed(px[..., :3], a > 0.9, 6)

	ys, xs = np.nonzero(a > 0)
	pad = 6
	y0, y1 = max(0, ys.min() - pad), min(h, ys.max() + 1 + pad)
	x0, x1 = max(0, xs.min() - pad), min(w, xs.max() + 1 + pad)
	crop = px[y0:y1, x0:x1].copy()
	crop[..., :3] *= crop[..., 3:4]

	width, height = round((x1 - x0) * SCALE), round((y1 - y0) * SCALE)
	out = resized(crop, width, height)
	out.set_write_format(oiio.UINT8)
	out.specmod().attribute('compression', 'webp:92')
	dst = os.path.join(ASSETS, 'clouds.webp')
	if not out.write(dst):
		raise RuntimeError(out.geterror())
	print(f'cloud band: {width} x {height} ({os.path.getsize(dst) // 1024} KB)')
	return out


def make_sky_mask():
	px = oiio.ImageBuf(BACKGROUND).get_pixels(oiio.FLOAT)[..., :3]
	h, w, _ = px.shape
	jump = np.zeros((h, w), np.float32)
	jump[2:] = np.abs(px[2:] - px[:-2]).sum(-1)
	ground = (jump > EDGE) | (px[..., 0] > SNOW_RED)
	skyline = np.where(ground.any(axis=0), np.argmax(ground, axis=0), h)
	# no column lower than both its neighbours (a 1 px gap a cloud would show through)
	skyline[1:-1] = np.minimum(skyline[1:-1], np.maximum(skyline[:-2], skyline[2:]))
	rows = np.arange(h)[:, None]
	# a soft edge: full sky 1 px above the skyline, none on it
	sky = np.clip((skyline[None, :] - rows) / 1.5, 0, 1).astype(np.float32)

	mw, mh = round(w * MASK_SCALE), round(h * MASK_SCALE)
	small = resized(sky[..., None], mw, mh)
	small.set_write_format(oiio.UINT8)
	dst = os.path.join(ASSETS, 'sky-mask.png')
	if not small.write(dst):
		raise RuntimeError(small.geterror())
	print(f'sky mask: {mw} x {mh} ({os.path.getsize(dst) // 1024} KB); skyline y {skyline.min()}-{skyline.max()}')
	return px, sky


def preview(path, background, sky, band):
	out = background.copy()
	h, w, _ = out.shape
	px = band.get_pixels(oiio.FLOAT)  # premultiplied
	tile_w = round(BAND_HEIGHT * px.shape[1] / px.shape[0])
	tile = resized(px, tile_w, BAND_HEIGHT).get_pixels(oiio.FLOAT)
	x = -tile_w // 3
	while x < w:
		part = tile
		xa, xb = max(0, x), min(w, x + tile_w)
		ya, yb = max(0, BAND_TOP), min(h, BAND_TOP + BAND_HEIGHT)
		p = part[ya - BAND_TOP : yb - BAND_TOP, xa - x : xb - x]
		s = sky[ya:yb, xa:xb, None]
		out[ya:yb, xa:xb] = out[ya:yb, xa:xb] * (1 - p[..., 3:4] * s) + p[..., :3] * s
		x += tile_w + BAND_GAP
	image(out).write(path)
	print('preview ->', path)


band = make_band()
background, sky = make_sky_mask()
if len(sys.argv) > 1:
	preview(sys.argv[1], background, sky, band)
