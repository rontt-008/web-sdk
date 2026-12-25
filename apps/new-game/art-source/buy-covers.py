# The buy bonus cards' cover pictures (Modals' bonusCovers: the cards' wells and the confirm's picture), the
# user, 2026-12-19: "make the cover arts for these card, i was thinking the different color cards have a random
# image of the background but they have different hues depending on the colors".
#
#   "<Blender>/5.3/python/bin/python.exe" -I art-source/buy-covers.py
#
# Each card gets its own part of the game's background, the user's autumn forest as painted (with its branches:
# 'blender stuff'/folders/autumn_forest_idle/source/forest.webp, as background.py), its colours turned round the
# colour wheel from the picture's own oranges (the median hue of its saturated pixels) to the card's colour
# (BONUS_COLORS in src/game/betModes.ts, read from there), so its greens, sky and shadows turn with them and it
# keeps its variety, and then pulled a little (PULL) towards the card's colour itself. As painted otherwise: the
# card darkens its foot under the name (BonusCardWide).
#
# Each is CROP (600 x 480 px of the 1672 x 941 picture, at its own size): a card's well shows its middle
# (about 412 x 480), the confirm's wide picture a band across its middle (600 x 240). It writes
# static/assets/buy-covers/<mode>.webp (BONUS_COVERS in betModes.ts).

import colorsys, os, re

import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
SOURCE = os.path.join(os.path.expanduser('~'), 'Downloads', 'blender stuff', 'folders', 'autumn_forest_idle', 'source', 'forest.webp')
BET_MODES = os.path.join(APP, 'src', 'game', 'betModes.ts')
OUT = os.path.join(APP, 'static', 'assets', 'buy-covers')

CROP = (600, 480)
# each card's part of the picture: its top left corner (px)
CORNERS = {
	'BOOST': (1072, 200),  # the trunk on the right, its leaves and the mossy rock
	'SUPER_BOOST': (0, 380),  # the fallen log, the leaves and the fern
	'FEATURE_SPIN': (520, 100),  # deep into the forest down the middle
	'BONUS': (1000, 0),  # the sunbeams through the trees
	'SUPER_BONUS': (0, 0),  # the big trunks on the left under the leaves
	'MYSTERY_BONUS': (760, 260),  # a trunk and the big mossy rock
}
PULL = 0.2
LUMA = np.array([0.2126, 0.7152, 0.0722])


def card_colors():
	"""BONUS_COLORS from betModes.ts, by mode name."""
	text = open(BET_MODES, encoding='utf-8').read()
	names = dict(re.findall(r"export const (\w+_MODE) = '(\w+)'", text))
	block = text[text.index('export const BONUS_COLORS'):]
	block = block[: block.index('};')]
	colors = {names[key]: value for key, value in re.findall(r"\[(\w+_MODE)\]: '(#[0-9a-fA-F]{6})'", block)}
	assert set(colors) == set(CORNERS), colors
	return colors


def rgb_to_hsv(rgb):
	r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
	top, bottom = rgb.max(-1), rgb.min(-1)
	spread = top - bottom
	hue = np.zeros_like(top)
	some = spread > 1e-6
	red = some & (top == r)
	green = some & (top == g) & ~red
	blue = some & ~red & ~green
	hue[red] = ((g - b)[red] / spread[red]) % 6
	hue[green] = (b - r)[green] / spread[green] + 2
	hue[blue] = (r - g)[blue] / spread[blue] + 4
	saturation = np.where(top > 1e-6, spread / np.maximum(top, 1e-6), 0)
	return np.stack([hue / 6, saturation, top], -1)


def hsv_to_rgb(hsv):
	h, s, v = hsv[..., 0] * 6, hsv[..., 1], hsv[..., 2]
	sector = np.floor(h).astype(int) % 6
	f = h - np.floor(h)
	p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
	out = np.zeros(hsv.shape)
	for k, channels in enumerate([(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)]):
		where = sector == k
		for c, value in enumerate(channels):
			out[..., c][where] = value[where]
	return out


def hex_rgb(color):
	return np.array([int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)])


picture = oiio.ImageBuf(SOURCE).get_pixels(oiio.FLOAT)[:, :, :3]
hsv = rgb_to_hsv(picture)
own_hue = float(np.median(hsv[..., 0][hsv[..., 1] > 0.3]))
os.makedirs(OUT, exist_ok=True)

for mode, color in card_colors().items():
	x, y = CORNERS[mode]
	part = picture[y : y + CROP[1], x : x + CROP[0]]
	assert part.shape[:2] == (CROP[1], CROP[0]), (mode, part.shape)
	turned = rgb_to_hsv(part)
	turned[..., 0] = (turned[..., 0] + colorsys.rgb_to_hsv(*hex_rgb(color))[0] - own_hue) % 1
	turned = hsv_to_rgb(turned)
	tinted = hex_rgb(color) * (part @ LUMA)[..., None] * 1.6
	cover = np.clip(turned * (1 - PULL) + tinted * PULL, 0, 1).astype(np.float32)

	out = oiio.ImageBuf(oiio.ImageSpec(CROP[0], CROP[1], 3, oiio.FLOAT))
	out.set_pixels(oiio.ROI(0, CROP[0], 0, CROP[1]), np.ascontiguousarray(cover))
	out.set_write_format(oiio.UINT8)
	out.specmod().attribute('compression', 'webp:85')
	path = os.path.join(OUT, f'{mode.lower()}.webp')
	if not out.write(path):
		raise RuntimeError(out.geterror())
	print(f'{os.path.basename(path)}: {color}, {os.path.getsize(path) // 1024} KB')
print(f'(the picture\'s own hue: {own_hue * 360:.1f} degrees)')
