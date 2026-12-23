import _ from 'lodash';

import { stateBet } from 'state-shared';
import type { BookEventHandlerMap } from 'utils-book';
import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

import { stateGame, stateGameDerived } from './stateGame.svelte';
import { PADDING_REELS, withRows } from './constants';
import {
	boardPlay,
	clearWin,
	playCollect,
	playMultiplierWin,
	playSpinWin,
	playThrow,
	playTumble,
	playWin,
	resetMultipliers,
	showBanner,
} from './boardPlay.svelte';
import type { BookEvent, BookEventOfType, BookEventContext } from './typesBookEvent';

// How each book event plays. A spin: the reels spin to a board whose reels each show 2 to 7 symbols (every
// symbol tagged with its reel's height, its size; what spins by before them has none), maybe the bunny
// throws a symbol onto it (all of the kind it hits turn into it), its wins pulse, pop and tumble till
// nothing wins. Multipliers that land (on the board or with a tumble) fly to the frame's top right cloud
// as the bunny's eyes flash; at the end the spin's win shows over the reels, multiplied by them if it
// has any. Free spins: a banner, then their count and the win multiplier over
// the board, and a banner with their total at the end.
export const bookEventHandlerMap: BookEventHandlerMap<BookEvent, BookEventContext> = {
	reveal: async (bookEvent: BookEventOfType<'reveal'>) => {
		clearWin();
		resetMultipliers();
		stateGame.gameType = bookEvent.gameType;
		const rows = bookEvent.board.map((reel) => reel.length - 2);
		await stateGameDerived.enhancedBoard.spin({
			revealEvent: {
				...bookEvent,
				board: bookEvent.board.map((reel, r) => withRows(reel, rows[r])),
			},
			paddingBoard: PADDING_REELS[bookEvent.gameType],
		});
		stateGame.rows = rows;
	},
	bunnyThrow: async (bookEvent: BookEventOfType<'bunnyThrow'>) => {
		await playThrow(bookEvent);
	},
	collectMultipliers: async (bookEvent: BookEventOfType<'collectMultipliers'>) => {
		await playCollect(bookEvent);
	},
	applyMultiplier: async (bookEvent: BookEventOfType<'applyMultiplier'>) => {
		await playMultiplierWin(bookEvent);
	},
	winInfo: async (bookEvent: BookEventOfType<'winInfo'>) => {
		const positions = _.flatten(bookEvent.wins.map((win) => win.positions));
		await playWin(positions, _.sumBy(bookEvent.wins, (win) => win.win));
	},
	updateTumbleWin: async () => {
		// the UI's win shows the round's total when the spin ends (setTotalWin)
	},
	tumbleBoard: async (bookEvent: BookEventOfType<'tumbleBoard'>) => {
		await playTumble(bookEvent);
	},
	setWin: async (bookEvent: BookEventOfType<'setWin'>) => {
		await playSpinWin(bookEvent.amount);
		clearWin();
	},
	setTotalWin: async (bookEvent: BookEventOfType<'setTotalWin'>) => {
		stateBet.winBookEventAmount = bookEvent.amount;
	},
	freeSpinTrigger: async (bookEvent: BookEventOfType<'freeSpinTrigger'>) => {
		await playWin(bookEvent.positions, 0);
		clearWin();
		await showBanner(`${bookEvent.totalFs} FREE SPINS`, 'every tumble adds x1 to the win multiplier');
		boardPlay.freeSpins = { current: 0, total: bookEvent.totalFs };
		boardPlay.multiplier = 1;
	},
	freeSpinRetrigger: async (bookEvent: BookEventOfType<'freeSpinRetrigger'>) => {
		const added = bookEvent.totalFs - (boardPlay.freeSpins?.total ?? 0);
		await playWin(bookEvent.positions, 0);
		clearWin();
		await showBanner(`+${added} FREE SPINS`, '', 1300);
		if (boardPlay.freeSpins) boardPlay.freeSpins.total = bookEvent.totalFs;
	},
	updateFreeSpin: async (bookEvent: BookEventOfType<'updateFreeSpin'>) => {
		boardPlay.freeSpins = { current: bookEvent.amount, total: bookEvent.total };
	},
	updateGlobalMult: async (bookEvent: BookEventOfType<'updateGlobalMult'>) => {
		boardPlay.multiplier = bookEvent.globalMult;
	},
	freeSpinEnd: async (bookEvent: BookEventOfType<'freeSpinEnd'>) => {
		clearWin();
		await showBanner('FREE SPINS WON', bookEventAmountToCurrencyString(bookEvent.amount), 2400);
		boardPlay.freeSpins = null;
		boardPlay.multiplier = 1;
		stateGame.gameType = 'basegame';
	},
	wincap: async () => {
		clearWin();
		await showBanner('MAX WIN', '5,000x', 2000);
	},
	finalWin: async () => {
		clearWin();
	},
};
