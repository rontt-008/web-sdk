import type { BetType } from 'rgs-requests';

import type { SymbolName, RawSymbol, GameType, Position } from './types';

// book events shared with the scatter sample (pays anywhere, tumbles)
type BookEventReveal = {
	index: number;
	type: 'reveal';
	board: RawSymbol[][];
	paddingPositions: number[];
	anticipation: number[];
	gameType: GameType;
};

type BookEventSetTotalWin = {
	index: number;
	type: 'setTotalWin';
	amount: number;
};

type BookEventFinalWin = {
	index: number;
	type: 'finalWin';
	amount: number;
};

// which free spins start (the math, math-sdk games/icy_wind): 3 S FREE SPINS (normal), 4 S SUPER FREE SPINS
// (super), 5 S the HIDDEN BONUS (hidden)
export type BonusKind = 'normal' | 'super' | 'hidden';
type BookEventFreeSpinTrigger = {
	index: number;
	type: 'freeSpinTrigger';
	totalFs: number;
	positions: Position[];
	bonus: BonusKind;
};

// the round's win has reached the max win (25,000x the bet): its spins stop there
type BookEventWincap = {
	index: number;
	type: 'wincap';
	amount: number;
};

type BookEventUpdateFreeSpin = {
	index: number;
	type: 'updateFreeSpin';
	amount: number;
	total: number;
};

type BookEventSetWin = {
	index: number;
	type: 'setWin';
	amount: number;
	winLevel: number;
};

type BookEventFreeSpinEnd = {
	index: number;
	type: 'freeSpinEnd';
	amount: number;
	winLevel: number;
};

// pays anywhere (the math, math-sdk games/icy_wind): each win is 8+ of a symbol anywhere on
// the board, its positions (rows counted from the top padding row: the board's rows are 1-5) and the
// cell its amount is shown on (meta.overlay)
type BookEventWinInfo = {
	index: number;
	type: 'winInfo';
	totalWin: number;
	wins: {
		symbol: SymbolName;
		win: number;
		positions: Position[];
		meta: {
			globalMult: number;
			clusterMult: number;
			winWithoutMult: number;
			overlay: Position;
		};
	}[];
};

// the spin's win so far, after each win (before its tumble)
type BookEventUpdateTumbleWin = {
	index: number;
	type: 'updateTumbleWin';
	amount: number;
};

// the winners go (explodingSymbols) and every reel's symbols above them fall down, newSymbols (top
// first) falling in from above the board
type BookEventTumbleBoard = {
	index: number;
	type: 'tumbleBoard';
	explodingSymbols: Position[];
	newSymbols: RawSymbol[][];
};

// 3+ S in free spins: more free spins (totalFs: the new total)
type BookEventFreeSpinRetrigger = {
	index: number;
	type: 'freeSpinRetrigger';
	totalFs: number;
	positions: Position[];
};

// After the last tumble of a spin that won (the math's apply_ice_multipliers): the M on the board (triggers;
// one a spin; it has no multiplier itself: the user, 2026-12-03, "not give a multiplier") drops 4 to 12 ice
// blocks on random cells (the user, 2026-12-04: "many multies instead of 1 big"), each hiding a multiplier,
// blue or red (rows counted from the top padding row). The blues add up (x1 if none), then the reds multiply
// that: `multiplier`.
type IceMultiplier = { reel: number; row: number; value: number; red: boolean };
type BookEventIceMultipliers = {
	index: number;
	type: 'iceMultipliers';
	triggers: Position[];
	blocks: IceMultiplier[];
	multiplier: number;
};

// then the spin's win (win) times the multiplier makes the spin's win (amount, no more than the wincap leaves)
type BookEventMultiplyWin = {
	index: number;
	type: 'multiplyWin';
	win: number;
	multiplier: number;
	amount: number;
};

// customised
type BookEventCreateBonusSnapshot = {
	index: number;
	type: 'createBonusSnapshot';
	bookEvents: BookEvent[];
};

export type BookEvent =
	| BookEventReveal
	| BookEventWinInfo
	| BookEventUpdateTumbleWin
	| BookEventTumbleBoard
	| BookEventSetTotalWin
	| BookEventFreeSpinTrigger
	| BookEventFreeSpinRetrigger
	| BookEventIceMultipliers
	| BookEventMultiplyWin
	| BookEventWincap
	| BookEventUpdateFreeSpin
	| BookEventCreateBonusSnapshot
	| BookEventFinalWin
	| BookEventSetWin
	| BookEventFreeSpinEnd
	// customised
	| BookEventCreateBonusSnapshot;

export type Bet = BetType<BookEvent>;
export type BookEventOfType<T> = Extract<BookEvent, { type: T }>;
export type BookEventContext = { bookEvents: BookEvent[] };
