// A clock for what moves on its own on the board (the multipliers bobbing, BoardFx's effects): `now`, ms
// (as performance.now counts), set every frame once something has started it (startFxClock).
export const fxClock = $state({ now: 0 });

let running = false;

export const startFxClock = () => {
	if (running) return;
	running = true;
	fxClock.now = performance.now();
	const tick = (time: number) => {
		fxClock.now = time;
		requestAnimationFrame(tick);
	};
	requestAnimationFrame(tick);
};

// resolves on the first frame that `done` is so
export const until = (done: () => boolean) =>
	new Promise<void>((resolve) => {
		const check = () => {
			if (done()) resolve();
			else requestAnimationFrame(check);
		};
		check();
	});
