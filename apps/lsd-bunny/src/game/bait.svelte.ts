import _ from 'lodash';

import { stateBet } from 'state-shared';

import { BOUGHT_FS } from './betModes';
import { stateGame } from './stateGame.svelte';
import { fxClock, startFxClock, until } from './fxClock.svelte';
import { BAIT, REEL_HEIGHT, rowHeight } from './constants';
import type { RawSymbol } from './types';

// The bait: two FS or more are on the board and what is still to come in could bring one more: the third starts the
// free spins, and in the base game each one after it makes them a better bonus. The columns where it
// could light up (Bait) and their new symbols drop in one by one, while the FS already down shake on the
// light's beat (SymbolRig's `tease`). In a spin (playBait) the reels still to come run out empty (emptied),
// then get theirs one reel after another; in a tumble (playBaitTumble) all the reels that lost symbols and have no FS
// yet (a reel has one at most) light up together and theirs come one after another from the left. Once the most FS there can be are down, or the player presses
// to skip it (skipBait), what is left drops in quickly. All times are fxClock's (ms).
export const bait = $state({
	// when it began (null: there is none): what the light's beat and the FS symbols' shakes are counted from
	since: null as number | null,
	// the reels of a spin whose symbols aren't all down yet
	waiting: {} as Record<number, true>,
	// the columns that are lit: since when, and when they go out again (null: not yet)
	lit: {} as Record<number, { from: number; out: number | null }>,
	// a reel that symbols are dropping in on: when each lands, by index (0: it isn't the bait's to drop: it is
	// in its place already, or one over or under the board)
	landings: {} as Record<number, number[]>,
});
let hurried = false;

// a press while a spin plays: what there is of the bait, or would be, is over with quickly
export const skipBait = () => {
	hurried = true;
};

// how long it has been going (s)
export const baitTime = () => (bait.since === null ? 0 : (fxClock.now - bait.since) / 1000);

const countFs = (reels: RawSymbol[][]) =>
	_.sumBy(reels, (reel) => reel.slice(1, -1).filter(({ name }) => name === 'S').length);

// the most FS the board can come to have; no more than the bonus has in the spin that buys it
const mostFs = () => {
	const bought = BOUGHT_FS[stateBet.activeBetModeKey.toUpperCase()];
	return stateGame.gameType === 'basegame' && bought ? bought : BAIT.most[stateGame.gameType];
};

// how many more FS could come onto the board as it is now, if that is worth the bait (0: too few are down, or
// there is no room for more)
export const fsToCome = () => {
	const down = countFs(
		stateGame.board.map(({ reelState }) =>
			_.sortBy(reelState.symbols, (symbol) => symbol.symbolIndex).map(({ rawSymbol }) => rawSymbol),
		),
	);
	return down < BAIT.from ? 0 : Math.max(0, mostFs() - down);
};

// where a symbol is drawn over its place as it drops in (board units; ReelSymbol): it waits a reel's height
// above it, falls speeding up, then bounces a little
export const baitOffset = (reel: number, index: number) => {
	const landings = bait.landings[reel];
	const landing = landings?.[index];
	if (!landing) return 0;
	const u = 1 - (landing - fxClock.now) / BAIT.fall;
	if (u <= 0) return -REEL_HEIGHT;
	if (u < 1) return -REEL_HEIGHT * (1 - u * u);
	const up = (fxClock.now - landing) / BAIT.bounceTime;
	const height = rowHeight(landings.length - 2);
	return up < 1 ? -BAIT.bounce * height * Math.sin(Math.PI * up) : 0;
};

// whether it is still to land (it plays its `land` as this ends)
export const baitFalling = (reel: number, index: number) => {
	const landing = bait.landings[reel]?.[index];
	return !!landing && fxClock.now < landing;
};

// how bright each lit column is now (0 to 1; Bait)
export const baitLights = () =>
	Object.entries(bait.lit).map(([reel, { from, out }]) => {
		const up = _.clamp((fxClock.now - from) / BAIT.light.in, 0, 1);
		const down = out === null ? 0 : _.clamp((fxClock.now - out) / BAIT.light.out, 0, 1);
		return { reel: Number(reel), alpha: up * up * (3 - 2 * up) * (1 - down) };
	});

const lightUp = (reel: number) => {
	bait.lit[reel] = { from: fxClock.now, out: null };
};
const goOut = (reel: number) => {
	const light = bait.lit[reel];
	if (!light || light.out !== null) return;
	const out = fxClock.now;
	light.out = out;
	// (unless it has been lit again since)
	until(() => fxClock.now >= out + BAIT.light.out).then(() => {
		if (bait.lit[reel]?.out === out) delete bait.lit[reel];
	});
};

// Lets symbols go one after another, the first at `from`, each `every` after the one before; from the
// `missing`th FS among them on, quickly.
type Coming = { reel: number; row: number; symbol: RawSymbol };
const letGo = (coming: Coming[], from: number, every: number, missing = Infinity) => {
	let landing = from + BAIT.fall;
	coming.forEach(({ reel, row, symbol }) => {
		bait.landings[reel][row] = landing;
		if (symbol.name === 'S') missing -= 1;
		landing += missing > 0 ? every : Math.min(every, BAIT.quick.every);
	});
};
// a reel's symbols from the bottom one up
const upwards = (reel: number, symbols: RawSymbol[]): Coming[] =>
	symbols.map((symbol, row) => ({ reel, row, symbol })).reverse();

// the ones still waiting over a reel go quickly now
const hurryIn = (reel: number) => {
	const landings = bait.landings[reel];
	let landing = fxClock.now + BAIT.fall;
	for (let row = landings.length - 2; row >= 1; row--) {
		if (landings[row] <= landing) continue;
		landings[row] = landing;
		landing += BAIT.quick.every;
	}
};
// (0: nothing is dropping in on it any more)
const lastLanding = (reel: number) => Math.max(0, ...(bait.landings[reel] ?? []));
const dropping = () => Object.keys(bait.landings).map(Number);
const isDown = (reel: number) => {
	delete bait.landings[reel];
	delete bait.waiting[reel];
};
// once everything that is dropping in has landed and settled, it is over
const finish = async () => {
	await until(() => dropping().every((reel) => fxClock.now >= lastLanding(reel) + BAIT.settle));
	dropping().forEach(isDown);
	bait.since = null;
};

// --- in a spin

// the board to spin to when the reels from `first` on wait for the bait: nothing on those
export const emptied = (board: RawSymbol[][], first: number): RawSymbol[][] =>
	board.map((reel, r) => (r < first ? reel : reel.map((symbol) => ({ ...symbol, blank: true }))));

const ranOut = (reel: number) => {
	const { scrolling, motion, symbols } = stateGame.board[reel].reelState;
	return !scrolling && motion === 'stopped' && !!symbols[0]?.rawSymbol.blank;
};

// plays it on the reels from `first` on, each empty once it has run out, and drops the board's symbols in; `held`: the
// ones that don't spin, sticky wild reels (they stay as they are)
export const playBait = async (board: RawSymbol[][], first: number, held: number[]) => {
	startFxClock();
	const pace = stateBet.isTurbo ? BAIT.turbo : 1;
	const left = _.difference(_.range(first, board.length), held);
	let missing = mostFs() - countFs(board.slice(0, first));
	hurried = false;
	bait.waiting = Object.fromEntries(left.map((reel) => [reel, true]));
	const dropIn = (reel: number, from: number, every: number) => {
		bait.landings[reel] = board[reel].map(() => 0);
		letGo(upwards(reel, board[reel]).slice(1, -1), from, every, missing);
		stateGame.board[reel].setSymbolsWithRawSymbols(board[reel]);
	};

	await until(() => ranOut(first));
	bait.since = fxClock.now;

	while (left.length && missing > 0 && !hurried) {
		const reel = left[0];
		lightUp(reel);
		const go = fxClock.now + BAIT.wait * pace;
		await until(() => hurried || (fxClock.now >= go && ranOut(reel)));
		if (hurried) break;
		left.shift();
		const [least, most] = BAIT.every;
		dropIn(reel, fxClock.now, pace * _.clamp(BAIT.all / (board[reel].length - 2), least, most));
		await until(() => hurried || fxClock.now >= lastLanding(reel) + BAIT.settle * pace);
		if (hurried) hurryIn(reel);
		missing -= countFs([board[reel]]);
		goOut(reel);
		until(() => fxClock.now >= lastLanding(reel) + BAIT.bounceTime).then(() => isDown(reel));
	}

	// the rest all together
	Object.keys(bait.lit).forEach((reel) => goOut(Number(reel)));
	await until(() => left.every(ranOut));
	left.forEach((reel, i) => dropIn(reel, fxClock.now + i * BAIT.quick.reels, BAIT.quick.every));
	await finish();
};

// --- in a tumble

// `reels`: those that lost symbols and have no FS yet, and how many each lost; the new ones are on them already, in their places (the
// top ones), and everything else drops into the gaps by itself (boardPlay playTumble); `missing`: fsToCome before
// they came
export const playBaitTumble = async (reels: { reel: number; count: number }[], missing: number) => {
	startFxClock();
	const pace = stateBet.isTurbo ? BAIT.turbo : 1;
	const { wait, all, every } = BAIT.tumble;
	hurried = false;
	bait.since = fxClock.now;
	const coming = reels.flatMap(({ reel, count }) => {
		const symbols = stateGame.board[reel].reelState.symbols.map(({ rawSymbol }) => rawSymbol);
		bait.landings[reel] = symbols.map(() => 0);
		lightUp(reel);
		return upwards(reel, symbols.slice(0, count + 1)).slice(0, -1);
	});
	letGo(coming, fxClock.now + wait * pace, pace * _.clamp(all / coming.length, ...every), missing);

	reels.forEach(({ reel }) => {
		until(() => hurried || fxClock.now >= lastLanding(reel) + BAIT.bounceTime).then(() =>
			goOut(reel),
		);
	});
	await until(() => hurried || dropping().every((reel) => fxClock.now >= lastLanding(reel)));
	if (hurried) dropping().forEach(hurryIn);
	await finish();
};
