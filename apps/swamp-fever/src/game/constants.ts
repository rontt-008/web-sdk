import { quadIn } from 'svelte/easing';

import type { RawSymbol, SymbolName, SymbolState } from './types';

// a cell of the board, 5 x 5 of them (the user, 2026-12-22: "rework the game so the board is 5x5 and fits the
// symbols perfect"), as big as a symbol's picture, 256 x 256 px. Everything on the board is in these units, drawn at
// the board's scale (stateGame boardLayout).
export const SYMBOL_SIZE = 256;

// where the reels' middles are, in cells
export const REEL_PADDING = 0.5;

// initial board (padded top and bottom): about as many premiums as the math's boards show, and no win
const INITIAL_REELS: SymbolName[][] = [
	['L3', 'H4', 'H4', 'L5', 'H1', 'L1', 'H3'],
	['H3', 'L4', 'H1', 'H1', 'L2', 'L3', 'H4'],
	['L5', 'H2', 'H2', 'L3', 'L4', 'L1', 'H3'],
	['H4', 'L1', 'H3', 'H3', 'L5', 'H2', 'L4'],
	['L2', 'H1', 'L4', 'H4', 'L5', 'H2', 'L3'],
];
export const INITIAL_BOARD: RawSymbol[][] = INITIAL_REELS.map((reel) =>
	reel.map((name) => ({ name })),
);

export const BOARD_DIMENSIONS = { x: INITIAL_BOARD.length, y: INITIAL_BOARD[0].length - 2 };

export const BOARD_SIZES = {
	width: SYMBOL_SIZE * BOARD_DIMENSIONS.x,
	height: SYMBOL_SIZE * BOARD_DIMENSIONS.y,
};

export const INITIAL_SYMBOL_STATE: SymbolState = 'static';

// what the game draws in code: behind the background's picture, the free spins count's tab, and what is outlined
export const COLORS = {
	background: 0x16201b,
	board: 0x101116,
	outline: 0x0a0a0c,
};

// The symbols' pictures (Symbol, the rules, the bonus menu's cards), by their keys in assets.ts (art-source/symbols.py,
// fs-spine.py), all the user's, the best paying first (their pay table, 2026-12-23): the heron, the lotus, the fireflies and
// the cattails (2026-12-22: "add the 4 premium symbols"), then the wooden A K Q J 10 ("heres the new letter symbols").
export const SYMBOL_PICTURES = {
	H1: 'symbolH1',
	H2: 'symbolH2',
	H3: 'symbolH3',
	H4: 'symbolH4',
	L1: 'symbolL1',
	L2: 'symbolL2',
	L3: 'symbolL3',
	L4: 'symbolL4',
	L5: 'symbolL5',
	// the fly, only in the free spins (the user, 2026-12-22: "only drop these in a bonus"). It pays nothing: the frog WILD
	// catches it (FrogWild).
	F: 'symbolF',
	// the golden fly, a rare one there, and the FEATURE SPIN's: the frog WILD grows to 3 x 3 cells with it (the user,
	// 2026-12-23: "add this golden fly to the game that is rare and when hits it makes the 2x2 a 3x3")
	G: 'symbolG',
	// the scatter: the user's FS symbol (2026-12-23: "add these", swamp_fs_land and swamp_fs_hit)
	S: 'symbolS',
} as const satisfies Record<SymbolName, string>;

// Their animations (SymbolSpine; the user, 2026-12-22: "add a hit and land animation for each letter", "add the 4
// premium symbols with their hit, land, idle animations"), by their skeletons' keys in assets.ts
// (art-source/premiums-spine.py, letters-spine.py, fs-spine.py): `land` as it drops into its place, `hit` when it wins (the
// FS symbol's: when free spins start or are added), and between them the premiums' and the fly's `idle` (IDLING; the
// letters and the FS symbol are still).
export const SYMBOL_SPINES: Record<SymbolName, string> = {
	H1: 'premiumH1',
	H2: 'premiumH2',
	H3: 'premiumH3',
	H4: 'premiumH4',
	L1: 'letterL1',
	L2: 'letterL2',
	L3: 'letterL3',
	L4: 'letterL4',
	L5: 'letterL5',
	F: 'fly',
	G: 'goldFly',
	S: 'fs',
};
// the flies: they win nothing, so they have no hit
export const FLIES: ReadonlySet<SymbolName> = new Set(['F', 'G']);
export const IDLING: ReadonlySet<SymbolName> = new Set(['H1', 'H2', 'H3', 'H4', ...FLIES]);

// how far into its land (ms) a symbol, dropping in, hits the board: its reel starts it so much before it gets to its
// place, so it hits as it does (stateGame landLead)
export const LAND_IMPACT_MS = 100;

// how long (s) a premium's hit, which starts on the still symbol, takes to take over from where its idle was
export const SYMBOL_HIT_MIX = 0.1;

// The frog WILD (FrogWild), in board units and seconds at the game's normal speed:
export const FROG_WILD = {
	// his picture (512 px for 2 x 2 cells) this big: as far from his square's edges as a symbol's from its cell's (once he is
	// 3 x 3, it and all below that is drawn on him are that much bigger)
	picture: 0.98,
	// how fast he falls onto the board, on average: as the symbols do in the free spins (SPIN_OPTIONS_BONUS)
	fallSpeed: 3000,
	// how far into his land, and into his arrival at a fly's square, the round goes on (he is down, the rest is his to
	// finish), and he is ready for a (next) fly; and how far into his arrival he gulps the last one down, and has it down for a
	// win (his head tucked in, his eyes shut: his win starts with a crouch like it)
	landed: { goOn: 0.6, ready: 1 },
	caught: { goOn: 26 / 60, gulp: 71 / 60, win: 77 / 60, ready: 96 / 60 },
	// A win: from what he does into it; how far into it the next one may start (as long as a letter's hit: he is down again,
	// what is left is his smug look), and he is ready for a fly
	won: { mix: 0.1, goOn: 64 / 60, ready: 80 / 60 },
	// from his idle into the shot
	shotMix: 0.1,
	// his tongue (FrogWildTongue), in his picture's px where his head is as big as at rest: how thick its strip is; how long its
	// root is, at most and where there is little room, and how soon it is as thin as the strip; and the tongue drawn in his
	// mouth it grows out of, an ellipse: its middle from the point the .blends give (the bone `tongue`), half as wide as it may
	// start there, half as high, and half as wide where it goes down over his lip.
	// And its picture as art-source/frog-tongue.py prints it: how long its root, the strip kept after it and its tip are, how
	// much of the tip goes past the fly's middle, how thick its strip is, how high it is, how far down the strip's middle is,
	// and from where to where it is plain pink
	tongue: {
		width: 54,
		root: { long: 100, least: 48, curve: 2.3 },
		drawn: { x: 3, y: 29, wide: 58, high: 10, wideDown: 30 },
		picture: {
			root: 112,
			between: 16,
			tip: 180,
			past: 82,
			thick: 67,
			height: 96,
			middle: 48.5,
			plain: [36, 71],
		},
	},
	// how big the fly is as it gets into his mouth, as a share of its size on the board (FLY_GROWN)
	swallowed: 0.34,
	// He grows with a golden fly (the user, 2026-12-23: "when hits it makes the 2x2 a 3x3"), `at` into his arrival, as it goes
	// down into his belly: he crouches a little (`dip` of his size, that long), then swells up over his new square, a
	// little past it and back, that long; it is his `downAfter` into that, and the round goes on once he is done
	grow: { at: 1.38, dip: 0.07, dipFor: 0.14, swellFor: 0.42, downAfter: 0.16, goOn: 0.75 },
	// his multiplier going up: how big it jumps
	pop: { grows: 1.45 },
	// what is written on him, over his tongue, in his picture's px from its middle: WILD big across his belly, under his
	// mouth, and his multiplier below it (the user, 2026-12-23: "make the wild text bigger and more centerd and put the
	// multi below it"), in front of it (the same day: "make the multi on the toad be over the wild text and move the wild
	// text couple pixels up")
	label: {
		wild: { x: 0, y: 80, size: 134, maxWidth: 440 },
		multiplier: { x: 0, y: 196, size: 100, maxWidth: 330 },
	},
};

// The frog by the board taking a symbol off it (FrogSteal; the user, 2026-12-23: "add this suck animation for the mascot ...
// after the spin sometimes when u get 2 fs symbols, it hits a random symbol with the tongue ... and behind it is a fs symbol
// which results a bonus"), in seconds at the game's normal speed, from the start of his `tongue` animation
// (art-source/frog-spine.py):
export const FROG_STEAL = {
	// from his idle into it
	mix: 0.15,
	// As he moves for it in the user's frog_tongue.blend: his tongue starts out of his mouth, is on the symbol, starts back
	// with it (the FS symbol behind it is seen), and is all in; his mouth shuts on it, and he gulps it down
	at: {
		out: 35 / 60,
		hit: 40 / 60,
		pull: 58 / 60,
		in: 64 / 60,
		bite: 66 / 60,
		gulp: 131 / 60,
	},
	// his tongue (FrogTongue), in his art's px: how thick its strip is where his head is as big as at rest, how far back in his
	// mouth it starts (its picture's px), and its picture as art-source/frog-tongue.py prints it: how long its root in his
	// mouth and its tip are, how much of the tip goes past the symbol's middle, how thick its strip is, and how far down that's
	// middle is (a share of the picture's height)
	tongue: {
		width: 84,
		back: 40,
		picture: { root: 128, tip: 180, past: 82, thick: 67, middle: 48.5 / 96 },
	},
	// the symbol on it: how much it gives as the tongue slaps onto it, for how long, how far it comes loose while he pulls,
	// in cells, trembling, and how big it is as it gets into his mouth
	slap: { gives: 0.1, lasts: 0.16 },
	loose: { by: 0.07, trembles: 0.012, times: 13 },
	swallowed: 0.34,
	// where he isn't on the lily pad he comes in from the side just for this (stateGame frogPeekLayout): how long that takes,
	// when he goes again, and how long that takes
	peek: { in: 0.3, out: 1.75, outFor: 0.28 },
};

// The frog by the board as the free spins are won (FrogSpine): from what he is doing into his laugh, s
export const FROG_WIN = { mix: 0.15 };
// ... and as the player is out of luck, from his idle into his sigh: after more than this many rounds in a row that won nothing,
// if this many since the last bonus were a bait (losingStreak.ts); and after a bonus that won less than this many times the bet
export const FROG_SAD = { mix: 0.3, deadSpins: 3, baits: 2, bonusUnder: 50 };
// ... and asleep (frogSleep.ts), in seconds:
export const FROG_SLEEP = {
	// once the player has done nothing for this long, with no round or autoplay on
	after: 10,
	// at random, in the base game: how far apart, and for how many breaths (one is his `asleep` once)
	nap: { every: [60, 180], breaths: [1, 3], breath: 4 },
	// from his idle into it, and from it into waking up
	mix: { fall: 0.4, wake: 0.15 },
	// where he has his eyes shut for a moment: he can go over from one to another there
	shut: { fall_asleep: 106 / 60, idle: 46 / 30, sad: 20 / 60 },
	// from here on in his `fall_asleep` they stay shut
	asleepFrom: 181 / 60,
	// The user's lists (frog_sleep's README: his head is as low there): up to which frame, from which one of `wake_up` on
	// (all 60 a second, from 0)
	wakeFrom: {
		fall_asleep: [
			[185, 8],
			[190, 7],
			[196, 6],
			[201, 5],
			[206, 4],
			[212, 3],
			[220, 2],
			[223, 0],
			[254, 2],
			[Infinity, 0],
		],
		asleep: [
			[1, 0],
			[9, 1],
			[19, 2],
			[31, 3],
			[45, 4],
			[63, 5],
			[87, 6],
			[131, 7],
			[161, 6],
			[183, 5],
			[201, 4],
			[217, 3],
			[231, 2],
			[Infinity, 0],
		],
	},
} as const;

// A line win's line (WinLine), in board units and ms at the game's normal speed:
export const WIN_LINE = {
	// the user's picture (WinLineStroke), as art-source/win-line.py prints it, and how big a px of it is
	picture: { width: 176, height: 85, end: 84, light: 27 },
	scale: 0.9,
	// how far it goes past the middles of its first and last symbols, and how far before a corner it starts to turn
	overhang: 0.3 * SYMBOL_SIZE,
	corner: 60,
	sweepMs: 320,
	popMs: 300,
	fadeMs: 140,
	// what it won, on it: how far past the board's cells it may go, and over the frog WILD's frame where it only fits next
	// to him
	amount: {
		size: 0.44 * SYMBOL_SIZE,
		maxWidth: 2.6 * SYMBOL_SIZE,
		past: 0.18 * SYMBOL_SIZE,
		overFrog: 0.12 * SYMBOL_SIZE,
	},
};

// How big a symbol's picture is drawn, in cells: the user's fill theirs to 5 px from its edges, so a little less than
// the cell leaves about as much between two of them as between them and the frame's wood.
export const SYMBOL_PICTURE = 0.96;
// The flies' are drawn so much bigger, a little past its cell and over its neighbours: in its picture it is small, some
// room round it (the user, 2026-12-23: "make the fly alot bigger")
// (the golden one's picture is fuller; it is a little bigger still)
export const FLY_GROWN = { F: 1.6, G: 1.35 };
// What reaches over its neighbours on the board, the later the higher (BoardBase): the FS symbol's land, its light and the
// rings on its water, and the fly
export const SYMBOLS_OVER: readonly SymbolName[] = ['S', 'F', 'G'];

// The board's frame (BoardFrame): the user's wooden one round a teal panel (2026-12-22: "heres the board"),
// board-wood.webp and board-panel.webp from art-source/board-frame.py, which prints this. In the picture's px:
// its size, the box its solid part fills, and its cells' top left corner and size (as big as fit its opening).
// The picture is drawn so much bigger that a cell comes out at SYMBOL_SIZE.
export const BOARD_FRAME = {
	picture: { width: 1792, height: 1792 },
	box: { x: 44, y: 28, width: 1706, height: 1719 },
	grid: { x: 182, y: 188, cell: 286 },
};

// How much of the frame's wood may be out of sight, in the picture's px from its box's edges: past the screen's
// edges and behind the keys (stateGame boardLayout; the user, 2026-12-22: "make the board and symbols as big as u
// can"). The wood is some 90 px thick there, its waving outer edge up to 90 px in from the box's: about half of it
// still shows all round, and the symbols always do whole; at the top a little more, so the top row's letters stay on
// the screen as they jump up at a win (up to 84 board units over their cells, the J's).
export const BOARD_HIDDEN = { top: 66, bottom: 60, side: 66 };

// how far past the cells, at the top and bottom, symbols still show (BoardMask), in board units: the opening's
// waving edge is up to 40 away, and the wood round it reaches past this
export const BOARD_REACH = 44;

// The frog on the big lily pad (Frog, stateGame frogLayout): how big he is drawn, in the background picture's px
// for one of his art's, and where his skeleton's origin (between his feet, on the line they stand on) is from the
// pad's middle, in the picture's px: his feet on the leaf, on both sides of its notch.
export const FROG = { scale: 0.35, x: -15, y: 24 };

// The logo (Logo, LoadingScreen): what shows of it over its whole loop, in its art's px: how wide it is, its middle from
// the skeleton's origin, and how far it reaches above and below that (art-source/logo-spine.py prints this)
export const LOGO_ART = { width: 1498, shiftX: -17, above: 420.5, below: 413.5 };

// The free spins count's sign (FreeSpinCounter): the user's (static/assets/fs-sign.webp, art-source/fs-sign.py prints its
// size), and the plank's even middle, for the text, in its px from its middle
export const FS_SIGN = {
	width: 768,
	height: 384,
	plank: { x: -4, y: -10, width: 500, height: 204 },
};
// and its tab where there is no room for the sign, in board units: on the frame's top beam, whose middle is at `beam` (the
// picture's px), at least `gap` under the screen's top
export const COUNTER_TAB = { width: 532, height: 70, textSize: 46, beam: 122, gap: 6 };

// the size the texts over the board (wins, free spins) go by, in board units: a quarter of the board
export const TEXT_SIZE = BOARD_SIZES.width / 4;

// More free spins won during them (FreeSpinsAdded): how many pops up, how long that is up in all, and it fades out; ms at the
// game's normal speed
export const FREE_SPINS_ADDED = { popMs: 350, staysMs: 1800, fadeMs: 250 };

// The reels drop instead of spinning (the user, 2026-12-22: "remove the spin animation just have the symbol fall"), with
// Mushroom Maniacs' drop, its numbers exactly: a spin's old set falls out of the board, reel after reel (reelFallOutDelay
// ms apart, the bottom symbol first, symbolFallOutInterval ms apart), and the new set falls in from above
// (reelFallInDelay, symbolFallInInterval), speeding up all the way (quadIn) into its places with no bounce of the reel's
// own (the symbols land with theirs: landLead in stateGame). Speeds in board units a ms, on average: that game's are for
// cells of 120. DROP_PACE: how many times as slow as at 1; free spins drop at BONUS_DROP_PACE; turbo (SPIN_OPTIONS_FAST) is
// the same in both.
const DROP_SPEED = SYMBOL_SIZE / 120;
const DROP_PACE = 1.4;
const BONUS_DROP_PACE = 1.8;
const SPIN_OPTIONS_SHARED = {
	reelPaddingMultiplierNormal: 1.25,
	// (an anticipated reel's: slowDrop's)
	reelPaddingMultiplierAnticipated: 1.25,
	symbolFallInBounceSpeed: 0.15 * DROP_SPEED,
	symbolFallInBounceSizeMulti: 0,
	symbolFallInEasing: quadIn,
	symbolFallOutEasing: quadIn,
};

const spinOptionsAtPace = (pace: number) => ({
	...SPIN_OPTIONS_SHARED,
	reelFallOutDelay: 60 * pace,
	reelFallInDelay: 90 * pace,
	symbolFallOutSpeed: (3.2 * DROP_SPEED) / pace,
	symbolFallOutInterval: 20 * pace,
	symbolFallInSpeed: (2.6 * DROP_SPEED) / pace,
	symbolFallInInterval: 40 * pace,
});

export const SPIN_OPTIONS_DEFAULT = spinOptionsAtPace(DROP_PACE);
export const SPIN_OPTIONS_BONUS = spinOptionsAtPace(BONUS_DROP_PACE);

export const SPIN_OPTIONS_FAST = {
	...SPIN_OPTIONS_SHARED,
	reelFallOutDelay: 60,
	reelFallInDelay: 90,
	symbolFallOutSpeed: 6 * DROP_SPEED,
	symbolFallOutInterval: 0,
	symbolFallInSpeed: 5 * DROP_SPEED,
	symbolFallInInterval: 10,
};

// A reel with anticipation (one more scatter would start free spins) drops its new set in slow motion, as Mushroom
// Maniacs': `slow` times as slow as the others and one symbol after another from the bottom up, each landing
// `symbolGap` reel-steps (reelFallInDelay) after the one under it. From the first such reel on, a reel's first symbol comes
// into view only once the reel before it has all its symbols down, `reelGap` reel-steps later (the user, 2026-12-23: "after
// the last symbol of the reel drops the next reel drops too at the same time, make it drop after").
const SLOW_DROP = { slow: 2.2, symbolGap: 2.8, reelGap: 2 };
// How many times as fast a spin goes once the player presses (hurry.svelte.ts): the slow drop and the usual one (a symbol
// then falls about as fast as in turbo), and what plays on the board: lands, hits, lines, the frog WILD
export const HURRY = { anticipation: 5, drop: 3, play: 4 };

type DropOptions = typeof SPIN_OPTIONS_DEFAULT & { symbolFallInOneByOne?: boolean };

export const slowDrop = (options: DropOptions): DropOptions => ({
	...options,
	symbolFallInSpeed: options.symbolFallInSpeed / SLOW_DROP.slow,
	symbolFallInInterval: options.reelFallInDelay * SLOW_DROP.symbolGap,
	symbolFallInOneByOne: true,
});

// When a reel's bottom symbol comes into view and when its top one is down, in ms after the reel's set starts to fall in.
// (createReelForCascading: they all fall the reel's length less half a cell, the bottom one from two cells over the board,
// `symbolFallInInterval` apart, the bottom one an interval in, or at once if they fall one by one.)
const dropTimes = (options: DropOptions) => {
	const cells = BOARD_DIMENSIONS.y + 1.5;
	const lasts = (cells * SYMBOL_SIZE) / options.symbolFallInSpeed;
	const outOfView = 1.5 - BOARD_REACH / SYMBOL_SIZE;
	const first = options.symbolFallInOneByOne ? 0 : options.symbolFallInInterval;
	return {
		// (quadIn: how far it has fallen is the share of the time, squared)
		inView: first + lasts * Math.sqrt(outOfView / cells),
		down: first + options.symbolFallInInterval * (BOARD_DIMENSIONS.y - 1) + lasts,
	};
};

// The options of a reel that waits for the one before it (`previous`: its options; `atOnce`: in turbo it started with the
// spin, no reel-steps in): how much later it starts, in reel-steps
export const dropAfter = (
	options: DropOptions,
	{ previous, atOnce }: { previous: DropOptions; atOnce: boolean },
): DropOptions => {
	const wait = dropTimes(previous).down - dropTimes(options).inView;
	const steps = wait / options.reelFallInDelay + SLOW_DROP.reelGap + (atOnce ? 1 : 0);
	return {
		...options,
		reelPaddingMultiplierNormal: steps,
		reelPaddingMultiplierAnticipated: steps,
	};
};

// The board's dip as a spin starts (boardNudge.svelte.ts), Mushroom Maniacs' numbers: down `distance` (board units: 8% of
// a cell) and back in one smooth move of durationMs (at the game's speed), the first `down` of it going down; a spin's own
// start doesn't dip again within pressWindowMs of a press.
export const BOARD_NUDGE = {
	distance: SYMBOL_SIZE * 0.08,
	durationMs: 420,
	down: 0.3,
	pressWindowMs: 3000,
};

export const zIndexes = {
	background: {
		backdrop: -3,
		normal: -2,
		frog: -1,
	},
};

export const SCATTER_LAND_SOUND_MAP = {
	1: 'sfx_scatter_stop_1',
	2: 'sfx_scatter_stop_2',
	3: 'sfx_scatter_stop_3',
	4: 'sfx_scatter_stop_4',
	5: 'sfx_scatter_stop_5',
} as const;

// each reel's set landing, left to right
export const REEL_STOP_SOUNDS = [
	'sfx_reel_stop_1',
	'sfx_reel_stop_2',
	'sfx_reel_stop_3',
	'sfx_reel_stop_4',
	'sfx_reel_stop_5',
] as const;
