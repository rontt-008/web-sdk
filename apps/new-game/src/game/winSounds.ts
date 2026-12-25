import { stateBetDerived } from 'state-shared';
import { waitForTimeout } from 'utils-shared/wait';

import { eventEmitter } from './eventEmitter';
import type { WinTickSoundName } from './sound';

// A win counting up (BigWin, FreeSpinOutro; Snow Blind's, 2026-12-18): a little wooden tick
// every `every` ms (at the game's speed), the tick `step` (1-5, a step higher each; a big win's climbs
// with its level) and the one above it by turns, so it never sounds machine-made. Returns what stops it.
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
