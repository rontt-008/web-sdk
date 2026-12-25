import type { Spine } from '../components/SpineHandle.svelte';
import { FROG_SAD, FROG_SLEEP } from './constants';

// The frog on the lily pad asleep (the user, 2026-12-24: "add this sleep animation randomly or when the player hasnt done
// anything in 10 seconds"): their frog_sleep.blend, three animations of his skeleton (art-source/frog-spine.py).
// - `fall_asleep` goes over to `asleep`, which plays over and over, and `wake_up` from there to his idle.
// - The player doing nothing, he sleeps till they do something. A nap he takes at random, whatever they do: he wakes up by
//   himself after a breath or more.
// - He may be woken any time (the user's README): with his eyes shut he starts up (`wake_up`, from where his head is as low
//   as it is now); before that he goes on to where he blinks, or back to it, and from there on as if nothing had been.
// What he is doing is read off the skeleton's track, so whatever else is played on it (his laugh, the tongue shot) ends it.
const { after, nap, mix, shut, asleepFrom, wakeFrom } = FROG_SLEEP;
const between = ([from, to]: readonly [number, number]) => from + Math.random() * (to - from);

export const createFrogSleep = ({ state }: Spine) => {
	// how long the player has done nothing, how long till his next nap, and how long he stays in `asleep` in this one (s)
	let still = 0;
	let untilNap = between(nap.every);
	let napFor = 0;

	const track = () => {
		const entry = state.getCurrent(0)!;
		const { name, duration } = entry.animation!;
		const time = entry.getAnimationTime();
		return { entry, name, duration, at: entry.reverse ? duration - time : time };
	};
	const isAsleep = () => {
		const { entry, name } = track();
		// (not if he is on his way to his blink already)
		return (
			name === 'asleep' || (name === 'fall_asleep' && entry.next?.animation?.name === 'asleep')
		);
	};

	const fallAsleep = () => {
		napFor = still < after ? Math.round(between(nap.breaths)) * nap.breath : 0;
		untilNap = between(nap.every);
		state.setAnimation(0, 'fall_asleep', false).mixDuration = mix.fall;
		state.addAnimation(0, 'asleep', true, 0).mixDuration = 0;
	};

	// from his sleep into his idle, or his sigh
	const wake = (into: 'idle' | 'sad' = 'idle') => {
		const { entry, name, duration, at } = track();
		if (name === 'fall_asleep' && at < asleepFrom) {
			const back = at > shut.fall_asleep;
			if (back) {
				const blink = state.setAnimation(0, 'fall_asleep', false);
				blink.mixDuration = 0;
				blink.reverse = true;
				blink.trackTime = duration - at;
			} else state.clearNext(entry);
			const next = state.addAnimation(
				0,
				into,
				into === 'idle',
				back ? duration - shut.fall_asleep : shut.fall_asleep,
			);
			next.mixDuration = mix.wake;
			next.trackTime = shut[into];
		} else if (into === 'sad') {
			const sad = state.setAnimation(0, 'sad', false);
			sad.mixDuration = FROG_SAD.mix;
			sad.trackTime = shut.sad;
		} else {
			const up = state.setAnimation(0, 'wake_up', false);
			up.mixDuration = mix.wake;
			const frame = Math.floor(at * 60);
			up.trackTime =
				wakeFrom[name as keyof typeof wakeFrom].find(([last]) => frame <= last)![1] / 60;
		}
		if (into === 'sad' || track().name === 'wake_up')
			state.addAnimation(0, 'idle', true, 0).mixDuration = 0;
	};

	return {
		// the player does something
		stir: () => (still = 0),
		// each frame; `busy`: a round or autoplay is on; `mayNap`: not in the free spins
		tick: (seconds: number, { busy, mayNap }: { busy: boolean; mayNap: boolean }) => {
			still = busy ? 0 : still + seconds;
			// (away by now: his nap is a sleep, he wakes up as they come back)
			if (still >= after) napFor = 0;
			const { entry, name } = track();
			if (name === 'idle') {
				if (mayNap) untilNap -= seconds;
				if (still >= after || (mayNap && untilNap <= 0)) fallAsleep();
			} else if (still < after && isAsleep()) {
				const napping = napFor > 0 && (name === 'fall_asleep' || entry.trackTime < napFor);
				if (!napping) wake();
			}
		},
		// he sighs: straight from his sleep, or once he has woken up
		sigh: () => {
			const { entry, name } = track();
			if (name === 'fall_asleep' || name === 'asleep') wake('sad');
			else if (name === 'wake_up') {
				state.clearNext(entry);
				state.addAnimation(0, 'sad', false, 0).mixDuration = 0;
				state.addAnimation(0, 'idle', true, 0).mixDuration = 0;
			}
		},
	};
};
