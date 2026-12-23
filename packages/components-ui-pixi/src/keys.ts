// The raised keys of the user's Bet Panel design (its "Game control bar", 2026-12-15): a face sitting in
// a dark slot with a hard drop straight down under it, a lighter line along the face's top inside and a
// darker one along its bottom (the design's inset box shadows). Pressed, a key sinks by its drop; hovered
// it brightens; disabled it fades. See UiKey, which draws them, and UiTheme.keys, their colours.

// how a key is shaped, in the design's px: the slot's size and corner radius, how thick the slot is
// round the face, the face's corner radius and the drop under the slot
export type KeyLook = { size: number; radius: number; pad: number; faceRadius: number; drop: number };

// the face's inside edges: how deep the lighter top one and the darker bottom one are (px) and how
// strong (the white or black over the face)
export type KeyEdges = {
	top: { depth: number; alpha: number };
	bottom: { depth: number; alpha: number };
};

export const KEY_LOOKS = {
	// the menu, sound, + and - keys
	square: { size: 44, radius: 12, pad: 3, faceRadius: 9, drop: 3 },
	// auto spin and turbo
	round: { size: 44, radius: 22, pad: 3, faceRadius: 19, drop: 3 },
	// - and + beside the bet on the desktop bar: the design's updated 56 px ones (2026-12-15) made
	// bigger still (the user: "also the plus and minus bigger")
	bet: { size: 68, radius: 17, pad: 5, faceRadius: 12, drop: 5 },
	spin: { size: 148, radius: 74, pad: 6, faceRadius: 68, drop: 6 },
	buyBonus: { size: 124, radius: 24, pad: 4, faceRadius: 20, drop: 5 },
} satisfies Record<string, KeyLook>;

export const KEY_EDGES = {
	// a grey key
	plain: { top: { depth: 2, alpha: 0.18 }, bottom: { depth: 4, alpha: 0.3 } },
	// a key in the accent colour (+, auto spin running), or turbo's while it is on
	accent: { top: { depth: 2, alpha: 0.45 }, bottom: { depth: 4, alpha: 0.25 } },
	spin: { top: { depth: 4, alpha: 0.45 }, bottom: { depth: 7, alpha: 0.25 } },
	buyBonus: { top: { depth: 3, alpha: 0.45 }, bottom: { depth: 6, alpha: 0.22 } },
} satisfies Record<string, KeyEdges>;

// the CSS filter brightness(1.1) of a hovered key
export const KEY_HOVER_BRIGHTNESS = 1.1;
// the CSS opacity of a disabled key
export const KEY_DISABLED_ALPHA = 0.35;

// `color` with each channel times `factor`
export const brighten = (color: number, factor: number) => {
	const channel = (shift: number) =>
		Math.min(255, Math.round(((color >> shift) & 0xff) * factor)) << shift;
	return channel(16) | channel(8) | channel(0);
};

// `over` laid over `color` at `alpha`
export const mixColor = (color: number, over: number, alpha: number) => {
	const channel = (shift: number) =>
		Math.round(((color >> shift) & 0xff) * (1 - alpha) + ((over >> shift) & 0xff) * alpha) << shift;
	return channel(16) | channel(8) | channel(0);
};

// what is drawn with: a pixi Graphics (this package has no pixi.js of its own to name it by)
type Graphics = {
	moveTo(x: number, y: number): Graphics;
	lineTo(x: number, y: number): Graphics;
	arc(x: number, y: number, radius: number, start: number, end: number): Graphics;
	roundRect(x: number, y: number, width: number, height: number, radius: number): Graphics;
	closePath(): Graphics;
	fill(style: { color: number; alpha?: number }): Graphics;
};

// The rounded box `width` x `height` (corner radius `radius`) centred on (0, y), moved down by `down`
// and cut to the same box moved up by `up`: its top edge is the lower box's, its bottom edge the higher
// one's. With both 0 it is the box itself. A key's face is drawn as three of them, one over the other:
// whole in the light top colour, moved down in the dark bottom colour, then the middle (down and up) in
// the face's own colour, which leaves the light line along the top inside and the dark one along the
// bottom, as the design's inset shadows do (also round keys: a circle is a box with radius half its size)
export const pathKeyShape = <G extends Graphics>(
	graphics: G,
	options: { width: number; height: number; radius: number; y?: number; down?: number; up?: number },
) => {
	const { width, height, y = 0, down = 0, up = 0 } = options;
	const radius = Math.min(options.radius, width * 0.5, height * 0.5);
	const top = y - height * 0.5 + down;
	const bottom = y + height * 0.5 - up;
	if (bottom <= top) return graphics;

	const left = -width * 0.5 + radius;
	const right = width * 0.5 - radius;
	// the centres of the top corners and of the bottom ones
	const topCorners = top + radius;
	const bottomCorners = bottom - radius;

	if (bottomCorners >= topCorners) {
		graphics.roundRect(-width * 0.5, top, width, bottom - top, radius);
		return graphics;
	}

	// the top corners' arcs and the bottom corners' meet half way between their centres
	const meet = Math.asin(Math.min(1, (topCorners - bottomCorners) / (2 * radius)));
	graphics
		.moveTo(left, top)
		.lineTo(right, top)
		.arc(right, topCorners, radius, -Math.PI * 0.5, -meet)
		.arc(right, bottomCorners, radius, meet, Math.PI * 0.5)
		.lineTo(left, bottom)
		.arc(left, bottomCorners, radius, Math.PI * 0.5, Math.PI - meet)
		.arc(left, topCorners, radius, Math.PI + meet, Math.PI * 1.5)
		.closePath();
	return graphics;
};

// The slab the keys sit on (the design's: a lighter edge, a hard drop under it, a darker line along its
// bottom inside) and the wells sunk into it (a darker line along their top inside), centred on (0, y),
// their look in the design's px times `unit`
export const SLAB_LOOK = { border: 3, drop: 5, shade: { depth: 4, alpha: 0.3 } };
export const WELL_SHADE = { depth: 3, alpha: 0.45 };

export const drawSlab = (
	graphics: Graphics,
	options: {
		width: number;
		height: number;
		radius: number;
		y?: number;
		unit?: number;
		colors: { panel: number; edge: number; lip: number };
	},
) => {
	const { width, height, radius, y = 0, unit = 1, colors } = options;
	const border = SLAB_LOOK.border * unit;
	const inner = { width: width - border * 2, height: height - border * 2, radius: radius - border, y };
	pathKeyShape(graphics, { width, height, radius, y: y + SLAB_LOOK.drop * unit }).fill({
		color: colors.lip,
	});
	pathKeyShape(graphics, { width, height, radius, y }).fill({ color: colors.edge });
	pathKeyShape(graphics, inner).fill({
		color: mixColor(colors.panel, 0x000000, SLAB_LOOK.shade.alpha),
	});
	pathKeyShape(graphics, { ...inner, up: SLAB_LOOK.shade.depth * unit }).fill({ color: colors.panel });
};

export const drawWell = (
	graphics: Graphics,
	options: { width: number; height: number; radius: number; y?: number; unit?: number; color: number },
) => {
	const { width, height, radius, y = 0, unit = 1, color } = options;
	const box = { width, height, radius, y };
	pathKeyShape(graphics, box).fill({ color: mixColor(color, 0x000000, WELL_SHADE.alpha) });
	pathKeyShape(graphics, { ...box, down: WELL_SHADE.depth * unit }).fill({ color });
};

// a theme's keys colours, or the design's
export const getKeyColors = (keys: KeyColors | undefined) => ({
	slot: keys?.slot ?? 0x0a0c0f,
	accent: keys?.accent ?? 0x4ade80,
	panel: keys?.panel ?? 0x1b1f2a,
	edge: keys?.edge ?? 0x2c3242,
	lip: keys?.lip ?? 0x05070a,
	well: keys?.well ?? 0x12151c,
});
type KeyColors = { slot: number; accent: number; panel: number; edge: number; lip: number; well: number };
