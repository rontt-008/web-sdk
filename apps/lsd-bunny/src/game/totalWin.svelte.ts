import { cubicIn, cubicInOut } from 'svelte/easing';

import { stateBetDerived } from 'state-shared';
import {
	bookEventAmountToCurrencyString,
	bookEventAmountToNormalisedAmount,
} from 'utils-shared/amount';
import { waitForTimeout } from 'utils-shared/wait';

import { boardPlay } from './boardPlay.svelte';
import {
	bend,
	bonusSmoke,
	chance,
	clamp,
	cloudBunnyPose,
	frame,
	inFrame,
	mix,
	popIn,
	type SmokePose,
} from './bonusSmoke.svelte';
import { SMOKE } from './constants';
import { fxClock, startFxClock } from './fxClock.svelte';
import { gameTextLetters, gameTextWidth } from './gameFont';
import { stateGameDerived } from './stateGame.svelte';
import type { SymbolName } from './types';

// What the free spins won, as they end (showTotal, clearTotal), and more of them won in them (showMoreSpins),
// drawn by TotalWin: smoke bursts out of the cloud the bunny rides over the board, with the text on its middle
// cloud in the game's font. A title pops in, then the total drops onto the cloud digit by digit, the cloud
// giving under each; as the last one lands the bunny bounces and smileys and mushrooms fly out from behind the
// cloud, more of them the more was won. The state here says when each step began; where everything is at any
// moment comes from the pose functions below, off fxClock, in MainContainer's units.

// Places are from the frame's middle: a cloud's x, y and width in shares of the frame's width and height (as
// constants SMOKE's bank), the text's all in shares of its height. Times in ms.
// - come: the clouds set off within `spread`, the nearest to the bunny first, and take `travel` each; clear: they
//   go within `spread`, from the middle out.
// - fall: how a digit drops, from how `high` and how long; pace: how long until the next one: the whole
//   digits take their time, each `slower` than the one before, the rest of the text comes quickly after them.
// - wave: once all is there the digits hop in turn (`step` apart, `hop` long, `high`), and again `every` so often.
// - fly: the symbols flying out as the last digit lands: how fast up (`up` to `up` + `more`) and to the
//   sides, `gravity` (frame heights a second), and its size.
// - shadow: how far from a letter its shadow on the cloud is.
// - settle: how long after the last digit a press goes on (so a second quick one doesn't miss it all), auto: how
//   long it stays with autoplay, more: how long "+5 free spins" does.
const TOTAL = {
	come: { spread: 460, travel: 620 },
	clear: { spread: 240, travel: 460 },
	fall: { time: 180, high: 0.36 },
	pace: { whole: 110, slower: 28, rest: 45 },
	wave: { first: 1000, every: 2800, step: 70, hop: 380, high: 0.026 },
	fly: { up: 1.3, more: 0.65, aside: 0.7, gravity: 2.6, size: 0.07, bigger: 0.07 },
	shadow: { x: 0.007, y: 0.02 },
	settle: 400,
	auto: 2600,
	more: 1100,
};

type Line = { size: number; y: number };
type Layout = {
	bank: (typeof SMOKE.bank)[number][];
	title: Line & { arc: number; at: number; every: number };
	big: Line & { maxWidth: number; at: number };
	under: Line & { after: number };
	press: Line & { after: number };
};
// the total: over the whole board, the opening's smoke with a bigger cloud in the middle
const WHOLE: Layout = {
	bank: [
		...SMOKE.bank.slice(0, -1),
		{ kind: 'plain', x: 0, y: -0.02, width: 1.14, flip: false, turn: 4 },
	],
	title: { size: 0.13, y: -0.245, arc: 0.035, at: 800, every: 45 },
	big: { size: 0.25, y: 0, maxWidth: 1.1, at: 1200 },
	under: { size: 0.068, y: 0.175, after: 260 },
	press: { size: 0.05, y: 0.415, after: 650 },
};
// more free spins: only a few clouds over the middle of the reels
const SMALL: Layout = {
	bank: [
		{ kind: 'cloud', x: 0.02, y: -0.16, width: 0.5, flip: true, turn: 0 },
		{ kind: 'cloud', x: 0.24, y: 0.05, width: 0.48, flip: false, turn: -3 },
		{ kind: 'cloud', x: -0.24, y: 0.05, width: 0.48, flip: true, turn: 3 },
		{ kind: 'cloud', x: 0, y: 0.2, width: 0.48, flip: false, turn: 0 },
		{ kind: 'plain', x: 0, y: 0.02, width: 0.74, flip: false, turn: 4 },
	],
	title: { size: 0.1, y: -0.2, arc: 0, at: 600, every: 45 },
	big: { size: 0.22, y: -0.05, maxWidth: 0.7, at: 600 },
	under: { size: 0.09, y: 0.115, after: 60 },
	press: { size: 0.05, y: 0.4, after: 0 },
};

// a letter on its own: its middle, how tall it is, when it comes in, and whether it drops (or pops in)
type Letter = {
	id: string;
	letter: string;
	x: number;
	y: number;
	size: number;
	rotation: number;
	at: number;
	drops: boolean;
};
type Cloud = Layout['bank'][number] & { comes: number; goes: number };
// what is up now, laid out: the text, what flies out, and when the last digit has landed (`lands`, ms in)
type Shown = {
	clouds: Cloud[];
	from: { x: number; y: number };
	letters: Letter[];
	lines: (Line & { text: string; at: number })[];
	fly: { symbols: SymbolName[]; burst: number; stream: number };
	lands: number;
};
let shown = $state.raw<Shown | null>(null);

type Time = number | null;
const START = {
	// when the smoke burst out, and when it began to clear (fxClock ms)
	came: null as Time,
	left: null as Time,
	// a press goes on (TotalWinPress)
	waiting: false,
};
export const totalWin = $state({ ...START });

const since = (then: Time) => (then === null ? -1 : fxClock.now - then);
// ms since the last digit landed (before that: negative)
const sinceLanded = () => (shown ? since(totalWin.came) - shown.lands : -1);
const DEGREES = Math.PI / 180;
// a spring let go: from 1 down past 0 and back, less each time (s seconds in)
const spring = (s: number, stiff: number, damped: number) =>
	s < 0 ? 0 : Math.exp(-damped * s) * Math.cos(stiff * s);

// ---------------------------------------------------------------- laying it out

type Says = {
	title?: string;
	big: string;
	// how many digits its number has before the decimals
	whole: number;
	under: string;
	press?: string;
	fly: Shown['fly'];
};

const layOut = (
	layout: Layout,
	{ title = '', big, whole, under, press = '', fly }: Says,
): Shown => {
	// out of the cloud the bunny rides; with no bunny on screen, from the middle of the board
	const ridden = stateGameDerived.bunnyLayout().shown ? cloudBunnyPose() : null;
	const from = ridden ? { x: ridden.x, y: ridden.y - 220 * ridden.scale } : inFrame({ x: 0, y: 0 });

	// each cloud's turn (0 to 1), by how far it is from there as they come and from the middle as they go
	const turns = (far: number[]) =>
		far.map((d, i) => far.filter((o, j) => o < d || (o === d && j < i)).length / (far.length - 1));
	const homes = layout.bank.map(inFrame);
	const comes = turns(homes.map(({ x, y }) => Math.hypot(x - from.x, y - from.y)));
	const goes = turns(
		layout.bank.map(({ kind, x, y }) => (kind === 'plain' ? 0 : Math.hypot(x, y))),
	);

	// the title, its ends lower than its middle
	const MEASURE = 100;
	const titled = gameTextLetters(title, MEASURE).map(({ letter, x }) => ({
		letter,
		x: (x / MEASURE) * layout.title.size,
	}));
	const half = Math.max(0.01, ...titled.map(({ x }) => Math.abs(x)));
	const letters: Letter[] = titled.map(({ letter, x }, i) => ({
		id: `title${i}`,
		letter,
		x,
		y: layout.title.y + layout.title.arc * (x / half) ** 2,
		size: layout.title.size,
		rotation: Math.atan((2 * layout.title.arc * x) / half ** 2),
		at: layout.title.at + layout.title.every * i,
		drops: false,
	}));

	// the total, as big as fits
	const size = Math.min(
		layout.big.size,
		(layout.big.maxWidth * MEASURE) / gameTextWidth(big, MEASURE),
	);
	let at = layout.big.at;
	let count = 0;
	gameTextLetters(big, MEASURE).forEach(({ letter, x }, i) => {
		letters.push({
			id: `big${i}`,
			letter,
			x: (x / MEASURE) * size,
			y: layout.big.y,
			size,
			rotation: 0,
			at,
			drops: true,
		});
		const digit = /\d/.test(letter);
		if (digit) count += 1;
		at +=
			digit && count <= whole
				? TOTAL.pace.whole + TOTAL.pace.slower * (count - 1)
				: TOTAL.pace.rest;
	});
	const lands = (letters.at(-1)?.at ?? 0) + TOTAL.fall.time;

	return {
		clouds: layout.bank.map((cloud, i) => ({ ...cloud, comes: comes[i], goes: goes[i] })),
		from,
		letters,
		lines: [
			{ text: under, ...layout.under, at: lands + layout.under.after },
			{ text: press, ...layout.press, at: lands + layout.press.after },
		].filter(({ text }) => text),
		fly,
		lands,
	};
};

// ---------------------------------------------------------------- where everything is now

// the middle cloud, and the text on it: how far it is pushed down by what has landed on it (frame heights)
const pushed = ({ letters, lands }: Shown) => {
	const t = since(totalWin.came);
	const push = (landed: number, by: number) => {
		const s = (t - landed) / 1000;
		return s < 0 ? 0 : by * Math.exp(-7 * s) * Math.sin(17 * s);
	};
	return letters
		.filter(({ drops }) => drops)
		.reduce((sum, { at }) => sum + push(at + TOTAL.fall.time, 0.014), push(lands, 0.03));
};
const drift = (seconds: number, i: number) => ({
	x: 5 * Math.sin(seconds * 1.2 + i * 1.9),
	y: 5 * Math.sin(seconds * 1.55 + i * 2.7),
});

const cloudPose = (cloud: Cloud, i: number, all: Shown): SmokePose | null => {
	const t = since(totalWin.came) - TOTAL.come.spread * cloud.comes;
	if (t < 0) return null;
	const middle = cloud.kind === 'plain';
	const { x: midX, y: midY, width, height } = frame();
	const home = inFrame(cloud);

	// out of the bunny's cloud fast and in an arc, swelling as it slows down, and wobbling as it gets there
	const u = clamp(t / TOTAL.come.travel);
	const gone = 1 - (1 - u) ** 2.4;
	const lift = 0.14 * Math.hypot(home.x - all.from.x, home.y - all.from.y);
	const over = { x: mix(all.from.x, home.x, 0.5), y: mix(all.from.y, home.y, 0.5) - lift };
	let { x, y } = bend(all.from, over, home, gone);
	const after = (t - TOTAL.come.travel) / 1000;
	let scale =
		((cloud.width * width) / SMOKE.artWidth) *
		mix(0.1, 1, gone ** 1.2) *
		(1 + 0.05 * (after < 0 ? 0 : Math.exp(-3.4 * after) * Math.sin(9 * after)));
	const side = cloud.flip ? 1 : -1;
	const rotation = (cloud.turn + side * 45 * (1 - gone)) * DEGREES;
	const { x: driftX, y: driftY } = drift(t / 1000, i);
	x += gone * driftX;
	y += gone * driftY;
	if (middle) y += height * pushed(all);

	// away: outwards and to nothing, the middle one first
	const leaving = since(totalWin.left) - TOTAL.clear.spread * cloud.goes;
	if (leaving > 0) {
		const v = leaving / TOTAL.clear.travel;
		if (v >= 1) return null;
		const e = cubicIn(v);
		x += 0.45 * e * (x - midX);
		y += 0.45 * e * (y - midY);
		scale *= 1 - cubicInOut(v);
	}
	return {
		id: `total${i}`,
		kind: cloud.kind,
		x,
		y,
		scale,
		flip: cloud.flip,
		rotation,
		zIndex: middle ? 60 : i,
	};
};

// its smoke now
export const totalSmoke = (): SmokePose[] => {
	const all = shown;
	if (!all) return [];
	return all.clouds.flatMap((cloud, i) => cloudPose(cloud, i, all) ?? []);
};

// where the text is, a frame's height being 1 in it (null: it isn't up): on the middle cloud, going with it, and
// jumping as the last digit lands
export const totalTextPose = () => {
	if (!shown) return null;
	const middle = shown.clouds.length - 1;
	const cloud = shown.clouds[middle];
	const leaving = since(totalWin.left);
	const left = leaving < 0 ? 1 : 1 - cubicIn(clamp(leaving / 210));
	if (left <= 0) return null;
	const { height } = frame();
	const seconds = (since(totalWin.came) - TOTAL.come.spread * cloud.comes) / 1000;
	const { x, y } = drift(seconds, middle);
	const at = inFrame({ x: 0, y: 0 });
	const s = sinceLanded() / 1000;
	const jump = s < 0 ? 0 : 0.17 * Math.exp(-6 * s) * Math.sin(15 * s);
	return {
		x: at.x + x,
		y: at.y + y + height * pushed(shown),
		scale: height * left * (1 + jump),
	};
};

// a letter now: how far over the cloud its foot is, how it is stretched, and its alpha (null: not there yet)
const letterPose = (letter: Letter, i: number) => {
	const time = since(totalWin.came);
	const t = time - letter.at;
	if (t <= 0) return null;
	if (!letter.drops) {
		const { scale, up } = popIn(time, letter.at);
		return { over: up, scale: { x: scale, y: scale }, alpha: 1 };
	}
	// falling: faster and faster, stretched
	const p = t / TOTAL.fall.time;
	if (p < 1)
		return {
			over: TOTAL.fall.high * (1 - p * p),
			scale: { x: 1 - 0.14 * p, y: 1 + 0.26 * p },
			alpha: clamp(p * 4),
		};
	// landed: squashed, springing back; then hopping as the wave comes by
	const squash = 0.34 * spring((t - TOTAL.fall.time) / 1000, 25, 8.5);
	const { first, every, step, hop, high } = TOTAL.wave;
	const waved = sinceLanded() - first;
	const phase = waved < 0 ? -1 : (waved % every) - step * i;
	const up = phase > 0 && phase < hop ? Math.sin((Math.PI * phase) / hop) : 0;
	return {
		over: high * up,
		scale: { x: 1 + 0.6 * squash - 0.04 * up, y: 1 - squash + 0.09 * up },
		alpha: 1,
	};
};
// the letters that are there now, each with where its foot is, and its shadow, which stays on the cloud
export const totalLetters = () =>
	(shown?.letters ?? []).flatMap((letter, i) => {
		const pose = letterPose(letter, i);
		if (!pose) return [];
		const { id, size, x, rotation } = letter;
		const { over, scale, alpha } = pose;
		const foot = letter.y + size / 2;
		return [
			{
				id,
				letter: letter.letter,
				size,
				pose: { x, y: foot - over, rotation, scale, alpha },
				shadow: {
					x: x + TOTAL.shadow.x,
					y: foot + TOTAL.shadow.y,
					rotation,
					scale,
					alpha: 1 - clamp(over / TOTAL.fall.high),
				},
			},
		];
	});

// the lines under the total that are there now: how many free spins, and that a press goes on
export const totalLines = () => {
	const time = since(totalWin.came);
	return (shown?.lines ?? [])
		.filter(({ at }) => time > at)
		.map((line) => ({ ...line, scale: popIn(time, line.at).scale }));
};

type Flying = {
	id: number;
	name: SymbolName;
	x: number;
	y: number;
	size: number;
	rotation: number;
};
// what is flying out from behind the middle cloud now: `burst` of them as the last digit lands, and `stream` a
// second after that; each flies up and to a side, turning, and falls out of the picture
export const totalFlying = (): Flying[] => {
	if (!shown) return [];
	const t = sinceLanded() / 1000;
	const { symbols, burst, stream } = shown.fly;
	if (t < 0 || !burst) return [];
	const { up, more, aside, gravity, size, bigger } = TOTAL.fly;
	const { x: midX, y: midY, height } = frame();
	const LOWEST = 0.8;
	const longest = (up + more + Math.sqrt((up + more) ** 2 + 2 * gravity * LOWEST)) / gravity;
	const left = 1 - clamp(since(totalWin.left) / 320);

	const poses: Flying[] = [];
	const add = (n: number, born: number) => {
		const age = t - born;
		if (age < 0 || age > longest) return;
		const way = 2 * chance(n) - 1;
		const fast = up + more * chance(n + 0.31);
		const y = -fast * age + (gravity * age * age) / 2;
		if (y > LOWEST) return;
		const x = way * (0.34 + aside * age * (0.5 + 0.5 * chance(n + 0.53)));
		const spin = (chance(n + 0.77) - 0.5) * 9;
		poses.push({
			id: n,
			name: symbols[Math.floor(chance(n + 0.17) * symbols.length)],
			x: midX + x * height,
			y: midY + y * height,
			size: height * (size + bigger * chance(n + 0.91)) * clamp(age / 0.12) * left,
			rotation: spin * age,
		});
	};
	for (let n = 0; n < burst; n++) add(n, 0.14 * chance(n + 0.43));
	if (stream) {
		const START_AT = 0.35;
		const newest = Math.floor((t - START_AT) * stream);
		const oldest = Math.max(0, Math.ceil((t - START_AT - longest) * stream));
		for (let k = oldest; k <= newest; k++) add(burst + k, START_AT + k / stream);
	}
	return poses;
};

// ---------------------------------------------------------------- the steps

let press: (() => void) | null = null;
// a press (TotalWinPress): all of it at once if it is still coming, else it goes on
export const pressTotal = () => press?.();
const pressed = () => new Promise<void>((resolve) => (press = resolve));

const come = (layout: Layout, says: Says) => {
	startFxClock();
	shown = layOut(layout, says);
	Object.assign(totalWin, { ...START, came: performance.now() });
	return shown;
};

// The free spins are over: what they won (`amount`, the book's, and its win level there) over the whole board. It is
// done once a press goes on (with autoplay it does by itself after a while); the smoke still covers the
// board then, until clearTotal.
export const showTotal = async (says: {
	title: string;
	amount: number;
	level: number;
	under: string;
}) => {
	const { lands, fly } = come(WHOLE, {
		title: says.title,
		big: bookEventAmountToCurrencyString(says.amount),
		whole: String(Math.floor(bookEventAmountToNormalisedAmount(says.amount))).length,
		under: says.under,
		press: 'PRESS ANYWHERE TO CONTINUE',
		// nothing for less than the bet (level 1), and from 100 times the bet (7) on they go on flying
		fly: {
			symbols: ['H1', 'H2'],
			burst: says.level < 2 ? 0 : 4 + 3 * says.level,
			stream: Math.max(0, 4 * (says.level - 6)),
		},
	});
	totalWin.waiting = true;
	await Promise.race([waitForTimeout(lands), pressed()]);
	press = null;
	totalWin.came = Math.min(totalWin.came ?? 0, performance.now() - lands);
	if (fly.burst) {
		boardPlay.glows += 1;
		bonusSmoke.lands += 1;
	}
	await waitForTimeout(TOTAL.settle);
	const goesOn = stateBetDerived.hasAutoBetCounter() || stateBetDerived.isContinuousBet();
	await Promise.race([pressed(), ...(goesOn ? [waitForTimeout(TOTAL.auto)] : [])]);
	press = null;
	totalWin.waiting = false;
};

// the smoke parts and is gone
export const clearTotal = async () => {
	totalWin.left = performance.now();
	await waitForTimeout(TOTAL.clear.spread + TOTAL.clear.travel);
	Object.assign(totalWin, START);
	shown = null;
};

// more free spins won in them: how many, for a moment
export const showMoreSpins = async (added: number) => {
	const { lands } = come(SMALL, {
		big: `+${added}`,
		whole: 1,
		under: 'FREE SPINS',
		fly: { symbols: ['S'], burst: 2 * added, stream: 0 },
	});
	await waitForTimeout(lands);
	boardPlay.glows += 1;
	bonusSmoke.lands += 1;
	await waitForTimeout(TOTAL.more);
	await clearTotal();
};
