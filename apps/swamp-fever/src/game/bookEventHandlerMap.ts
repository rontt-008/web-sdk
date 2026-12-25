import _ from 'lodash';

import { BOOK_AMOUNT_MULTIPLIER } from 'constants-shared/bet';
import { recordBookEvent, checkIsMultipleRevealEvents, type BookEventHandlerMap } from 'utils-book';
import { stateBet, stateUi } from 'state-shared';
import { sequence } from 'utils-shared/sequence';

import { RETRIGGER_SPINS } from './betModes';
import { nudgeBoardOnSpin } from './boardNudge.svelte';
import { FROG_SAD } from './constants';
import { eventEmitter } from './eventEmitter';
import { closeSpin, endAnticipation, endSpin, isSpinOn, startSpin } from './hurry.svelte';
import { isStreakSad } from './losingStreak';
import { playBookEvent } from './utils';
import { winLevelMap, type WinLevel, type WinLevelData } from './winLevelMap';
import { stateGame, stateGameDerived, isBoardRow } from './stateGame.svelte';
import type { BookEvent, BookEventOfType, BookEventContext } from './typesBookEvent';
import type { Position } from './types';
import config from './config';

// the UI is out of the way of the max win (a win's sounds are its screen's own: Win, FreeSpinOutro)
const uiHideForMaxWin = ({ winLevelData }: { winLevelData: WinLevelData }) => {
	if (winLevelData?.alias === 'max') eventEmitter.broadcastAsync({ type: 'uiHide' });
};

const showWin = async (amount: number, winLevelData?: WinLevelData) => {
	if (winLevelData?.type !== 'big') return;

	closeSpin();

	eventEmitter.broadcast({ type: 'winShow' });
	uiHideForMaxWin({ winLevelData });
	await eventEmitter.broadcastAsync({ type: 'winUpdate', amount, winLevelData });
	eventEmitter.broadcastAsync({ type: 'uiShow' });
	eventEmitter.broadcast({ type: 'winHide' });
};

const animateSymbols = async ({ positions }: { positions: Position[] }) => {
	eventEmitter.broadcast({ type: 'boardShow' });
	await eventEmitter.broadcastAsync({
		type: 'boardWithAnimateSymbols',
		symbolPositions: positions,
	});
};

export const bookEventHandlerMap: BookEventHandlerMap<BookEvent, BookEventContext> = {
	reveal: async (bookEvent: BookEventOfType<'reveal'>, { bookEvents }: BookEventContext) => {
		const isBonusGame = checkIsMultipleRevealEvents({ bookEvents });
		if (isBonusGame) {
			eventEmitter.broadcast({ type: 'stopButtonEnable' });
			recordBookEvent({ bookEvent });
		}
		// (the player can hurry it, hurry.svelte.ts: a round's first spin since Spin was pressed, a free spin from here)
		if (bookEvent.gameType === 'freegame' || !isSpinOn()) startSpin();

		stateGame.gameType = bookEvent.gameType;
		const isBaseGame = bookEvent.gameType === 'basegame';
		// (the last round's frog WILD goes with its set, unless he has: actor)
		if (isBaseGame) eventEmitter.broadcast({ type: 'frogWildLeave' });
		if (isBaseGame && bookEvents.some(({ type }) => type === 'frogLand'))
			eventEmitter.broadcast({ type: 'frogWildReady' });
		if (isBaseGame && bookEvents.some(({ type }) => type === 'frogSteal'))
			eventEmitter.broadcast({ type: 'frogStealReady' });
		// (the board dips as the spin starts, unless Spin was just pressed: it did then)
		nudgeBoardOnSpin();
		await stateGameDerived.enhancedBoard.spin({
			revealEvent: bookEvent,
			paddingBoard: config.paddingReels[bookEvent.gameType],
		});
		if (isBaseGame) eventEmitter.broadcast({ type: 'frogWildHide' });
		endAnticipation();
		eventEmitter.broadcast({ type: 'soundScatterCounterClear' });
	},
	// the frog by the board takes a symbol one more FS symbol is behind (FrogSteal)
	frogSteal: async ({ position }: BookEventOfType<'frogSteal'>) => {
		await eventEmitter.broadcastAsync({ type: 'frogSteal', position });
	},
	// one line win after another: its symbols play their hit, the frog WILD with them (once he is ready for it), with its line
	// through them and what it won on it (WinLine)
	winInfo: async (bookEvent: BookEventOfType<'winInfo'>) => {
		await sequence(bookEvent.wins, async (win) => {
			await eventEmitter.broadcastAsync({ type: 'frogWildSettle', positions: win.positions });
			eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_winlevel_small' });
			eventEmitter.broadcast({ type: 'winLineShow', win });
			await animateSymbols({ positions: win.positions });
		});
		eventEmitter.broadcast({ type: 'winLineHide' });
	},
	// the frog WILD (FrogWild): he comes down on the board, catches flies, his multiplier doubles with each, and he grows with a
	// golden one
	frogLand: async ({ position, multiplier }: BookEventOfType<'frogLand'>) => {
		await eventEmitter.broadcastAsync({ type: 'frogWildLand', position, multiplier });
	},
	frogCatch: async ({ fly, position }: BookEventOfType<'frogCatch'>) => {
		await eventEmitter.broadcastAsync({ type: 'frogWildCatch', fly, position });
	},
	frogGrow: async ({ position, size }: BookEventOfType<'frogGrow'>) => {
		await eventEmitter.broadcastAsync({ type: 'frogWildGrow', position, size });
	},
	frogMultiplier: async ({ multiplier }: BookEventOfType<'frogMultiplier'>) => {
		await eventEmitter.broadcastAsync({ type: 'frogWildMultiplier', multiplier });
	},
	setTotalWin: async (bookEvent: BookEventOfType<'setTotalWin'>) => {
		endSpin();
		stateBet.winBookEventAmount = bookEvent.amount;
	},
	freeSpinTrigger: async (bookEvent: BookEventOfType<'freeSpinTrigger'>) => {
		// animate scatters, the frog by the board laughing at them: he goes on while the free spins start
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_scatter_win_v2' });
		eventEmitter.broadcast({ type: 'frogWin' });
		await animateSymbols({ positions: bookEvent.positions });
		// show free spin intro
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_superfreespin' });
		await eventEmitter.broadcastAsync({ type: 'uiHide' });
		await eventEmitter.broadcastAsync({ type: 'transition' });
		eventEmitter.broadcast({ type: 'freeSpinIntroShow' });
		eventEmitter.broadcast({ type: 'frogWildReady' });
		eventEmitter.broadcast({ type: 'soundOnce', name: 'jng_intro_fs' });
		await eventEmitter.broadcastAsync({
			type: 'freeSpinIntroUpdate',
			totalFreeSpins: bookEvent.totalFs,
			bonus: bookEvent.bonus,
		});
		stateGame.gameType = 'freegame';
		eventEmitter.broadcast({ type: 'freeSpinIntroHide' });
		eventEmitter.broadcast({ type: 'freeSpinCounterShow' });
		stateUi.freeSpinCounterShow = true;
		eventEmitter.broadcast({
			type: 'freeSpinCounterUpdate',
			current: undefined,
			total: bookEvent.totalFs,
		});
		stateUi.freeSpinCounterTotal = bookEvent.totalFs;
		await eventEmitter.broadcastAsync({ type: 'uiShow' });
		await eventEmitter.broadcastAsync({ type: 'drawerButtonShow' });
		eventEmitter.broadcast({ type: 'drawerFold' });
	},
	// more scatters in the free spins: they pulse, how many more spins they give comes up on the screen, and the count goes up
	// as that goes (the books' positions may hold a padding row's: only the board's own scatters)
	freeSpinRetrigger: async (bookEvent: BookEventOfType<'freeSpinRetrigger'>) => {
		const board = stateGameDerived.boardRaw();
		const positions = bookEvent.positions.filter(
			({ reel, row }) => isBoardRow(row) && board[reel][row].name === 'S',
		);
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_scatter_win_v2' });
		await animateSymbols({ positions });
		const fs = bookEvent.positions.length as keyof typeof RETRIGGER_SPINS;
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_multiplier_up' });
		await eventEmitter.broadcastAsync({ type: 'freeSpinsAdded', spins: RETRIGGER_SPINS[fs] });
		eventEmitter.broadcast({ type: 'freeSpinCounterUpdate', total: bookEvent.totalFs });
		stateUi.freeSpinCounterTotal = bookEvent.totalFs;
	},
	updateFreeSpin: async (bookEvent: BookEventOfType<'updateFreeSpin'>) => {
		eventEmitter.broadcast({ type: 'freeSpinCounterShow' });
		stateUi.freeSpinCounterShow = true;
		eventEmitter.broadcast({
			type: 'freeSpinCounterUpdate',
			current: bookEvent.amount + 1,
			total: bookEvent.total,
		});
		stateUi.freeSpinCounterCurrent = bookEvent.amount + 1;
		stateUi.freeSpinCounterTotal = bookEvent.total;
	},
	freeSpinEnd: async (bookEvent: BookEventOfType<'freeSpinEnd'>) => {
		const winLevelData = winLevelMap[bookEvent.winLevel as WinLevel];

		await eventEmitter.broadcastAsync({ type: 'uiHide' });
		stateGame.gameType = 'basegame';
		eventEmitter.broadcast({ type: 'freeSpinOutroShow' });
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_youwon_panel' });
		await eventEmitter.broadcastAsync({
			type: 'freeSpinOutroCountUp',
			amount: bookEvent.amount,
			winLevelData,
		});
		eventEmitter.broadcastAsync({ type: 'uiShow' });
		eventEmitter.broadcast({ type: 'freeSpinOutroHide' });
		eventEmitter.broadcast({ type: 'freeSpinCounterHide' });
		stateUi.freeSpinCounterShow = false;
		await eventEmitter.broadcastAsync({ type: 'transition' });
		// (the screen is black now; the frog by the board is seen sighing at a small total as it clears)
		eventEmitter.broadcast({ type: 'frogWildHide' });
		if (bookEvent.amount < FROG_SAD.bonusUnder * BOOK_AMOUNT_MULTIPLIER)
			eventEmitter.broadcast({ type: 'frogSad' });
		await eventEmitter.broadcastAsync({ type: 'uiShow' });
		await eventEmitter.broadcastAsync({ type: 'drawerUnfold' });
		eventEmitter.broadcast({ type: 'drawerButtonHide' });
	},
	// (only the big ones have a screen: Win)
	setWin: async (bookEvent: BookEventOfType<'setWin'>) => {
		await showWin(bookEvent.amount, winLevelMap[bookEvent.winLevel as WinLevel]);
	},
	// instead of the setWin of the spin the round reaches the max win with: the round is over, all it won is shown
	wincap: async (bookEvent: BookEventOfType<'wincap'>) => {
		await showWin(bookEvent.amount, winLevelMap[10]);
	},
	finalWin: async ({ amount }: BookEventOfType<'finalWin'>, { bookEvents }: BookEventContext) => {
		endSpin();
		if (isStreakSad({ won: amount > 0, bookEvents })) eventEmitter.broadcast({ type: 'frogSad' });
	},
	// customised
	createBonusSnapshot: async (bookEvent: BookEventOfType<'createBonusSnapshot'>) => {
		const { bookEvents } = bookEvent;

		function findLastBookEvent<T>(type: T) {
			return _.findLast(bookEvents, (bookEvent) => bookEvent.type === type) as
				| BookEventOfType<T>
				| undefined;
		}

		const lastFreeSpinTriggerEvent = findLastBookEvent('freeSpinTrigger' as const);
		const lastUpdateFreeSpinEvent = findLastBookEvent('updateFreeSpin' as const);
		const lastSetTotalWinEvent = findLastBookEvent('setTotalWin' as const);
		// the frog WILD, where he was, as big as he was, with the multiplier he had
		const frogLandEvent = findLastBookEvent('frogLand' as const);
		if (frogLandEvent) {
			const { position } =
				_.findLast(
					bookEvents,
					(event) => event.type === 'frogCatch' || event.type === 'frogGrow',
				) ?? frogLandEvent;
			const size = findLastBookEvent('frogGrow' as const)?.size;
			const { multiplier } = findLastBookEvent('frogMultiplier' as const) ?? frogLandEvent;
			eventEmitter.broadcast({ type: 'frogWildShow', position, multiplier, size });
		}

		if (lastFreeSpinTriggerEvent) await playBookEvent(lastFreeSpinTriggerEvent, { bookEvents });
		if (lastUpdateFreeSpinEvent) playBookEvent(lastUpdateFreeSpinEvent, { bookEvents });
		if (lastSetTotalWinEvent) playBookEvent(lastSetTotalWinEvent, { bookEvents });
	},
};
