import type { BetType } from 'rgs-requests';

import type { Chest, SymbolName, RawSymbol, GameType, Position } from './types';

// A round as the game gets it.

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

// the symbol at `position` pops (SymbolPop), and behind it is one more chest, `symbol`: with the 2 on the board they are 3, so
// the free spins start (freeSpinTrigger, as ever). It comes right after the reveal, and the spin's wins are counted with the
// chest there.
type BookEventSymbolPop = {
	index: number;
	type: 'symbolPop';
	position: Position;
	symbol: Chest;
};

// 3 chests start free spins: which kind of bonus goes by which ones they are (betModes BONUSES)
export type BonusKind = 'normal' | 'super' | 'epic' | 'mythical';

type BookEventFreeSpinTrigger = {
	index: number;
	type: 'freeSpinTrigger';
	totalFs: number;
	positions: Position[];
	bonus: BonusKind;
};

// 3 or more chests of either kind during the free spins: totalFs is the new total
type BookEventFreeSpinRetrigger = {
	index: number;
	type: 'freeSpinRetrigger';
	totalFs: number;
	positions: Position[];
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

// the round reached the max win: `amount` is all of it, and it comes instead of its last spin's setWin
type BookEventWincap = {
	index: number;
	type: 'wincap';
	amount: number;
};

type BookEventFreeSpinEnd = {
	index: number;
	type: 'freeSpinEnd';
	amount: number;
	winLevel: number;
};

type BookEventWinInfo = {
	index: number;
	type: 'winInfo';
	totalWin: number;
	wins: {
		symbol: SymbolName;
		kind: number;
		win: number;
		positions: Position[];
		meta: {
			lineIndex: number;
			multiplier: number;
			winWithoutMult: number;
			globalMult: number;
			lineMultiplier: number;
		};
		// the WILDs whose multipliers go up with this win, and what to: the ones in the spin's wins, each on its last one
		wilds?: { position: Position; multiplier: number }[];
	}[];
};

// The WILDs (Wilds). One lands with a spin's symbols, a W on the reveal's board with its `multiplier`; a line it is in is won
// times that, or times what theirs add up to where it is in more of them. Squares are named by their top left cell, its row counted
// from the padding row as everywhere.

// before a free spin's reveal: every WILD goes to a new square, all at once, where it is by the time the new symbols are down
// (that board's symbols there are only what falls by behind it)
type BookEventWildMove = {
	index: number;
	type: 'wildMove';
	moves: { from: Position; to: Position }[];
};

// after the reveal, before the wins: the WILDs that fill a square of 2 x 2 cells, or 3 x 3 (a 2 x 2 one may be among those),
// are one from now on, `size` cells wide, and their multipliers add up
type BookEventWildMerge = {
	index: number;
	type: 'wildMerge';
	from: Position[];
	position: Position;
	size: number;
	multiplier: number;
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
	| BookEventSetTotalWin
	| BookEventSymbolPop
	| BookEventFreeSpinTrigger
	| BookEventFreeSpinRetrigger
	| BookEventUpdateFreeSpin
	| BookEventFinalWin
	| BookEventSetWin
	| BookEventWincap
	| BookEventFreeSpinEnd
	| BookEventWildMove
	| BookEventWildMerge
	// customised
	| BookEventCreateBonusSnapshot;

export type Bet = BetType<BookEvent>;
export type BookEventOfType<T> = Extract<BookEvent, { type: T }>;
export type BookEventContext = { bookEvents: BookEvent[] };
