import _ from 'lodash';
import { quadIn } from 'svelte/easing';

import { UI_FONT_FAMILY } from 'constants-shared/fonts';

import type { RawSymbol, SymbolName, SymbolState } from './types';
import { SYMBOL_PICTURES, type PictureSymbol } from './symbolPictures';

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
	H5: { fill: 0x3f9a8a, text: 0xffffff },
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

// how big the symbols drawn as the user's pictures (SYMBOL_PICTURES) are, as parts of a cell, by their fit: the
// lows' stone letters (A K Q J 10) all as tall as `height`, none wider than `width` (the 10 is the widest, 0.96
// at 0.9 tall); the premiums (none yet) bigger, as big as fits the square. The letters were 0.8 tall till the
// user, 2026-12-17: "also make the letters bigger"
export const SYMBOL_PICTURE_FIT = {
	low: { height: 0.9, width: 0.97 },
	high: { height: 0.94, width: 0.94 },
};

// The premiums: the user's framed mushrooms (2026-12-17: "these are the 3 best premium symbol idle animations",
// IDLE/<blend>.blend, then "add these land animation for them", <name>_land.blend, and 2026-12-18 "add these hit
// animations, they dissapear", <name>_hit.blend; as Spine by art-source/premiums-spine.py, each skeleton with its
// `land`, `idle` and `hit`: he reacts, comes closer, pops in a burst, his frame fading away; it ends gone, a
// winner's way out before the tumble, Symbol's explosion). H1 the smoking mascot, H2 the
// chanterelle, H3 the blue oyster, in the order the user listed them (assumed); H4 and H5 are unframed (below). Each
// skeleton's bounds are its 256 px picture's square, its root the middle; the stone frame nearly fills it (its
// bars ~12-243, its moss and bumps 7-248). Drawn PREMIUM_SIZE cells across: as big as they go with no two frames
// overlapping (the user, 2026-12-17: "make the premium symbols bigger doesnt matter if the mushrooms overlap just
// make sure the frames do not"; was 1.05). Column by column over every pairing of the three frames (alpha > 0.05),
// two mascots stacked meet first, at 1.080 (side by side they'd meet at 1.113); at 1.075 ~1 px of 256 is left
// between them. The mushrooms' caps reach over their frames, into the cells round them. `still`: frame 1 of the
// user's sheet, for the rules' pay table.
export const PREMIUM_SIZE = 1.075;

// When a premium's land hits the board (its skeleton's `impact` event, 0.1 s in; the exporter checks it): its
// whole symbol starts 19.4 px of its 256 above its cell, already falling, so the reels (stateGame landLead) and the
// tumble (TumbleBoard) start a landing symbol's land that long before it gets to its place, and it thumps down as
// its reel hits the bottom of its slide (or as it falls into its cell)
export const LAND_IMPACT_MS = 100;

// When a premium's hit bursts (its skeleton's `burst` event, hit_common's FX frame 84; the exporter checks it): he
// has just shrunk away, and the burst flashes out where he was. A hit plays the pop's sound then (before turbo).
// PREMIUM_HIT_MIX: s its hit takes to blend in from wherever its idle was (the winner's skeleton is made anew on the
// board's top layer, so it keeps its idle's place: PremiumSpine)
export const PREMIUM_HIT_BURST_MS = 1383;
export const PREMIUM_HIT_MIX = 0.15;

//
// The WILD (W) is drawn as a premium too (the user, 2026-12-18: "add these 3 animations for the wild": the
// mushroom_wild_drop, _idle and _hit .blends, as Spine by art-source/mushrooms-spine.py): the gold WILD letters in front
// of a white mushroom on its rocks, its `land` the premiums' drop (the letters squashing like jelly), its `idle`
// the word floating and the mushroom swaying, its `hit` the letters popping out like jelly, then the premiums'
// come-closer and pop in a burst (on their frames: PREMIUM_HIT_BURST_MS), ending gone. Its skeleton's bounds are
// its 256 px cell (it fills x 7-248, y 5-253 of it), so it is drawn `size` 1 cell across, within its cell.
//
// H4 and H5 are unframed mushroom symbols the same way (the user, 2026-12-18: "add 1 of each animation,so each
// symbol should have land/hit/idle": <name>_land, <name>_hit and IDLE/<name>_idle .blends; H4 the blue log, H5
// the mossy skull, the user's pick; H5 is new in the placeholder math that day): their mushrooms sway in the idle,
// squash on the land and crouch, spring up and wobble in the hit before the premiums' come-closer and burst. Their
// skeletons' bounds are their 256 px cell too (the log fills x 25-232, y 11-240; the skull x 34-213, y 5-236).
//
// So are the lows' stone letters, L1-L5 = A K Q J 10 (the user, 2026-12-19: "i made hit and land animations for
// the non premiums add them": rock_<x>_land and _hit .blends, as Spine by art-source/mushrooms-spine.py -- letters):
// their `land` the premiums' drop (19.4 px of 256 up, already falling, a small thump and two bounces), their `hit` a
// crouch, a spring and a rock to and fro on the base, then the premiums' come-closer and pop in a burst in the
// letter's own colours (on their frames: PREMIUM_HIT_BURST_MS), ending gone. No idle: at rest each is its setup
// pose, the still. Each is drawn as big as its still was (`size`: its 256 px square at the still's scale,
// SYMBOL_PICTURE_FIT, all as tall; 2026-12-17: "also make the letters bigger"); every letter's art is centred
// in its square, as the still's was. `still`: the still, for the rules.
const letterArt = (symbol: PictureSymbol, skeleton: string, still: string) => {
	const picture = SYMBOL_PICTURES[symbol];
	const fit = SYMBOL_PICTURE_FIT[picture.fit];
	const size = 256 * Math.min(fit.height / picture.height, fit.width / picture.width);
	return { skeleton, still, size };
};

export const PREMIUM_ART: Partial<
	Record<SymbolName, { skeleton: string; still: string; size?: number }>
> = {
	L1: letterArt('L1', 'letterA', new URL('../../assets/symbols/l1.webp', import.meta.url).href),
	L2: letterArt('L2', 'letterK', new URL('../../assets/symbols/l2.webp', import.meta.url).href),
	L3: letterArt('L3', 'letterQ', new URL('../../assets/symbols/l3.webp', import.meta.url).href),
	L4: letterArt('L4', 'letterJ', new URL('../../assets/symbols/l4.webp', import.meta.url).href),
	L5: letterArt('L5', 'letter10', new URL('../../assets/symbols/l5.webp', import.meta.url).href),
	// (H1, the best paying, is the chanterelle and H2 the mascot since the real math, 2026-12-18: the user's pay
	// table has the chanterelle 8 / 3 / 2, the mascot 6 / 2 / 1)
	H1: {
		skeleton: 'premiumChanterelle',
		still: new URL('../../assets/symbols/chanterelle.webp', import.meta.url).href,
	},
	H2: {
		skeleton: 'premiumMascot',
		still: new URL('../../assets/symbols/mascot.webp', import.meta.url).href,
	},
	H3: {
		skeleton: 'premiumOyster',
		still: new URL('../../assets/symbols/oyster.webp', import.meta.url).href,
	},
	H4: {
		skeleton: 'blueLogSymbol',
		still: new URL('../../assets/symbols/blue_log.webp', import.meta.url).href,
		size: 1,
	},
	H5: {
		skeleton: 'mossySkullSymbol',
		still: new URL('../../assets/symbols/mossy_skull.webp', import.meta.url).href,
		size: 1,
	},
	W: {
		skeleton: 'wildSymbol',
		still: new URL('../../assets/symbols/wild.webp', import.meta.url).href,
		size: 1,
	},
};

// The FS symbol, S (the scatter): the user's gold F and S on a stone circle with red mushrooms (2026-12-18: "add
// the fs drop and hit its the bonus symbol", fs_drop.blend and fs_hit.blend, as Spine by art-source/fs-spine.py).
// Its skeleton has a `land` (the premiums' drop: it lands LAND_IMPACT_MS in, the letters squashing like jelly) and a
// `hit`, played when it starts (or adds) free spins: the letters burst out to 1.5x, wobble and snap back. It has no
// idle: both end on its setup pose, the still symbol. Its bounds are the 256 px cell, its root the middle; the
// circle fills 250 px of it, so it is drawn `size` cells across (as tall as the premiums' frames). Its hit plays
// at `hitSpeed` (times the game's speed: turbo still hurries it; the user, 2026-12-18: "make the fs hit
// animation lil slower": 1.15 s as made, 1.44 s at 0.8). `still`: the still symbol, for the rules
export const SCATTER_ART = {
	skeleton: 'fsSymbol',
	size: 1,
	hitSpeed: 0.8,
	still: new URL('../../assets/symbols/fs.webp', import.meta.url).href,
};

// the game's plain text: the UI's font, heavy, with a near-black outline
export const textStyle = (fontSize: number, fill: number = COLORS.white) => ({
	fontFamily: UI_FONT_FAMILY,
	fontSize,
	fontWeight: '800' as const,
	fill,
	align: 'center' as const,
	stroke: { color: COLORS.outline, width: Math.max(2, fontSize * 0.1) },
});

// The reels drop instead of spinning (the user, 2026-12-18: "remove spinning animation just make a new set
// of symbols drop"; Snow Blind's drop, its numbers exactly): a spin's old set falls out of the board, reel
// after reel (reelFallOutDelay ms apart, the bottom symbol first, symbolFallOutInterval ms apart), and the new
// set drops in from above (reelFallInDelay, symbolFallInInterval), speeding up all the way (quadIn) into
// their places with no bounce of their own (their lands: landLead in stateGame). Speeds in px/ms (on
// average). A reel with anticipation drops slower (SLOW_DROP). SPIN_PACE: how many times as slow as Crystal Hollows' first drop (Snow Blind's
// 1.25, its user's pick between 1 "too fast" and 1.5; here 1.4 since the user, 2026-12-18: "make the spin
// tumble slower and the spins slightly slower"). Free spins drop at BONUS_SPIN_PACE (the user, 2026-12-19: "make
// the spins slower in a bonus"). Turbo (SPIN_OPTIONS_FAST) is as it was, in the bonus too.
const SPIN_PACE = 1.4;
const BONUS_SPIN_PACE = 1.8;
const SPIN_OPTIONS_SHARED = {
	reelPaddingMultiplierNormal: 1.25,
	// (an anticipated reel's: slowDrop's)
	reelPaddingMultiplierAnticipated: 1.25,
	symbolFallInBounceSpeed: 0.15,
	symbolFallInBounceSizeMulti: 0,
	symbolFallInEasing: quadIn,
	symbolFallOutEasing: quadIn,
};

const spinOptionsAtPace = (pace: number) => ({
	...SPIN_OPTIONS_SHARED,
	reelFallOutDelay: 60 * pace,
	reelFallInDelay: 90 * pace,
	symbolFallOutSpeed: 3.2 / pace,
	symbolFallOutInterval: 20 * pace,
	symbolFallInSpeed: 2.6 / pace,
	symbolFallInInterval: 40 * pace,
});

export const SPIN_OPTIONS_DEFAULT = spinOptionsAtPace(SPIN_PACE);
export const SPIN_OPTIONS_BONUS = spinOptionsAtPace(BONUS_SPIN_PACE);

export const SPIN_OPTIONS_FAST = {
	...SPIN_OPTIONS_SHARED,
	reelFallOutDelay: 60,
	reelFallInDelay: 90,
	symbolFallOutSpeed: 6,
	symbolFallOutInterval: 0,
	symbolFallInSpeed: 5,
	symbolFallInInterval: 10,
};

// Reels with anticipation don't wait with a glowing column any more (the user, 2026-12-19: "remove reel
// anticipation and just make the symbols drop slower"): their new sets drop in slow motion, `slow` times as
// slow as the spin's other reels (at the base game's or the bonus's pace, turbo or not), and one symbol
// after another (the user, 2026-12-20: "during reel anticipation make the symbols come one by one"): the
// bottom one first, each next one landing `symbolGap` reel-steps (~0.35 s in the base game) after the one
// under it, coming into view after that one has landed (symbolFallInOneByOne). The first such reel starts
// when a reel would anyway (its first symbol shows ~0.2 s after the reel before it has landed: the slow
// fall's first part is above the board); a next one starts when the one before has all its symbols in
// (its rows times symbolGap later, instead of 1.25 reel-steps). Base game, anticipation on the last two
// reels: the last symbol down ~3.5 s after the first reel set off (none: ~1.4 s; slow, all at once: ~2.4 s;
// the column's wait was ~1.9 s more a reel).
export const SLOW_DROP = { slow: 2.2, symbolGap: 2.8 };

export const slowDrop = (
	options: typeof SPIN_OPTIONS_DEFAULT,
	{ followsSlowReel }: { followsSlowReel: boolean },
) => ({
	...options,
	symbolFallInSpeed: options.symbolFallInSpeed / SLOW_DROP.slow,
	symbolFallInInterval: options.reelFallInDelay * SLOW_DROP.symbolGap,
	symbolFallInOneByOne: true,
	reelPaddingMultiplierAnticipated: followsSlowReel
		? BOARD_DIMENSIONS.y * SLOW_DROP.symbolGap
		: options.reelPaddingMultiplierNormal,
});

// The board's dip as a spin starts (boardNudge.svelte.ts; the user, 2026-12-19: "make the board go down a
// little when spinning like in snowblind": Snow Blind's numbers): down `distance` (board units: 8% of a cell)
// and back in one smooth move of durationMs (at the game's speed), the first `down` of it going down; a spin's
// own start doesn't dip again within pressWindowMs of a press.
export const BOARD_NUDGE = { distance: SYMBOL_SIZE * 0.08, durationMs: 420, down: 0.3, pressWindowMs: 3000 };

// How the board tumbles after a hit (TumbleBoard; Snow Blind's): `pause` ms after the winners have gone, every
// symbol above an empty cell falls into its new place, speeding up all the way (quadIn), taking `cell` ms to
// fall one cell (longer falls take longer, by the root of the distance), the reels from the left reelDelay ms
// apart and in each the lowest first, rowDelay ms apart; each reel thuds as its first symbol lands. All of it
// TUMBLE_PACE times Snow Blind's (the user, 2026-12-18: "make the spin tumble slower"; turbo divides it as before).
const TUMBLE_PACE = 1.5;
export const TUMBLE_FALL = {
	pause: 120 * TUMBLE_PACE,
	cell: 240 * TUMBLE_PACE,
	reelDelay: 30 * TUMBLE_PACE,
	rowDelay: 25 * TUMBLE_PACE,
};

// The WILD a hit leaves (TumbleBoard's tumbleBoardWildAppear; the math: one in a random cell of the hit's,
// game_executables.tumble_board): once the winners have gone it plays its `spawn` in its cell (the user's
// mushroom_wild_spawn.blend, 2026-12-19: "add this wild mushroom spawn animation"; art-source/mushrooms-spine.py):
// sparkles spiral in and gather, it goes poof `poof` ms in (its sound then; the skeleton's `poof` event, checked
// by the exporter), grows out of the poof, overshoots and settles, on the still from 1.37 s (1.48 s long; then its
// idle). Everything starts falling `tumbleAfter` ms in, as it springs back from the overshoot (its last wobble goes
// on meanwhile). (ms before turbo: turbo plays it all faster.) It doesn't drop in from the top (the user,
// 2026-12-18: "it appears, doesnt fall down"), but then falls with the others into any empty cell below it
// (2026-12-19: "make sure it falls down if it can").
export const WILD_SPAWN = { poof: 383, tumbleAfter: 850 };

// a winner (explosion): pulses `pulses` times (as a win), then shrinks away in `vanish` ms (before turbo); a premium
// plays its hit instead (PREMIUM_ART)
export const SYMBOL_EXPLODE = { pulses: 2, vanish: 220 };
// A win of a hit's several shown on its own: how long its symbols stay lit, still (ms before turbo), about
// till HitWin's multiplier merge has run together (2026-12-19: it was a pulse, 2 x 2 x 200 ms)
export const SYMBOL_WIN_HOLD = 900;

// A hit's wins one at a time (bookEventHandlerMap winInfo; the user, 2026-12-18: "make each hit easier to see /
// more clearer, one at a time, other symbols become darker"): while they're shown, the symbols not in the win
// showing are darker, `dim` their brightness (a grey tint, ReelSymbol), fading over `fade` ms (before turbo).
export const WIN_FOCUS = { dim: 0.38, fade: 160 };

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

// each reel's set landing (and its first symbol tumbling in), left to right: Snow Blind's soft, muffled
// pat, a hair apart per reel (scripts/generate-sounds.mjs; the user, 2026-12-19: "take some sounds from
// snowblind like the symbols tumbling")
export const REEL_STOP_SOUNDS = [
	'sfx_reel_stop_1',
	'sfx_reel_stop_2',
	'sfx_reel_stop_3',
	'sfx_reel_stop_4',
	'sfx_reel_stop_5',
] as const;

// The mascot right of the board (Mascot, stateGame mascotLayout): the user's grumpy smoking mushroom
// (IDLE/mushroom_mascot_idle.blend as Spine, now with his big win and shocked reactions in the skeleton too:
// art-source/mascot-spine.py). How far its `idle` reaches in the
// skeleton's px, its feet at 0 (spine-core over the whole 6 s loop: the body's mesh, the smoke stays inside
// it); how tall it is drawn, ground to cap, in main units (2026-12-17: "make the mushroom mascot bigger",
// was 380); its feet at groundY (main units), on the forest floor just above the UI bar's top, and
// fromFrame right of the frame's right edge (its cap reaches over the frame: it is drawn in front of the
// board since 2026-12-18, "make the character be on top of the board"). Both from the user's blue line, 2026-12-18 ("the characters feet on the blue line", two
// strokes where his feet go, drawn on a 2.28 : 1 screen with the board then moved to the middle: his feet
// ~103 units right and ~7 lower; it was the red line of 2026-12-16, 656). Where the screen is too narrow
// for the board in the middle, the board moves left to keep him that far from it, his cap's edge at most
// edgeOver past the screen's right edge (as on 16 : 9 since 2026-12-17's "move slightly to the right").
// groundInPicture: the background picture's row (its px, 1671 x 941) his feet were on there, on the dirt just
// behind the big mossy boulder at its bottom right, his right boot's sole at the boulder's top: on narrower
// screens (Stake's 16 : 9 frame) groundY was lower in the picture, his boots on the boulder's front ("the
// mascot is floating", 2026-12-20), so his feet never stand lower in it than that row (stateGame
// mascotLayout); he is then drawn smaller if need be, his cap at least minTop down (main units: room for
// the logo above him at its full size on 16 : 9, LOGO.right: its top 10, ~121 tall, 16 over his cap).
export const MASCOT = {
	reach: { left: -488, right: 552, top: 1171 },
	height: 480,
	groundY: 663,
	groundInPicture: 711,
	minTop: 147,
	fromFrame: 136,
	edgeOver: 10,
};

// The free spins count's sign (FreeSpinCounter): the user's mossy wooden sign (2026-12-19: "add this as the
// spin count sign"; art-source/fs-sign.py). Its picture's size, and where the count goes on it: the plank
// between its nails, under its moss (its middle and size as fractions of the picture)
export const FS_SIGN = {
	width: 1024,
	height: 383,
	slot: { x: 0.49, y: 0.5, width: 0.62, height: 0.7 },
};

// The logo (Logo, LoadingScreen): the user's MUSHROOM MANIACS (2026-12-18, IDLE/mushroom_maniacs_idle.blend as
// Spine, art-source/logo-spine.py: its letters floating, the two big mushrooms swaying behind them). What shows
// of it over its whole loop, in the skeleton's px (its origin is the middle of the user's 2063 x 873 frames,
// measured from them: alpha over 8/255): how wide, how far the middle of that is right of the origin, and how
// far it reaches above and below the origin
export const LOGO_ART = { width: 1989, shiftX: -2, above: 381.5, below: 358.5 };
