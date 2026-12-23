import _ from 'lodash';

import { UI_FONT_FAMILY } from 'constants-shared/fonts';

import type { RawSymbol, SymbolName, SymbolState } from './types';

export const SYMBOL_SIZE = 120;

export const REEL_PADDING = 0.53;

// initial board (padded top and bottom)
export const INITIAL_BOARD: RawSymbol[][] = [
	[
		{
			name: 'L2',
		},
		{
			name: 'L1',
		},
		{
			name: 'L4',
		},
		{
			name: 'H2',
		},
		{
			name: 'L1',
		},
	],
	[
		{
			name: 'H1',
		},
		{
			name: 'L5',
		},
		{
			name: 'L2',
		},
		{
			name: 'H3',
		},
		{
			name: 'L4',
		},
	],
	[
		{
			name: 'L3',
		},
		{
			name: 'L5',
		},
		{
			name: 'L3',
		},
		{
			name: 'H4',
		},
		{
			name: 'L4',
		},
	],
	[
		{
			name: 'H4',
		},
		{
			name: 'H3',
		},
		{
			name: 'L4',
		},
		{
			name: 'L5',
		},
		{
			name: 'L1',
		},
	],
	[
		{
			name: 'H3',
		},
		{
			name: 'L3',
		},
		{
			name: 'L3',
		},
		{
			name: 'H1',
		},
		{
			name: 'H1',
		},
	],
];

export const BOARD_DIMENSIONS = { x: INITIAL_BOARD.length, y: INITIAL_BOARD[0].length - 2 };

export const BOARD_SIZES = {
	width: SYMBOL_SIZE * BOARD_DIMENSIONS.x,
	height: SYMBOL_SIZE * BOARD_DIMENSIONS.y,
};

export const BACKGROUND_RATIO = 2039 / 1000;
export const PORTRAIT_BACKGROUND_RATIO = 1242 / 2208;
const PORTRAIT_RATIO = 800 / 1422;
const LANDSCAPE_RATIO = 1600 / 900;
const DESKTOP_RATIO = 1422 / 800;

const DESKTOP_HEIGHT = 800;
const LANDSCAPE_HEIGHT = 900;
const PORTRAIT_HEIGHT = 1422;
export const DESKTOP_MAIN_SIZES = { width: DESKTOP_HEIGHT * DESKTOP_RATIO, height: DESKTOP_HEIGHT };
export const LANDSCAPE_MAIN_SIZES = {
	width: LANDSCAPE_HEIGHT * LANDSCAPE_RATIO,
	height: LANDSCAPE_HEIGHT,
};
export const PORTRAIT_MAIN_SIZES = {
	width: PORTRAIT_HEIGHT * PORTRAIT_RATIO,
	height: PORTRAIT_HEIGHT,
};

export const HIGH_SYMBOLS = ['H1', 'H2', 'H3', 'H4', 'H5'];

export const INITIAL_SYMBOL_STATE: SymbolState = 'static';

// Placeholders only (no art yet): every symbol is a flat rounded tile with its name on it, the board a flat
// panel, and the texts plain (see textStyle). Swap these for the game's own art as it comes.
export const COLORS = {
	background: 0x1b1d24,
	freeSpinBackground: 0x241c2e,
	board: 0x101116,
	boardOutline: 0x0a0a0c,
	outline: 0x0a0a0c,
	white: 0xffffff,
	gold: 0xffd34d,
};

export type SymbolLook = { fill: number; text: number; label?: string };

export const SYMBOL_LOOK: Record<SymbolName, SymbolLook> = {
	H1: { fill: 0xd9534f, text: 0xffffff },
	H2: { fill: 0xe8833a, text: 0xffffff },
	H3: { fill: 0xe0b43c, text: 0x1a1a1a },
	H4: { fill: 0x6fa83b, text: 0xffffff },
	L1: { fill: 0x3f7fbf, text: 0xffffff },
	L2: { fill: 0x2f9a9a, text: 0xffffff },
	L3: { fill: 0x5c6bc0, text: 0xffffff },
	L4: { fill: 0x6f7c89, text: 0xffffff },
	L5: { fill: 0x4a5560, text: 0xffffff },
	W: { fill: 0xf2f2f2, text: 0x1a1a1a, label: 'WILD' },
	S: { fill: 0x8e44ad, text: 0xffffff, label: 'SCATTER' },
};

// a tile's size, as a part of a cell
export const SYMBOL_TILE = 0.9;

// how big the low symbols' letters (LOW_SYMBOLS: the user's stone A K Q J 10) are drawn, as parts of a cell:
// all as tall as `height`, none wider than `width` (the 10 is the widest)
export const LOW_SYMBOL_FIT = { height: 0.8, width: 0.88 };

// the game's plain text: the UI's font, heavy, with a near-black outline
export const textStyle = (fontSize: number, fill: number = COLORS.white) => ({
	fontFamily: UI_FONT_FAMILY,
	fontSize,
	fontWeight: '800' as const,
	fill,
	align: 'center' as const,
	stroke: { color: COLORS.outline, width: Math.max(2, fontSize * 0.1) },
});

const SPIN_OPTIONS_SHARED = {
	reelBounceBackSpeed: 0.15,
	reelSpinSpeedBeforeBounce: 4,
	reelPaddingMultiplierNormal: 1.2,
	reelPaddingMultiplierAnticipated: 10,
	reelSpinDelay: 145,
};

export const SPIN_OPTIONS_DEFAULT = {
	...SPIN_OPTIONS_SHARED,
	reelPreSpinSpeed: 2,
	reelSpinSpeed: 3,
	reelBounceSizeMulti: 0.3,
};

export const SPIN_OPTIONS_FAST = {
	...SPIN_OPTIONS_SHARED,
	reelPreSpinSpeed: 5,
	reelSpinSpeed: 5,
	reelBounceSizeMulti: 0.05,
};

export const MOTION_BLUR_VELOCITY = 31;

// How the board tumbles after a hit (TumbleBoard; Snow Blind's): `pause` ms after the winners have gone, every
// symbol above an empty cell falls into its new place, speeding up all the way (quadIn), taking `cell` ms to
// fall one cell (longer falls take longer, by the root of the distance), the reels from the left reelDelay ms
// apart and in each the lowest first, rowDelay ms apart; each reel thuds as its first symbol lands.
export const TUMBLE_FALL = { pause: 120, cell: 240, reelDelay: 30, rowDelay: 25 };

// a winner (explosion): pulses `pulses` times (as a win), then shrinks away in `vanish` ms (before turbo)
export const SYMBOL_EXPLODE = { pulses: 2, vanish: 220 };

export const zIndexes = {
	background: {
		backdrop: -3,
		normal: -2,
		feature: -1,
	},
};

export const SCATTER_LAND_SOUND_MAP = {
	1: 'sfx_scatter_stop_1',
	2: 'sfx_scatter_stop_2',
	3: 'sfx_scatter_stop_3',
	4: 'sfx_scatter_stop_4',
	5: 'sfx_scatter_stop_5',
} as const;

// The mascot right of the board (Mascot): the user's grumpy smoking mushroom (IDLE/mushroom_mascot_idle.blend
// as Spine, art-source/mascot-spine.py). How far its `idle` reaches in the skeleton's px, its feet at 0
// (spine-core over the whole 6 s loop: the body's mesh, the smoke stays inside it); how tall it is drawn,
// ground to cap, in main units; its feet at groundY (main units), standing on the forest floor on the
// user's red line (2026-12-16: "make sure his feet ar on the red line": its middle was 80 below the board
// of then, whose bottom was at 580, read off their screenshot by its cells; the soles reach 13 skeleton px
// below the feet; it stays there now the board is the wooden frame); and centred in the room between the
// frame and the main layout's right edge, at least minGap from the frame
export const MASCOT = {
	reach: { left: -488, right: 552, top: 1171 },
	height: 380,
	groundY: 656,
	minGap: 24,
};
