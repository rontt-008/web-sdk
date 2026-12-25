import type * as PIXI from 'pixi.js';

import { spinPace } from './hurry.svelte';

// Plays a move made in code (Wilds, SymbolPop) that lasts `seconds`: `draw` gets how far it is, 0 to 1, now
// and then each frame, at the spin's speed (turbo and a hurried spin play it faster, one that is on already too). It starts
// `from` seconds in. `done` once it is over, or stopped where it is.
export const play = (
	ticker: PIXI.Ticker | undefined,
	seconds: number,
	draw: (share: number) => void,
	from = 0,
) => {
	let stop = () => {};
	const done = new Promise<void>((resolve) => {
		let t = from;
		const show = () => draw(Math.min(1, Math.max(0, t / seconds)));
		const tick = ({ deltaMS }: PIXI.Ticker) => {
			t += (deltaMS / 1000) * spinPace();
			show();
			if (t >= seconds) stop();
		};
		stop = () => {
			ticker?.remove(tick);
			resolve();
		};
		show();
		ticker?.add(tick);
	});
	return { done, stop };
};
