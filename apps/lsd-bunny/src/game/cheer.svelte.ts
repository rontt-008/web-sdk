import { bonusSmoke } from './bonusSmoke.svelte';
import { CHEER, PAYOUT } from './constants';
import { fxClock, startFxClock, until } from './fxClock.svelte';

// The bunny celebrating a win (constants CHEER), the standing one and the one on the cloud alike: BunnyCheer plays it.
// He only does while there is a win to see. He dances from when a spin first wins (dance: payout.svelte.ts), the wilder
// the more it has come to; as the win in the middle of the board has come to all of it he does something for how good it
// is (finish: the `cheer` of its level in PAYOUT). As the win goes, a bait begins or he has something else to do it is
// over (stopCheering). The same for what the free spins won (cheerTotal).
export const cheer = $state({
	// there is a win: once there is none he is soon through with whatever he is at (CHEER.rest)
	on: false,
	dancing: false,
	// how wildly: which of PAYOUT's levels the win has come to
	heat: 0,
	// what he does at its end: `end`, each time `ends` goes up, in no more than `time` ms
	ends: 0,
	end: '',
	time: 0,
});
export type Cheer = typeof cheer;

export const dance = () => {
	if (!cheer.dancing) cheer.heat = 0;
	cheer.on = true;
	cheer.dancing = true;
};
export const heatUp = (heat: number) => {
	cheer.heat = Math.max(cheer.heat, heat);
};
export const finish = (end: string, time = Infinity) => {
	cheer.on = true;
	cheer.dancing = false;
	cheer.end = end;
	cheer.time = time;
	cheer.ends += 1;
};
export const stopCheering = () => {
	cheer.on = false;
	cheer.dancing = false;
};

// What the free spins won, coming in (`shown`: totalWin's showTotal, over once a press goes on), a win of that level: he
// dances as its digits drop in, and once the last has landed, which bounces him (bonusSmoke's `lands`), he does what is
// for it.
export const cheerTotal = async (
	shown: Promise<unknown>,
	level: (typeof PAYOUT.levels)[number],
) => {
	startFxClock();
	const { lands } = bonusSmoke;
	let over = false;
	shown.then(() => (over = true));
	const wait = (time: number) => {
		const end = fxClock.now + time;
		return until(() => over || fxClock.now >= end);
	};

	await wait(CHEER.total.from);
	if (!over) {
		dance();
		heatUp(PAYOUT.levels.indexOf(level));
	}
	await until(() => over || bonusSmoke.lands > lands);
	await wait(CHEER.total.after);
	if (!over) {
		if (level.cheer) finish(level.cheer);
		else stopCheering();
	}
	await shown;
	stopCheering();
};
