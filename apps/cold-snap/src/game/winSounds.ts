import { stateBet, stateBetDerived } from 'state-shared';
import { waitForTimeout } from 'utils-shared/wait';

import { eventEmitter } from './eventEmitter';
import { stateGame } from './stateGame.svelte';
import type { MusicName, WinTickSoundName } from './sound';

// The wins' sounds (2026-12-10: Engine rejected the game for, among others, "bad sound design"; a big
// win counted up in silence, the music carrying on under it).

// A win counting up (WinBanner, BigWin, FreeSpinOutro): a tiny chip of ice ticking every `every` ms (at
// the game's speed), the tick `step` (1-5, a step higher each; a big win's climbs with its level) and the
// one above it by turns, so it never sounds machine-made. Returns what stops it.
export const startWinTicks = (step: () => number, every = 95) => {
	let on = true;
	(async () => {
		for (let k = 0; on; k++) {
			const at = Math.max(1, Math.min(5, step() + (k % 2)));
			eventEmitter.broadcast({
				type: 'soundOnce',
				name: `sfx_win_tick_${at}` as WinTickSoundName,
				forcePlay: true,
			});
			await waitForTimeout(every / stateBetDerived.timeScale());
		}
	})();
	return () => (on = false);
};

// the game's music now: the free spins' in the bonus (and a super spin), else the base game's
export const gameMusic = (): MusicName =>
	stateBet.activeBetModeKey === 'SUPERSPIN' || stateGame.gameType === 'freegame'
		? 'bgm_freespin'
		: 'bgm_main';

// A big win (and a big bonus total) has its own music (bgm_bigwin): the game's fades out under it, paused
// where it was, and after the win fades back in from there (the user, 2026-12-05, of the silent
// placeholders the big wins switched to: "the music stops when the game is counting ur win fix it").
// One after another, so a quick skip can't overtake the start.
const FADE = { out: 250, bigWinOut: 450, in: 800, restore: 50 };
let queue = Promise.resolve();
const then = (step: () => Promise<void>) => (queue = queue.then(step, step));
// the music faded out under the big win's
let faded: MusicName | undefined;

export const bigWinMusicStart = (from: MusicName) =>
	then(async () => {
		faded = from;
		eventEmitter.broadcast({ type: 'soundFade', name: from, from: 1, to: 0, duration: FADE.out });
		await waitForTimeout(FADE.out);
		eventEmitter.broadcast({ type: 'soundMusic', name: 'bgm_bigwin' });
	});

export const bigWinMusicEnd = (to: MusicName) =>
	then(async () => {
		eventEmitter.broadcast({
			type: 'soundFade',
			name: 'bgm_bigwin',
			from: 1,
			to: 0,
			duration: FADE.bigWinOut,
		});
		await waitForTimeout(FADE.bigWinOut);
		// (stopped, so the next big win's starts from its top; the game's resumes where it was paused)
		eventEmitter.broadcast({ type: 'soundStop', name: 'bgm_bigwin' });
		eventEmitter.broadcast({ type: 'soundMusic', name: to });
		eventEmitter.broadcast({ type: 'soundFade', name: to, from: 0, to: 1, duration: FADE.in });
		// another music faded out (the free spins' under the bonus total's big win, the base game's coming
		// back after it) gets its volume back while it waits, paused, or it would come back silent
		if (faded && faded !== to) {
			eventEmitter.broadcast({ type: 'soundFade', name: faded, from: 0, to: 1, duration: FADE.restore });
		}
		faded = undefined;
	});
