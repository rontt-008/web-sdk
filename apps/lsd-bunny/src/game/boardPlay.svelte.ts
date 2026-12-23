import _ from 'lodash';
import { Tween } from 'svelte/motion';
import { linear, cubicOut, cubicIn, cubicInOut, backOut } from 'svelte/easing';

import { waitForTimeout } from 'utils-shared/wait';

import { stateGame, stateGameDerived } from './stateGame.svelte';
import type { Reel, ReelSymbol } from './stateGame.svelte';
import { stateLayoutDerived } from './stateLayout';
import { fxClock } from './fxClock.svelte';
import {
	TUMBLE,
	SYMBOL_MOTION,
	BALLOON,
	THROW_FX,
	MULTI,
	MULTI_CLOUD,
	EYE_GLOW,
	BOARD_SIZES,
	REEL_WIDTH,
	SYMBOL_FILL,
	getSymbolX,
	rowHeight,
	withRows,
} from './constants';
import type { Position, RawSymbol, SymbolName } from './types';

// What plays on the board between spins: the bunny's throw (the symbol it throws flying onto the board
// and the ones it hits turning into it), the multipliers (popping like balloons as they are collected to
// the frame's top right cloud, and multiplying the spin's win at its end), wins (the symbols' hits),
// tumbles (the winning symbols popping, the rest dropping and landing, new ones falling
// in), and what the free spins show (their count, the win multiplier, the banners). Positions are as the book gives them: rows counted from the reel's top padding symbol, so
// they are the symbols' indexes on a reel at rest.

const key = (reel: number, row: number) => `${reel}:${row}`;

export const boardPlay = $state({
	// the winning symbols, popping (keys of key())
	winning: {} as Record<string, true>,
	// each winning symbol's hit: it plays it each time its number here goes up (keys of key())
	hits: {} as Record<string, number>,
	// what a win's symbols won (book amount), shown on the board while they hit
	winAmount: 0,
	// the free spins: which one this is and how many there are (null outside them), and the multiplier
	freeSpins: null as { current: number; total: number } | null,
	multiplier: 1,
	// a big line across the board (free spins starting, more of them, their total, the max win)
	banner: null as { title: string; text: string } | null,
	// the bunny's throw: how many it has made (the bunny throws as this goes up), what it holds in its
	// fist (null: nothing), the symbol flying from its fist to the board (in the bunny's and the board's
	// parent's units, MainContainer's) and the ring bursting where it lands
	throws: 0,
	holding: null as SymbolName | null,
	flight: null as { symbol: SymbolName; from: Spot; to: Spot } | null,
	burst: null as Spot | null,
	// the symbols turning into the thrown one (keys of key(): when each starts turning, ms) and it
	turning: {} as Record<string, number>,
	turningTo: null as SymbolName | null,
	// the multipliers: the spin's (all it has collected, added up; 0: none, the cloud shows nothing), the
	// bunny's eye flashes (they flash as this goes up), the ones flying from their cells to the cloud and
	// the spin's flying from the cloud into its win at the end (null: none); `multiplied`: the spin's win
	// has been multiplied and shown (so setWin need not show it again)
	spinMultiplier: 0,
	glows: 0,
	collecting: [] as { value: number; x: number; y: number }[],
	merging: null as number | null,
	multiplied: false,
	// the multipliers popping like balloons as they are collected (keys of key(): when each starts to
	// inflate, fxClock ms); once burst, each is gone from the board until the tumble after it
	balloons: {} as Record<string, number>,
	// what bursts on the board now (BoardFx): balloons
	effects: [] as BoardEffect[],
});

// an effect on the board (BoardFx): where (board units), how big a symbol is there, when it started
// (fxClock ms), and a number to vary it by
export type BoardEffect = {
	id: number;
	kind: 'balloon';
	x: number;
	y: number;
	size: number;
	start: number;
	seed: number;
};
// how long each kind of effect lasts (ms)
export const EFFECT_TIME: Record<BoardEffect['kind'], number> = {
	balloon: BALLOON.burst,
};
let effectCount = 0;
const addEffect = (kind: BoardEffect['kind'], at: Position) => {
	const effect = { id: ++effectCount, kind, ...cellMiddle(at), size: cellSize(at), start: performance.now(), seed: Math.random() };
	boardPlay.effects.push(effect);
	setTimeout(() => {
		boardPlay.effects = boardPlay.effects.filter((e) => e.id !== effect.id);
	}, EFFECT_TIME[kind] + 100);
};

// the symbol at a place on the board now
const symbolAt = ({ reel, row }: Position) =>
	stateGame.board[reel]?.reelState.symbols.find((symbol) => symbol.symbolIndex === row)?.rawSymbol.name;

// a place in MainContainer's units, and a symbol's size there
export type Spot = { x: number; y: number; size: number };

// 0 to 1: the winning symbols' popping
const pop = new Tween(0);
// the throw's flight and burst (0 to 1) and the turning (ms since it began)
const flight = new Tween(0);
const burst = new Tween(0);
const turn = new Tween(0);
// the multipliers flying to the cloud (ms since they set off), the cloud's and the win's pop (their
// scale) and the spin's multiplier flying into its win (0 to 1)
const collect = new Tween(0);
const cloudPop = new Tween(1);
const winPop = new Tween(1);
const merge = new Tween(0);
// each reel's drop, 0 to 1, and how far above its place each symbol (by index) starts it
const drops = _.range(6).map(() => new Tween(1));
let dropOffsets: number[][] = _.range(6).map(() => []);

// how much of a winning symbol is left as it pops (1: all)
export const winScale = (reel: number, index: number) => {
	if (!boardPlay.winning[key(reel, index)]) return 1;
	return 1 - pop.current;
};

// how many times a symbol has been told to play its hit (SymbolRig plays it as this goes up)
export const hitOf = (reel: number, index: number) => boardPlay.hits[key(reel, index)] ?? 0;
let hitCount = 0;

// where a symbol is drawn below its place as its reel's drop plays (board units; negative is above it):
// it falls from its start speeding up, then bounces up a little and settles
export const dropOffset = (reel: number, index: number) => {
	const offset = dropOffsets[reel]?.[index] ?? 0;
	if (!offset) return 0;
	const t = drops[reel].current;
	const fall = DROP_FALL;
	if (t < fall) return offset * (1 - (t / fall) ** 2);
	return -TUMBLE.bounce * rowHeight(stateGame.rows[reel]) * Math.sin((Math.PI * (t - fall)) / (1 - fall));
};
const DROP_FALL = 0.82;

// whether a symbol is still falling in its reel's drop (it lands, SymbolRig's `land`, as this ends)
export const dropFalling = (reel: number, index: number) =>
	!!dropOffsets[reel]?.[index] && drops[reel].current < DROP_FALL;

// winInfo: the winning symbols play their hit, their win shown on the board; a wild among them tweaks
// (its hit), and the win shows for most of that
export const playWin = async (positions: Position[], amount: number) => {
	boardPlay.winning = {};
	boardPlay.winAmount = amount;
	hitCount += 1;
	const unique = _.uniqBy(positions, (p) => key(p.reel, p.row));
	unique.forEach((p) => {
		boardPlay.hits[key(p.reel, p.row)] = hitCount;
	});
	const wild = unique.some((p) => symbolAt(p) === 'W');
	await waitForTimeout(wild ? SYMBOL_MOTION.tweak * SYMBOL_MOTION.tweakShown : SYMBOL_MOTION.hit);
};

// Puts these symbols on a reel at rest. `were` has the one each of them was on the reel already (none if
// it is new): it goes on as the same one, with that one's id (Board keys them by it), so its skeleton
// plays on wherever it is now. Without it every symbol on the reel is made again and starts its idle over.
const setReel = (reel: Reel, symbols: RawSymbol[], were: (ReelSymbol | undefined)[]) => {
	reel.setSymbolsWithRawSymbols(symbols);
	reel.reelState.symbols.forEach((symbol, i) => {
		const was = were[i];
		if (was) symbol.id = was.id;
	});
};

// tumbleBoard: the winning symbols pop, then on each reel that lost some, the rest drop into the gaps
// and the new ones fall in from above. The book's new symbols for a reel are its new top padding symbol,
// then the ones that come in (all but one: the old top padding symbol drops in too).
export const playTumble = async ({
	explodingSymbols,
	newSymbols,
}: {
	explodingSymbols: Position[];
	newSymbols: RawSymbol[][];
}) => {
	boardPlay.winning = Object.fromEntries(explodingSymbols.map((p) => [key(p.reel, p.row), true]));
	await pop.set(1, { duration: TUMBLE.pop, easing: cubicOut });
	boardPlay.hits = {};
	boardPlay.balloons = {};

	const dropping: number[] = [];
	stateGame.board.forEach((reel, r) => {
		const gone = new Set(explodingSymbols.filter((p) => p.reel === r).map((p) => p.row));
		if (!gone.size) {
			dropOffsets[r] = [];
			return;
		}
		const rows = stateGame.rows[r];
		const height = rowHeight(rows);
		const old = _.sortBy(reel.reelState.symbols, (s) => s.symbolIndex);
		const kept = _.range(1, rows + 1).filter((row) => !gone.has(row));
		const fresh = withRows(newSymbols[r] ?? [], rows);
		// the new reel: new top padding, new symbols, then what stays: the old top padding, what is left,
		// the bottom padding
		const stay = [old[0], ...kept.map((row) => old[row]), old[rows + 1]];
		// everything from the old top padding up falls by all that went; what is left by what went under it
		const offsets = [
			...fresh.map(() => -gone.size * height),
			-gone.size * height,
			...kept.map((row, i) => (row - (fresh.length + 1 + i)) * height),
			0,
		];
		setReel(
			reel,
			[...fresh, ...stay.map((s) => s.rawSymbol)],
			[...fresh.map(() => undefined), ...stay],
		);
		dropOffsets[r] = offsets;
		drops[r].set(0, { duration: 0 });
		dropping.push(r);
	});

	boardPlay.winning = {};
	pop.set(0, { duration: 0 });
	await Promise.all(dropping.map((r) => drops[r].set(1, { duration: TUMBLE.drop, easing: linear })));
	dropping.forEach((r) => (dropOffsets[r] = []));
};

// --- the multipliers

// a symbol's middle on the board, and its size there (board units)
const cellMiddle = ({ reel, row }: Position) => ({
	x: getSymbolX(reel),
	y: (row - 0.5) * rowHeight(stateGame.rows[reel]),
});
const cellSize = ({ reel }: Position) => Math.min(REEL_WIDTH, rowHeight(stateGame.rows[reel])) * SYMBOL_FILL;

// a multiplier popping like a balloon now: how much it is stretched (x, y) as it inflates, or gone once
// it has burst (null: it isn't popping, or not yet)
export const balloonPose = (reel: number, index: number) => {
	const start = boardPlay.balloons[key(reel, index)];
	if (start === undefined) return null;
	const t = (fxClock.now - start) / BALLOON.inflate;
	if (t < 0) return null;
	if (t >= 1) return { x: 0, y: 0, gone: true };
	const grow = 1 + (BALLOON.swell - 1) * cubicIn(t);
	const wobble = 0.08 * t * Math.sin(Math.PI * 6 * t);
	return { x: grow * (1 + wobble), y: grow * (1 - wobble), gone: false };
};
const WIN_SPOT = { x: BOARD_SIZES.width / 2, y: BOARD_SIZES.height / 2 };

// the cloud's multiplier and the win over the reels: how big they are drawn now
export const cloudScale = () => cloudPop.current;
export const winTextScale = () => winPop.current;

const popCloud = () => {
	cloudPop.set(MULTI.pop, { duration: 0 });
	cloudPop.set(1, { duration: MULTI.popTime, easing: cubicOut });
};
// the win over the reels shows this amount, popping in
const showWin = (amount: number) => {
	boardPlay.winAmount = amount;
	winPop.set(MULTI.pop, { duration: 0 });
	winPop.set(1, { duration: MULTI.popTime, easing: backOut });
};

// a point `u` (0 to 1) of the way from a to b, in an arc `arc` high
const along = (a: { x: number; y: number }, b: { x: number; y: number }, u: number, arc: number) => ({
	x: a.x + (b.x - a.x) * u,
	y: a.y + (b.y - a.y) * u - arc * 4 * u * (1 - u),
});

// the multipliers flying to the cloud now (board units): each leaves its cell in turn, a little bigger
// as it rises, and shrinks into the cloud
export const collectPoses = () =>
	boardPlay.collecting.flatMap((fly, i) => {
		const u = _.clamp((collect.current - i * MULTI.stagger) / MULTI.flight, 0, 1);
		if (u >= 1) return [];
		const e = cubicInOut(u);
		return [{ value: fly.value, ...along(fly, MULTI_CLOUD, e, MULTI.arc), scale: 1 + 0.35 * Math.sin(Math.PI * e) - 0.25 * e }];
	});

// the spin's multiplier flying from the cloud into its win now (null: it isn't)
export const mergePose = () => {
	if (boardPlay.merging === null) return null;
	const u = merge.current;
	return { value: boardPlay.merging, ...along(MULTI_CLOUD, WIN_SPOT, u, -MULTI.arc), scale: 1 + 0.6 * Math.sin(Math.PI * u) - 0.4 * u };
};

// a new spin: no multiplier yet
export const resetMultipliers = () => {
	boardPlay.spinMultiplier = 0;
	boardPlay.collecting = [];
	boardPlay.merging = null;
	boardPlay.multiplied = false;
	boardPlay.balloons = {};
};

// collectMultipliers: the bunny's eyes flash purple (when it is on screen), then each multiplier that
// landed pops like a balloon in turn (inflating, then bursting: BoardFx) and its multiplier flies to the
// cloud, which counts up as they come in. The tumble after this fills their places.
export const playCollect = async ({
	positions,
	multiplier,
}: {
	positions: (Position & { multiplier: number })[];
	multiplier: number;
}) => {
	if (stateGameDerived.bunnyLayout().shown) {
		boardPlay.glows += 1;
		await waitForTimeout(EYE_GLOW.time * 0.55);
	}
	const inflating = performance.now();
	positions.forEach((p, i) => {
		boardPlay.balloons[key(p.reel, p.row)] = inflating + i * MULTI.stagger;
	});
	positions.forEach((p, i) => waitForTimeout(BALLOON.inflate + i * MULTI.stagger).then(() => addEffect('balloon', p)));
	await waitForTimeout(BALLOON.inflate);
	boardPlay.collecting = positions.map((p) => ({ value: p.multiplier, ...cellMiddle(p) }));
	const total = MULTI.flight + MULTI.stagger * (positions.length - 1);
	collect.set(0, { duration: 0 });
	const arrivals = positions.map((p, i) =>
		waitForTimeout(MULTI.flight + i * MULTI.stagger).then(() => {
			boardPlay.spinMultiplier += p.multiplier;
			popCloud();
		}),
	);
	await Promise.all([collect.set(total, { duration: total, easing: linear }), ...arrivals]);
	boardPlay.collecting = [];
	boardPlay.spinMultiplier = multiplier;
};

// applyMultiplier: the spin's win shows over the reels, its multiplier flies from the cloud into it and
// it turns into the multiplied win
export const playMultiplierWin = async ({ base, multiplier, amount }: { base: number; multiplier: number; amount: number }) => {
	boardPlay.winning = {};
	showWin(base);
	await waitForTimeout(MULTI.settle);
	boardPlay.spinMultiplier = 0;
	boardPlay.merging = multiplier;
	merge.set(0, { duration: 0 });
	await merge.set(1, { duration: MULTI.flight, easing: cubicIn });
	boardPlay.merging = null;
	showWin(amount);
	boardPlay.multiplied = true;
	await waitForTimeout(MULTI.hold);
};

// setWin: the spin's win over the reels for a moment, unless its multiplier has just shown it
export const playSpinWin = async (amount: number) => {
	if (boardPlay.multiplied) {
		boardPlay.multiplied = false;
		return;
	}
	boardPlay.winning = {};
	showWin(amount);
	await waitForTimeout(MULTI.holdPlain);
};

// after a spin or its tumbles: nothing left winning
export const clearWin = () => {
	boardPlay.winning = {};
	boardPlay.hits = {};
	boardPlay.winAmount = 0;
	pop.set(0, { duration: 0 });
};

// a banner across the board for a while
export const showBanner = async (title: string, text: string, duration = 1800) => {
	boardPlay.banner = { title, text };
	await waitForTimeout(duration);
	boardPlay.banner = null;
};

// --- the bunny's throw

// where a symbol on the board is, in MainContainer's units (the board's layout), and its size there
const cellSpot = ({ reel, row }: Position): Spot => {
	const layout = stateGameDerived.boardLayout();
	const height = rowHeight(stateGame.rows[reel]);
	return {
		x: layout.x + (getSymbolX(reel) - layout.pivot.x) * layout.scale,
		y: layout.y + ((row - 0.5) * height - layout.pivot.y) * layout.scale,
		size: Math.min(REEL_WIDTH, height) * SYMBOL_FILL * layout.scale,
	};
};

// just past the screen's top right corner, in MainContainer's units: where a symbol comes from when no
// bunny is there to throw it
const offScreenSpot = (size: number): Spot => {
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	return {
		x: main.width / 2 + canvas.width / 2 / main.scale + size,
		y: main.height / 2 - canvas.height / 2 / main.scale - size,
		size,
	};
};

// the bunny lets go of what it holds (its fist's spot), as its throw's `release` comes (Bunny onrelease)
let letGo: ((spot: Spot) => void) | null = null;
export const bunnyReleased = (spot: Spot) => {
	letGo?.(spot);
	letGo = null;
};

// the flying symbol now: from the fist to the cell, in an arc, spinning, growing to its size there
export const flightPose = () => {
	const f = boardPlay.flight;
	if (!f) return null;
	const u = flight.current;
	const length = Math.hypot(f.to.x - f.from.x, f.to.y - f.from.y);
	return {
		symbol: f.symbol,
		x: f.from.x + (f.to.x - f.from.x) * u,
		y: f.from.y + (f.to.y - f.from.y) * u - THROW_FX.arc * length * 4 * u * (1 - u),
		size: f.from.size + (f.to.size - f.from.size) * u,
		rotation: -2 * Math.PI * THROW_FX.spins * u,
	};
};

// the ring where it landed now: growing and fading
export const burstPose = () => {
	const b = boardPlay.burst;
	if (!b || burst.current >= 1) return null;
	const u = burst.current;
	return { x: b.x, y: b.y, radius: (b.size / 2) * (0.6 + (THROW_FX.ring - 0.6) * u), alpha: 1 - u };
};

// how far into turning a symbol on the board is (0 to 1; null: it isn't turning)
const turned = (reel: number, index: number) => {
	const start = boardPlay.turning[key(reel, index)];
	if (start === undefined) return null;
	return _.clamp((turn.current - start) / THROW_FX.morph, 0, 1);
};

// a turning symbol: its size (shrinking away, then the new one growing in a little too big and
// settling), its turn (half a turn out, half a turn in) and what it is now (the thrown symbol from half
// way; null: as it was)
export const turnScale = (reel: number, index: number) => {
	const t = turned(reel, index);
	if (t === null) return 1;
	return t < 0.5 ? 1 - cubicIn(t / 0.5) : backOut((t - 0.5) / 0.5);
};
export const turnRotation = (reel: number, index: number) => {
	const t = turned(reel, index);
	if (t === null) return 0;
	return t < 0.5 ? Math.PI * (t / 0.5) : -Math.PI * (1 - (t - 0.5) / 0.5);
};
export const turnedName = (reel: number, index: number) => {
	const t = turned(reel, index);
	return t !== null && t >= 0.5 ? boardPlay.turningTo : null;
};

// bunnyThrow: the bunny throws `symbol` (with no bunny on screen it comes in from the top right), it flies
// to `target`, a ring bursts there, and the symbols at `positions` turn into it, the target first and the
// rest by how far they are from it; then the reels hold the new symbols.
export const playThrow = async ({
	symbol,
	target,
	positions,
}: {
	symbol: SymbolName;
	target: Position;
	positions: Position[];
}) => {
	const to = cellSpot(target);
	let from: Spot | null = null;
	if (stateGameDerived.bunnyLayout().shown) {
		boardPlay.holding = symbol;
		const released = new Promise<Spot>((resolve) => (letGo = resolve));
		boardPlay.throws += 1;
		from = await Promise.race([released, waitForTimeout(THROW_FX.release).then(() => null)]);
		letGo = null;
	}
	boardPlay.holding = null;
	boardPlay.flight = { symbol, from: from ?? offScreenSpot(to.size), to };
	flight.set(0, { duration: 0 });
	await flight.set(1, { duration: THROW_FX.flight, easing: linear });
	boardPlay.flight = null;

	boardPlay.burst = to;
	burst.set(0, { duration: 0 });
	burst.set(1, { duration: THROW_FX.burst, easing: cubicOut });

	const away = (p: Position) => {
		const spot = cellSpot(p);
		return Math.hypot(spot.x - to.x, spot.y - to.y);
	};
	const farthest = Math.max(1, ...positions.map(away));
	boardPlay.turning = Object.fromEntries(
		positions.map((p) => [key(p.reel, p.row), (THROW_FX.spread * away(p)) / farthest]),
	);
	boardPlay.turningTo = symbol;
	const total = THROW_FX.spread + THROW_FX.morph;
	turn.set(0, { duration: 0 });
	await turn.set(total, { duration: total, easing: linear });

	// the reels now hold the thrown symbol where the others were
	stateGame.board.forEach((reel, r) => {
		const rows = new Set(positions.filter((p) => p.reel === r).map((p) => p.row));
		if (!rows.size) return;
		const old = _.sortBy(reel.reelState.symbols, (s) => s.symbolIndex);
		setReel(
			reel,
			old.map(({ rawSymbol }, i) => (rows.has(i) ? { ...rawSymbol, name: symbol } : rawSymbol)),
			old,
		);
	});
	boardPlay.turning = {};
	boardPlay.turningTo = null;
	boardPlay.burst = null;
};
