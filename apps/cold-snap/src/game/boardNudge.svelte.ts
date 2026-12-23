import { Tween } from 'svelte/motion';

import { stateBetDerived } from 'state-shared';

import { BOARD_NUDGE, IMPACT_MS } from './constants';

// The board's nudge as a spin starts (the user, 2026-12-04: "every spin move the board slightly down and
// back like in crystalhollows": its boardNudge, ported): the board and everything on it (BoardContainer:
// the symbols, the anticipation columns, the ice blocks and multipliers) and its ice frame (BoardFrame) go
// down BOARD_NUDGE.distance and come back, as if pressed. boardNudgeY is how far down they are now, in
// board units (times the board's scale where it is drawn).
// - When: the moment Spin is pressed (the UI's `bet` event, Board: nudgeBoardOnPress), not when the round
//   comes back from the RGS; a spin nobody pressed for (autoplay, free spins) nudges as it starts (the
//   reveal handler: nudgeBoardOnSpin), and one that follows a press within pressWindowMs doesn't again.
// - How: one smooth move, `t` (0 to 1) through it at the game's speed: down over its first `down` of it
//   (setting off at once, as pressed, and slowing to a stop: a quarter sine), then back up (easing in
//   and out: a half cosine). No hold at the bottom, no bounce.

const t = new Tween(1);
let lastPress = -Infinity;

const at = (p: number) => {
	const { distance, down } = BOARD_NUDGE;
	if (p >= 1) return 0;
	if (p < down) return distance * Math.sin((Math.PI / 2) * (p / down));
	return (distance * (1 + Math.cos(Math.PI * ((p - down) / (1 - down))))) / 2;
};

// The board's jolt as something lands hard on it (impact.ts; the user, 2026-12-10: "make More weight in the
// motion"): the board and everything on it, and its frame, go down `size` board units at once (by a tenth
// of IMPACT_MS) and spring back past where they were and down again, the wobble dying away by its end,
// with a little judder sideways. One landing on another: as hard as the harder of it and what is left of
// the last, from the start.
const jolt = new Tween(1);
let joltSize = $state(0);
// how much of a jolt is left `p` (0 to 1) through it
const left = (p: number) => (p >= 1 ? 0 : Math.exp(-4 * p) * (1 - p));
// (its first dip, at p 0.1, is `size` deep)
const FIRST_DIP = Math.exp(-0.4) * 0.9;
const joltAt = (p: number) => {
	const size = (joltSize / FIRST_DIP) * left(p);
	return { x: size * 0.3 * Math.sin(7 * Math.PI * p + 0.6), y: size * Math.sin(5 * Math.PI * p) };
};

export const boardImpact = (size: number) => {
	if (size <= 0) return;
	joltSize = Math.max(size, joltSize * left(jolt.current));
	const timeScale = stateBetDerived.timeScale() || 1;
	jolt.set(0, { duration: 0 });
	jolt.set(1, { duration: IMPACT_MS / timeScale });
};

export const boardNudgeY = () => at(t.current) + joltAt(jolt.current).y;
// (only a jolt moves it sideways)
export const boardShakeX = () => joltAt(jolt.current).x;

const nudge = () => {
	// (one at a time: a second asked for while one runs would jump)
	if (t.current < 1) return;
	const timeScale = stateBetDerived.timeScale() || 1;
	t.set(0, { duration: 0 });
	t.set(1, { duration: BOARD_NUDGE.durationMs / timeScale });
};

export const nudgeBoardOnPress = () => {
	lastPress = performance.now();
	nudge();
};

export const nudgeBoardOnSpin = () => {
	if (performance.now() - lastPress < BOARD_NUDGE.pressWindowMs) return;
	nudge();
};
