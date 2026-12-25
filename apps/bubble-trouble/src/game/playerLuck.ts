import { MASCOT } from './constants';
import type { BookEvent } from './typesBookEvent';

// How the player's luck is, for the mascot by the board (the user, 2026-12-26: "sad when the losing streak and bonus below 50x but how about
// the mad"): how many rounds in a row have won nothing, and how many have been a miss, their last reels coming down slowly for one
// more chest that wasn't there. As Swamp Fever's frog he is sad after so many of both, the misses counted since the last bonus or
// since he last was; and mad at a miss that won nothing, not at each of them.
let deadSpins = 0;
let misses = 0;
let allMisses = 0;

const startOver = () => {
	deadSpins = 0;
	misses = 0;
};

/** A round is over: the mood it puts him in, if any */
export const moodAfter = ({ won, bookEvents }: { won: boolean; bookEvents: BookEvent[] }) => {
	// (one that is gone on with after a reload may only have the bonus's end)
	if (bookEvents.some(({ type }) => type === 'freeSpinTrigger' || type === 'freeSpinEnd')) {
		startOver();
		return undefined;
	}
	const missed = bookEvents.some(
		(event) => event.type === 'reveal' && event.anticipation.some(Boolean),
	);
	if (missed) {
		misses += 1;
		allMisses += 1;
	}
	deadSpins = won ? 0 : deadSpins + 1;
	const { sadAfter, madEvery } = MASCOT.moods;
	if (deadSpins > sadAfter.deadSpins && misses >= sadAfter.misses) {
		startOver();
		return 'sad' as const;
	}
	return missed && !won && allMisses % madEvery === 1 ? ('mad' as const) : undefined;
};
