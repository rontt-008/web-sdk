# The user's ice frames round blue panels (pictures sent in chat, transparent outside), cleared of
# near-transparent specks, cropped to what is drawn and made smaller (about their size on a 1440p screen):
#
#   static/assets/info-card.webp    the start screen's tall info card (LoadingScreen, InfoCard; info-card-source.png,
#                                   2026-12-05: "in this screen make the logo move up and then 3 of these cards pop
#                                   up in the middle floating")
#   static/assets/bonus-card.webp   the buy bonus menu's square card (IceBonusCard; bonus-card-source.png, the same
#                                   day: "in this screen make each card have this")
#
#   "<Blender>/5.3/python/bin/python.exe" -I art-source/ice-cards.py
#
# For each it prints its size, its height over its width and where its blue panel is, as fractions of it and
# in its px (the panel: from the middle out along many rows and columns to the navy line round it, the median
# of each side, so an icicle poking in here or there doesn't count; the line has gaps a fill gets out by),
# for InfoCard's INFO_CARD_ART and IceCard's ART. (This was info-card.py, for the info card alone.)

import os
import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'static', 'assets')
FRAMES = [
	# source, saved as, width (px)
	('info-card-source.png', 'info-card.webp', 620),
	('bonus-card-source.png', 'bonus-card.webp', 520),
]
SPECK = 8
MARGIN = 2
QUALITY = 92
# the navy line round the panel: dark and solid (its blue up to ~100, the panel's from ~165)
DARK = 130


def read(path):
	config = oiio.ImageSpec()
	config.attribute('oiio:UnassociatedAlpha', 1)
	return oiio.ImageBuf(path, 0, 0, config).get_pixels(oiio.UINT8)


def first_dark(line, start, step):
	i = start
	while 0 <= i < len(line) and not line[i]:
		i += step
	return i


def cut(source, saved, width):
	img = read(os.path.join(HERE, source))
	assert img.ndim == 3 and img.shape[2] == 4, 'not RGBA'
	img = img.copy()
	img[img[..., 3] <= SPECK] = 0
	ys, xs = np.nonzero(img[..., 3])
	x0, y0 = max(0, xs.min() - MARGIN), max(0, ys.min() - MARGIN)
	x1, y1 = min(img.shape[1], xs.max() + 1 + MARGIN), min(img.shape[0], ys.max() + 1 + MARGIN)
	img = img[y0:y1, x0:x1]
	h, w = img.shape[:2]

	dark = (img[..., :3].max(axis=2) < DARK) & (img[..., 3] > 200)
	cy, cx = h // 2, w // 2
	rows = range(int(h * 0.3), int(h * 0.7), 4)
	cols = range(int(w * 0.3), int(w * 0.7), 4)
	left = int(np.median([first_dark(dark[y], cx, -1) for y in rows])) + 1
	right = int(np.median([first_dark(dark[y], cx, 1) for y in rows])) - 1
	top = int(np.median([first_dark(dark[:, x], cy, -1) for x in cols])) + 1
	bottom = int(np.median([first_dark(dark[:, x], cy, 1) for x in cols])) - 1

	# smaller (premultiplied, so the soft edge doesn't darken), back to straight alpha
	height = round(h * width / w)
	buf = oiio.ImageBuf(oiio.ImageSpec(w, h, 4, oiio.FLOAT))
	buf.set_pixels(oiio.ROI(0, w, 0, h, 0, 1, 0, 4), img.astype(np.float32) / 255)
	buf = oiio.ImageBufAlgo.premult(buf)
	small = oiio.ImageBufAlgo.resize(buf, roi=oiio.ROI(0, width, 0, height, 0, 1, 0, 4))
	px = small.get_pixels(oiio.FLOAT)
	alpha = px[..., 3:4]
	px[..., :3] = np.where(alpha > 0, px[..., :3] / np.maximum(alpha, 1e-6), 0)
	px = np.clip(np.round(px * 255), 0, 255).astype(np.uint8)

	out_path = os.path.join(ASSETS, saved)
	spec = oiio.ImageSpec(width, height, 4, oiio.UINT8)
	spec.attribute('oiio:UnassociatedAlpha', 1)
	spec.attribute('compression', 'webp:%d' % QUALITY)
	out = oiio.ImageOutput.create(out_path)
	out.open(out_path, spec)
	out.write_image(np.ascontiguousarray(px))
	out.close()

	k = width / w
	print('%s: cut %dx%d (x %d y %d), saved %s %dx%d: %d KB' % (
		source, w, h, x0, y0, saved, width, height, os.path.getsize(out_path) // 1024))
	print('  aspect (height / width) %.4f' % (h / w))
	print('  panel: x %.4f y %.4f width %.4f height %.4f' % (
		left / w, top / h, (right + 1 - left) / w, (bottom + 1 - top) / h))
	print('  panel in the saved px: left %d top %d right %d bottom %d (from each edge)' % (
		round(left * k), round(top * k), round((w - 1 - right) * k), round((h - 1 - bottom) * k)))


for frame in FRAMES:
	cut(*frame)
