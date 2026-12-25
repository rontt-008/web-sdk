# The bonus menu cards' cover pictures (Modals' bonusCovers: the cards' wells and the confirm's picture), the user, 2026-12-25, on a
# screenshot of the menu with flat ones: "make the crad backgrounds".
#
#   "<Blender>/5.3/python/bin/python.exe" -I art-source/bonus-covers.py
#
# As Swamp Fever's and Mushroom Maniacs' ("take images from the background with different hues and use it"): each card gets its own
# part of the user's backgrounds as painted ('blender stuff'/folders/<name>/source/background.webp), the three spins' of the sea
# floor they play on, the three bonuses' of the sunken ship they play in. Its colours are turned round the colour wheel from the
# part's own blues (the median hue of its saturated pixels) to the card's colour (MODES in src/game/betModes.ts, read from there),
# so its corals and wood turn with them and it keeps its variety, and then pulled some of the way (PULL) towards the card's colour
# itself. These two pictures are far more vivid than those games': turned as they are they glare, and the chests on them are lost.
# So they are made about as strong in colour as the card's colour is (VIVID), and each as bright as the others (LIGHT, on average, in the part of it a card shows round its symbols: SEEN). The card
# darkens its foot under the name (BonusCardWide).
#
# Each is CROP (600 x 480 px, at the picture's own size or seen from a little further off): a card's well shows its middle (about 420 x 480), the confirm's wide
# picture a band across its middle (600 x 220). It writes static/assets/bonus-covers/<mode>.webp (BONUS_COVERS in betModes.ts).

import colorsys, os, re, sys

import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
FOLDERS = os.path.join(os.path.expanduser('~'), 'Downloads', 'blender stuff', 'folders')
BET_MODES = os.path.join(APP, 'src', 'game', 'betModes.ts')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(APP, 'static', 'assets', 'bonus-covers')

CROP = (600, 480)
# each card's part: of which picture, and its top left corner there (px) and how much bigger than CROP it is (a wider view)
SEA, SHIP = 'underwater_idle', 'sunken_ship_idle'
CORNERS = {
	'BOOST': (SEA, 0, 90, 1.35),  # the wreck
	'SUPER_BOOST': (SEA, 0, 450, 1.3),  # the corals on the left
	'FEATURE_SPIN': (SEA, 560, 0, 1),  # the sun's rays under the surface
	'BONUS': (SHIP, 0, 60, 1),  # the portholes
	'SUPER_BONUS': (SHIP, 680, 0, 1),  # the broken deck, the light falling in
	'MYSTERY_BONUS': (SHIP, 200, 440, 1),  # the barrels in the dark
}
PULL = 0.3
LIGHT = 0.27
SEEN = (slice(0, 310), slice(90, 510))
VIVID = 1.35  # how much stronger than the card's colour its blues are
LUMA = np.array([0.2126, 0.7152, 0.0722])


def card_colors():
	"""Each card's colour from betModes.ts (MODES), by mode name."""
	text = open(BET_MODES, encoding='utf-8').read()
	names = dict(re.findall(r"export const (\w+_MODE) = '(\w+)'", text))
	block = text[text.index('const MODES') :]
	colors = {names[key]: color for key, color in re.findall(r"\[(\w+_MODE)\]: \{.*?color: '(#[0-9a-fA-F]{6})'", block, re.S)}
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


pictures = {
	name: oiio.ImageBuf(os.path.join(FOLDERS, name, 'source', 'background.webp')).get_pixels(oiio.FLOAT)[:, :, :3]
	for name in (SEA, SHIP)
}
os.makedirs(OUT, exist_ok=True)

for mode, color in card_colors().items():
	name, x, y, wider = CORNERS[mode]
	size = tuple(round(side * wider) for side in CROP)
	part = np.ascontiguousarray(pictures[name][y : y + size[1], x : x + size[0]])
	assert part.shape[:2] == size[::-1], (mode, part.shape)
	if wider != 1:
		small = oiio.ImageBufAlgo.resize(oiio.ImageBuf(part), roi=oiio.ROI(0, CROP[0], 0, CROP[1], 0, 1, 0, 3))
		part = np.clip(small.get_pixels(oiio.FLOAT), 0, 1)
	hue, strength, _ = colorsys.rgb_to_hsv(*hex_rgb(color))
	turned = rgb_to_hsv(part)
	vivid = turned[..., 1] > 0.3
	own_hue, own_strength = (float(np.median(turned[..., c][vivid])) for c in (0, 1))
	turned[..., 0] = (turned[..., 0] + hue - own_hue) % 1
	turned[..., 1] *= min(1, VIVID * strength / own_strength)
	turned = hsv_to_rgb(turned)
	# (as light and dark as they were painted: a turned blue is darker or lighter to the eye than the blue was)
	painted = (part @ LUMA)[..., None]
	turned *= painted / np.maximum((turned @ LUMA)[..., None], 1e-3)
	tinted = hex_rgb(color) * painted / (hex_rgb(color) @ LUMA)
	cover = turned * (1 - PULL) + tinted * PULL
	cover = np.clip(cover * LIGHT / painted[SEEN].mean(), 0, 1).astype(np.float32)

	out = oiio.ImageBuf(oiio.ImageSpec(CROP[0], CROP[1], 3, oiio.FLOAT))
	out.set_pixels(oiio.ROI(0, CROP[0], 0, CROP[1]), np.ascontiguousarray(cover))
	out.set_write_format(oiio.UINT8)
	out.specmod().attribute('compression', 'webp:85')
	path = os.path.join(OUT, f'{mode.lower()}.webp')
	if not out.write(path):
		raise RuntimeError(out.geterror())
	print(f'{os.path.basename(path)}: {color}, its own hue {own_hue * 360:.0f}, {os.path.getsize(path) // 1024} KB')
