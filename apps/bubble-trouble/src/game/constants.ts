import { quadIn } from 'svelte/easing';

import type { Chest, RawSymbol, SymbolName, SymbolState } from './types';

// a cell of the board, 5 x 4 of them (the user, 2026-12-25: "the game is 5x4 board"), as big as a symbol's
// picture, 256 x 256 px. Everything on the board is in these units, drawn at the board's scale (stateGame boardLayout).
export const SYMBOL_SIZE = 256;

// where the reels' middles are, in cells
export const REEL_PADDING = 0.5;

// initial board (padded top and bottom): about as many premiums as the math's boards show, and no win
const INITIAL_REELS: SymbolName[][] = [
	['L3', 'H4', 'L2', 'L4', 'H1', 'L1'],
	['H3', 'L4', 'H1', 'H1', 'L2', 'L3'],
	['L1', 'H2', 'L3', 'H2', 'L4', 'H3'],
	['H4', 'L1', 'H3', 'L4', 'L2', 'H2'],
	['L2', 'H1', 'L4', 'H4', 'L3', 'H2'],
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

// what the game draws in code: the flat colour until the background is in (Background), the free spins count's tab on the board's
// frame (tab: the board's own blue), and the outline round it and the lettering
export const COLORS = {
	background: 0x0a9bd6,
	tab: 0x021f5e,
	outline: 0x0a0a0c,
};

// The symbols' pictures (Symbol, the rules, the bonus menu's cards), by their keys in assets.ts, the best paying first: the
// premiums are the user's reef fish, a shark, an anglerfish, a piranha and an eel (2026-12-25: "add these 4 premiums they are
// the only for the game"; which pays what isn't said yet), the lows their bubble letters A K Q J ("they are the only non premium
// symbols": there is no 10), the WILD their pufferfish in a frame ("its the main thing in the game", with WILD and the 2x it
// lands with written on it), the free spins symbols their BONUS and SUPER BONUS treasure chests ("add these 2 fs symbol").
export const SYMBOL_PICTURES = {
	H1: 'symbolH1',
	H2: 'symbolH2',
	H3: 'symbolH3',
	H4: 'symbolH4',
	L1: 'symbolL1',
	L2: 'symbolL2',
	L3: 'symbolL3',
	L4: 'symbolL4',
	W: 'symbolW',
	// the free spins symbols (CHESTS): the BONUS chest and the SUPER BONUS chest
	S: 'symbolS',
	SS: 'symbolSS',
} as const satisfies Record<SymbolName, string>;

// The free spins symbols: 3 of them start a bonus, which one goes by how many of each (betModes BONUSES)
const CHEST_NAMES: readonly Chest[] = ['S', 'SS'];
export const CHESTS: ReadonlySet<SymbolName> = new Set(CHEST_NAMES);

// The symbols drawn over the others on the board, the last on top: a chest lands with gold and light that reach past its cell,
// and the WILD bursts out of its frame in its hit
export const SYMBOLS_OVER: readonly SymbolName[] = [...CHEST_NAMES, 'W'];

// The symbols' animations (SymbolSpine), by their skeletons' keys in assets.ts (art-source/premiums-spine.py, letters-spine.py,
// wild-spine.py, fs-spine.py): `land` as one drops into its place, `hit` when it wins, and the premiums', the WILD's and the chests'
// `idle` between them (IDLING); a letter is still then.
export const SYMBOL_SPINES: Record<SymbolName, string> = {
	H1: 'premiumH1',
	H2: 'premiumH2',
	H3: 'premiumH3',
	H4: 'premiumH4',
	L1: 'letterL1',
	L2: 'letterL2',
	L3: 'letterL3',
	L4: 'letterL4',
	W: 'wild',
	S: 'chestS',
	SS: 'chestSS',
};
export const IDLING: ReadonlySet<SymbolName> = new Set([
	'H1',
	'H2',
	'H3',
	'H4',
	'W',
	...CHEST_NAMES,
]);

// how long (s) such a symbol's hit, which starts on the still symbol, takes to take over from where its idle was
export const SYMBOL_HIT_MIX = 0.1;

// how far into its land (ms) a symbol, dropping in, hits the board: its reel starts it so much before it gets to its
// place, so it hits as it does (stateGame landLead)
export const LAND_IMPACT_MS = 100;

// The WILDs (Wilds), in seconds at the game's normal speed, and shares of their size or of the way they go:
export const WILD = {
	// how big its picture is drawn, for each cell it is wide: its frame, 0.96 of that, fills its cells (the user, 2026-12-25: "make the
	// wild a lil bigger"), and two next to each other just touch
	picture: 1.05,
	// so far into its hit he thumps down again, and its multiplier goes up (art-source/wild-spine.py THUMP)
	thump: 0.75,
	// to a new square: one starts `apart` after another; how much its way bends, how far it leans into it (radians) and how much
	// bigger it is on the way (nearer), and it gives a little as it stops
	move: {
		lasts: 0.68,
		apart: 0.05,
		bends: 0.16,
		leans: 0.13,
		lifts: 0.1,
		settles: 0.26,
		gives: 0.045,
	},
	// the bubbles behind it on its way, for each cell it is wide; `spreads`, `rises` and `sizes` in cells
	trail: { each: 16, spreads: 0.34, rises: 0.5, lives: [0.4, 0.8], sizes: [0.05, 0.16] },
	// Into a big one: they draw back and rush together, up to `meets` of the way, and he bursts out of them, `from` of his size to
	// all of it, his hit from `bursts` on. The round goes on so long `after` his thump
	merge: {
		rushes: 0.36,
		drawsBack: 1.3,
		meets: 0.72,
		swells: 0.08,
		grows: 0.3,
		from: 0.62,
		bursts: 0.13,
		after: 0.12,
	},
	// its multiplier, in its skeleton's px (a cell is 256), from its right edge; it jumps as it goes up
	label: { size: 72, maxWidth: 190, pop: { grows: 1.5, upMs: 130, downMs: 260 } },
};

// One more chest behind a symbol (SymbolPop), in seconds at the game's normal speed: the symbol shakes, swelling by `grows`, then
// pops, `bursts` times as big as it goes
export const SYMBOL_POP = {
	shakes: 0.55,
	grows: 0.14,
	turns: 0.09,
	times: 5,
	pops: 0.16,
	bursts: 1.5,
};

// A line win's line (WinLine), in board units and ms at the game's normal speed:
export const WIN_LINE = {
	// the user's line (WinLineStroke) as its picture is (art-source/win-line.py prints it): how long it is in px, its colours, how
	// much of its thickness is the cyan one, and its waves, where its middle is at each crest and hollow. As long as a line over all the
	// reels; a shorter one is as much of it as it needs. As thick as in the picture it would be 6: "make it little thicker"
	stroke: {
		length: 2170,
		thick: 16,
		cyan: { color: 0x00ddd9, share: 0.57 },
		navy: 0x001d50,
		wave: [
			[0, 0],
			[254, -13.3],
			[461, 0.7],
			[728, -20.8],
			[1034, 7.9],
			[1257, -5.8],
			[1524, -21],
			[1761, 0.3],
			[1960, -14.2],
			[2169, 0.4],
		],
	},
	// how far it goes past the middles of its first and last symbols, and how far before a corner it starts to turn
	overhang: 0.3 * SYMBOL_SIZE,
	corner: 130,
	sweepMs: 320,
	popMs: 300,
	fadeMs: 140,
	// what it won, on it: how far past the board's cells it may go, in what steps it is moved off the WILDs, and how far over a big
	// one's edge it goes where it only fits next to it
	amount: {
		size: 0.38 * SYMBOL_SIZE,
		maxWidth: 2.6 * SYMBOL_SIZE,
		past: 0.12 * SYMBOL_SIZE,
		step: 0.1 * SYMBOL_SIZE,
		overWild: 0.12 * SYMBOL_SIZE,
		// one a WILD multiplies says what it won before that and the multiplier first ("$0.40 × 8×"): the × between them and the gaps
		// at its sides, in shares of the size, how wide it may all be, and how far off the line it goes if it would be on a WILD
		times: 0.7,
		gap: 0.26,
		rowWidth: 3.4 * SYMBOL_SIZE,
		offLine: 0.72 * SYMBOL_SIZE,
	},
	// then they run together into what it won, in s: how long they are up, how long they take, and how long that is up at least
	merge: { holds: 0.62, slides: 0.22, settles: 0.55 },
};

// While the line wins are shown what isn't in the line is darker (WinFocus): how bright it is, and how long it takes to get there,
// in ms at the game's normal speed
export const WIN_FOCUS = { dim: 0.38, fadeMs: 160 };

// How big a symbol's picture is drawn, in cells; a chest's a little past its own (the user, 2026-12-26: "the bonus symbol could be
// lil bigger"), over the symbols round it (SYMBOLS_OVER); a WILD's: WILD.picture
export const SYMBOL_PICTURE = 0.96;
export const CHEST_PICTURE = 1.06;
// (its lettering is wider than its cell then: on the outer reels a chest sits this far in, clear of the frame, in cells)
export const CHEST_IN = 0.04;

// The board's frame (BoardFrame): the user's driftwood frame, in its picture's px: the picture's size, the box its wood fills
// (the corals at two of its corners reach past that: BOARD_HIDDEN), and its cells' top left corner and size
// (art-source/board-frame.py prints them). It is drawn at such a size that a cell comes out at SYMBOL_SIZE.
export const BOARD_FRAME = {
	picture: { width: 1502, height: 1330 },
	box: { x: 47, y: 77, width: 1406, height: 1153 },
	grid: { x: 98.9, y: 131.2, cell: 260.7 },
};

// How much of the frame may be out of sight, in its px from its box's edges, past the screen's edges and behind the keys
// (stateGame boardLayout); below 0: how much is kept clear round it there, so the corals show whole: the purple one stands 49
// over the wood at the top right and 13 past its side, the pink one reaches 41 past it at the bottom left
export const BOARD_HIDDEN = { top: -51, bottom: -5, left: -43, right: -15 };

// how far past the cells, at the top and bottom, symbols still show (BoardMask), in board units: up to under the wood, which
// reaches past this where it is thinnest too
export const BOARD_REACH = 26;

// The logo (LogoArt; on the start screen and by the board), in its picture's px (art-source/logo-spine.py prints it): how wide its
// letters are over the whole loop, their middle from its origin, and how far they reach above and below that; `lifted`: how much
// higher the big bubble goes that carries a B away. Its small bubbles fly some 100 px further out on every side
export const LOGO_ART = { width: 1698, shiftX: -3, above: 335, below: 411, lifted: 107 };

// The mascot (Mascot; stateGame mascotLayout), the user's pufferfish, in his picture's px from the middle of his body: how far he and
// his bubbles reach as he idles and blows (art-source/mascot-spine.py prints it), and his tail as he puffs himself up in his moods.
// `idles`: how many times his idle, 8 s, plays before he blows bubbles again, at random from the least to the most, and `blows`
// is when in that he does, in s. `hookBlend`: how long he takes to go over into being hooked (a bonus is won), in s. `surface`:
// how far over him the screen's top is in the picture of his splash (the bonus starts). `moods`: how long he takes to go over
// into one, in s; he is sad after more than so many rounds in a row that won nothing, if so many since the last bonus were a
// miss (playerLuck.ts), and after a bonus that won less than so many times the play amount; mad at one miss in so many. `sounds`:
// what is heard as he is hooked and as he splashes back in, and when in them, in s: a moment before it shows, as the sounds start
// softly; `coveredAfter`: how long after the transition starts its bubbles are over him, in ms
export const MASCOT = {
	reach: { left: 632, right: 900, above: 676, below: 568 },
	idles: [2, 5],
	hookBlend: 0.25,
	blows: 1.87,
	surface: 1002,
	moods: {
		blend: 0.2,
		sadAfter: { deadSpins: 3, misses: 2, bonusUnder: 50 },
		madEvery: 2,
	},
	sounds: {
		hook: [
			{ at: 0.4, name: 'sfx_hook_drop' },
			{ at: 2.68, name: 'sfx_hook_bite' },
			{ at: 2.78, name: 'sfx_hook_yank' },
		],
		splash: [{ at: 0.08, name: 'sfx_splash' }],
		coveredAfter: 700,
	},
} as const;

// The free spins count's sign (FreeSpinCounter), the user's: its size, and the room on it for the text, from its middle
// (art-source/fs-sign.py prints them)
export const FS_SIGN = {
	width: 1019,
	height: 507,
	plank: { x: -0.5, y: 0.5, width: 800, height: 344 },
};
// and its tab where there is no room for the sign, in board units: on the frame's top bar, whose middle is at `beam` (the
// frame's px), at least `gap` under the screen's top
export const COUNTER_TAB = { width: 500, height: 58, textSize: 38, beam: 108, gap: 5 };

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

// A reel with anticipation (one more chest would start free spins) drops its new set in slow motion, as Mushroom
// Maniacs': `slow` times as slow as the others and one symbol after another from the bottom up, each landing
// `symbolGap` reel-steps (reelFallInDelay) after the one under it. From the first such reel on, a reel's first symbol comes
// into view only once the reel before it has all its symbols down, `reelGap` reel-steps later (the user, 2026-12-23: "after
// the last symbol of the reel drops the next reel drops too at the same time, make it drop after").
const SLOW_DROP = { slow: 2.2, symbolGap: 2.8, reelGap: 2 };
// How many times as fast a spin goes once the player presses (hurry.svelte.ts): the slow drop and the usual one (a symbol
// then falls about as fast as in turbo), and what plays on the board: lands, hits, lines, the WILDs' moves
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
