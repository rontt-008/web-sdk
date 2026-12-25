import _ from 'lodash';

import { recordBookEvent, checkIsMultipleRevealEvents, type BookEventHandlerMap } from 'utils-book';
import { stateBet, stateBetDerived, stateUi } from 'state-shared';
import { waitForTimeout } from 'utils-shared/wait';

import { eventEmitter } from './eventEmitter';
import { playBookEvent } from './utils';
import { winLevelMap, type WinLevel, type WinLevelData } from './winLevelMap';
import { stateGame, stateGameDerived, getWinLevelDataByWinLevelAlias } from './stateGame.svelte';
import type { BookEvent, BookEventOfType, BookEventContext } from './typesBookEvent';
import type { Position } from './types';
import type { VanishSoundName } from './sound';
import config from './config';
import { SYMBOL_EXPLODE, PREMIUM_ART, PREMIUM_HIT_BURST_MS, WIN_FOCUS } from './constants';
import { nudgeBoardOnSpin } from './boardNudge.svelte';

// a winner's pulses before it shrinks away (Symbol: 2 x 200 ms up and back each), when its pop plays; a
// premium's pops when its hit bursts
const PULSES_MS = SYMBOL_EXPLODE.pulses * 2 * 200;

// the multiplier in the frame's sign (GlobalMultiplier) set at once (a new spin's x1, the bonus's start
// and end)
const setGlobalMultiplier = (multiplier: number) =>
	eventEmitter.broadcast({ type: 'globalMultiplierUpdate', multiplier, animate: false });

// HitWin with what some of a hit's wins pay before the multiplier and the multiplier they are paid at
// (the user, 2026-12-19: "make this say the multi and the win like 0.30 x 256x"); just what they pay if
// they don't share one or the sum doesn't come out (never with the real math: win = winWithoutMult x
// globalMult)
const showHitWin = (wins: BookEventOfType<'winInfo'>['wins'], amount: number) => {
	const multiplier = wins[0]?.meta.globalMult ?? 1;
	const base = _.sumBy(wins, (win) => win.meta.winWithoutMult);
	const fits =
		wins.every((win) => win.meta.globalMult === multiplier) &&
		Math.abs(base * multiplier - amount) < 0.01;
	eventEmitter.broadcast({
		type: 'hitWinShow',
		amount,
		...(fits ? { base, multiplier } : {}),
	});
};
// its parts run together into what it pays (the user, 2026-12-19: "make these merge before showing next
// hit"): done once this resolves (at once if there's nothing to merge)
const mergeHitWin = () => eventEmitter.broadcastAsync({ type: 'hitWinMerge' });

// (a win's count ticks and its stings are the win screens' own: BigWin, FreeSpinOutro; the
// template's coin loop under a big win went with Snow Blind's win screens, 2026-12-18)
const winLevelSoundsPlay = ({ winLevelData }: { winLevelData: WinLevelData }) => {
	if (winLevelData?.alias === 'max') eventEmitter.broadcastAsync({ type: 'uiHide' });
	if (winLevelData?.sound?.sfx) {
		eventEmitter.broadcast({ type: 'soundOnce', name: winLevelData.sound.sfx });
	}
	if (winLevelData?.sound?.bgm) {
		eventEmitter.broadcast({ type: 'soundMusic', name: winLevelData.sound.bgm });
	}
};

// (the one song plays on under every win and in the free spins: sound.ts MusicName; this only makes sure it
// is playing, it carries on where it was)
const winLevelSoundsStop = () => {
	eventEmitter.broadcast({ type: 'soundMusic', name: 'bgm_main' });
	eventEmitter.broadcastAsync({ type: 'uiShow' });
};

// the FS symbols' win (free spins starting or more of them): they play their hit, the rest of the board
// darker meanwhile, as in a hit (the user, 2026-12-19: "also darken the board on fs symbol wins";
// stateGame.winFocus, WIN_FOCUS)
const animateSymbols = async ({ positions }: { positions: Position[] }) => {
	eventEmitter.broadcast({ type: 'boardShow' });
	stateGame.winFocus = true;
	await eventEmitter.broadcastAsync({
		type: 'boardWithAnimateSymbols',
		symbolPositions: positions,
	});
	stateGame.winFocus = false;
	await waitForTimeout(WIN_FOCUS.fade / stateBetDerived.timeScale());
};

export const bookEventHandlerMap: BookEventHandlerMap<BookEvent, BookEventContext> = {
	reveal: async (bookEvent: BookEventOfType<'reveal'>, { bookEvents }: BookEventContext) => {
		const isBonusGame = checkIsMultipleRevealEvents({ bookEvents });
		if (isBonusGame) {
			eventEmitter.broadcast({ type: 'stopButtonEnable' });
			recordBookEvent({ bookEvent });
		}
		// A spin with anticipation (its last reels drop in slow motion: SLOW_DROP) can't be hurried (the user,
		// 2026-12-18: "remove the ability to fast forward spins by clicking during reel anticipation"; a press there
		// turned turbo on for the rest of the round):
		// the spin button (and Space) does nothing till the round is over (a free spin: till the next one's
		// reveal), and a press just before it was known is undone (turbo the player locked on stays on)
		if (bookEvent.anticipation?.some(Boolean)) {
			eventEmitter.broadcast({ type: 'stopButtonDisable' });
			stateBetDerived.updateIsTurbo(false, { persistent: false });
		}

		stateGame.gameType = bookEvent.gameType;
		// the board dips a little and comes back as the spin starts, unless Spin was just pressed (it did
		// then: boardNudge)
		nudgeBoardOnSpin();
		stateGame.winBeforeSpin = stateBet.winBookEventAmount;
		stateGame.tumbleStep = 0;
		eventEmitter.broadcast({ type: 'hitWinHide' });
		// every base game spin starts at x1 (a FEATURE SPIN's starting multiplier came before its reveal:
		// updateGlobalMult); in free spins it is kept (updateGlobalMult says so)
		const startsHigher = bookEvents.some(
			(event) => event.type === 'updateGlobalMult' && event.index < bookEvent.index,
		);
		if (bookEvent.gameType === 'basegame' && !startsHigher) setGlobalMultiplier(1);
		await stateGameDerived.enhancedBoard.spin({
			revealEvent: bookEvent,
			paddingBoard: config.paddingReels[bookEvent.gameType],
		});
		eventEmitter.broadcast({ type: 'soundScatterCounterClear' });
		// a base game spin that won nothing (no hit, no bonus), as its symbols have landed: the mascot sighs at
		// it now and then (the user, 2026-12-21: "trigger when a dead spin"; Mascot's NO_WIN says how often)
		const wonNothing = !bookEvents.some(
			(event) => event.type === 'winInfo' || event.type === 'freeSpinTrigger',
		);
		if (bookEvent.gameType === 'basegame' && !isBonusGame && wonNothing) {
			eventEmitter.broadcast({ type: 'mascotNoWin' });
		}
	},
	// A hit (the user, 2026-12-16: "for the hits it has ways so a symbol has to be in the first 3 reels to
	// hit and then disapear"), its wins one at a time, the symbols not in the win showing darker (the user,
	// 2026-12-18: "make each hit easier to see / more clearer, one at a time, other symbols become darker";
	// stateGame.winFocus, ReelSymbol): with one win its symbols play their hits, ending gone (every symbol has its
	// own since the letters got theirs, 2026-12-19; a pop as they burst), what it pays in the middle of the board
	// meanwhile (HitWin); with more, each win's symbols are lit on their own, still (SYMBOL_WIN_HOLD; they bobbed
	// till 2026-12-19, the user: "remove the symbol bobbin i didnt give u"), with what that win pays, then all the
	// hit's winners play their hits together with what the whole hit pays. The tumble (tumbleBoard) fills their
	// cells. Above x1 each win shows what it pays before the multiplier × the multiplier, merging into what
	// it pays before the next (HitWin); the whole hit after several is shown as what it pays.
	winInfo: async (bookEvent: BookEventOfType<'winInfo'>) => {
		eventEmitter.broadcast({ type: 'boardShow' });
		stateGame.winFocus = true;
		// the mascot reacts (the user, 2026-12-20: "add this animation to the mascot when you get a win"):
		// a double take, a smirk and a drag, 6 s, not waited for (a hit while it plays: he carries on with it)
		eventEmitter.broadcast({ type: 'mascotWin' });
		const several = bookEvent.wins.length > 1;
		if (several) {
			for (const win of bookEvent.wins) {
				eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_winlevel_small' });
				showHitWin([win], win.win);
				await Promise.all([
					eventEmitter.broadcastAsync({
						type: 'boardWithAnimateSymbols',
						symbolPositions: win.positions,
					}),
					mergeHitWin(),
				]);
			}
			eventEmitter.broadcast({ type: 'hitWinShow', amount: bookEvent.totalWin });
		} else {
			eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_winlevel_small' });
			showHitWin(bookEvent.wins, bookEvent.totalWin);
		}
		const positions = bookEvent.wins.flatMap((win) => win.positions);
		const premiums = positions.map(
			(p) => !!PREMIUM_ART[stateGame.board[p.reel].reelState.symbols[p.row].rawSymbol.name],
		);
		// as they burst, the user's pop (Snow Blind's winners going), a whole tone higher for each hit in a
		// row of the spin (its tumbles' chain), so a chain climbs
		stateGame.tumbleStep++;
		const vanish = `sfx_symbols_vanish_${Math.min(5, stateGame.tumbleStep)}` as VanishSoundName;
		const pop = (ms: number) =>
			waitForTimeout(ms / stateBetDerived.timeScale()).then(() =>
				eventEmitter.broadcast({ type: 'soundOnce', name: vanish }),
			);
		// (after the wins one by one the letters only shrink away: no pulses first)
		if (premiums.some((premium) => !premium)) pop(several ? 0 : PULSES_MS);
		if (premiums.some((premium) => premium)) pop(PREMIUM_HIT_BURST_MS);
		await Promise.all([
			eventEmitter.broadcastAsync({
				type: 'boardWithExplodeSymbols',
				symbolPositions: positions,
				shown: several,
			}),
			mergeHitWin(),
		]);
		// (the rest back to full brightness before the tumble)
		stateGame.winFocus = false;
		await waitForTimeout(WIN_FOCUS.fade / stateBetDerived.timeScale());
	},
	// the UI's win counts the spin's hits as they come: the round's win before the spin plus the spin's
	updateTumbleWin: async (bookEvent: BookEventOfType<'updateTumbleWin'>) => {
		stateBet.winBookEventAmount = stateGame.winBeforeSpin + bookEvent.amount;
	},
	// the multiplier in the frame's sign: a hit doubles it (it pops); one the same is a free spin starting at
	// the one the bonus has reached, shown at once. A FEATURE SPIN's comes first, before its reveal: the
	// sign counts up from x1 to it, doubling (GlobalMultiplier's roll)
	updateGlobalMult: async (bookEvent: BookEventOfType<'updateGlobalMult'>) => {
		if (bookEvent.index === 0) {
			eventEmitter.broadcast({ type: 'hitWinHide' });
			await eventEmitter.broadcastAsync({
				type: 'globalMultiplierRoll',
				multiplier: bookEvent.globalMult,
			});
			return;
		}
		await eventEmitter.broadcastAsync({
			type: 'globalMultiplierUpdate',
			multiplier: bookEvent.globalMult,
			animate: bookEvent.globalMult > stateGame.globalMultiplier,
		});
	},
	// a WILD pops up in one of the winners' cells, then the others close up, everything above them but the
	// WILDs falling down and new symbols falling in (TumbleBoard)
	tumbleBoard: async (bookEvent: BookEventOfType<'tumbleBoard'>) => {
		eventEmitter.broadcast({ type: 'hitWinHide' });
		eventEmitter.broadcast({
			type: 'tumbleBoardInit',
			addingBoard: bookEvent.newSymbols,
			explodingPositions: bookEvent.explodingSymbols,
			newWild: bookEvent.newWild,
		});
		eventEmitter.broadcast({ type: 'tumbleBoardShow' });
		eventEmitter.broadcast({ type: 'boardHide' });
		eventEmitter.broadcast({ type: 'tumbleBoardRemoveExploded' });
		await eventEmitter.broadcastAsync({ type: 'tumbleBoardWildAppear' });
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
	// more free spins: the scatters win and the counter's total goes up
	freeSpinRetrigger: async (bookEvent: BookEventOfType<'freeSpinRetrigger'>) => {
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_scatter_win_v2' });
		await animateSymbols({ positions: bookEvent.positions });
		eventEmitter.broadcast({ type: 'freeSpinCounterUpdate', total: bookEvent.totalFs });
		stateUi.freeSpinCounterTotal = bookEvent.totalFs;
	},
	// the round reached the max win: its spin's win shows as the max win (no setWin comes after it)
	wincap: async (bookEvent: BookEventOfType<'wincap'>) => {
		eventEmitter.broadcast({ type: 'hitWinHide' });
		const winLevelData = getWinLevelDataByWinLevelAlias('max') as WinLevelData;
		eventEmitter.broadcast({ type: 'winShow' });
		winLevelSoundsPlay({ winLevelData });
		await eventEmitter.broadcastAsync({
			type: 'winUpdate',
			amount: bookEvent.amount - stateGame.winBeforeSpin,
			winLevelData,
		});
		winLevelSoundsStop();
		eventEmitter.broadcast({ type: 'winHide' });
	},
	setTotalWin: async (bookEvent: BookEventOfType<'setTotalWin'>) => {
		stateBet.winBookEventAmount = bookEvent.amount;
	},
	freeSpinTrigger: async (bookEvent: BookEventOfType<'freeSpinTrigger'>) => {
		// animate scatters; meanwhile the mascot is shocked (the user, 2026-12-20: "and the shocked one when u
		// get a bonus": his jaw drops and the cigarette falls to the ground, 5 s at the game's speed). The bonus
		// doesn't wait for him (the user, 2026-12-21: "start the bonus while the mascot animation is running,
		// it waits until its done to start"): it goes on once the scatters' hit is done, his shock carrying on
		// as the transition comes, and under its black he is back in his idle unseen
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_scatter_win_v2' });
		eventEmitter.broadcast({ type: 'mascotShocked' });
		await animateSymbols({ positions: bookEvent.positions });
		// show free spin intro
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_superfreespin' });
		await eventEmitter.broadcastAsync({ type: 'uiHide' });
		await eventEmitter.broadcastAsync({ type: 'transition' });
		eventEmitter.broadcast({ type: 'mascotIdle' });
		eventEmitter.broadcast({ type: 'freeSpinIntroShow' });
		eventEmitter.broadcast({ type: 'soundOnce', name: 'jng_intro_fs' });
		// (the song plays on into the free spins: there's no bonus music of its own)
		// which free spins (3, 4 or 5 FS), and the multiplier they start at: the one the spin that started
		// them reached, kept till they end (the user, 2026-12-18: "if the multiplier increases as during the
		// spin u get in a bonus it saves and starts the bonus with that")
		await eventEmitter.broadcastAsync({
			type: 'freeSpinIntroUpdate',
			totalFreeSpins: bookEvent.totalFs,
			bonus: bookEvent.bonus ?? 'normal',
			multiplier: stateGame.globalMultiplier,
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
		winLevelSoundsPlay({ winLevelData });
		await eventEmitter.broadcastAsync({
			type: 'freeSpinOutroCountUp',
			amount: bookEvent.amount,
			winLevelData,
		});
		winLevelSoundsStop();
		eventEmitter.broadcast({ type: 'freeSpinOutroHide' });
		eventEmitter.broadcast({ type: 'freeSpinCounterHide' });
		stateUi.freeSpinCounterShow = false;
		setGlobalMultiplier(1);
		await eventEmitter.broadcastAsync({ type: 'transition' });
		await eventEmitter.broadcastAsync({ type: 'uiShow' });
		await eventEmitter.broadcastAsync({ type: 'drawerUnfold' });
		eventEmitter.broadcast({ type: 'drawerButtonHide' });
	},
	// a spin's win once its tumbles are done: a big win (15x and more) its own screen (Win: BigWin); a smaller
	// one nothing more than the UI's win (the user, 2026-12-18, of the banner Snow Blind's win screens had
	// brought: "remove this box that comes when u win")
	setWin: async (bookEvent: BookEventOfType<'setWin'>) => {
		eventEmitter.broadcast({ type: 'hitWinHide' });
		const winLevelData = winLevelMap[bookEvent.winLevel as WinLevel];
		if (winLevelData?.type !== 'big') return;

		eventEmitter.broadcast({ type: 'winShow' });
		winLevelSoundsPlay({ winLevelData });
		await eventEmitter.broadcastAsync({
			type: 'winUpdate',
			amount: bookEvent.amount,
			winLevelData,
		});
		winLevelSoundsStop();
		eventEmitter.broadcast({ type: 'winHide' });
	},
	finalWin: async (bookEvent: BookEventOfType<'finalWin'>) => {
		// Do nothing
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
		const lastUpdateGlobalMultEvent = findLastBookEvent('updateGlobalMult' as const);

		if (lastFreeSpinTriggerEvent) await playBookEvent(lastFreeSpinTriggerEvent, { bookEvents });
		if (lastUpdateFreeSpinEvent) playBookEvent(lastUpdateFreeSpinEvent, { bookEvents });
		if (lastSetTotalWinEvent) playBookEvent(lastSetTotalWinEvent, { bookEvents });
		if (lastUpdateGlobalMultEvent) playBookEvent(lastUpdateGlobalMultEvent, { bookEvents });
	},
};
