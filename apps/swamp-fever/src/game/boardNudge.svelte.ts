import { Tween } from 'svelte/motion';

import { stateBetDerived } from 'state-shared';

import { BOARD_NUDGE } from './constants';

// The board's dip as a spin starts (the user, 2026-12-22: "make the board shift slightly down when spinning like in the
// mushroom maniacs"), as in that game: the board and everything on it (BoardContainer), its frame (BoardFrame) and the
// free spins count where it is on the frame's beam (FreeSpinCounter) go down BOARD_NUDGE.distance and come back, as if pressed.
// boardNudgeY is how far down they are now, in board units (times the board's scale where it is drawn). The logo and the
// frog stay put.
// - When: the moment Spin is pressed (the UI's `bet` event, Board: nudgeBoardOnPress), not when the round comes; a spin
//   nobody pressed for (autoplay, free spins) dips as it starts (the reveal handler: nudgeBoardOnSpin), and one that
//   follows a press within pressWindowMs doesn't again.
// - How: one smooth move at the game's speed: down over the first `down` of it (setting off at once and slowing to a
//   stop), then back up, easing in and out. No hold at the bottom, no bounce.

const t = new Tween(1);
let lastPress = -Infinity;

const at = (p: number) => {
	const { distance, down } = BOARD_NUDGE;
	if (p >= 1) return 0;
	if (p < down) return distance * Math.sin((Math.PI / 2) * (p / down));
	return (distance * (1 + Math.cos(Math.PI * ((p - down) / (1 - down))))) / 2;
};

export const boardNudgeY = () => at(t.current);

const nudge = () => {
	// (one at a time: a second asked for while one runs would jump)
	if (t.current < 1) return;
	t.set(0, { duration: 0 });
	t.set(1, { duration: BOARD_NUDGE.durationMs / (stateBetDerived.timeScale() || 1) });
};

export const nudgeBoardOnPress = () => {
	lastPress = performance.now();
	nudge();
};

export const nudgeBoardOnSpin = () => {
	if (performance.now() - lastPress < BOARD_NUDGE.pressWindowMs) return;
	nudge();
};
