import _ from 'lodash';
import { Tween } from 'svelte/motion';
import { linear, cubicOut, cubicIn, cubicInOut, backOut } from 'svelte/easing';

import { waitForTimeout } from 'utils-shared/wait';

import { cellMiddle, cellSize, stateGame, stateGameDerived } from './stateGame.svelte';
import type { Reel, ReelSymbol } from './stateGame.svelte';
import { stateLayoutDerived } from './stateLayout';
import { fxClock, startFxClock, until } from './fxClock.svelte';
import { fsToCome, playBaitTumble } from './bait.svelte';
import { stopCheering } from './cheer.svelte';
import { addEffect } from './effects.svelte';
import { gameTextWidth } from './gameFont';
import { clearPayout, pace, presentWin, shadeReels } from './payout.svelte';
import {
	TUMBLE,
	SYMBOL_MOTION,
	BALLOON,
	THROW_FX,
	MULTI,
	MULTI_ART,
	MULTI_CLOUD,
	EYE_GLOW,
	POOF,
	REEL_HEIGHT,
	REEL_WIDTH,
	SYMBOL_FILL,
	BITE,
	WILD_REEL,
	asWildReel,
	getSymbolX,
	rowHeight,
	withRows,
} from './constants';
import type { Bonus } from './constants';
import type { Position, RawSymbol, SymbolName } from './types';

// What plays on the board between spins: the bunny's throw (the symbol it throws flying onto the board
// and the ones it hits turning into it) and its bite (a carrot's reel eaten: all wilds), the multipliers (popping like bubbles as they are collected to
// the frame's top right cloud, and multiplying the spin's win at its end), wins (the symbols' hits; what they pay is
// payout.svelte.ts's), tumbles (the winning symbols going up in smoke, the rest falling and landing, new ones falling
// in), and the free spins' count. Positions are as the book gives them: rows counted from the reel's top padding
// symbol, so they are the symbols' indexes on a reel at rest.

const key = (reel: number, row: number) => `${reel}:${row}`;

export const boardPlay = $state({
	// the winning symbols, over the violet the rest of the reels go (keys of key())
	won: {} as Record<string, true>,
	// each one's hit: it plays it each time its number here goes up (keys of key())
	hits: {} as Record<string, number>,
	// the ones popping: since when, and how long each takes (keys of key(); fxClock ms)
	popping: {} as Record<string, Span>,
	// the symbols falling into their places on each reel, by index (none: it isn't): from how far above (board
	// units), since when and how long (fxClock ms)
	falls: _.range(6).map(() => [] as ((Span & { height: number }) | undefined)[]),
	// the free spins: which one this is and how many there are, and which bonus they are, what the multipliers do
	// in them (constants BONUSES) (both null outside them)
	freeSpins: null as { current: number; total: number } | null,
	bonus: null as Bonus | null,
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
	// the bunny's bites: how many it has taken (it takes one as this goes up), and its teeth on a reel: which, since when
	// (fxClock ms) and how long things take (of BITE's times: payout pace)
	bites: 0,
	bite: null as { reel: number; start: number; pace: number } | null,
	// the multipliers: what the ones collected come to (0: none, the cloud shows nothing) and the
	// bunny's eye flashes (they flash as this goes up);
	// `multiplied`: the spin's win has been multiplied and shown (so setWin need not show it again)
	multiplier: 0,
	glows: 0,
	multiplied: false,
	// the ones popping as they are collected (keys of key()); once burst, each is gone from the board
	// until the tumble after it
	balloons: {} as Record<string, Balloon>,
});

type Span = { start: number; time: number };
// a multiplier popping: its balloon's place and size (board units), since when (fxClock ms) and how long things take (of
// BALLOON's times: payout pace); whether what is on the cloud is there already as its number comes to it, and whether
// that has
type Balloon = {
	value: number;
	x: number;
	y: number;
	size: number;
	start: number;
	pace: number;
	joins: boolean;
	there: boolean;
};

// what is at a place on the board now, and its name
const rawAt = ({ reel, row }: Position) =>
	stateGame.board[reel]?.reelState.symbols.find((symbol) => symbol.symbolIndex === row)?.rawSymbol;
const symbolAt = (place: Position) => rawAt(place)?.name;

// a place in MainContainer's units, and a symbol's size there
export type Spot = { x: number; y: number; size: number };

// the throw's flight and burst (0 to 1) and the turning (ms since it began)
const flight = new Tween(0);
const burst = new Tween(0);
const turn = new Tween(0);
// when a multiplier last came to the cloud (fxClock ms)
let cloudHit = $state(-Infinity);

// how far a winning symbol is into popping (0 to 1)
const popped = (reel: number, index: number) => {
	const popping = boardPlay.popping[key(reel, index)];
	return popping ? _.clamp((fxClock.now - popping.start) / popping.time, 0, 1) : 0;
};
// how big it is as it does: it swells, then is gone
export const winScale = (reel: number, index: number) => {
	const t = popped(reel, index);
	const swelling = 0.55;
	if (t < swelling) return 1 + (TUMBLE.swell - 1) * cubicOut(t / swelling);
	return TUMBLE.swell * (1 - cubicIn((t - swelling) / (1 - swelling)));
};

// a whole reel of wilds popping: it swells a little, gone under its smoke
export const wildReelPose = (reel: number) => {
	const t = popped(reel, 1);
	return { scale: 1 + (WILD_REEL.swell - 1) * cubicOut(t), alpha: 1 - cubicIn(t) };
};

// whether a symbol is one of the winners now (they stay over the violet)
export const hasWon = (reel: number, index: number) => !!boardPlay.won[key(reel, index)];

// how many times a symbol has been told to play its hit (SymbolRig plays it as this goes up)
export const hitOf = (reel: number, index: number) => boardPlay.hits[key(reel, index)] ?? 0;
let hitCount = 0;

// a symbol falling into its place in a tumble: how far below it it is drawn (`y`, board units; negative is above it)
// and how much longer than it is (`stretch`, a share of it). It speeds up as it falls, then bounces up a little and
// settles.
export const fallPose = (reel: number, index: number) => {
	const fall = boardPlay.falls[reel]?.[index];
	if (!fall) return { y: 0, stretch: 0 };
	const { height, start, time } = fall;
	const t = Math.max(0, (fxClock.now - start) / time);
	if (t < 1) {
		return {
			y: -height * (1 - t * t),
			stretch: TUMBLE.stretch * t * Math.sqrt(height / REEL_HEIGHT),
		};
	}
	const up = Math.min(1, (fxClock.now - start - time) / (TUMBLE.bounceTime * pace()));
	return {
		y: -TUMBLE.bounce * rowHeight(stateGame.rows[reel]) * Math.sin(Math.PI * up),
		stretch: 0,
	};
};

// whether it is still to land (it lands, SymbolRig's `land`, as this ends)
export const isDropping = (reel: number, index: number) => {
	const fall = boardPlay.falls[reel]?.[index];
	return !!fall && fxClock.now < fall.start + fall.time;
};

// winInfo: the winning symbols play their hit, the rest of the reels going violet; a wild among them tweaks (its
// hit), which goes on for longer. The FS that start free spins (or bring more) play all of theirs; they stay on the
// board, so the violet goes out while they are still over it
export const playWin = async (positions: Position[]) => {
	const winners = _.uniqBy(positions, (p) => key(p.reel, p.row));
	hitCount += 1;
	boardPlay.won = Object.fromEntries(winners.map((p) => [key(p.reel, p.row), true]));
	boardPlay.hits = Object.fromEntries(winners.map((p) => [key(p.reel, p.row), hitCount]));
	shadeReels(true);
	const among = (name: SymbolName) => winners.some((p) => symbolAt(p) === name);
	const { hit, tweak, tweakShown, scatter } = SYMBOL_MOTION;
	if (!among('S')) {
		await waitForTimeout((among('W') ? tweak * tweakShown : hit) * pace());
		return;
	}
	await waitForTimeout((scatter - TUMBLE.shadeOut) * pace());
	shadeReels(false);
	await waitForTimeout(TUMBLE.shadeOut * pace());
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

// tumbleBoard: one reel after another its winning symbols pop, each in a puff of smoke (a whole reel of wilds in a few
// down it), and what is left falls into the gaps, the new ones behind it. The book's new symbols for a reel are its new top padding symbol, then the ones
// that come in (all but one: the old top padding symbol falls in too). With two FS or more on the board, on the reels
// among them that could still get one (the math gives a reel one at most) the new ones don't fall with the rest but
// one by one, once all of them have (the bait: playBaitTumble); a reel that has its FS fills up as ever. (A sticky wild
// reel wins and stays: the book never has it go.)
export const playTumble = async ({
	explodingSymbols,
	newSymbols,
}: {
	explodingSymbols: Position[];
	newSymbols: RawSymbol[][];
}) => {
	startFxClock();
	const speed = pace();
	const wave = TUMBLE.wave * speed;
	// (the book has a wild in here once for every win it is in)
	const going = _.uniqBy(explodingSymbols, (p) => key(p.reel, p.row));
	const lost = stateGame.board.flatMap((_reel, r) => {
		const gone = going.filter((p) => p.reel === r).map((p) => p.row);
		return gone.length ? [{ r, gone }] : [];
	});
	const hasFs = (r: number) =>
		_.range(1, stateGame.rows[r] + 1).some((row) => symbolAt({ reel: r, row }) === 'S');
	const missing = fsToCome();
	const baited = missing ? lost.filter(({ r }) => !hasFs(r)) : [];

	// (the multipliers have burst already: playCollect)
	const winners = going.filter((p) => symbolAt(p) !== 'M');
	const start = fxClock.now;
	const time = winners.length ? TUMBLE.pop * speed : 0;
	const goneAt = (i: number) => start + time + (winners.length ? i * wave : 0);
	shadeReels(false);
	boardPlay.hits = {};
	winners.forEach((p) => {
		const wait = wave * lost.findIndex(({ r }) => r === p.reel);
		boardPlay.popping[key(p.reel, p.row)] = { start: start + wait, time };
		const raw = rawAt(p);
		const tint = POOF.tints[raw?.name ?? 'W'];
		const smoke = wait + time / 3;
		if (raw?.part === undefined) {
			addEffect({ kind: 'poof', ...cellMiddle(p), size: cellSize(p), tint }, smoke);
		} else if (raw.part === 0) {
			const { puffs, every, puff } = WILD_REEL;
			_.range(puffs).forEach((i) => {
				const at = { x: getSymbolX(p.reel), y: ((i + 0.5) / puffs) * REEL_HEIGHT };
				addEffect(
					{ kind: 'poof', ...at, size: puff * REEL_WIDTH, tint },
					smoke + i * every * speed,
				);
			});
		}
	});

	// a reel's new symbols, falling from `from` on; `landed`: when the last of all has
	let landed = 0;
	const fill = ({ r, gone }: (typeof lost)[number], from: number) => {
		const reel = stateGame.board[r];
		const rows = stateGame.rows[r];
		const old = _.sortBy(reel.reelState.symbols, (s) => s.symbolIndex);
		const kept = _.range(1, rows + 1).filter((row) => !gone.includes(row));
		const fresh = withRows(newSymbols[r] ?? [], rows);
		// from the top: new top padding, new symbols, then what stays: the old top padding, what is left, the
		// bottom padding
		const stay = [old[0], ...kept.map((row) => old[row]), old[rows + 1]];
		setReel(
			reel,
			[...fresh, ...stay.map((s) => s.rawSymbol)],
			[...fresh.map(() => undefined), ...stay],
		);
		gone.forEach((row) => {
			delete boardPlay.popping[key(r, row)];
			delete boardPlay.balloons[key(r, row)];
			delete boardPlay.won[key(r, row)];
		});
		// how many rows each falls: everything from the old top padding up all that went, what is left those that
		// went under it
		const all = baited.some((lure) => lure.r === r) ? 0 : gone.length;
		const falls = [
			...fresh.map(() => all),
			all,
			...kept.map((row, i) => fresh.length + 1 + i - row),
			0,
		];
		boardPlay.falls[r] = falls.map((count, i) => {
			if (!count) return undefined;
			const height = count * rowHeight(rows);
			const under = falls.slice(i + 1).filter(Boolean).length;
			const fall = {
				height,
				start: from + under * TUMBLE.every * speed,
				time: TUMBLE.fall * speed * Math.sqrt(height / REEL_HEIGHT),
			};
			landed = Math.max(landed, fall.start + fall.time);
			return fall;
		});
	};

	if (baited.length) {
		await until(() => fxClock.now >= goneAt(lost.length - 1));
		lost.forEach((reel, i) => fill(reel, fxClock.now + i * wave));
		stopCheering();
		await playBaitTumble(
			baited.map(({ r, gone }) => ({ reel: r, count: gone.length })),
			missing,
		);
	} else {
		await Promise.all(
			lost.map(async (reel, i) => {
				await until(() => fxClock.now >= goneAt(i));
				fill(reel, fxClock.now);
			}),
		);
	}
	await until(() => fxClock.now >= landed + TUMBLE.bounceTime * speed);
	lost.forEach(({ r }) => (boardPlay.falls[r] = []));
};

// --- the multipliers

// how long ago one began to pop (ms of BALLOON's)
const poppingFor = ({ start, pace }: Balloon) => (fxClock.now - start) / pace;

// a multiplier popping on its reel now: how far into its swell it is (ms), or gone once it has burst (null: it isn't
// popping, or not yet)
export const balloonPose = (reel: number, index: number) => {
	const balloon = boardPlay.balloons[key(reel, index)];
	const time = balloon ? poppingFor(balloon) : -1;
	return time < 0 ? null : { time, gone: time >= BALLOON.swell };
};

// the ones bursting now, over the reels (board units; `time`: ms into it)
export const burstPoses = () =>
	Object.entries(boardPlay.balloons).flatMap(([id, balloon]) => {
		const { value, x, y, size } = balloon;
		const time = poppingFor(balloon) - BALLOON.swell;
		return time < 0 || time >= BALLOON.burst ? [] : [{ id, value, x, y, size, time }];
	});

// a spring let go: up to 1 at once, a little back past 0, and still (0) by the time t is 1
const spring = (t: number) =>
	t <= 0 || t >= 1 ? 0 : 1.965 * Math.exp(-4 * t) * Math.sin(2.5 * Math.PI * t) * (1 - t ** 4);

// the cloud's multiplier: how big it is drawn now
export const cloudScale = () =>
	1 + (MULTI.pop - 1) * spring((fxClock.now - cloudHit) / MULTI.popTime);

// how big a multiplier's number is on its balloon (`size` wide, at rest), as a scale of the text it flies off as
// (MULTI.text, which is smaller for the long ones)
const numberScale = (value: number, size: number) => {
	const art = MULTI_ART[value];
	const { size: tall, maxWidth } = MULTI.text;
	const letters = tall * Math.min(1, maxWidth / gameTextWidth(`x${value}`, tall));
	return ((art ? art.text / art.ball.size : 0.4) * size) / letters;
};

// a balloon's number let go as it bursts: from 1 (as grown as it was on it) up a little more at once, then down to 0
// (its size at rest), a little past that, and still by the time t is 1
const letGrow = (t: number) => {
	if (t >= 1) return 0;
	const swing = 2.4 * Math.PI * t;
	return Math.exp(-5 * t) * (Math.cos(swing) + 2.2 * Math.sin(swing)) * (1 - t ** 4);
};

// the multipliers' numbers on their way to the cloud now (board units): each comes out of its balloon as that bursts,
// hangs there a moment, draws back and flies off, stretched (`stretch`) the way it goes (`way`), into what is on the cloud
export const collectPoses = () =>
	Object.entries(boardPlay.balloons).flatMap(([id, balloon]) => {
		const { grown, spring: settle, hang, back, stretch } = BALLOON.number;
		const { value, x, y, size, joins, there } = balloon;
		const t = poppingFor(balloon) - BALLOON.swell;
		if (t < 0 || there) return [];
		const u = _.clamp((t - hang) / MULTI.flight, 0, 1);
		const way = Math.atan2(MULTI_CLOUD.y - y, MULTI_CLOUD.x - x);
		const e = 0.65 * cubicInOut(u) + 0.35 * u ** 3;
		const pull = back * Math.sin(Math.PI * Math.min(1, u / 0.4));
		const out = numberScale(value, size);
		return [
			{
				id,
				value,
				x: x + (MULTI_CLOUD.x - x) * e - pull * Math.cos(way),
				y: y + (MULTI_CLOUD.y - y) * e - pull * Math.sin(way) - MULTI.arc * 4 * e * (1 - e),
				scale: (out + ((joins ? 0.55 : 1) - out) * e) * (1 + (grown - 1) * letGrow(t / settle)),
				way,
				stretch: stretch * u * u,
			},
		];
	});

// a new spin: no multiplier yet, but in the bonuses that keep it
export const resetMultipliers = () => {
	if (!boardPlay.bonus?.keeps) boardPlay.multiplier = 0;
	boardPlay.multiplied = false;
	boardPlay.balloons = {};
};

// collectMultipliers: the bunny's eyes light up violet (when it is on screen), then each multiplier that
// landed pops like a bubble in turn (swelling on its reel, then bursting: BoardFx) and its number flies to the
// cloud, where it is added to what is there, or multiplies it in the bonuses that say so (`multiplier`: what they
// come to). The tumble after this fills their places.
export const playCollect = async ({
	positions,
	multiplier,
}: {
	positions: (Position & { multiplier: number })[];
	multiplier: number;
}) => {
	if (stateGameDerived.bunnyLayout().shown) {
		boardPlay.glows += 1;
		await waitForTimeout(EYE_GLOW.lead);
	}
	startFxClock();
	const speed = pace();
	const start = fxClock.now;
	const joins = boardPlay.multiplier > 0;
	// (the nearest to the cloud first, so none flies over one that is still to go)
	const away = (p: Position) => {
		const { x, y } = cellMiddle(p);
		return Math.hypot(MULTI_CLOUD.x - x, MULTI_CLOUD.y - y);
	};
	await Promise.all(
		_.sortBy(positions, away).map(async (p, i) => {
			const id = key(p.reel, p.row);
			const from = start + i * MULTI.stagger * speed;
			boardPlay.balloons[id] = {
				value: p.multiplier,
				...cellMiddle(p),
				size: cellSize(p),
				start: from,
				pace: speed,
				joins: joins || i > 0,
				there: false,
			};
			const arrives = from + (BALLOON.swell + BALLOON.number.hang + MULTI.flight) * speed;
			await until(() => fxClock.now >= arrives);
			const now = boardPlay.multiplier;
			// (it goes no further than the book's: the math has a top)
			boardPlay.multiplier = boardPlay.bonus?.multiplies
				? Math.min(Math.max(now, 1) * p.multiplier, multiplier)
				: now + p.multiplier;
			if (boardPlay.balloons[id]) boardPlay.balloons[id].there = true;
			cloudHit = fxClock.now;
		}),
	);
	boardPlay.multiplier = multiplier;
};

// applyMultiplier: the spin's win comes to the middle of the board, the multiplier flies from the cloud into it (and
// stays on the cloud too in the bonuses that keep it) and it counts up to the multiplied win (payout presentWin)
export const playMultiplierWin = async (win: {
	base: number;
	multiplier: number;
	amount: number;
}) => {
	await presentWin({
		...win,
		onmultiply: () => {
			if (!boardPlay.bonus?.keeps) boardPlay.multiplier = 0;
		},
	});
	boardPlay.multiplied = true;
};

// setWin: the spin's win, unless its multiplier has just shown it
export const playSpinWin = async (amount: number) => {
	if (!boardPlay.multiplied) await presentWin({ amount });
	boardPlay.multiplied = false;
};

// after a spin or its tumbles: nothing left winning
export const clearWin = () => {
	boardPlay.won = {};
	boardPlay.hits = {};
	boardPlay.popping = {};
	clearPayout();
};

// --- the bunny's bite

// bunnyBite: a carrot has landed (`target`). It hops, the bunny takes a bite and its teeth eat the carrot's reel
// (constants BITE): once they have bitten shut on it, all it shows is a whole reel of wilds
export const playBite = async ({ target }: { target: Position }) => {
	startFxClock();
	const speed = pace();
	const start = fxClock.now;
	hitCount += 1;
	boardPlay.hits = { [key(target.reel, target.row)]: hitCount };
	stopCheering();
	boardPlay.bites += 1;
	boardPlay.bite = { reel: target.reel, start, pace: speed };

	await until(() => fxClock.now >= start + BITE.shut * speed);
	const reel = stateGame.board[target.reel];
	const old = _.sortBy(reel.reelState.symbols, (s) => s.symbolIndex);
	setReel(
		reel,
		asWildReel(old.map(({ rawSymbol }) => rawSymbol)),
		old.map((symbol, i) => (i && i < old.length - 1 ? undefined : symbol)),
	);
	boardPlay.hits = {};

	await until(() => fxClock.now >= start + BITE.time * speed);
	boardPlay.bite = null;
};

// the teeth on a reel now: how far into their bite (s; null: there are none)
export const teethPose = () => {
	if (!boardPlay.bite) return null;
	const { reel, start, pace } = boardPlay.bite;
	return { reel, time: Math.max(0, fxClock.now - start) / 1000 / pace };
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
	// fastest as it leaves the fist, about as fast as the hand goes
	await flight.set(1, { duration: THROW_FX.flight, easing: (t) => t * (1.6 - 0.6 * t) });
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
