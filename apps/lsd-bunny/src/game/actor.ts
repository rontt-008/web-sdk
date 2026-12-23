import _ from 'lodash';

import { stateBet } from 'state-shared';
import { checkIsMultipleRevealEvents } from 'utils-book';
import { createPrimaryMachines, createIntermediateMachines, createGameActor } from 'utils-xstate';

import type { Bet } from './typesBookEvent';
import { stateXstateDerived } from './stateXstate';
import { playBet } from './utils';
import { stateGame, stateGameDerived } from './stateGame.svelte';
import { PADDING_REELS, withRows } from './constants';

// The game's round flow (the SDK's state machines): a round left unfinished is played again from the
// start; one that was finished shows its last board, its reels at its heights.
const primaryMachines = createPrimaryMachines<Bet>({
	onResumeGameActive: (betToResume) => betToResume,
	onResumeGameInactive: (betToResume) => {
		const lastRevealEvent = _.findLast(
			betToResume.state,
			(bookEvent) => bookEvent?.type === 'reveal',
		);

		if (lastRevealEvent) {
			const rows = lastRevealEvent.board.map((reel) => reel.length - 2);
			stateGame.rows = rows;
			stateGameDerived.enhancedBoard.settle(
				lastRevealEvent.board.map((reel, r) => withRows(reel, rows[r])),
			);
		}
	},
	onNewGameStart: async () => {
		if ((stateBet.isTurbo && stateXstateDerived.isAutoBetting()) || stateBet.isSpaceHold) return;
		stateBet.winBookEventAmount = 0;
		// the strips spin by, all at the same size, till the round's board comes
		await stateGameDerived.enhancedBoard.preSpin({
			paddingBoard: PADDING_REELS[stateGame.gameType],
		});
	},
	onNewGameError: () => stateGameDerived.enhancedBoard.settle(),
	onPlayGame: async (bet) => await playBet(bet),
	checkIsBonusGame: (bet) => checkIsMultipleRevealEvents({ bookEvents: bet.state }),
});

const intermediateMachines = createIntermediateMachines(primaryMachines);

export const gameActor = createGameActor(intermediateMachines);
