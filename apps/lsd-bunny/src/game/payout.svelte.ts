import _ from 'lodash';
import { Tween } from 'svelte/motion';
import { backOut, cubicIn, cubicInOut, cubicOut } from 'svelte/easing';

import { BOOK_AMOUNT_MULTIPLIER } from 'constants-shared/bet';
import { stateBet } from 'state-shared';
import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

import { dance, finish, heatUp, stopCheering } from './cheer.svelte';
import { addEffect } from './effects.svelte';
import { fxClock, startFxClock, until } from './fxClock.svelte';
import { gameTextWidth } from './gameFont';
import { cellMiddle, stateGame } from './stateGame.svelte';
import {
	BOARD_SIZES,
	CHEER,
	MULTI,
	MULTI_CLOUD,
	PAYOUT,
	POOF,
	REEL_HEIGHT,
	REEL_WIDTH,
	TUMBLE,
	WILD_REEL,
	getSymbolX,
} from './constants';
import type { Position } from './types';

// What the wins pay (constants PAYOUT; board units, ms). Each win's amount pops up on its own symbols as they hit
// (showAmounts) and flies into a small cloud on the frame as they go (collectAmounts), which so has what the spin
// has won so far. At the spin's end (presentWin) a small win is just said once more there; else the cloud comes to
// the middle of the board, growing, the multiplier flies into it and the win counts up, a word over it for how good
// it is. Then it is gone in a puff of smoke. The bunny dances from the first win on, wilder the more it is, and does
// something for how good it was as all of it is there (cheer.svelte.ts). The state here says when things began; where they
// are at any moment comes from the pose functions, off fxClock.
type Time = number | null;
type Win = { win: number; positions: Position[] };

export const payout = $state({
	// the amounts on the symbols: when each came up, and when it left for the cloud (null: it hasn't)
	amounts: [] as {
		id: number;
		text: string;
		size: number;
		x: number;
		y: number;
		pace: number;
		born: number;
		left: Time;
	}[],
	// the cloud: since when it is there (null: it isn't), and when it went
	came: null as Time,
	went: null as Time,
	// it says how good what is on it is
	titled: false,
	// the multiplier on its way into it, and since when
	multiplier: null as { value: number; left: number } | null,
	// the win is being shown in the middle: a press hurries it
	showing: false,
});

// where the cloud is on its way from and to, when something last hit it, and what its amount counts from and to
type Place = { x: number; y: number; width: number };
type Move<T> = { from: T; to: T; start: number; time: number };
const still = <T>(at: T): Move<T> => ({ from: at, to: at, start: 0, time: 0 });
let moving = $state.raw(still<Place>({ x: 0, y: 0, width: 0 }));
let counting = $state.raw(still(0));
let bump = $state.raw({ at: 0, by: 0 });
let hurried = false;
let count = 0;

const clamp = (v: number) => Math.min(1, Math.max(0, v));
const mix = (a: number, b: number, u: number) => a + (b - a) * u;
const along = ({ start, time }: { start: number; time: number }) =>
	time ? clamp((fxClock.now - start) / time) : 1;

// how long things take: shorter with turbo on
export const pace = () => (stateBet.isTurbo ? TUMBLE.turbo : 1);
// that long, or till a press
const pause = (time: number) => {
	const end = fxClock.now + time * pace();
	return until(() => hurried || fxClock.now >= end);
};

// a press while a win shows in the middle: its count is over at once, and once it is, the win is gone
export const hurryPayout = () => {
	hurried = true;
};

// --- the reels go violet but for the winners (Board)
const shade = new Tween(0, { easing: cubicOut });
export const winShade = () => shade.current;
export const shadeReels = (on: boolean) => {
	if (shade.target === (on ? 1 : 0)) return;
	shade.set(on ? 1 : 0, { duration: (on ? TUMBLE.shadeIn : TUMBLE.shadeOut) * pace() });
};

// --- the amounts on the symbols

// what an amount takes up, x and y its middle
type Box = { x: number; y: number; width: number; size: number };
// what is on the whole reels of wilds: their bunnies and their ways
const onWildReels = (): Box[] =>
	stateGame.board.flatMap(({ reelState }, reel) =>
		reelState.symbols.some(({ rawSymbol }) => rawSymbol.part !== undefined)
			? [WILD_REEL.bunny, WILD_REEL.ways].map(({ y, height }) => ({
					x: getSymbolX(reel),
					y: y * REEL_HEIGHT,
					width: REEL_WIDTH,
					size: height * REEL_HEIGHT,
				}))
			: [],
	);

// winInfo: each win's amount on the one of its symbols nearest their middle, clear of the other amounts and of what is on
// a whole reel of wilds; the more it is, the bigger
export const showAmounts = (wins: Win[]) => {
	startFxClock();
	dance();
	const { size: sizes, maxWidth, every } = PAYOUT.amount;
	const taken = onWildReels();
	wins.forEach(({ win, positions }, i) => {
		const text = bookEventAmountToCurrencyString(win);
		const size = mix(...sizes, clamp(Math.log10((10 * win) / BOOK_AMOUNT_MULTIPLIER) / 2));
		const width = Math.min(maxWidth, gameTextWidth(text, size));
		const cells = positions.map(cellMiddle);
		const middle = { x: _.meanBy(cells, 'x'), y: _.meanBy(cells, 'y') };
		const near = _.sortBy(cells, ({ x, y }) => Math.hypot(x - middle.x, y - middle.y));
		const room = (cell: { x: number; y: number }) =>
			Math.min(
				Infinity,
				...taken.map((other) =>
					Math.max(
						Math.abs(other.x - cell.x) / ((other.width + width) / 2),
						Math.abs(other.y - cell.y) / ((other.size + size) / 2),
					),
				),
			);
		const { x, y } = near.find((cell) => room(cell) >= 1.2) ?? _.maxBy(near, room) ?? middle;
		taken.push({ x, y, width, size });
		payout.amounts.push({
			id: ++count,
			text,
			size,
			x: _.clamp(x, width / 2, BOARD_SIZES.width - width / 2),
			y,
			pace: pace(),
			born: fxClock.now + i * every * pace(),
			left: null,
		});
	});
};

// where each is now: popping up, rising a little, then on its way to the cloud
export const amountPoses = () =>
	payout.amounts.flatMap(({ id, text, size, x, y, pace, born, left }) => {
		const { pop, rise, riseTime, fly, arc } = PAYOUT.amount;
		const t = (fxClock.now - born) / pace;
		if (t < 0) return [];
		const u = left === null ? 0 : clamp((fxClock.now - left) / (fly * pace));
		const home = cloudPlace();
		return [
			{
				id,
				text,
				size,
				x: mix(x, home.x, cubicInOut(u)),
				y:
					mix(y - rise * cubicOut(clamp(t / riseTime)), home.y, cubicInOut(u)) -
					arc * 4 * u * (1 - u),
				scale: (0.3 + 0.7 * backOut(clamp(t / pop))) * mix(1, 0.6, cubicIn(u)),
				alpha: 1 - cubicIn(clamp(3 * u - 2)),
			},
		];
	});

// --- the cloud

const onFrame = (): Place => {
	const { x, freeX, y, width } = PAYOUT.cloud.top;
	return { x: stateGame.gameType === 'freegame' ? freeX : x, y, width };
};
const cloudPlace = (): Place => {
	const u = cubicInOut(along(moving));
	return _.mapValues(moving.to, (to, key) => mix(moving.from[key as keyof Place], to, u));
};
const goTo = (to: Place, time: number) => {
	moving = { from: cloudPlace(), to, start: fxClock.now, time: time * pace() };
};
const countTo = (to: number, time: number) => {
	counting = { from: cloudAmount().value, to, start: fxClock.now, time: time * pace() };
};
const hit = (by = 1) => {
	bump = { at: fxClock.now, by };
};

// it comes up on the frame, with nothing on it yet
const come = () => {
	if (payout.came !== null && payout.went === null) return;
	startFxClock();
	moving = still(onFrame());
	counting = still(0);
	payout.titled = false;
	payout.went = null;
	payout.came = fxClock.now;
};
const goAway = async () => {
	const { x, y, width } = cloudPlace();
	const gone = fxClock.now + PAYOUT.cloud.leave * pace();
	payout.went = fxClock.now;
	stopCheering();
	shadeReels(false);
	PAYOUT.cloud.puffs.forEach((puff) =>
		addEffect({
			kind: 'puff',
			x: x + puff.x * width,
			y: y + puff.y * width,
			size: puff.size * width,
			tint: POOF.cloud,
		}),
	);
	await until(() => fxClock.now >= gone);
	payout.came = null;
};

// the cloud now (null: there is none): what hits it squashes it, wobbling
export const cloudPose = () => {
	if (payout.came === null) return null;
	const { grow, leave, width: full, squash, wobble } = PAYOUT.cloud;
	const { x, y, width } = cloudPlace();
	const grown = backOut(clamp((fxClock.now - payout.came) / (grow * pace())));
	const gone = payout.went === null ? 0 : clamp((fxClock.now - payout.went) / (leave * pace()));
	const t = (fxClock.now - bump.at) / wobble;
	const flat = squash * bump.by * Math.exp(-2.2 * t) * Math.cos(2 * Math.PI * t);
	const size = (width / full) * grown * (1 - cubicIn(gone));
	return {
		x,
		y: y + PAYOUT.cloud.drift * Math.sin(fxClock.now / 600),
		scale: { x: size * (1 + flat), y: size * (1 - flat) },
	};
};
// what is on it now (0: nothing yet). It counts up by the same factor in the same time, not the same amount, slower at
// the end: so a big win goes through the words for the smaller ones on its way
export const cloudAmount = () => {
	const { from, to } = counting;
	const u = along(counting);
	const e = 1 - (1 - u) ** 1.5;
	const value = u < 1 ? Math.floor(from ? from * (to / from) ** e : to * e) : to;
	return { value, text: bookEventAmountToCurrencyString(value, { counting: u < 1 }) };
};
// how good a win is (PAYOUT.levels), and the bunny dancing as wildly
export const levelOf = (amount: number) =>
	_.findLast(PAYOUT.levels, ({ from }) => amount >= from * BOOK_AMOUNT_MULTIPLIER) ??
	PAYOUT.levels[0];
const danceTo = (amount: number) => heatUp(PAYOUT.levels.indexOf(levelOf(amount)));
// the word for what is on it ('': none)
export const cloudTitle = () => (payout.titled ? levelOf(cloudAmount().value).title : '');

// updateTumbleWin: the amounts fly off their symbols into the cloud, which then says `total`, the spin's win so far.
// It goes on while the reels tumble; what comes at the spin's end waits for it (`collecting`).
let collecting: Promise<unknown> = Promise.resolve();
export const collectAmounts = (total: number) => {
	come();
	danceTo(total);
	const { fly, flyEvery } = PAYOUT.amount;
	const leaving = payout.amounts.filter(({ left }) => left === null);
	const start = fxClock.now;
	if (!leaving.length) countTo(total, 0);
	collecting = Promise.all(
		leaving.map(async (amount, i) => {
			amount.left = start + i * flyEvery * amount.pace;
			const there = amount.left + fly * amount.pace;
			await until(() => fxClock.now >= there);
			payout.amounts = payout.amounts.filter(({ id }) => id !== amount.id);
			hit();
			if (!i) countTo(total, flyEvery * leaving.length + PAYOUT.count);
		}),
	);
};

// the multiplier on its way from the frame's top right cloud into the win (null: it isn't)
export const multiplierPose = () => {
	if (!payout.multiplier) return null;
	const { value, left } = payout.multiplier;
	const u = clamp((fxClock.now - left) / (MULTI.flight * pace()));
	const to = cloudPlace();
	const e = cubicIn(u);
	return {
		value,
		x: mix(MULTI_CLOUD.x, to.x, e),
		y: mix(MULTI_CLOUD.y, to.y, e) - MULTI.arc * 4 * e * (1 - e),
		scale: 1 + 0.9 * Math.sin(Math.PI * Math.min(1, 0.72 * u)),
	};
};

// The spin's win at its end: `amount`, or `base` that a `multiplier` makes it (setWin, applyMultiplier; `onmultiply`:
// as that sets off).
export const presentWin = async ({
	amount,
	base = amount,
	multiplier,
	onmultiply,
}: {
	amount: number;
	base?: number;
	multiplier?: number;
	onmultiply?: () => void;
}) => {
	await collecting;
	come();
	hurried = false;
	const { middle, nod, settle, short } = PAYOUT;
	const level = levelOf(amount);
	countTo(base, 0);

	// a small one is just said once more where it is
	if (!multiplier && !level.middle) {
		hit();
		await pause(nod);
		return goAway();
	}

	// what the bunny does for it, to be at its height as all of it is there, in `time`, and over as it goes (pressed on:
	// only a quick leap)
	const finale = _.once(() => {
		const { lead } = CHEER;
		const { leave } = PAYOUT.cloud;
		if (!level.cheer) return;
		if (hurried) finish('yes', (short + leave) * pace());
		else finish(level.cheer, (lead + level.hold + leave) * pace());
	});
	const finaleIn = (time: number) => pause(time - CHEER.lead).then(finale);

	payout.showing = true;
	shadeReels(true);
	goTo({ ...middle, width: multiplier ? PAYOUT.levels[0].width : level.width }, PAYOUT.cloud.move);
	if (multiplier) {
		dance();
		danceTo(base);
	} else finaleIn(PAYOUT.cloud.move);
	await pause(PAYOUT.cloud.move);
	payout.titled = true;
	hit();
	if (multiplier) {
		await pause(settle);
		onmultiply?.();
		payout.multiplier = { value: multiplier, left: fxClock.now };
		await pause(MULTI.flight);
		payout.multiplier = null;
		hit(1.7);
		countTo(amount, level.count);
		// each word it comes to on its way lands on it
		PAYOUT.levels.forEach(({ from, title }) => {
			const least = from * BOOK_AMOUNT_MULTIPLIER;
			if (!title || least <= base || least > amount) return;
			until(() => hurried || cloudAmount().value >= least).then(() => {
				if (hurried) return;
				hit();
				danceTo(least);
			});
		});
		goTo({ ...middle, width: level.width }, level.count);
		finaleIn(level.count);
		await pause(level.count);
		// (pressed on)
		if (hurried) countTo(amount, 0);
		hit();
	}
	finale();
	if (hurried) goTo({ ...middle, width: level.width }, 0);
	const hold = hurried ? short : level.hold;
	hurried = false;
	await pause(hold);
	payout.showing = false;
	await goAway();
};

// nothing of it left
export const clearPayout = () => {
	payout.amounts = [];
	payout.came = null;
	payout.went = null;
	payout.multiplier = null;
	payout.showing = false;
	stopCheering();
	shadeReels(false);
};
