import type { BetType } from 'rgs-requests';

import type { SymbolName, RawSymbol, GameType, Position } from './types';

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

// the frog by the board (Frog) takes the symbol at `position` with his tongue, and behind it is one more scatter: with 2 on the
// board they are 3, so the free spins start (freeSpinTrigger, as ever); 3 make 4 and 4 make 5, better bonuses. It comes right
// after the reveal, and the spin's wins are counted with the scatter there.
type BookEventFrogSteal = {
	index: number;
	type: 'frogSteal';
	position: Position;
};

// 3, 4 or 5 scatters start free spins: which kind of bonus (betModes BONUSES)
export type BonusKind = 'normal' | 'super' | 'hidden';

type BookEventFreeSpinTrigger = {
	index: number;
	type: 'freeSpinTrigger';
	totalFs: number;
	positions: Position[];
	bonus: BonusKind;
};

// more scatters during the free spins: totalFs is the new total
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
	}[];
};

// The frog WILD, 2 x 2 cells till he grows (FrogWild). `position` is his top left cell, its row counted from the padding row as
// everywhere: he lands there after the symbols have, with his multiplier (a line he is in is paid times it). In the free spins
// on the first one, and he stays for all of them; in the base game for that spin only, now and then, and on every FEATURE SPIN
// (multiplier 1: he has none till he has eaten its golden fly)
type BookEventFrogLand = {
	index: number;
	type: 'frogLand';
	position: Position;
	multiplier: number;
};

// a fly on the board: he catches it and is pulled to `position`, before the spin's wins (one event a fly)
type BookEventFrogCatch = {
	index: number;
	type: 'frogCatch';
	fly: Position;
	position: Position;
};

// a fly he just ate (or came down on) was a golden one: he is this many cells wide from now on, at `position`
type BookEventFrogGrow = {
	index: number;
	type: 'frogGrow';
	position: Position;
	size: number;
};

// he ate a fly: his multiplier from this spin's wins on (after the frogGrow in a FEATURE SPIN, whose random one it is)
type BookEventFrogMultiplier = {
	index: number;
	type: 'frogMultiplier';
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
	| BookEventFrogSteal
	| BookEventFreeSpinTrigger
	| BookEventFreeSpinRetrigger
	| BookEventUpdateFreeSpin
	| BookEventFinalWin
	| BookEventSetWin
	| BookEventWincap
	| BookEventFreeSpinEnd
	| BookEventFrogLand
	| BookEventFrogCatch
	| BookEventFrogGrow
	| BookEventFrogMultiplier
	// customised
	| BookEventCreateBonusSnapshot;

export type Bet = BetType<BookEvent>;
export type BookEventOfType<T> = Extract<BookEvent, { type: T }>;
export type BookEventContext = { bookEvents: BookEvent[] };
