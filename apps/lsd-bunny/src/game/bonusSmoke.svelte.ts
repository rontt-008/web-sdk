import { backOut, cubicIn, cubicInOut, cubicOut } from 'svelte/easing';

import { stateBetDerived } from 'state-shared';
import { waitForTimeout } from 'utils-shared/wait';

import { stateGameDerived } from './stateGame.svelte';
import { stateLayoutDerived } from './stateLayout';
import { fxClock, startFxClock } from './fxClock.svelte';
import { CLOUD_BUNNY, FRAME, SMOKE, TABS, type Tab } from './constants';

// The free spins coming and going (constants SMOKE, CLOUD_BUNNY): smoke pours out of the bong over the whole
// board, the bonus's name in it (fillWithSmoke); once they start it all goes next to the bunny and becomes one
// cloud, he jumps onto it and is the cloud bunny (bunnyToCloud), and rides it until they are over (bunnyOffCloud).
// The state here says when each step began; where everything is at any moment comes from the pose functions
// below, off fxClock. All places are in MainContainer's units.
type Time = number | null;
const START = {
	// when the smoke began to pour, and when it left for the bunny (`clearing`: no bunny on screen, it just clears)
	poured: null as Time,
	left: null as Time,
	clearing: false,
	// the bonus's name, in lines, and the tabs under it; waiting for a press to start
	name: [] as string[],
	tabs: [] as Tab[],
	waiting: false,
	// the bunny: when he crouched to jump onto his cloud, landed on it, and got off it again
	jumped: null as Time,
	landed: null as Time,
	off: null as Time,
	// on his cloud (the cloud bunny shows, not the standing one)
	riding: false,
	// his skeletons' moves: each plays as its number goes up
	jumps: 0,
	lands: 0,
	drops: 0,
};
export const bonusSmoke = $state({ ...START });

export const clamp = (v: number) => Math.min(1, Math.max(0, v));
export const mix = (a: number, b: number, u: number) => a + (b - a) * u;
const DEGREES = Math.PI / 180;
// ms since then (before it, or if it hasn't come: negative)
const since = (then: Time) => (then === null ? -1 : fxClock.now - then);

type Point = { x: number; y: number };
// a point `u` of the way from a to b, bending towards c
export const bend = (a: Point, c: Point, b: Point, u: number) => ({
	x: (1 - u) ** 2 * a.x + 2 * u * (1 - u) * c.x + u * u * b.x,
	y: (1 - u) ** 2 * a.y + 2 * u * (1 - u) * c.y + u * u * b.y,
});
// 0 to 1, always the same for the same number
export const chance = (n: number) => {
	const v = Math.sin(n * 127.1 + 11.7) * 43758.5453;
	return v - Math.floor(v);
};

// ---------------------------------------------------------------- places

// the board's frame
export const frame = () => {
	const board = stateGameDerived.boardLayout();
	return {
		x: board.x,
		y: board.y,
		width: FRAME.width * board.scale,
		height: FRAME.height * board.scale,
	};
};
export const inFrame = ({ x, y }: Point) => {
	const f = frame();
	return { x: f.x + x * f.width, y: f.y + y * f.height };
};

// the bong's bowl (in the background's picture, which covers the screen), and how wide its mouth is
const bowl = () => {
	const picture = stateGameDerived.backgroundLayout();
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	const scale = picture.scale / main.scale;
	return {
		x: main.width / 2 + (picture.x - canvas.width / 2) / main.scale + SMOKE.bowl.x * scale,
		y: main.height / 2 + (picture.y - canvas.height / 2) / main.scale + SMOKE.bowl.y * scale,
		width: SMOKE.bowl.width * scale,
	};
};
// smoke on its way out of the bowl to a place: it sets off the way the bowl points
const outOfBowl = (to: Point, u: number) => {
	const from = bowl();
	const far = 0.45 * Math.hypot(to.x - from.x, to.y - from.y);
	const way = SMOKE.bowl.way * DEGREES;
	return bend(from, { x: from.x + far * Math.cos(way), y: from.y + far * Math.sin(way) }, to, u);
};

// where the cloud gathers next to the bunny, and where he rides on it (his skeleton's origin, its scale)
const beside = () => {
	const bunny = stateGameDerived.bunnyLayout();
	return {
		x: bunny.x + CLOUD_BUNNY.beside.x * bunny.scale,
		y: bunny.y + CLOUD_BUNNY.beside.y * bunny.scale,
	};
};
const ride = () => {
	const bunny = stateGameDerived.bunnyLayout();
	return {
		x: bunny.x + CLOUD_BUNNY.ride.x * bunny.scale,
		y: bunny.y + CLOUD_BUNNY.ride.y * bunny.scale,
	};
};
const cloudScale = () => stateGameDerived.bunnyLayout().scale * CLOUD_BUNNY.scale;

// ---------------------------------------------------------------- the smoke

export type SmokePose = {
	id: string;
	kind: string;
	x: number;
	y: number;
	scale: number;
	flip: boolean;
	rotation: number;
	zIndex: number;
};

// the order the clouds set off in for the bunny: the nearest first (0 to 1)
const turnToLeave = SMOKE.bank.map((cloud, i) => {
	const far = (c: (typeof SMOKE.bank)[number]) => Math.hypot(0.75 - c.x, 0.3 - c.y);
	return (
		SMOKE.bank.filter((other, j) => far(other) < far(cloud) || (far(other) === far(cloud) && j < i))
			.length /
		(SMOKE.bank.length - 1)
	);
});

// a cloud of the bank now (null: it isn't out of the bowl yet, or gone)
const bankPose = (i: number): SmokePose | null => {
	const cloud = SMOKE.bank[i];
	const t = since(bonusSmoke.poured) - SMOKE.first - i * SMOKE.every;
	if (t < 0) return null;
	const u = clamp(t / SMOKE.travel);
	const home = inFrame(cloud);
	const side = cloud.flip ? 1 : -1;
	const full = (cloud.width * frame().width) / SMOKE.artWidth;
	const tiny = bowl().width / SMOKE.artWidth;

	// out of the bowl fast, slowing down as it swells; then it wobbles into its place, and drifts there
	const gone = 1 - (1 - u) ** 2.4;
	let { x, y } = outOfBowl(home, gone);
	const after = Math.max(0, t - SMOKE.travel) / 1000;
	const settle = u < 1 ? 0 : 0.045 * Math.exp(-3.2 * after) * Math.sin(8.5 * after);
	let scale = mix(tiny, full, gone ** 1.3) * (1 + settle);
	let rotation = (cloud.turn + side * 55 * (1 - gone)) * DEGREES;
	const seconds = t / 1000;
	x += 5 * gone * Math.sin(seconds * 1.2 + i * 1.9);
	y += 5 * gone * Math.sin(seconds * 1.55 + i * 2.7);

	const leaving = since(bonusSmoke.left);
	if (leaving >= 0) {
		const { spread, travel } = bonusSmoke.clearing ? SMOKE.clear : SMOKE.leave;
		const v = clamp((leaving - spread * turnToLeave[i]) / travel);
		if (v >= 1) return null;
		if (bonusSmoke.clearing) {
			y -= 70 * cubicIn(v);
			scale *= 1 - cubicIn(v);
		} else {
			const e = cubicInOut(v);
			const cloudScaled = cloudScale();
			const to = beside();
			const middle = { x: to.x, y: to.y - 220 * CLOUD_BUNNY.beside.small * cloudScaled };
			const lift = 0.16 * Math.hypot(middle.x - x, middle.y - y);
			({ x, y } = bend(
				{ x, y },
				{ x: mix(x, middle.x, 0.55), y: mix(y, middle.y, 0.5) - lift },
				middle,
				e,
			));
			scale =
				mix(scale, (SMOKE.leave.size * frame().width) / SMOKE.artWidth, e) *
				(1 - clamp((v - 0.86) / 0.14));
			rotation += side * 25 * e * DEGREES;
		}
	}
	return {
		id: `bank${i}`,
		kind: cloud.kind,
		x,
		y,
		scale,
		flip: cloud.flip,
		rotation,
		zIndex: 100 + i,
	};
};

// the puffs streaming out of the bowl into the smoke; the last of them go away as it leaves
const PUFFS = ['puff_1', 'puff_2', 'puff_3'];
const puffPoses = (): SmokePose[] => {
	const t = since(bonusSmoke.poured);
	if (t < 0) return [];
	const { count, life, size, artWidth, to, sway } = SMOKE.puffs;
	const last = bonusSmoke.left === null ? Infinity : bonusSmoke.left - (bonusSmoke.poured ?? 0);
	const stays = 1 - cubicIn(clamp(since(bonusSmoke.left) / 360));
	if (stays <= 0) return [];
	const width = frame().width;
	const end = inFrame(to);
	const mouth = bowl().width;
	const every = life / count;
	const newest = Math.floor(t / every);
	const poses: SmokePose[] = [];
	for (let n = Math.max(0, newest - count + 1); n <= newest; n++) {
		const born = n * every;
		const a = (t - born) / life;
		if (a >= 1 || born > last) continue;
		const { x, y } = outOfBowl(end, 1 - (1 - a) ** 1.5);
		const aside = (chance(n) - 0.5) * 2 * sway * width * a;
		const grown = mix(mouth * 0.9, size * width * (0.85 + 0.3 * chance(n + 0.5)), a ** 0.8);
		poses.push({
			id: `puff${n}`,
			kind: PUFFS[n % PUFFS.length],
			x: x + aside,
			y: y + aside,
			scale:
				(grown / artWidth) *
				cubicOut(clamp(a / 0.08)) *
				(1 - cubicIn(clamp((a - 0.75) / 0.25))) *
				stays,
			flip: chance(n + 0.2) > 0.5,
			rotation: (chance(n + 0.7) - 0.5) * 70 * DEGREES + a * (n % 2 ? 0.5 : -0.5),
			zIndex: 50 - a,
		});
	}
	return poses;
};

// the smoke puffing up round the bunny as he turns (round his skeleton's origin on the cloud), since then
const poofPoses = (t: number, at: Point, name: string): SmokePose[] => {
	const { up, stay, gone, clouds } = CLOUD_BUNNY.poof;
	if (t < 0 || t > up + stay + gone) return [];
	const scale = cloudScale();
	const away = clamp((t - up - stay) / gone);
	return clouds.map((cloud, i) => {
		const e = cubicOut(clamp((t - i * 8) / up));
		const out = 0.45 + 0.55 * e + 0.32 * cubicOut(away);
		return {
			id: `${name}${i}`,
			kind: cloud.kind,
			x: at.x + cloud.x * out * scale,
			y: at.y + (cloud.y * (0.5 + 0.5 * e) - 60 * away) * scale,
			scale:
				(cloud.width / (cloud.kind === 'cloud' ? SMOKE.artWidth : SMOKE.puffs.artWidth)) *
				scale *
				e *
				(1 - cubicInOut(away)),
			flip: cloud.flip,
			rotation: (cloud.x < 0 ? -0.35 : 0.35) * away,
			zIndex: 200 + i,
		};
	});
};

// all of the smoke now
export const smokePoses = (): SmokePose[] => {
	const { landed, off } = bonusSmoke;
	return [
		...puffPoses(),
		...(bonusSmoke.poured === null
			? []
			: SMOKE.bank.map((_, i) => bankPose(i)).filter((pose): pose is SmokePose => !!pose)),
		...poofPoses(
			landed === null ? -1 : since(landed) + CLOUD_BUNNY.poof.up - CLOUD_BUNNY.squash,
			beside(),
			'on',
		),
		...poofPoses(since(off), ride(), 'off'),
	];
};

// ---------------------------------------------------------------- the bonus's name

// where the cloud it stands on is (null: not there yet), how far in the name is, and how much of it is left
export const namePose = () => {
	const t = since(bonusSmoke.poured);
	if (t < SMOKE.name.at || !bonusSmoke.name.length) return null;
	const leaving = since(bonusSmoke.left);
	const left = leaving < 0 ? 1 : 1 - cubicIn(clamp(leaving / 230));
	if (left <= 0) return null;
	const cloud = SMOKE.bank.length - 1;
	const { x, y } = inFrame(SMOKE.bank[cloud]);
	const seconds = (t - SMOKE.first - cloud * SMOKE.every) / 1000;
	return {
		x: x + 5 * Math.sin(seconds * 1.2 + cloud * 1.9),
		y: y + 5 * Math.sin(seconds * 1.55 + cloud * 2.7),
		unit: frame().height,
		left,
		time: t,
	};
};
// a letter (or the sign under the tabs) that comes in `at`: how big it is now, popping in, and how far up it is
export const popIn = (time: number, at: number) => {
	const u = clamp((time - at) / SMOKE.name.pop);
	const seconds = Math.max(0, time - at) / 1000;
	return { scale: u <= 0 ? 0 : backOut(u), up: 0.012 * u * Math.sin(seconds * 2.6 - at * 0.004) };
};

// ---------------------------------------------------------------- the bunny

// The standing bunny: how far he is from where he stands (x; `lift`: his feet over the floor), squashed by,
// and whether he shows.
export const bunnyPose = () => {
	const here = { x: 0, lift: 0, squash: 0, shown: !bonusSmoke.riding };
	const bunny = stateGameDerived.bunnyLayout();
	if (bonusSmoke.off !== null) {
		const { hop, high } = CLOUD_BUNNY.off;
		const u = clamp((since(bonusSmoke.off) - CLOUD_BUNNY.poof.up) / hop);
		return {
			...here,
			x: (ride().x - bunny.x) * (1 - u),
			lift: high * bunny.scale * 4 * u * (1 - u),
		};
	}
	const t = since(bonusSmoke.jumped) - CLOUD_BUNNY.crouch;
	if (bonusSmoke.poured === null || bonusSmoke.jumped === null || t <= 0) return here;
	const u = clamp(t / CLOUD_BUNNY.air);
	const to = beside();
	const seat = bunny.y - (to.y - CLOUD_BUNNY.seat * cloudScale());
	const sunk = clamp((t - CLOUD_BUNNY.air) / CLOUD_BUNNY.squash);
	return {
		...here,
		x: (to.x - bunny.x) * u,
		lift: seat * u + CLOUD_BUNNY.high * bunny.scale * 4 * u * (1 - u) - 70 * bunny.scale * sunk,
		squash: 0.5 * cubicOut(sunk),
	};
};

// The cloud next to him, and he on it (null: neither is there): its place, its scale and whether he is on it
export const cloudBunnyPose = () => {
	const { left, jumped, landed, off, riding, clearing } = bonusSmoke;
	const full = cloudScale();
	if (off !== null) {
		// he is off it: it drifts up and away
		const v = clamp((since(off) - CLOUD_BUNNY.poof.up) / CLOUD_BUNNY.off.away);
		if (v >= 1) return null;
		const at = ride();
		const e = cubicIn(v);
		return {
			x: at.x + 160 * full * e,
			y: at.y - 420 * full * e,
			scale: full * (1 - e),
			alone: !riding,
			lift: 0,
		};
	}
	if (riding) {
		const from = landed === null ? ride() : beside();
		const to = ride();
		const u =
			landed === null
				? 1
				: cubicInOut(clamp((since(landed) - CLOUD_BUNNY.glide.at) / CLOUD_BUNNY.glide.time));
		return { x: mix(from.x, to.x, u), y: mix(from.y, to.y, u), scale: full, alone: false, lift: 0 };
	}
	if (left === null || clearing) return null;
	// it swells as the smoke comes in, and to its whole size as he comes down
	const t = since(left) - 0.72 * SMOKE.leave.travel;
	if (t < 0) return null;
	const { small } = CLOUD_BUNNY.beside;
	const come = clamp(t / (SMOKE.leave.spread + 0.28 * SMOKE.leave.travel));
	const grow = clamp(
		(since(jumped) - CLOUD_BUNNY.crouch - 0.35 * CLOUD_BUNNY.air) / (0.6 * CLOUD_BUNNY.air),
	);
	return {
		...beside(),
		scale: full * mix(small * backOut(come), 1, backOut(grow)),
		alone: true,
		lift: 0,
	};
};

// ---------------------------------------------------------------- the steps

// as at the start (but for the counts of his moves: they play as those go up)
const reset = (to: Partial<typeof START> = {}) => {
	const { jumps, lands, drops } = bonusSmoke;
	Object.assign(bonusSmoke, { ...START, jumps, lands, drops, ...to });
};

let start: (() => void) | null = null;
// a press (BonusStart): the bonus starts
export const startBonus = () => start?.();

// The smoke pours out of the bong over the board, the bonus's name in it, and waits for a press (with autoplay on it
// goes on by itself after a while)
export const fillWithSmoke = async ({ name, tabs }: { name: string[]; tabs: Tab[] }) => {
	startFxClock();
	reset({ name, tabs, poured: performance.now() });
	await waitForTimeout(TABS.at);
	bonusSmoke.waiting = true;
	await new Promise<void>((resolve) => {
		start = resolve;
		if (stateBetDerived.hasAutoBetCounter() || stateBetDerived.isContinuousBet())
			waitForTimeout(SMOKE.hold).then(resolve);
	});
	start = null;
	bonusSmoke.waiting = false;
};

// All of it goes next to the bunny and is one cloud; he jumps onto it and is the cloud bunny. (With no bunny on
// screen the smoke clears.) It is done as he has landed: the cloud carries him to his place while the first spin starts.
export const bunnyToCloud = async () => {
	const { shown } = stateGameDerived.bunnyLayout();
	bonusSmoke.clearing = !shown;
	bonusSmoke.left = performance.now();
	if (!shown) {
		bonusSmoke.riding = true;
		await waitForTimeout(SMOKE.clear.spread + SMOKE.clear.travel);
		bonusSmoke.poured = null;
		return;
	}
	await waitForTimeout(SMOKE.leave.spread + SMOKE.leave.travel - 120);
	bonusSmoke.jumped = performance.now();
	bonusSmoke.jumps += 1;
	await waitForTimeout(CLOUD_BUNNY.crouch + CLOUD_BUNNY.air);
	bonusSmoke.landed = performance.now();
	await waitForTimeout(CLOUD_BUNNY.squash);
	bonusSmoke.riding = true;
	bonusSmoke.lands += 1;
	await waitForTimeout(CLOUD_BUNNY.poof.stay + CLOUD_BUNNY.poof.gone);
	bonusSmoke.poured = null;
};

// The free spins are over: in another puff of smoke he is himself again, hops back to where he stood, and the cloud
// drifts off
export const bunnyOffCloud = async () => {
	if (!stateGameDerived.bunnyLayout().shown) return reset();
	startFxClock();
	bonusSmoke.landed = null;
	bonusSmoke.off = performance.now();
	await waitForTimeout(CLOUD_BUNNY.poof.up);
	bonusSmoke.riding = false;
	bonusSmoke.drops += 1;
	const { stay, gone } = CLOUD_BUNNY.poof;
	await waitForTimeout(Math.max(CLOUD_BUNNY.off.hop, CLOUD_BUNNY.off.away, stay + gone) + 50);
	reset();
};
