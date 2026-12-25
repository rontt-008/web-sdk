import _ from 'lodash';

import { stateBet } from 'state-shared';
import { checkIsMultipleRevealEvents } from 'utils-book';
import { createPrimaryMachines, createIntermediateMachines, createGameActor } from 'utils-xstate';

import type { Bet } from './typesBookEvent';
import { stateXstateDerived } from './stateXstate';
import { playBet, convertTorResumableBet } from './utils';
import { eventEmitter } from './eventEmitter';
import { endSpin, startSpin } from './hurry.svelte';
import { stateGame, stateGameDerived } from './stateGame.svelte';
import { showWilds, wildsAfter } from './wilds.svelte';
import config from './config';

const primaryMachines = createPrimaryMachines<Bet>({
	onResumeGameActive: (betToResume) => convertTorResumableBet(betToResume),
	onResumeGameInactive: (betToResume) => {
		const lastRevealEvent = _.findLast(
			betToResume.state,
			(bookEvent) => bookEvent?.type === 'reveal',
		);

		if (!lastRevealEvent) return;
		stateGameDerived.enhancedBoard.settle(lastRevealEvent.board);
		// (not after free spins: their WILDs are gone with them)
		const inFreeSpins = betToResume.state.some(({ type }) => type === 'freeSpinTrigger');
		showWilds(inFreeSpins ? [] : wildsAfter(betToResume.state));
	},
	onNewGameStart: async () => {
		startSpin();
		if ((stateBet.isTurbo && stateXstateDerived.isAutoBetting()) || stateBet.isSpaceHold) return;
		stateBet.winBookEventAmount = 0;
		// The old set starts falling out as Spin is pressed, and the round is asked for at the same time, not once it has all
		// fallen out: the spin itself waits for every reel to be empty before the new set drops in
		// (the WILDs that aren't their reel's any more with it)
		eventEmitter.broadcast({ type: 'wildsLeave' });
		stateGameDerived.enhancedBoard.preSpin({
			paddingBoard: config.paddingReels[stateGame.gameType],
		});
	},
	// no round came: the set that fell out drops back in
	onNewGameError: async () => {
		stateGameDerived.refillBoard();
		await stateGameDerived.enhancedBoard.spin({
			revealEvent: {
				index: 0,
				type: 'reveal',
				board: stateGameDerived.boardRaw(),
				anticipation: [],
			},
		});
		endSpin();
		eventEmitter.broadcast({ type: 'soundScatterCounterClear' });
	},
	onPlayGame: async (bet) => await playBet(bet),
	checkIsBonusGame: (bet) => checkIsMultipleRevealEvents({ bookEvents: bet.state }),
});

const intermediateMachines = createIntermediateMachines(primaryMachines);

export const gameActor = createGameActor(intermediateMachines);
