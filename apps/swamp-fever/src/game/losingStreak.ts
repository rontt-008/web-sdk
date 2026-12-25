import { FROG_SAD } from './constants';
import type { BookEvent } from './typesBookEvent';

// The player's bad luck, for the frog by the board to feel for them (the user, 2026-12-24: "add this if the player has more
// than 3 deadspins and 2 baits (2fs reel anticipation but no bonus)"): how many rounds in a row have won nothing, and how many
// have been a bait, their last reels coming down slowly for one more FS that wasn't there. The baits are counted since the
// last bonus, or since he last felt for them, not only in the row they are in: two in one row of more than 3 come once in some
// 600 spins of the base game (the math's books), like this it is once in some 75.
let deadSpins = 0;
let baits = 0;

const startOver = () => {
	deadSpins = 0;
	baits = 0;
};

// A round is over: is it time for him to? (Then it all starts over.)
export const isStreakSad = ({ won, bookEvents }: { won: boolean; bookEvents: BookEvent[] }) => {
	// (one that is gone on with after a reload may only have the bonus's end)
	if (bookEvents.some(({ type }) => type === 'freeSpinTrigger' || type === 'freeSpinEnd')) {
		startOver();
		return false;
	}
	if (bookEvents.some((event) => event.type === 'reveal' && event.anticipation.some(Boolean)))
		baits += 1;
	deadSpins = won ? 0 : deadSpins + 1;
	if (deadSpins <= FROG_SAD.deadSpins || baits < FROG_SAD.baits) return false;
	startOver();
	return true;
};
