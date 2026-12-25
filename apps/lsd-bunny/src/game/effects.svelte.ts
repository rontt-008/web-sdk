import { waitForTimeout } from 'utils-shared/wait';

import { POOF } from './constants';

// An effect on the board: the puff of smoke a winning symbol goes up in (BoardFx) or one of those the win's cloud does
// (over it: WinCloud). Where (board units), how big what goes there is, its smoke's colour, when it started (fxClock
// ms), and a number to vary it by. (The multipliers bursting: boardPlay burstPoses.)
export type BoardEffect = {
	id: number;
	kind: 'poof' | 'puff';
	x: number;
	y: number;
	size: number;
	tint?: number;
	start: number;
	seed: number;
};
// how long each kind lasts (ms)
export const EFFECT_TIME: Record<BoardEffect['kind'], number> = {
	poof: POOF.time,
	puff: POOF.time,
};

// what plays on the board now
export const effects = $state({ now: [] as BoardEffect[] });
let count = 0;

// adds one, `wait` ms from now
export const addEffect = async (
	what: Pick<BoardEffect, 'kind' | 'x' | 'y' | 'size' | 'tint'>,
	wait = 0,
) => {
	if (wait > 0) await waitForTimeout(wait);
	const effect = { ...what, id: ++count, start: performance.now(), seed: Math.random() };
	effects.now.push(effect);
	await waitForTimeout(EFFECT_TIME[what.kind] + 100);
	effects.now = effects.now.filter(({ id }) => id !== effect.id);
};
