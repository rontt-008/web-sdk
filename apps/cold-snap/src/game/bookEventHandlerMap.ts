import _ from 'lodash';

import { recordBookEvent, checkIsMultipleRevealEvents, type BookEventHandlerMap } from 'utils-book';
import { stateBet, stateBetDerived, stateUi } from 'state-shared';
import { waitForTimeout } from 'utils-shared/wait';

import { eventEmitter } from './eventEmitter';
import { playBookEvent } from './utils';
import { winLevelMap, type WinLevel, type WinLevelData } from './winLevelMap';
import { stateGame, stateGameDerived } from './stateGame.svelte';
import type { BookEvent, BookEventOfType, BookEventContext } from './typesBookEvent';
import type { Position } from './types';
import { ICE_BLOCK, SYMBOL_GONE_SOUND_MS } from './constants';
import { nudgeBoardOnSpin } from './boardNudge.svelte';
import config from './config';
import { bigWinMusicEnd, bigWinMusicStart, gameMusic } from './winSounds';
import type { MusicName, VanishSoundName } from './sound';

// A big win (and a big bonus total) has its own music (bgm_bigwin, winSounds): the game's (`from`) fades out
// under it and back in after. (2026-12-10: it counted up in silence over the game's music, the user
// having had the count-up's crystal loop taken out on 2026-12-04, "remove the sounds when it counts the
// big win screen"; it ticks now, startWinTicks.) A max win hides the UI.
const winLevelSoundsPlay = ({ winLevelData, from }: { winLevelData: WinLevelData; from: MusicName }) => {
	if (winLevelData?.alias === 'max') eventEmitter.broadcastAsync({ type: 'uiHide' });
	if (winLevelData?.type === 'big') bigWinMusicStart(from);
};

const winLevelSoundsStop = ({ winLevelData }: { winLevelData: WinLevelData }) => {
	if (winLevelData?.type === 'big') bigWinMusicEnd(gameMusic());
	// (the game's own: the base game's again after the bonus)
	else eventEmitter.broadcast({ type: 'soundMusic', name: gameMusic() });
	eventEmitter.broadcastAsync({ type: 'uiShow' });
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

		stateGame.gameType = bookEvent.gameType;
		// the board dips a little and comes back as the spin starts, unless Spin was just pressed (it did
		// then: boardNudge)
		nudgeBoardOnSpin();
		stateGame.winBeforeSpin = stateBet.winBookEventAmount;
		stateGame.winPopped = false;
		stateGame.tumbleStep = 0;
		eventEmitter.broadcast({ type: 'iceSlotsClear' });
		await stateGameDerived.enhancedBoard.spin({
			revealEvent: bookEvent,
			paddingBoard: config.paddingReels[bookEvent.gameType],
		});
		eventEmitter.broadcast({ type: 'soundScatterCounterClear' });
	},
	// Pays anywhere (the user, 2026-12-03: "no lines, if theres 8 of the same symbol on the board it
	// hits"): every win at once, its symbols winning and going (a premium's hit, ending gone; the others
	// pulse and shrink away), what each pays on its cell meanwhile. The tumble (tumbleBoard) fills their
	// cells. As they go, a pop (sfx_symbols_vanish_k, SYMBOL_GONE_SOUND_MS in), a step higher for each
	// win in a row of the spin (its tumbles' chain). Since 2026-12-10 (Engine: "The win messages lack
	// clarity") the rest of the board darkens under the winners (boardDim) and, once they're gone, what
	// each paid flies into the frame's left slot (WinAmounts), which takes the spin's new win
	// (updateTumbleWin) as they arrive.
	winInfo: async (bookEvent: BookEventOfType<'winInfo'>) => {
		stateGame.tumbleStep++;
		const vanish = `sfx_symbols_vanish_${Math.min(5, stateGame.tumbleStep)}` as VanishSoundName;
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_winlevel_small' });
		waitForTimeout(SYMBOL_GONE_SOUND_MS / stateBetDerived.timeScale()).then(() =>
			eventEmitter.broadcast({ type: 'soundOnce', name: vanish }),
		);
		eventEmitter.broadcast({ type: 'boardShow' });
		eventEmitter.broadcast({ type: 'boardDim', on: true });
		eventEmitter.broadcast({
			type: 'winAmountsShow',
			wins: bookEvent.wins.map((win) => ({ amount: win.win, ...win.meta.overlay })),
		});
		await eventEmitter.broadcastAsync({
			type: 'boardWithExplodeSymbols',
			symbolPositions: bookEvent.wins.flatMap((win) => win.positions),
		});
		eventEmitter.broadcast({ type: 'boardDim', on: false });
		await eventEmitter.broadcastAsync({ type: 'winAmountsCollect' });
	},
	// the win shown (the UI's) counts the spin's wins as they come: the round's win before the spin plus
	// the spin's so far; the spin's so far shows in the left slot of the frame's top ice (IceMultipliers)
	updateTumbleWin: async (bookEvent: BookEventOfType<'updateTumbleWin'>) => {
		stateBet.winBookEventAmount = stateGame.winBeforeSpin + bookEvent.amount;
		eventEmitter.broadcast({ type: 'iceSlotWin', amount: bookEvent.amount });
	},
	// The spin won and nothing more wins: its M (the frozen snowman) plays its trigger (the user,
	// 2026-12-03: "add this animation and trigger it when the frozen snowman triggers the ice":
	// frozen_snowman_trigger.blend, SYMBOL_ART.M's winSheet) and as it pops up with its flash the ice
	// blocks fall onto random symbols one after another (IceBlocks) while it floats; once it has settled
	// and they are all down they crack at once, leaving their cells empty, the multiplier under each
	// showing as it bursts (the M stays whole and has none: "this one doesnt break", then "not give a
	// multiplier"), and the multipliers fly into the right slot, the blues adding up, then the reds
	// multiplying that (IceMultipliers)
	iceMultipliers: async (bookEvent: BookEventOfType<'iceMultipliers'>) => {
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_multiplier_landing' });
		const trigger = animateSymbols({ positions: bookEvent.triggers });
		await waitForTimeout(ICE_BLOCK.drop.release / stateBetDerived.timeScale());
		await eventEmitter.broadcastAsync({ type: 'iceBlocksDrop', blocks: bookEvent.blocks });
		await trigger;
		// (the burst's sound, once for them all)
		waitForTimeout((ICE_BLOCK.burst * 1000) / stateBetDerived.timeScale()).then(() =>
			eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_ice_crack' }),
		);
		await eventEmitter.broadcastAsync({ type: 'iceBlocksCrack' });
		await eventEmitter.broadcastAsync({ type: 'iceMultipliersCollect' });
	},
	// the win and the multiplier fly out of their slots to the middle and pop up as the win they make,
	// which the UI's win then shows; its setWin shows nothing more unless it's a big win
	multiplyWin: async (bookEvent: BookEventOfType<'multiplyWin'>) => {
		await eventEmitter.broadcastAsync({
			type: 'iceWinMerge',
			amount: bookEvent.amount,
			onpop: () => (stateBet.winBookEventAmount = stateGame.winBeforeSpin + bookEvent.amount),
		});
		stateGame.winPopped = true;
	},
	// the winners' cells close up, everything above falling down and new symbols falling in (TumbleBoard)
	tumbleBoard: async (bookEvent: BookEventOfType<'tumbleBoard'>) => {
		eventEmitter.broadcast({
			type: 'tumbleBoardInit',
			addingBoard: bookEvent.newSymbols,
			explodingPositions: bookEvent.explodingSymbols,
		});
		eventEmitter.broadcast({ type: 'tumbleBoardShow' });
		eventEmitter.broadcast({ type: 'boardHide' });
		eventEmitter.broadcast({ type: 'tumbleBoardRemoveExploded' });
		await eventEmitter.broadcastAsync({ type: 'tumbleBoardSlideDown' });
		eventEmitter.broadcast({
			type: 'boardSettle',
			board: stateGameDerived
				.tumbleBoardCombined()
				.map((tumbleReel) => tumbleReel.map((tumbleSymbol) => tumbleSymbol.rawSymbol)),
		});
		eventEmitter.broadcast({ type: 'boardShow' });
		eventEmitter.broadcast({ type: 'tumbleBoardHide' });
		eventEmitter.broadcast({ type: 'tumbleBoardReset' });
	},
	setTotalWin: async (bookEvent: BookEventOfType<'setTotalWin'>) => {
		stateBet.winBookEventAmount = bookEvent.amount;
	},
	freeSpinTrigger: async (bookEvent: BookEventOfType<'freeSpinTrigger'>) => {
		// animate scatters; meanwhile the snowman right of the board takes fright and hides in its
		// snowball (Snowman; the user, 2026-12-08: "trigger this animation when u get a bonus"), and the
		// free spins wait till it is in; it stays hidden till they start. The bird doesn't come by itself
		// now till the bonus is over (Bird): if it isn't there yet, the free spins bring it.
		eventEmitter.broadcast({ type: 'birdWait' });
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_scatter_win_v2' });
		const hidden = eventEmitter.broadcastAsync({ type: 'snowmanHide' });
		// (the rest of the board darkening under the badges, as under a win's symbols)
		eventEmitter.broadcast({ type: 'boardDim', on: true });
		await animateSymbols({ positions: bookEvent.positions });
		eventEmitter.broadcast({ type: 'boardDim', on: false });
		await hidden;
		// a snowy gale sweeps the screen (SnowTransition; the user, 2026-12-04: "create a custom snowy
		// wind transition when u get a bonus. like in runefall"). Under it the free spins intro is put up,
		// its spins on it (its jingle and music start under the wind), so it is there as it clears. It
		// waits for a press.
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_superfreespin' });
		await eventEmitter.broadcastAsync({ type: 'uiHide' });
		let intro: Promise<unknown> | undefined;
		await eventEmitter.broadcastAsync({
			type: 'snowTransition',
			oncovered: () => {
				eventEmitter.broadcast({ type: 'freeSpinIntroShow' });
				eventEmitter.broadcast({ type: 'soundOnce', name: 'jng_intro_fs' });
				eventEmitter.broadcast({ type: 'soundMusic', name: 'bgm_freespin' });
				intro = eventEmitter.broadcastAsync({
					type: 'freeSpinIntroUpdate',
					totalFreeSpins: bookEvent.totalFs,
					bonus: bookEvent.bonus,
				});
			},
		});
		await intro;
		stateGame.gameType = 'freegame';
		eventEmitter.broadcast({ type: 'freeSpinIntroHide' });
		// as the intro goes, the snowman pops back out of its snowball (Snowman: "so he pops out in the
		// bonus"), and the bird flies in from the left and lands on the snow under the counter, if it
		// hasn't come by itself already (Bird; the user, 2026-12-07: "every time u are in a bonus at the
		// start he flies here"); the spins don't wait for either
		eventEmitter.broadcast({ type: 'snowmanPopOut' });
		eventEmitter.broadcast({ type: 'birdArrive' });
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
	// 3+ S in free spins: they pulse and the counter's total goes up
	freeSpinRetrigger: async (bookEvent: BookEventOfType<'freeSpinRetrigger'>) => {
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_scatter_win_v2' });
		eventEmitter.broadcast({ type: 'boardDim', on: true });
		await animateSymbols({ positions: bookEvent.positions });
		eventEmitter.broadcast({ type: 'boardDim', on: false });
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
		winLevelSoundsPlay({ winLevelData, from: 'bgm_freespin' });
		await eventEmitter.broadcastAsync({
			type: 'freeSpinOutroCountUp',
			amount: bookEvent.amount,
			winLevelData,
		});
		winLevelSoundsStop({ winLevelData });
		// the snowy gale again (SnowTransition): under it the end screen, the spins' counter and the bird go
		// (it comes again by itself, at a random time: Bird)
		await eventEmitter.broadcastAsync({
			type: 'snowTransition',
			oncovered: () => {
				eventEmitter.broadcast({ type: 'freeSpinOutroHide' });
				eventEmitter.broadcast({ type: 'freeSpinCounterHide' });
				eventEmitter.broadcast({ type: 'birdLeave' });
				stateUi.freeSpinCounterShow = false;
			},
		});
		// back in the base game, the snowman loses its nose and puts it back again, as it did when the
		// bonus started before its hide (the user, 2026-12-05: "also play the bonus trigger snowman
		// animation when the bonus ends"); the next spin doesn't wait for it
		eventEmitter.broadcast({ type: 'snowmanNoseFall' });
		await eventEmitter.broadcastAsync({ type: 'uiShow' });
		await eventEmitter.broadcastAsync({ type: 'drawerUnfold' });
		eventEmitter.broadcast({ type: 'drawerButtonHide' });
	},
	setWin: async (bookEvent: BookEventOfType<'setWin'>) => {
		const winLevelData = winLevelMap[bookEvent.winLevel as WinLevel];
		const popped = stateGame.winPopped;
		stateGame.winPopped = false;
		if (popped && winLevelData?.type !== 'big') return;

		eventEmitter.broadcast({ type: 'winShow' });
		winLevelSoundsPlay({ winLevelData, from: gameMusic() });
		await eventEmitter.broadcastAsync({
			type: 'winUpdate',
			amount: bookEvent.amount,
			winLevelData,
		});
		winLevelSoundsStop({ winLevelData });
		eventEmitter.broadcast({ type: 'winHide' });
	},
	finalWin: async (bookEvent: BookEventOfType<'finalWin'>) => {
		// Do nothing
	},
	// the max win is reached: the math ends the round's spins there (its setWin/freeSpinEnd show the win)
	wincap: async () => {},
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
		const lastUpdateGlobalMultEvent = findLastBookEvent('updateGlobalMult' as const);

		if (lastFreeSpinTriggerEvent) await playBookEvent(lastFreeSpinTriggerEvent, { bookEvents });
		if (lastUpdateFreeSpinEvent) playBookEvent(lastUpdateFreeSpinEvent, { bookEvents });
		if (lastSetTotalWinEvent) playBookEvent(lastSetTotalWinEvent, { bookEvents });
		if (lastUpdateGlobalMultEvent) playBookEvent(lastUpdateGlobalMultEvent, { bookEvents });
	},
};
