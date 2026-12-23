import _ from 'lodash';

import config from './config';
import type { GameType, PictureSymbol, RawSymbol, SymbolState } from './types';

// The frame round the board (BoardFrame): the user's cloud frame round a lavender swirl panel
// (art-source/grid.png, as static/assets/grid.webp under the reels and grid-front.webp, its clouds only,
// over them; both by art-source/board-art.py). Its size in px, where the 6 reels go in it (`cells`, as
// the script prints them: the whole inside of the panel, its rounded corners and the swirls at its
// sides covering the reels' edges) and the panel's bounding box (`panel`: as far as the reels can be
// seen under the clouds). The picture is drawn at the scale that makes the cells the board's size, so
// FRAME is where it goes in board units, from the reels' top left corner.
export const GRID_ART = {
	width: 1448,
	height: 1086,
	cells: { x: 76, y: 132, width: 1290, height: 852 },
	panel: { x: 63, y: 95, width: 1322, height: 914 },
};

// The board, in board units (scaled to fit the screen: stateGame boardLayout): 6 reels REEL_WIDTH wide
// and REEL_HEIGHT tall (the frame's cells' shape). Every spin each reel shows 2 to MAX_ROWS symbols (the
// math draws its height), each as tall as the reel's height shares out (rowHeight), drawn as big as fits
// in that and the reel's width (ReelSymbol). What spins by between two boards always goes SPIN_ROWS to a
// reel (cells about as tall as wide), whatever the reel showed or will show: so the last spin's sizes
// leave with its board, and each reel's new height shows as it lands.
export const MAX_ROWS = Math.max(...config.numRows);
export const SPIN_ROWS = 4;
export const REEL_WIDTH = 110;
export const REEL_HEIGHT = (REEL_WIDTH * GRID_ART.cells.height * config.numReels) / GRID_ART.cells.width;

export const BOARD_DIMENSIONS = { x: config.numReels, y: MAX_ROWS };

export const BOARD_SIZES = {
	width: REEL_WIDTH * BOARD_DIMENSIONS.x,
	height: REEL_HEIGHT,
};

// the middle of a reel's column, across the board
export const getSymbolX = (reelIndex: number) => REEL_WIDTH * (reelIndex + 0.5);
// a symbol's height on a reel showing this many
export const rowHeight = (rows: number) => REEL_HEIGHT / rows;
// a symbol's height: by how many its reel shows (RawSymbol rows), or as what spins by
export const symbolHeight = (symbol: RawSymbol) => rowHeight(symbol.rows ?? SPIN_ROWS);
// a board's ways: its reels' heights multiplied
export const countWays = (rows: number[]) => rows.reduce((ways, n) => ways * n, 1);

const FRAME_SCALE = BOARD_SIZES.width / GRID_ART.cells.width;
export const FRAME = {
	x: -GRID_ART.cells.x * FRAME_SCALE,
	y: -GRID_ART.cells.y * FRAME_SCALE,
	width: GRID_ART.width * FRAME_SCALE,
	height: GRID_ART.height * FRAME_SCALE,
	scale: FRAME_SCALE,
};

// the board's window (BoardMask), board units: the panel, a little past the reels' top and bottom, so a
// spinning or dropping symbol slides under the clouds rather than being cut at a straight edge
export const WINDOW = {
	x: (GRID_ART.panel.x - GRID_ART.cells.x) * FRAME_SCALE,
	y: (GRID_ART.panel.y - GRID_ART.cells.y) * FRAME_SCALE,
	width: GRID_ART.panel.width * FRAME_SCALE,
	height: GRID_ART.panel.height * FRAME_SCALE,
};

// The symbols (Symbol): the user's pictures (art-source/symbols.png, cut out by
// art-source/board-art.py), each its asset's key and its size in px (as the script prints it), drawn
// centred in its cell, as big as fits in `SYMBOL_FILL` of it. H1-H4 the blotter, mushroom, syringe and
// bag; L1-L5 the A, K, Q, J and 10; S the FS scatter. No math yet, so the order of the premiums is a
// guess, the blotter (the LSD) the top one. W the wild (art-source/wild.png, scaled to the others' size by
// the same script). M, a multiplier, is MultiplierSymbol's (its orbs: MULTI_ART).
export const SYMBOL_FILL = 0.9;

export const SYMBOL_ART: Record<PictureSymbol, { key: string; width: number; height: number }> = {
	H1: { key: 'symbolBlotter', width: 375, height: 354 },
	H2: { key: 'symbolMushroom', width: 362, height: 375 },
	H3: { key: 'symbolSyringe', width: 305, height: 389 },
	H4: { key: 'symbolBag', width: 337, height: 371 },
	L1: { key: 'symbolA', width: 361, height: 379 },
	L2: { key: 'symbolK', width: 327, height: 380 },
	L3: { key: 'symbolQ', width: 345, height: 383 },
	L4: { key: 'symbolJ', width: 282, height: 389 },
	L5: { key: 'symbol10', width: 398, height: 372 },
	S: { key: 'symbolFs', width: 363, height: 394 },
	W: { key: 'symbolWild', width: 349, height: 398 },
};

// The symbols' skeletons (SymbolRig): each picture above as a Spine skeleton (art-source/symbols-spine.py,
// all on one atlas), its asset's key. At rest a skeleton is exactly its picture (as big, as centred), so a
// symbol shows its picture while its reel spins and its skeleton once it stops: `land` as it lands (its
// reel stopping, or dropping into place in a tumble), then `idle` looping (breathing and swaying, its parts
// moving: the caps, the plunger and drip, the bag's seal, the FS's middle, the wild's ears, tongue and
// spinning eyes) and `hit` when it wins (the wild's hit is its tweak: it goes crazy).
export const SYMBOL_RIG: Record<PictureSymbol, string> = {
	H1: 'rigBlotter',
	H2: 'rigMushroom',
	H3: 'rigSyringe',
	H4: 'rigBag',
	L1: 'rigA',
	L2: 'rigK',
	L3: 'rigQ',
	L4: 'rigJ',
	L5: 'rig10',
	S: 'rigFs',
	W: 'rigWild',
};
// How long the skeletons' animations are (ms, as symbols-spine.py makes them: LAND, HIT, TWEAK): a win
// shows for its symbols' hit (with a wild in it, `tweakShown` of the wild's tweak). Each symbol's idle
// plays at its own pace, between the `idleSpeed`s (so they don't all breathe as one), and each animation
// blends into the next over `mix` s.
export const SYMBOL_MOTION = {
	land: 450,
	hit: 1000,
	tweak: 1500,
	tweakShown: 0.8,
	idleSpeed: [0.85, 1.15] as [number, number],
	mix: 0.08,
};

// the game's own text (the title, "press anywhere"): Germania One, the font of RuneFall and Crystal
// Hollows (assets.ts)
export const FONT_FAMILY = 'Germania One';

// a seeded random (0 to 1), so the reel strips and the first board are the same every time
const seededRandom = (seed: number) => {
	let state = seed;
	return () => {
		state = (state * 1664525 + 1013904223) % 4294967296;
		return state / 4294967296;
	};
};

// any symbol but a multiplier or a wild (the first board's first reel can't have one)
const PICTURES = config.symbols.filter((name) => name !== 'M' && name !== 'W');
export const randomSymbol = (random: () => number = Math.random): RawSymbol => ({
	name: PICTURES[Math.floor(random() * PICTURES.length)],
});

// What the reels show while they spin, one strip a reel (the SDK's padding reels): random symbols, no
// FS (so one flashing by never looks like a trigger), no multipliers and no wilds. They have no `rows`:
// they go by SPIN_ROWS to a reel.
const STRIP_LENGTH = 40;
const stripRandom = seededRandom(7);
const STRIP_SYMBOLS = config.symbols.filter((name) => name !== 'S' && name !== 'M' && name !== 'W');
const strips = () =>
	_.range(BOARD_DIMENSIONS.x).map(() =>
		_.range(STRIP_LENGTH).map(() => ({
			name: STRIP_SYMBOLS[Math.floor(stripRandom() * STRIP_SYMBOLS.length)],
		})),
	);
export const PADDING_REELS: Record<GameType, RawSymbol[][]> = {
	basegame: strips(),
	freegame: strips(),
};

// each symbol of a reel tagged with how many its reel shows (RawSymbol rows)
export const withRows = (reel: RawSymbol[], rows: number) =>
	reel.map((symbol) => ({ ...symbol, rows }));

// the board before the first spin: these heights, a padding symbol over and under each reel's symbols
export const INITIAL_ROWS = [4, 6, 3, 7, 5, 4];
const boardRandom = seededRandom(42);
export const INITIAL_BOARD: RawSymbol[][] = INITIAL_ROWS.map((rows) =>
	withRows(
		_.range(rows + 2).map(() => randomSymbol(boardRandom)),
		rows,
	),
);

// How wins and tumbles play (ms): the winning symbols play their hit (SYMBOL_MOTION), then pop (`pop`:
// shrink away, nothing drawn round them: the user had that taken off), then what is left drops into
// the gaps and new symbols fall in from above (`drop`, speeding up as they fall, then a little `bounce` of
// a row's height), each landing as it hits.
export const TUMBLE = {
	pop: 200,
	drop: 340,
	bounce: 0.08,
};

// The bunny's throw (bunnyThrow; times in ms): it holds the thrown symbol in its fist, `held` big
// (its skeleton's units), and lets go of it (the game waits at most `release` for that; with no bunny on
// screen the symbol comes in from the screen's top right corner instead). The symbol flies to the cell
// it hits (`flight`, an `arc` of the way's length high, spinning `spins` turns, growing from its size in
// the fist to its size on the board); a ring bursts there (`burst`, out to `ring` times the symbol's
// size); then the symbols it changes turn into it one after another (`morph` each, the one it hit first
// and the rest by how far they are from it, over `spread` in all): each spins away and the thrown one
// spins back in a little too big and settles.
export const THROW_FX = {
	held: 150,
	release: 2500,
	flight: 520,
	arc: 0.22,
	spins: 1,
	burst: 460,
	ring: 1.3,
	ringColor: 0xfff1a6,
	morph: 380,
	spread: 520,
};

// What shows on the board besides its symbols (BoardHud), in board units: the ways `below` the reels
// and, in the free spins, the spin count and the multiplier `above` them (on the frame's clouds there),
// `side` in from the reels' edges (clear of the clouds' big corner swirls); a win's amount over the reels while it pulses (winSize); the banners
// across the frame (a dark band `height` tall, its title `gap` above the middle and its text under it).
// Dark purple ink on white, gold for the multiplier and the amounts.
export const HUD = {
	below: 28,
	above: 40,
	side: 70,
	fontSize: 30,
	winSize: 64,
	ink: 0x3b1d5e,
	paper: 0xffffff,
	gold: 0xffc93c,
	banner: { height: 150, gap: 18, titleSize: 66, textSize: 26, color: 0x1a0b2b, alpha: 0.82 },
};

// The multiplier orbs (MultiplierSymbol): the user's pictures (art-source/multi.png, cut out by
// art-source/multi-art.py), by multiplier: each its asset's key, its size in px and its ball (its middle
// and how wide it is, px, as the script prints them). The ball is drawn as wide as the other symbols'
// pictures are long (x500's and x1000's burst counts as their ball: only its tips and x1000's sparkles
// reach out past it). A multiplier the sheet has no orb for is drawn (MULTI's colours).
type MultiArt = { key: string; width: number; height: number; ball: { x: number; y: number; size: number } };
export const MULTI_ART: Record<number, MultiArt> = {
	2: { key: 'multi2', width: 289, height: 295, ball: { x: 144, y: 148, size: 282 } },
	3: { key: 'multi3', width: 283, height: 296, ball: { x: 141, y: 148, size: 280 } },
	5: { key: 'multi5', width: 288, height: 296, ball: { x: 144, y: 148, size: 282 } },
	10: { key: 'multi10', width: 292, height: 296, ball: { x: 145, y: 148, size: 286 } },
	15: { key: 'multi15', width: 291, height: 296, ball: { x: 145, y: 148, size: 286 } },
	50: { key: 'multi50', width: 300, height: 313, ball: { x: 149, y: 156, size: 294 } },
	100: { key: 'multi100', width: 303, height: 315, ball: { x: 149, y: 158, size: 296 } },
	250: { key: 'multi250', width: 309, height: 315, ball: { x: 152, y: 158, size: 300 } },
	500: { key: 'multi500', width: 311, height: 339, ball: { x: 154, y: 172, size: 302 } },
	1000: { key: 'multi1000', width: 340, height: 356, ball: { x: 169, y: 179, size: 326 } },
};

// The multipliers (collectMultipliers, applyMultiplier; times in ms). A multiplier symbol (M) is a purple
// orb, `orb` of its cell's symbol size across, its multiplier on it (MultiplierSymbol). As some land the
// bunny's eyes flash purple (EYE_GLOW), then each one's multiplier flies (`flight` long, `stagger` after
// the one before, in an `arc`) to the frame's top right cloud (`cloud`: its place in the frame's picture,
// px; MULTI_CLOUD in board units), where the spin's multiplier shows in the ways' font, `fontSize` big,
// popping `pop` times bigger (and back over `popTime`) as it goes up. When the spin's tumbles end with a
// win, it shows over the reels (`settle` long); with a multiplier, that flies from the cloud into it and
// it turns into the multiplied win, which shows `hold` long; with none, it shows `holdPlain` long.
export const MULTI = {
	cloud: { x: 1318, y: 118 },
	fontSize: 46,
	orb: 0.86,
	flight: 560,
	stagger: 140,
	arc: 70,
	pop: 1.4,
	popTime: 340,
	settle: 450,
	hold: 1200,
	holdPlain: 650,
	colors: { halo: 0xc58bff, orb: 0x8b3dff, light: 0xc79bff, dark: 0x4a1a8c, ink: 0x2a1040 },
};
export const MULTI_CLOUD = {
	x: (MULTI.cloud.x - GRID_ART.cells.x) * FRAME_SCALE,
	y: (MULTI.cloud.y - GRID_ART.cells.y) * FRAME_SCALE,
};

// A multiplier on the board bobs (`bob` of its size up and down, tilting `wobble` degrees, once every
// `bobTime` ms, each cell at its own phase). As it is collected it pops like a balloon (playCollect,
// BoardFx; ms): it inflates for `inflate`, swelling to `swell` times its size and wobbling, then bursts:
// `shreds` bits of it flying off and falling and `confetti` bits in the rainbow (out to `spread` times
// its size, over `burst`), and its multiplier flies off to the cloud. It is gone from the
// board until the tumble after it fills its place.
export const BALLOON = {
	bob: 0.035,
	wobble: 4,
	bobTime: 2400,
	inflate: 260,
	swell: 1.35,
	burst: 700,
	shreds: 12,
	confetti: 16,
	spread: 1.5,
};

// The bunny's eyes as multipliers land (BunnyGlow; ms): they flash `flashes` times over `time`, hard, in
// purple: their spirals tinted `tint` (rgb, 0 to 1) and lit up (`core`, added on), a purple glow
// (`color`) on the fur round each out to `radius` times the eye, spinning `spin` degrees more on top of
// their idle spin.
export const EYE_GLOW = {
	time: 900,
	flashes: 3,
	color: 0x9b2cff,
	core: 0x8f3cff,
	tint: [0.7, 0.35, 1] as [number, number, number],
	radius: 1.55,
	spin: 720,
};

export const INITIAL_SYMBOL_STATE: SymbolState = 'static';

// How the reels spin (speeds in board units a ms). Every symbol goes by at the same speed, whatever its
// size, to the very stop: at 60 frames a second what spins by moves about 0.4 of a symbol a frame (near
// half of one, it would seem to flicker in place rather than roll). The reels start `reelSpinDelay` ms
// after one another and stop a lap of what spins by (SPIN_ROWS + 2 symbols, times the padding multiplier)
// after one another, about 250 ms. The lift and the bounce are in symbols of that size too. They start as
// RuneFall's do: a small lift, then smoothly up to speed.
const SPIN_OPTIONS_SHARED = {
	reelBounceBackSpeed: 0.15,
	reelSpinSpeedBeforeBounce: 2.6,
	reelPaddingMultiplierNormal: 1,
	reelPaddingMultiplierAnticipated: 10,
	reelSpinDelay: 90,
};

export const SPIN_OPTIONS_DEFAULT = {
	...SPIN_OPTIONS_SHARED,
	reelPreSpinSpeed: 2.6,
	reelSpinSpeed: 2.6,
	reelBounceSizeMulti: 0.3,
	reelStart: { lift: 0.3, liftDuration: 100, accelerateDuration: 140 },
};

export const SPIN_OPTIONS_FAST = {
	...SPIN_OPTIONS_SHARED,
	reelPreSpinSpeed: 5,
	reelSpinSpeed: 5,
	reelBounceSizeMulti: 0.05,
	reelStart: { lift: 0, liftDuration: 0, accelerateDuration: 80 },
};

// Where the board goes on each screen type: its frame as big as fits between `top` and `bottom` (shares
// of the main layout's height) and within `width` of its width, its middle at `x` of that width. The
// bottom keeps it clear of the UI's bar. On desktop it is where the user marked it: standing right above
// the bar, its bottom edge from the bar's left end to the spin button, the bunny beside it (BUNNY). On
// landscape the board is wider than tall, so its `width` is what holds it back, leaving the bunny its room.
export const BOARD_FIT = {
	desktop: { x: 0.4515, top: 0.091, bottom: 0.864, width: 0.58 },
	tablet: { x: 0.5, top: 0.05, bottom: 0.8, width: 0.92 },
	landscape: { x: 0.5, top: 0.03, bottom: 0.83, width: 0.54 },
	portrait: { x: 0.5, top: 0.08, bottom: 0.66, width: 0.95 },
};

// The background picture's size in px (static/assets/background/plate.webp); it covers the screen, centred
export const BACKGROUND = { width: 1670, height: 941 };

// What moves in the room (BackgroundFx), in the picture's px; the layers and their places are from
// art-source/background-layers.py (rerun it if the picture changes, and copy what it prints here).
// - window: its sky drifts `drift` px each way over `driftSeconds` behind the still mountains (the sky
//   is drawn from skyX, filled out past the pane); every `lightSeconds` its light swells (the horizon's
//   glow up to `glow`, the light on its frame and sill up to `spill`), eases back, then dims to `dusk`
//   (the pane tinted by it) and eases back again.
// - lamp: swings from `pivot` (above the picture) `swing` degrees each way over `swingSeconds`, shaking
//   `shake` degrees over `shakeSeconds` on top; its glow (`radius` px, added on) on its bulb, which
//   flickers now and then.
// - smoke: `puffs` puffs rising in turn from the bong's mouth (x, y), each over `seconds`: up `rise`
//   px, swaying `sway` px and leaning `lean` px, growing from `size` px by `grow` times, up to `alpha`.
export const BG_FX = {
	window: {
		pane: { x: 1493, y: 120 },
		skyX: 1475,
		light: { x: 1395, y: 40 },
		drift: 9,
		driftSeconds: 16,
		lightSeconds: 12,
		glow: 0.55,
		spill: 0.45,
		dusk: 0xa08ccc,
	},
	lamp: {
		x: 362,
		y: 0,
		pivot: { x: 402.5, y: -30 },
		bulb: { x: 402.5, y: 119 },
		swing: 3,
		swingSeconds: 2.7,
		shake: 0.6,
		shakeSeconds: 0.55,
		glow: { radius: 120, color: 0xffa04a, alpha: 0.3 },
	},
	smoke: {
		x: 182,
		y: 536,
		puffs: 8,
		seconds: 5.5,
		rise: 200,
		sway: 12,
		lean: 26,
		size: 34,
		grow: 3.2,
		alpha: 0.4,
		tint: 0xdccdf2,
	},
};

// The bunny (Bunny) standing right of the board on wide screens, mirrored to face it, its feet level with
// the frame's bottom, as big as fits in the room between the frame and the screen's edge (`fill` of it,
// no taller than the frame). What shows of its skeleton unmirrored (bunny.json's bounds, Spine units from
// its origin between its feet, y up): x from `left`, `width` wide, `height` tall from `below` under the
// origin (its shadow). Hidden when it would be narrower than minWidth (tablet and portrait have no room
// beside the board). Moved `shift` of its width left from the middle of that room (its ear then behind
// the frame). On desktop it stands where the user marked it instead (`desktop`): its origin at `x` of the
// main layout's width, just right of the spin button, and `height` of the frame's height tall. The room's light on it is baked into its picture (art-source/bunny-spine.py); its
// `shadow` is a soft dark ellipse on the floor under its feet (skeleton units: centred at x, width x
// height; alpha at its darkest, built of `rings`).
export const BUNNY = {
	left: -448,
	width: 947,
	height: 1536,
	below: 36,
	margin: 12,
	fill: 0.92,
	minWidth: 170,
	shift: 0.2,
	desktop: { x: 0.83, height: 0.81 },
	shadow: { x: -50, width: 900, height: 110, color: 0x0e031a, alpha: 0.75, rings: 10 },
};
