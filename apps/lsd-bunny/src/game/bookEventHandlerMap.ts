import _ from 'lodash';

import { stateBet } from 'state-shared';
import type { BookEventHandlerMap } from 'utils-book';
import { bookEventAmountToBetAmountMultiplier } from 'utils-shared/amount';

import config from './config';
import { stateGame, stateGameDerived } from './stateGame.svelte';
import { BONUSES, PADDING_REELS, revealedBoard } from './constants';
import {
	boardPlay,
	clearWin,
	playBite,
	playCollect,
	playMultiplierWin,
	playSpinWin,
	playThrow,
	playTumble,
	playWin,
	resetMultipliers,
} from './boardPlay.svelte';
import { emptied, playBait } from './bait.svelte';
import { collectAmounts, levelOf, showAmounts } from './payout.svelte';
import { cheerTotal } from './cheer.svelte';
import { bunnyOffCloud, bunnyToCloud, fillWithSmoke } from './bonusSmoke.svelte';
import { clearTotal, showMoreSpins, showTotal } from './totalWin.svelte';
import type { BookEvent, BookEventOfType, BookEventContext } from './typesBookEvent';

const MAX_WIN = `${config.maxWin.toLocaleString('en-US')}x`;

// How each book event plays. A spin: the reels spin to a board whose reels each show 2 to 7 symbols (every
// symbol tagged with its reel's height, its size; what spins by before them has none), maybe the bunny
// throws a symbol onto it (all of the kind it hits turn into it), maybe a carrot lands (or falls in with a tumble) and
// he takes a bite, his teeth eating its reel, which is all wilds then (the FEATURE SPIN has two for sure, and a multiplier: betModes); its wins hit, what they pay on them, and tumble,
// what they pay flying to a cloud on the frame, till nothing wins. Whenever two FS or more are down, what is still to come in, in the spin or in a tumble, does so one by
// one, as bait (playBait, playBaitTumble). The bunny dances as long as a win counts up (cheer). Multipliers that land (on the board or with a tumble) fly to the frame's top right cloud
// as the bunny's eyes flash; at the end the spin's win comes to the middle of the board (unless it is small),
// multiplied by them if there are any. Free spins: the bong's smoke fills the board with the bonus's name in it, and as they start
// becomes the cloud the bunny rides through them (bonusSmoke); their count over the board, and at the end what
// they won, on smoke again (totalWin; more free spins and the max win come on it too). How many FS started
// them (3 to 6) says what the multipliers and the wild reels do in them (constants BONUSES): from 4 on a reel a carrot
// turned wild stays wild to the end, through its wins and the spins (it doesn't spin); with 5 and 6 the first spin has
// two carrots; with 6 the bunny throws a wild onto every spin.
export const bookEventHandlerMap: BookEventHandlerMap<BookEvent, BookEventContext> = {
	reveal: async (bookEvent: BookEventOfType<'reveal'>) => {
		clearWin();
		resetMultipliers();
		stateGame.gameType = bookEvent.gameType;
		const board = revealedBoard(bookEvent);
		// the sticky wild reels: they don't spin
		const held = bookEvent.stickyReels ?? [];
		// the reels after the second FS (none: -1): they run out empty at the usual pace, then the bait drops
		// their symbols in
		const first = bookEvent.anticipation.findIndex(Boolean);
		await Promise.all([
			stateGameDerived.enhancedBoard.spin({
				revealEvent: {
					...bookEvent,
					board: first < 0 ? board : emptied(board, first),
					anticipation: board.map(() => 0),
				},
				paddingBoard: PADDING_REELS[bookEvent.gameType],
				heldReels: held,
			}),
			first < 0 ? null : playBait(board, first, held),
		]);
		stateGame.rows = bookEvent.board.map((reel) => reel.length - 2);
	},
	bunnyBite: async (bookEvent: BookEventOfType<'bunnyBite'>) => {
		await playBite(bookEvent);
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
		showAmounts(bookEvent.wins);
		await playWin(_.flatten(bookEvent.wins.map((win) => win.positions)));
	},
	updateTumbleWin: async (bookEvent: BookEventOfType<'updateTumbleWin'>) => {
		// (the UI's win shows the round's total when the spin ends: setTotalWin)
		collectAmounts(bookEvent.amount);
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
		await playWin(bookEvent.positions);
		clearWin();
		const bonus = BONUSES[bookEvent.positions.length];
		boardPlay.bonus = bonus;
		await fillWithSmoke({
			name: bonus.name,
			tabs: [{ picture: 'spins', words: [`${bookEvent.totalFs} FREE`, 'SPINS'] }, ...bonus.tabs],
		});
		boardPlay.freeSpins = { current: 0, total: bookEvent.totalFs };
		boardPlay.multiplier = 0;
		await bunnyToCloud();
	},
	freeSpinRetrigger: async (bookEvent: BookEventOfType<'freeSpinRetrigger'>) => {
		const added = bookEvent.totalFs - (boardPlay.freeSpins?.total ?? 0);
		await playWin(bookEvent.positions);
		clearWin();
		await showMoreSpins(added);
		if (boardPlay.freeSpins) boardPlay.freeSpins.total = bookEvent.totalFs;
	},
	updateFreeSpin: async (bookEvent: BookEventOfType<'updateFreeSpin'>) => {
		boardPlay.freeSpins = { current: bookEvent.amount, total: bookEvent.total };
	},
	freeSpinEnd: async (bookEvent: BookEventOfType<'freeSpinEnd'>) => {
		clearWin();
		const most = bookEventAmountToBetAmountMultiplier(bookEvent.amount) >= config.maxWin;
		const spins = boardPlay.freeSpins?.total;
		const total = showTotal({
			title: most ? 'MAX WIN' : 'YOU WON',
			amount: bookEvent.amount,
			level: bookEvent.winLevel,
			under: most ? MAX_WIN : spins ? `IN ${spins} FREE SPINS` : '',
		});
		await (bookEvent.amount ? cheerTotal(total, levelOf(bookEvent.amount)) : total);
		// (the smoke still covers the board)
		boardPlay.freeSpins = null;
		boardPlay.bonus = null;
		boardPlay.multiplier = 0;
		stateGame.gameType = 'basegame';
		await Promise.all([clearTotal(), bunnyOffCloud()]);
	},
	wincap: async (bookEvent: BookEventOfType<'wincap'>) => {
		clearWin();
		// in the free spins their total, right after this, says so
		if (boardPlay.freeSpins) return;
		const { amount } = bookEvent;
		await cheerTotal(
			showTotal({ title: 'MAX WIN', amount, level: 10, under: MAX_WIN }),
			levelOf(amount),
		);
		await clearTotal();
	},
	finalWin: async () => {
		clearWin();
	},
};
