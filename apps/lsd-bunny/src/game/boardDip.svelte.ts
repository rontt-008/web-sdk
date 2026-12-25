import { Tween } from 'svelte/motion';

import { BOARD_DIP } from './constants';
import { pace } from './payout.svelte';

// The board's dip as a spin starts, Snow Blind's (its boardNudge; the user, 2026-12-23: "the same kinda thing from
// snowblind that the grid moves little bit when spinning and then back"): the frame, its shadow and all that is on
// the board (BoardContainer) go down BOARD_DIP.distance and come back, as if pressed. The bunny stays where it is.
// - When: as the reels set off (Board), so every spin has one, whoever started it: the moment Spin is pressed (not
//   when the round comes back from the server), and each spin of autoplay and of the free spins.
// - How: one smooth move, `t` (0 to 1) through it: down over the first `down` of it (setting off at once, as pressed,
//   and slowing to a stop), then back up (easing in and out). No hold at the bottom, no bounce.
const t = new Tween(1);

// how far down the board is now (board units)
export const boardDipY = () => {
	const { distance, down } = BOARD_DIP;
	const p = t.current;
	if (p >= 1) return 0;
	if (p < down) return distance * Math.sin((Math.PI / 2) * (p / down));
	return (distance * (1 + Math.cos(Math.PI * ((p - down) / (1 - down))))) / 2;
};

export const dipBoard = () => {
	const { distance, time, down } = BOARD_DIP;
	// (0 at rest; with turbo on the next spin can start before the last dip is over: down again from where it is)
	const from = (down * Math.asin(boardDipY() / distance)) / (Math.PI / 2);
	t.set(from, { duration: 0 });
	t.set(1, { duration: (1 - from) * time * pace() });
};
