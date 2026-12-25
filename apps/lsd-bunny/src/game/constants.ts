import _ from 'lodash';

import config from './config';
import type { GameType, PictureSymbol, RawSymbol, SymbolName, SymbolState } from './types';

// The frame round the board (BoardFrame): the user's cloud frame round a lavender swirl panel
// (art-source/grid.png, as static/assets/grid.webp under the reels and grid-front.webp, its clouds only,
// over them; both by art-source/board-art.py). Its size in px, where the 6 reels go in it (`cells`, as
// the script prints them: the whole inside of the panel, its rounded corners and the swirls at its
// sides covering the reels' edges), the panel's bounding box (`panel`: as far as the reels can be
// seen under the clouds), the shadow it casts on the room (`shadow`: grid-shadow.webp, `pad` px wider
// than the frame all round, its size divided by `shrink`: it is soft) and what covers the swirls on its clouds where the
// game writes (`clear`: where grid-clear-corner.webp, under the multiplier, and grid-clear-hill.webp, under the free
// spins' count, go on it: CleanClouds). The picture is drawn at the scale that makes the cells the board's size, so
// FRAME is where it goes in board units, from the reels' top left corner.
export const GRID_ART = {
	width: 1448,
	height: 1086,
	cells: { x: 76, y: 132, width: 1290, height: 852 },
	panel: { x: 63, y: 95, width: 1322, height: 914 },
	shadow: { pad: 171, shrink: 3 },
	clear: { corner: { x: 1282, y: 92 }, hill: { x: 603, y: 33 } },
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
export const REEL_HEIGHT =
	(REEL_WIDTH * GRID_ART.cells.height * config.numReels) / GRID_ART.cells.width;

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
// guess, the blotter (the LSD) the top one. W the wild and C the carrot (art-source/wild.png and carrot.png,
// scaled to the others' size by the same script). M, a multiplier, is MultiplierSymbol's (its balloons: MULTI_ART).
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
	S: { key: 'symbolFs', width: 378, height: 394 },
	W: { key: 'symbolWild', width: 349, height: 398 },
	C: { key: 'symbolCarrot', width: 393, height: 398 },
};

// The symbols' skeletons (SymbolRig): each picture above as a Spine skeleton (art-source/symbols-spine.py,
// all on one atlas; the FS from parts of its own on its own: fs-spine.py), its asset's key. At rest a skeleton
// is exactly its picture (as big, as centred), so a symbol shows its picture while its reel spins and its
// skeleton once it stops: `land` as it lands (its reel stopping, or dropping into place in a tumble), then
// `idle` looping (breathing and swaying, its parts moving: the caps, the plunger and drip, the bag's seal, the
// wild's ears, tongue and spinning eyes; the FS's portal turning in its floating stones, glowing) and `hit` when
// it wins (the wild's hit is its tweak: it goes crazy; the FS's portal bursts open, its stones going round).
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
	C: 'rigCarrot',
};
// How long the skeletons' animations are (ms, as symbols-spine.py makes them: LAND, HIT, TWEAK; the FS's hit,
// `scatter`: fs-spine.py's HIT): a win shows for its symbols' hit (with a wild in it, `tweakShown` of the wild's
// tweak). Each symbol's idle plays at its own pace, between the `idleSpeed`s (so they don't all breathe as one),
// and each animation blends into the next over `mix` s (an FS into its shaking in the bait, its `tease`, over
// `teaseMix`).
export const SYMBOL_MOTION = {
	land: 450,
	hit: 1000,
	tweak: 1500,
	tweakShown: 0.8,
	scatter: 1700,
	idleSpeed: [0.85, 1.15] as [number, number],
	mix: 0.08,
	teaseMix: 0.12,
};

// the font of everything the game itself writes (the board's texts, the bonus's name, "press anywhere"): the
// user's letters as a picture font (assets.ts lsdBunny, gameFont), written with the GameText component
export const FONT_FAMILY = 'LSD Bunny';

// a seeded random (0 to 1), so the reel strips and the first board are the same every time
const seededRandom = (seed: number) => {
	let state = seed;
	return () => {
		state = (state * 1664525 + 1013904223) % 4294967296;
		return state / 4294967296;
	};
};

// the paying symbols
const PAYING = config.symbols.filter((name) => !['S', 'M', 'W', 'C'].includes(name));
// any of them: the first board has no multiplier, no wild or carrot (its first reel can't have one) and no FS (three
// would start the free spins)
export const randomSymbol = (random: () => number = Math.random): RawSymbol => ({
	name: PAYING[Math.floor(random() * PAYING.length)],
});

// What the reels show while they spin, one strip a reel (the SDK's padding reels): random symbols, no
// FS (so one flashing by never looks like a trigger), no multipliers, wilds or carrots. They have no `rows`:
// they go by SPIN_ROWS to a reel.
const STRIP_LENGTH = 40;
const stripRandom = seededRandom(7);
const strips = () =>
	_.range(BOARD_DIMENSIONS.x).map(() =>
		_.range(STRIP_LENGTH).map(() => ({
			name: PAYING[Math.floor(stripRandom() * PAYING.length)],
		})),
	);
export const PADDING_REELS: Record<GameType, RawSymbol[][]> = {
	basegame: strips(),
	freegame: strips(),
};

// each symbol of a reel tagged with how many its reel shows (RawSymbol rows)
export const withRows = (reel: RawSymbol[], rows: number) =>
	reel.map((symbol) => ({ ...symbol, rows }));

// a whole reel of wilds: all a reel shows is one, each of its symbols a `part` of it, counted from the top
export const asWildReel = (reel: RawSymbol[]): RawSymbol[] =>
	reel.map((symbol, i) =>
		i && i < reel.length - 1 ? { name: 'W', rows: symbol.rows, part: i - 1 } : symbol,
	);

// a reveal's board as the reels get it: tagged with their heights, its sticky ones whole reels of wilds
export const revealedBoard = (reveal: { board: RawSymbol[][]; stickyReels?: number[] }) =>
	reveal.board.map((reel, r) => {
		const sized = withRows(reel, reel.length - 2);
		return reveal.stickyReels?.includes(r) ? asWildReel(sized) : sized;
	});

// the board before the first spin: these heights, a padding symbol over and under each reel's symbols
export const INITIAL_ROWS = [4, 6, 3, 7, 5, 4];
const boardRandom = seededRandom(42);
export const INITIAL_BOARD: RawSymbol[][] = INITIAL_ROWS.map((rows) =>
	withRows(
		_.range(rows + 2).map(() => randomSymbol(boardRandom)),
		rows,
	),
);

// How wins and tumbles play (times in ms). While the winning symbols play their hit (SYMBOL_MOTION) the rest of the
// reels go violet (`shade`, multiplied onto them, `shadeIn` and `shadeOut` long) and what each win pays shows on its
// symbols (PAYOUT). Then, one reel after another (`wave` apart), the winners swell (to `swell` of their size) and are
// gone (`pop` in all) in a puff of smoke (POOF), and what was over them falls into the gaps, the new ones behind it:
// the lowest first, each `every` after the one under it, all speeding up alike (a fall of the reel's whole height
// takes `fall`) and stretching as they do (up to `stretch`), then landing with a little bounce (`bounce` of a row's
// height, over `bounceTime`). With turbo on, all of it and of the payouts is `turbo` as long.
export const TUMBLE = {
	shade: 0x7c62c4,
	shadeIn: 160,
	shadeOut: 220,
	swell: 1.16,
	pop: 130,
	wave: 28,
	fall: 380,
	every: 22,
	stretch: 0.12,
	bounce: 0.1,
	bounceTime: 110,
	turbo: 0.55,
};

// The puff of smoke a winning symbol goes up in (SymbolPoof; art-source/poof-spine.py, in which a symbol is `artSize`
// units big): `time` ms, `size` of its size, turned up to half `turn` (radians) each way and up to half `vary` wider or
// narrower, in the symbol's colour (a pale one: its smoke stays smoke; `cloud`: the win's cloud's). A multiplier has
// none: it bursts (BALLOON).
export const POOF = {
	time: 620,
	artSize: 100,
	size: 1,
	turn: 0.4,
	vary: 0.3,
	cloud: 0xf1e9ff,
	tints: {
		H1: 0xffbcc4,
		H2: 0xffbeec,
		H3: 0xcebaff,
		H4: 0xe4ccff,
		L1: 0xffaa9c,
		L2: 0xe2beff,
		L3: 0xffe48c,
		L4: 0xd0f482,
		L5: 0xb8dcff,
		W: 0xffecbe,
	} as Partial<Record<SymbolName, number>>,
};

// What the wins pay (payout.svelte.ts, WinCloud; board units, ms; GameText's `size` and `maxWidth`).
// - amount: each win's, on its symbols, its `size` between these two (a tenth of the bet, ten bets): popping up
//   (`pop`) `every` after the one before and rising a little (`rise` over `riseTime`); as they go it flies to the
//   cloud (`fly`, in an `arc`), `flyEvery` apart.
// - cloud: with the spin's win on it. On the frame while the reels tumble (`top`: its middle, `freeX` in the free
//   spins, on the left corner, beside their count; and its width), growing as it comes (`grow`), going (`leave`) in a few puffs of smoke
//   (`puffs`: places and sizes in shares of its width); what lands on it squashes it (`squash`, one wobble `wobble`
//   long); it drifts `drift` up and down.
//   Its texts are placed as on one `width` wide, where its white is widest (`text`: the amount `alone` or `under` the
//   title).
// - A spin's win at its end: a small one nods there (`nod`), any other shows in the middle of the board, `move` on its
//   way. A multiplier flies into it (MULTI.flight) `settle` after it got there. How big the cloud is, the word on it,
//   how long it counts up to a multiplied win, how long it stays and what the bunny does for it (`cheer`: CHEER) go by how
//   many bets it is (`levels`, `from`). A press cuts all that short (`short`: how long the win still shows then).
export const PAYOUT = {
	amount: {
		size: [38, 60] as [number, number],
		maxWidth: 190,
		pop: 300,
		every: 70,
		rise: 10,
		riseTime: 700,
		fly: 360,
		flyEvery: 45,
		arc: 34,
	},
	cloud: {
		top: { x: 330, freeX: 66, y: -38, width: 190 },
		width: 400,
		grow: 280,
		leave: 170,
		move: 380,
		squash: 0.14,
		wobble: 260,
		drift: 2.5,
		puffs: [
			{ x: -0.32, y: 0.03, size: 0.27 },
			{ x: 0.33, y: 0.01, size: 0.29 },
			{ x: -0.13, y: -0.08, size: 0.33 },
			{ x: 0.13, y: 0.07, size: 0.35 },
			{ x: 0.12, y: -0.13, size: 0.25 },
		],
	},
	text: {
		title: { size: 38, maxWidth: 205, x: 8, y: -46 },
		amount: { size: 74, maxWidth: 262, alone: { x: 2, y: 2 }, under: { x: -8, y: 19 } },
	},
	middle: { x: BOARD_SIZES.width / 2, y: BOARD_SIZES.height / 2 },
	count: 200,
	nod: 450,
	settle: 180,
	short: 450,
	levels: [
		{ from: 0, title: '', middle: false, width: 330, count: 350, hold: 550, cheer: '' },
		{ from: 1, title: '', middle: true, width: 330, count: 350, hold: 550, cheer: 'yes' },
		{ from: 2, title: 'NICE WIN', middle: true, width: 400, count: 500, hold: 700, cheer: 'yes' },
		{ from: 5, title: 'GREAT WIN', middle: true, width: 450, count: 800, hold: 850, cheer: 'flip' },
		{
			from: 15,
			title: 'BIG WIN',
			middle: true,
			width: 510,
			count: 1300,
			hold: 1200,
			cheer: 'flip',
		},
		{
			from: 30,
			title: 'SUPER WIN',
			middle: true,
			width: 550,
			count: 1800,
			hold: 1500,
			cheer: 'wow',
		},
		{
			from: 50,
			title: 'MEGA WIN',
			middle: true,
			width: 590,
			count: 2400,
			hold: 1800,
			cheer: 'wow',
		},
		{
			from: 100,
			title: 'EPIC WIN',
			middle: true,
			width: 630,
			count: 3000,
			hold: 2200,
			cheer: 'wow',
		},
	],
};

// How the bunny celebrates a win (cheer.svelte.ts, BunnyCheer; his moves: art-source/bunny-motion.py and
// cloud-bunny-motion.py; ms), as long as there is one to see. He dances as it is counted, `in` and `out` again; from the
// level `wild` of PAYOUT's on the wilder dance (it takes him `wilder` to get into), `tempo` faster for each level from
// there. What he does for how good it is (a level's `cheer`: `yes` a leap with his fist up, `flip` a somersault, on the
// cloud a loop, `wow` his eyes popping out) he starts `lead` before all of it is there, to be at its height with it, and is
// through with it as the win goes: if that goes sooner (a press), in `rest`. What the free spins won: he dances
// `total.from` after it began to come (as its first digit drops), and does that `total.after` its last one has landed
// (which bounces him).
export const CHEER = {
	in: 250,
	out: 160,
	wild: 3,
	wilder: 320,
	tempo: 0.05,
	lead: 240,
	rest: 300,
	total: { from: 1100, after: 300 },
};

// The bait (bait.svelte.ts; times in ms): with `from` FS down in a spin, the reels that could still bring one more
// (up to the `most` there can be: BONUSES; in a buy as many as it has: betModes BOUGHT_FS) run out empty, and one after another each one's column lights up (Bait: `light` in and out again)
// and `wait`s, then its symbols drop in one by one, the bottom one first: each falls a reel's height in `fall`
// (about the reels' speed) and bounces a little (`bounce` of its row's height, over `bounceTime`), landing
// `every` so long after the one under it (between those two; all of a reel's take about `all`). `settle` after
// the last one the next column is lit. Once the most are down, or it is skipped, the rest drop in together:
// `quick.every` between a reel's symbols, `quick.reels` between the reels. With turbo on it is `turbo` as long.
// The light behind each FS that is down (BaitGlow) is `glow.size` of its size wide (`artWidth` in the skeleton).
// In a tumble with FS on the board and room for more (`tumble`) all the reels that lost symbols and have no FS yet (a
// reel has one at most) light up together, the others filling up as ever; `wait` after that, the rest having dropped into the gaps, the
// new ones start to come in one by one, `every` so long after one another (between those two; all of them take about
// `all`).
export const BAIT = {
	from: 2,
	most: { basegame: 6, freegame: 3 } as Record<GameType, number>,
	light: { in: 280, out: 260 },
	glow: { size: 1.7, artWidth: 200 },
	wait: 480,
	fall: 330,
	every: [150, 300] as [number, number],
	all: 1050,
	bounce: 0.08,
	bounceTime: 90,
	settle: 150,
	quick: { every: 45, reels: 70 },
	tumble: { wait: 400, every: [70, 160] as [number, number], all: 1300 },
	turbo: 0.55,
};

// The bunny's throw (bunnyThrow; times in ms): it holds the thrown symbol in its fist, `held` big
// (its skeleton's units), and lets go of it (the game waits at most `release` for that; with no bunny on
// screen the symbol comes in from the screen's top right corner instead). The symbol flies to the cell
// it hits (`flight`, fastest as it leaves the fist, an `arc` of the way's length high, spinning `spins`
// turns, growing from its size in the fist to its size on the board); a ring bursts there (`burst`, out to `ring` times the symbol's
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

// The bunny's bite (bunnyBite; boardPlay playBite; ms, TUMBLE.turbo as long with turbo on). A carrot (C) has landed: it
// hops and the bunny takes a bite, his `bite`, while his teeth come over the carrot's reel from its top and its bottom
// (ReelTeeth): they bite `shut` on it (what was on it is gone then, all of it wilds), chew, and open again, gone by
// `time` (as art-source/teeth-spine.py has it), on the whole reel's picture (WildReel); off its bunny at `clear`.
export const BITE = { shut: 520, clear: 1260, time: 1520 };
// That picture (art-source/wildreel.png), `height` px, drawn as tall as the reel. When it has won, it swells (to `swell`)
// and goes up in `puffs` puffs of smoke down the reel, each `every` ms after the one over it, `puff` of the reel's width big.
// On it are its `bunny` and, where the user marked it, how many `ways` the reel counts for (WildReelWays): their middles and
// how tall they are, in shares of its height. What the wins pay (PAYOUT) stays off them. The ways are a `number` over a
// `word`, px from their middle.
export const WILD_REEL = {
	height: 2172,
	swell: 1.05,
	puffs: 5,
	every: 22,
	puff: 1.1,
	bunny: { y: 0.39, height: 0.36 },
	ways: {
		y: 0.7385,
		height: 0.246,
		number: { size: 400, y: -67 },
		word: { size: 110, y: 212 },
	},
};

// The bonuses, by the FS that start them (as the math has them: math-sdk/games/lsd_bunny game_config BONUSES).
// What the multipliers do in them: `keeps`: they stay on the cloud from spin to spin (else every spin starts
// without any); `multiplies`: each new one multiplies what is there (else it is added to it). A carrot can drop on any
// spin of them all (bunnyBite); from 4 on the wild reel it makes is sticky, it stays to the end; with 5 and 6 two come
// on the first spin for sure. With 6 the bunny also throws a wild on every spin (bunnyThrow). `name`: what it is called, in
// lines, on the smoke (BonusName) and in the buy menu (betModes); `tabs`: what the player is told of it under that name, after
// how many free spins it has (BonusTabs): each a picture (of TABS) and a few words, in two or three lines.
export type Tab = { picture: keyof typeof TABS.pictures; words: string[] };
export type Bonus = {
	name: string[];
	keeps: boolean;
	multiplies: boolean;
	tabs: Tab[];
};
export const BONUSES: Record<number, Bonus> = {
	3: {
		name: ['BONUS'],
		keeps: false,
		multiplies: false,
		tabs: [
			{ picture: 'multiplier', words: ['MULTIPLIER', 'RESETS', 'EVERY SPIN'] },
			{ picture: 'wildReels', words: ['WILD REELS', 'ANYTIME'] },
		],
	},
	4: {
		name: ['SUPER', 'BONUS'],
		keeps: true,
		multiplies: false,
		tabs: [
			{ picture: 'multiplier', words: ['MULTIPLIER', 'STAYS'] },
			{ picture: 'wildReels', words: ['STICKY', 'WILD REELS'] },
		],
	},
	5: {
		name: ['5 SCATTER', 'BONUS'],
		keeps: true,
		multiplies: true,
		tabs: [
			{ picture: 'multipliers', words: ['MULTIPLIERS', 'MULTIPLY', 'AND STAY'] },
			{ picture: 'wildReels', words: ['2 STICKY', 'WILD REELS'] },
		],
	},
	6: {
		name: ['6 SCATTER', 'BONUS'],
		keeps: true,
		multiplies: true,
		tabs: [
			{ picture: 'multipliers', words: ['MULTIPLIERS', 'MULTIPLY', 'AND STAY'] },
			{ picture: 'wildReels', words: ['2 STICKY', 'WILD REELS'] },
			{ picture: 'wild', words: ['WILD', 'THROWS'] },
		],
	},
};

// What shows on the board besides its symbols (BoardHud), in board units and the game's font (`size`: its
// letters' height, outline and all; `maxWidth`: a longer text is written smaller), all of it casting a soft shadow on
// the frame: the ways `below` the reels, and in the free spins the spin count `above` them, both in the frame's middle
// (its hills there); what the multipliers come to: MULTI.
export const HUD = {
	below: 28,
	above: 31,
	ways: { size: 36, maxWidth: 420 },
	spins: { size: 34, maxWidth: 240 },
};

// The multiplier balloons (MultiplierSymbol): the user's pictures (art-source/balloons.png, cut out and
// their numbers written in them, in the game's font, by art-source/multi-art.py), by multiplier: each its
// asset's key, its size in px, its ball (its middle and how wide it is, px) and how tall its number's
// letters are (`text`, px), as the script prints them. The ball is drawn as wide as the other symbols' pictures
// are long (x500's and x1000's rim counts as their ball: only its spikes and x1000's stars reach out past
// it). A multiplier the sheet has no balloon for is drawn (MULTI's colours).
type MultiArt = {
	key: string;
	width: number;
	height: number;
	ball: { x: number; y: number; size: number };
	text: number;
};
export const MULTI_ART: Record<number, MultiArt> = {
	2: { key: 'multi2', width: 292, height: 295, ball: { x: 146, y: 149, size: 287 }, text: 143 },
	3: { key: 'multi3', width: 292, height: 296, ball: { x: 146, y: 149, size: 286 }, text: 143 },
	5: { key: 'multi5', width: 291, height: 296, ball: { x: 145, y: 148, size: 286 }, text: 143 },
	10: { key: 'multi10', width: 293, height: 296, ball: { x: 147, y: 148, size: 287 }, text: 115 },
	15: { key: 'multi15', width: 295, height: 296, ball: { x: 148, y: 148, size: 289 }, text: 116 },
	50: { key: 'multi50', width: 302, height: 313, ball: { x: 152, y: 156, size: 301 }, text: 113 },
	100: { key: 'multi100', width: 307, height: 315, ball: { x: 154, y: 157, size: 305 }, text: 93 },
	250: { key: 'multi250', width: 308, height: 315, ball: { x: 155, y: 158, size: 305 }, text: 87 },
	500: { key: 'multi500', width: 324, height: 339, ball: { x: 163, y: 173, size: 317 }, text: 89 },
	1000: {
		key: 'multi1000',
		width: 349,
		height: 356,
		ball: { x: 177, y: 182, size: 341 },
		text: 83,
	},
};

// The multipliers (collectMultipliers, applyMultiplier; times in ms). A multiplier symbol (M) is a balloon with its
// multiplier in it (MULTI_ART; one there is no picture for is a drawn orb, `orb` of its cell's symbol size across). As some
// land the bunny's eyes light up violet (EYE_GLOW), then each one pops (BALLOON), `stagger` after the one before, and
// its multiplier flies (`flight` long, in an `arc`) to the frame's top right cloud (`cloud`: its place in the frame's
// picture, px; MULTI_CLOUD in board units), where what they come to shows as big as `text` says (as HUD's texts),
// springing up to `pop` times bigger (and settling over `popTime`) as it goes up. When the spin's tumbles end with a
// win, that flies from the cloud into it (`flight`, in the same `arc`) and it counts up to the multiplied win (PAYOUT).
export const MULTI = {
	cloud: { x: 1305, y: 114 },
	text: { size: 46, maxWidth: 104 },
	orb: 0.86,
	flight: 480,
	stagger: 150,
	arc: 70,
	pop: 1.4,
	popTime: 480,
	colors: { halo: 0xc58bff, orb: 0x8b3dff, light: 0xc79bff, dark: 0x4a1a8c, ink: 0x2a1040 },
};
export const MULTI_CLOUD = {
	x: (MULTI.cloud.x - GRID_ART.cells.x) * FRAME_SCALE,
	y: (MULTI.cloud.y - GRID_ART.cells.y) * FRAME_SCALE,
};

// A multiplier on the board is a balloon (art-source/multi-spine.py: it lands soft, then floats, its skin wobbling). As it is
// collected it pops like a bubble (playCollect, MultiplierRig; ms): it swells for `swell`, trembling, what turns on x500 and
// x1000 going round `whirl` times as fast; then its skin opens from the middle, snaps back and flies off as drops, gone in
// `burst` (as long as multi-spine.py's SWELL and BURST). Its `number` comes out of the middle as it bursts, as big as it was
// on it by then (`grown`: how much bigger than at rest, multi-spine.py's FULL x FULL_NUMBER), springs up and back to its size
// (settling over `spring`), and after `hang` it draws back a little (`back`, board units) and flies off to the cloud,
// stretching up to `stretch` as it goes. The balloon is gone from the board until the tumble after it fills its place.
export const BALLOON = {
	swell: 300,
	burst: 400,
	whirl: 6,
	number: { grown: 1.55, spring: 440, hang: 190, back: 9, stretch: 0.16 },
};

// The bunny's eyes light up violet as multipliers land, twice (its skeleton's `glow`: BunnyGlow): the
// multipliers go this long after it starts (ms), as they light up the second time.
export const EYE_GLOW = { lead: 500 };

export const INITIAL_SYMBOL_STATE: SymbolState = 'static';

// How the reels spin (speeds in board units a ms). Every symbol goes by at the same speed, whatever its
// size, to the very stop: at 60 frames a second what spins by moves about 0.4 of a symbol a frame (near
// half of one, it would seem to flicker in place rather than roll). The reels start `reelSpinDelay` ms
// after one another and stop a lap of what spins by (SPIN_ROWS + 2 symbols, times the padding multiplier)
// after one another, about 250 ms; once two FS have landed the reels still to stop run out empty and wait
// for the bait (BAIT). The lift and the bounce are in symbols of that size too. They start as RuneFall's do: a small
// lift, then smoothly up to speed.
const SPIN_OPTIONS_SHARED = {
	reelBounceBackSpeed: 0.15,
	reelSpinSpeedBeforeBounce: 2.6,
	reelPaddingMultiplierNormal: 1,
	reelPaddingMultiplierAnticipated: 5,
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

// The board's dip as a spin starts (boardDip.svelte.ts), with Snow Blind's numbers: `distance` down (board units:
// 8% of a cell) and back in `time` ms (shorter with turbo on: TUMBLE.turbo), the first `down` of it going down.
export const BOARD_DIP = { distance: rowHeight(SPIN_ROWS) * 0.08, time: 420, down: 0.3 };

// Where the board goes on each screen type: its frame as big as fits between `top` and `bottom` (shares
// of the main layout's height) and within `width` of its width, its middle at `x` of that width. The
// bottom keeps it clear of the UI's bar. On desktop it is where the user marked it: standing right above
// the bar, its bottom edge from the bar's left end to the spin button, the bunny beside it (BUNNY). On
// landscape the board is wider than tall, so its `width` is what holds it back, leaving the bunny its room.
export const BOARD_FIT = {
	desktop: { x: 0.4515, top: 0.052, bottom: 0.825, width: 0.58 },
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

// The logo on the room's wall left of the board on desktop (RoomLogo), where the user marked it: in the middle between the
// screen's edge and the frame (whose clouds begin `margin` inside its picture), `fill` of that room wide, though no wider than
// `most` (main layout units), its middle `y` of the frame's height over the frame's. What shows of its picture is `width` px
// wide. It moves at `pace` of what it does on the loading screen. Its shadow's picture is a `shrink`th of its size
// (art-source/logo-spine.py).
export const LOGO = {
	width: 1682,
	margin: 12,
	fill: 0.875,
	most: 320,
	y: -0.218,
	pace: 0.7,
	shadow: { shrink: 6 },
};

// The free spins coming (bonusSmoke): smoke pours out of the bong until its clouds (the user's onlycloud.png,
// art-source/cloud-spine.py) lie over the whole frame, the bonus's name in the middle one; once they start,
// all of it goes to the bunny and becomes the one cloud he rides through them. Times in ms, turns in degrees.
// - bowl: the bong's side bowl the smoke comes out of (px of the background picture), its mouth's width, and
//   the way it points.
// - bank: the clouds, back to front, as each lies over the frame: its middle from the frame's (shares of the
//   frame's width and height), its width (a share of the frame's), mirrored or not, turned by (the first only fills
//   the gap between the name's and those under it). They come out
//   of the bowl one after another from `first` on, `every` ms apart, each `travel` on its way; the last is the
//   one without swirls the name stands on (its kind: the shape's name in the skeleton, `artWidth` px wide).
// - puffs: small ones streaming out of the bowl to `to` (in the frame, under the clouds) as long as the smoke
//   is there: `count` on the way at a time, each `life` long, growing to `size` of the frame's width.
// - name: its letters pop in from `at` on, `every` ms apart (one of short words is bigger: `short`, for one line and for
//   two), sizes and places as shares of the frame's height. What is under it: TABS. As the first of those comes a press
//   starts the free spins; with autoplay on they start by themselves, `hold` after that.
// - leave: the clouds set off for the bunny over `spread`, the nearest first, each `travel` on its way.
export const SMOKE = {
	bowl: { x: 214, y: 668, width: 30, way: -43 },
	artWidth: 1389,
	bank: [
		{ kind: 'cloud', x: 0.02, y: 0.2, width: 0.5, flip: true, turn: 0 },
		{ kind: 'cloud', x: 0.03, y: -0.38, width: 0.6, flip: true, turn: 0 },
		{ kind: 'cloud', x: 0.35, y: -0.12, width: 0.5, flip: false, turn: -3 },
		{ kind: 'cloud', x: -0.34, y: -0.12, width: 0.5, flip: true, turn: 3 },
		{ kind: 'cloud', x: 0.265, y: -0.345, width: 0.64, flip: false, turn: 2 },
		{ kind: 'cloud', x: -0.255, y: -0.345, width: 0.64, flip: true, turn: -2 },
		{ kind: 'cloud', x: 0.32, y: 0.14, width: 0.53, flip: false, turn: -2 },
		{ kind: 'cloud', x: -0.31, y: 0.14, width: 0.53, flip: true, turn: 2 },
		{ kind: 'cloud', x: 0.4, y: 0.43, width: 0.34, flip: true, turn: 0 },
		{ kind: 'cloud', x: 0.01, y: 0.37, width: 0.52, flip: false, turn: 0 },
		{ kind: 'cloud', x: -0.39, y: 0.43, width: 0.34, flip: false, turn: 0 },
		{ kind: 'cloud', x: 0.22, y: 0.36, width: 0.64, flip: false, turn: -3 },
		{ kind: 'cloud', x: -0.2, y: 0.36, width: 0.64, flip: true, turn: 3 },
		{ kind: 'plain', x: 0, y: -0.125, width: 0.88, flip: false, turn: 0 },
	],
	first: 260,
	every: 97,
	travel: 1150,
	puffs: {
		count: 14,
		life: 1000,
		size: 0.115,
		artWidth: 240,
		to: { x: -0.36, y: 0.2 },
		sway: 0.03,
	},
	name: { at: 2350, every: 42, pop: 420, size: 0.135, line: 0.145, y: -0.05, short: [1.3, 1.05] },
	hold: 2900,
	leave: { spread: 420, travel: 760, size: 0.12 },
	clear: { spread: 320, travel: 620 },
};

// The paper tabs that tell what a bonus has, in a row under its name on the smoke, and the sign under them (BonusTabs; the
// blank ones and the sign are art-source/tabs-art.py's, `art` px to a unit). On a tab everything is in its own units, from
// its middle: its paper is 228 x `paper` of them, which is `height` of the frame's height. The row and the sign are at `y`
// under the middle of the name's cloud (shares of the frame's height). Times in ms, turns in degrees.
// - at: the first is stamped onto the smoke, the next ones `every` after one another: each comes down on it within
//   `fall`, from nearer to us (`near` bigger, turned `twist` more).
// - step: from one's middle to the next; the outermost lean out by `lean`, and hang lower (`hang`, times the steps from the
//   middle squared); when there are four they are `four` times their size.
// - words: each line as big as fits `width`, but at most `most` (with three lines `three`), the last one's foot at `foot`; a
//   line is `line` times its letters' size high, `gap` between two.
// - picture: its middle's y, and about how high it is; over three lines it is `three` times its size. pictures: those a
//   tab can have, made of the game's own (asset keys), back to front, each with a soft shadow (`shadow`: the size of the
//   letters that would cast it, GameText).
export const TABS = {
	at: 2900,
	every: 190,
	fall: 250,
	near: 0.5,
	twist: 9,
	y: 0.35,
	height: 0.361,
	paper: 240,
	art: 2,
	step: 252,
	lean: 3.5,
	hang: 6,
	four: 0.86,
	words: { width: 186, most: 42, three: 34, foot: 101, line: 1.086, gap: 2 },
	picture: { y: -55, height: 132, three: 0.82 },
	shadow: 50,
	pictures: {
		spins: [{ key: SYMBOL_ART.S.key, x: 0, y: 0, scale: 132 / SYMBOL_ART.S.height, turn: 0 }],
		multiplier: [{ key: MULTI_ART[100].key, x: 0, y: 0, scale: 134 / 315, turn: 0 }],
		multipliers: [
			{ key: MULTI_ART[10].key, x: -47, y: -7, scale: 106 / 296, turn: -7 },
			{ key: MULTI_ART[100].key, x: 45, y: 7, scale: 112 / 315, turn: 7 },
		],
		wildReels: [
			{ key: 'wildReelCard', x: -27, y: 3, scale: 134 / 340, turn: -9 },
			{ key: 'wildReelCard', x: 27, y: 3, scale: 134 / 340, turn: 9 },
		],
		wild: [{ key: SYMBOL_ART.W.key, x: 0, y: 0, scale: 140 / SYMBOL_ART.W.height, turn: 0 }],
	},
	sign: { at: 3780, y: 0.588, size: 25 },
};

// The bunny on his cloud (CloudBunny: the user's cloudbunny.png, art-source/cloud-bunny-spine.py), in the free
// spins, where he stands on wide screens (BUNNY). His skeleton's origin is under the middle of the cloud, 1 unit
// = 1 px of the picture; mirrored, as he is. Places here are in the standing bunny's skeleton units from
// between his feet, so they go with his size; times in ms.
// - scale: of the standing bunny's, so their heads are about the same size; held: what he throws, of its size
//   in the standing bunny's fist.
// - beside: where the smoke gathers next to him, a cloud `small` of its size; ride: where he rides.
// - crouch, air: his jump onto it (bunny-motion.py's `jump`: down, then up and over), `high` at the top; `seat`:
//   how far over the cloud's underside he comes down (px of the cloud bunny's picture); the cloud grows to
//   its whole size as he comes; `squash` long he sinks into it, smoke puffing up round him (poof), and
//   he is the cloud bunny; then it carries him to his place (glide).
// - off: at the end he is himself again in another puff, his head about where it was, and hops off it (`hop`
//   long, `high` at the top: bunny-motion.py's `land` comes down as it ends) as the cloud drifts off (`away`).
// - poof: its clouds (kind, middle and width in px of the cloud bunny's picture from its origin): they swell up
//   over `up`, stay `stay`, and are gone after `gone`.
export const CLOUD_BUNNY = {
	scale: 1.04,
	held: 1.35,
	beside: { x: -430, y: -70, small: 0.6 },
	ride: { x: 70, y: -110 },
	crouch: 300,
	air: 600,
	high: 285,
	seat: 270,
	squash: 90,
	glide: { at: 420, time: 950 },
	off: { hop: 340, high: 120, away: 800 },
	poof: {
		up: 170,
		stay: 70,
		gone: 520,
		clouds: [
			{ kind: 'puff_1', x: 30, y: -910, width: 320, flip: false },
			{ kind: 'puff_2', x: -215, y: -835, width: 330, flip: true },
			{ kind: 'puff_2', x: 265, y: -845, width: 320, flip: false },
			{ kind: 'puff_3', x: 500, y: -460, width: 280, flip: false },
			{ kind: 'puff_3', x: -500, y: -450, width: 280, flip: true },
			{ kind: 'cloud', x: -170, y: -655, width: 860, flip: true },
			{ kind: 'cloud', x: 190, y: -635, width: 840, flip: false },
			{ kind: 'cloud', x: 0, y: -300, width: 1100, flip: false },
		],
	},
	shadow: { x: 0, width: 760, height: 90, color: 0x0e031a, alpha: 0.6, rings: 10 },
};
