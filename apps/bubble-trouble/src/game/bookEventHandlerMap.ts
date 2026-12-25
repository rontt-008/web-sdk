import _ from 'lodash';

import { BOOK_AMOUNT_MULTIPLIER } from 'constants-shared/bet';
import { recordBookEvent, checkIsMultipleRevealEvents, type BookEventHandlerMap } from 'utils-book';
import { stateBet, stateUi } from 'state-shared';
import { sequence } from 'utils-shared/sequence';
import { waitForTimeout } from 'utils-shared/wait';

import { RETRIGGER_SPINS } from './betModes';
import { nudgeBoardOnSpin } from './boardNudge.svelte';
import { CHESTS, MASCOT } from './constants';
import { eventEmitter } from './eventEmitter';
import { closeSpin, endAnticipation, endSpin, isSpinOn, startSpin } from './hurry.svelte';
import { moodAfter } from './playerLuck';
import { playBookEvent } from './utils';
import { winLevelMap, type WinLevel, type WinLevelData } from './winLevelMap';
import { stateGame, stateGameDerived, isBoardRow } from './stateGame.svelte';
import { showWilds, wildsAfter } from './wilds.svelte';
import type { BookEvent, BookEventOfType, BookEventContext } from './typesBookEvent';
import type { Position } from './types';
import config from './config';

// after the transition's bubbles have hidden the screen, how long till they have passed the mascot's splash, in ms
const BUBBLES_PASS = 1500;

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

// the WILDs on their way to new squares (wildMove)
let wildsMoving: Promise<unknown> | undefined;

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
		// (it is on already: the transition into the bonus or out of it changed it)
		stateGame.background = bookEvent.gameType === 'freegame' ? 'ship' : 'sea';
		// (the WILDs that don't go to another square go with their set, unless they have: actor)
		eventEmitter.broadcast({ type: 'wildsLeave' });
		// (the board dips as the spin starts, unless Spin was just pressed: it did then)
		nudgeBoardOnSpin();
		await Promise.all([
			stateGameDerived.enhancedBoard.spin({
				revealEvent: bookEvent,
				paddingBoard: config.paddingReels[bookEvent.gameType],
			}),
			wildsMoving,
		]);
		endAnticipation();
		eventEmitter.broadcast({ type: 'soundScatterCounterClear' });
	},
	// a symbol pops, and one more chest is behind it (SymbolPop)
	symbolPop: async ({ position, symbol }: BookEventOfType<'symbolPop'>) => {
		await eventEmitter.broadcastAsync({ type: 'symbolPop', position, symbol });
	},
	// one line win after another: its symbols play their hit, with its line through them and what it won on it (WinLine), and the
	// multipliers of the WILDs in the spin's wins go up with their last one. The rest of the board is darker (WinFocus)
	winInfo: async (bookEvent: BookEventOfType<'winInfo'>) => {
		await sequence(bookEvent.wins, async (win) => {
			stateGame.winFocus = win.positions;
			eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_winlevel_small' });
			await Promise.all([
				eventEmitter.broadcastAsync({ type: 'winLineShow', win }),
				animateSymbols({ positions: win.positions }),
				win.wilds && eventEmitter.broadcastAsync({ type: 'wildsDouble', wilds: win.wilds }),
			]);
		});
		stateGame.winFocus = undefined;
		eventEmitter.broadcast({ type: 'winLineHide' });
	},
	// the WILDs swim over to their new squares with the free spin that comes next: its reveal waits for them
	wildMove: async ({ moves }: BookEventOfType<'wildMove'>) => {
		wildsMoving = eventEmitter.broadcastAsync({ type: 'wildsMove', moves });
	},
	// the ones that fill a square become one big WILD, which shocks the mascot: he starts as it bursts out of them
	wildMerge: async ({ from, position, size, multiplier }: BookEventOfType<'wildMerge'>) => {
		eventEmitter.broadcast({ type: 'mascotMood', mood: 'shocked' });
		await eventEmitter.broadcastAsync({ type: 'wildsMerge', from, position, size, multiplier });
	},
	setTotalWin: async (bookEvent: BookEventOfType<'setTotalWin'>) => {
		endSpin();
		stateBet.winBookEventAmount = bookEvent.amount;
	},
	freeSpinTrigger: async (bookEvent: BookEventOfType<'freeSpinTrigger'>) => {
		// the chests burst open, and the mascot bites on a hook and is ripped away
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_scatter_win_v2' });
		eventEmitter.broadcast({ type: 'mascotHook' });
		await animateSymbols({ positions: bookEvent.positions });
		// show free spin intro
		await eventEmitter.broadcastAsync({ type: 'uiHide' });
		await eventEmitter.broadcastAsync({ type: 'transition' });
		// (the bubbles hide the screen now: in every bonus the player is inside the sunken ship)
		stateGame.background = 'ship';
		const bubblesPass = waitForTimeout(BUBBLES_PASS);
		eventEmitter.broadcast({ type: 'freeSpinIntroShow' });
		eventEmitter.broadcast({ type: 'soundOnce', name: 'jng_intro_fs' });
		await eventEmitter.broadcastAsync({
			type: 'freeSpinIntroUpdate',
			totalFreeSpins: bookEvent.totalFs,
			bonus: bookEvent.bonus,
		});
		stateGame.gameType = 'freegame';
		eventEmitter.broadcast({ type: 'freeSpinIntroHide' });
		// (the free spins start, and the mascot splashes back in: they don't wait for him)
		bubblesPass.then(() => eventEmitter.broadcast({ type: 'mascotBack' }));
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
	// more chests in the free spins: they burst open, how many more spins they give comes up on the screen, and the count goes up
	// as that goes (the books' positions may hold a padding row's: only the board's own chests)
	freeSpinRetrigger: async (bookEvent: BookEventOfType<'freeSpinRetrigger'>) => {
		const board = stateGameDerived.boardRaw();
		const positions = bookEvent.positions.filter(
			({ reel, row }) => isBoardRow(row) && CHESTS.has(board[reel][row].name),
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
		await eventEmitter.broadcastAsync({ type: 'transition' });
		// (the bubbles hide the screen now: they leave the player back on the sea floor)
		stateGame.background = 'sea';
		// (a small total makes the mascot sad, once they have passed him: the game doesn't wait for him)
		if (bookEvent.amount < MASCOT.moods.sadAfter.bonusUnder * BOOK_AMOUNT_MULTIPLIER)
			waitForTimeout(BUBBLES_PASS).then(() =>
				eventEmitter.broadcast({ type: 'mascotMood', mood: 'sad' }),
			);
		eventEmitter.broadcast({ type: 'freeSpinOutroHide' });
		eventEmitter.broadcast({ type: 'freeSpinCounterHide' });
		stateUi.freeSpinCounterShow = false;
		eventEmitter.broadcast({ type: 'wildsHide' });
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
		const mood = moodAfter({ won: amount > 0, bookEvents });
		if (mood) eventEmitter.broadcast({ type: 'mascotMood', mood });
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
		// the WILDs, where they were, as big as they were, with the multipliers they had; if they were on their way as the free
		// spin's symbols come next, they go there with that spin
		const lastEvent = bookEvents[bookEvents.length - 1];
		const move = lastEvent?.type === 'wildMove' ? lastEvent : undefined;
		showWilds(wildsAfter(move ? bookEvents.slice(0, -1) : bookEvents));

		if (lastFreeSpinTriggerEvent) await playBookEvent(lastFreeSpinTriggerEvent, { bookEvents });
		if (lastUpdateFreeSpinEvent) playBookEvent(lastUpdateFreeSpinEvent, { bookEvents });
		if (lastSetTotalWinEvent) playBookEvent(lastSetTotalWinEvent, { bookEvents });
		if (move) playBookEvent(move, { bookEvents });
	},
};
