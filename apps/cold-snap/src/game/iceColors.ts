// The ice font's other colours (IceText on the canvas, IceTextHtml in the menus): each pixel's brightness
// L = 0.3 R + 0.59 G + 0.11 B made a colour, a row per channel, [k, add]: the channel = k L + add (0 to 1).
// So the glyphs' light blues, their purples and their navy outline keep their lightness in the new colour
// (a tint can only darken the light blue, which came out a muddy red).
// - red (the red ice multipliers'): R = 1.3 L + 0.08, G = B = 0.7 L: a light red, a deeper red, a dark
//   red outline (2026-12-03 the user: "make the red multi less saturated", from R = 1.5 L + 0.1, G = B =
//   0.5 L)
// - gold: R = 1.2 L + 0.12, G = 0.95 L + 0.02, B = 0.3 L: a bright gold, bronze, a dark brown outline
// - snow: R = G = 1.35 L + 0.02, B = 1.3 L + 0.1: white, a cool grey, the outline still dark
// (2026-12-05, the user, of a start screen card: "make the max win text different color use multiple
// colors on different texts so its easier to read")
// - blue, violet, grey: the mystery bonus's chances on its confirm card (bonusLook MYSTERY_CHANCES; the
//   user, 2026-12-05: "use the given font for the colored text"): BONUS light blue, MYTHIC BONUS violet,
//   NO BONUS grey (SUPER BONUS gold)
export type IceColor = 'red' | 'gold' | 'snow' | 'blue' | 'violet' | 'grey';

export const ICE_COLOR_ROWS: Record<IceColor, [number, number][]> = {
	red: [
		[1.3, 0.08],
		[0.7, 0],
		[0.7, 0],
	],
	gold: [
		[1.2, 0.12],
		[0.95, 0.02],
		[0.3, 0],
	],
	snow: [
		[1.35, 0.02],
		[1.35, 0.02],
		[1.3, 0.1],
	],
	blue: [
		[0.6, 0],
		[1.15, 0.05],
		[1.35, 0.12],
	],
	violet: [
		[1.15, 0.06],
		[0.8, 0],
		[1.4, 0.12],
	],
	grey: [
		[0.95, 0.02],
		[0.95, 0.02],
		[1.0, 0.05],
	],
};

// the colour's 4 x 5 colour matrix (red, green, blue, alpha rows; the last column added), as Pixi's
// ColorMatrixFilter and SVG's feColorMatrix take it
export const iceColorMatrix = (color: IceColor) => [
	...ICE_COLOR_ROWS[color].flatMap(([k, add]) => [0.3 * k, 0.59 * k, 0.11 * k, 0, add]),
	...[0, 0, 0, 1, 0],
];
