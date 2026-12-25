import type { BetType } from 'rgs-requests';

import type { SymbolName, RawSymbol, GameType, Position } from './types';

// book events shared with scatter game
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

// 3, 4 or 5 FS start free spins: which kind (`bonus`: 3 FS FREE SPINS, 4 SUPER FREE SPINS, 5 the HIDDEN
// BONUS; only the number of spins differs)
export type BonusKind = 'normal' | 'super' | 'hidden';

type BookEventFreeSpinTrigger = {
	index: number;
	type: 'freeSpinTrigger';
	totalFs: number;
	positions: Position[];
	bonus?: BonusKind;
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

// a hit: the board's ways wins (243 ways: a symbol on reels 1-3 at least, and on without a gap), each paid
// at the multiplier (meta.globalMult); positions count the top padding row (row 1 is the board's top)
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
			ways: number;
			globalMult: number;
			winWithoutMult: number;
			symbolMult: number;
		};
	}[];
};

// the spin's win so far (its hits added up)
type BookEventUpdateTumbleWin = {
	index: number;
	type: 'updateTumbleWin';
	amount: number;
};

// the multiplier in the frame's sign: doubled after a hit; in free spins also sent as each spin starts
// (the one it starts at: it is kept through the bonus, which starts at the one the spin that started it
// reached); a FEATURE SPIN's comes first, before its reveal (index 0: x16 to x32,768)
type BookEventUpdateGlobalMult = {
	index: number;
	type: 'updateGlobalMult';
	globalMult: number;
};

// the winners go (explodingSymbols, rows counting the top padding row), a WILD appears in one of their
// cells (newWild), and each reel's new symbols fall in (newSymbols, top first, its first the new top
// padding row). Then what is left on each reel, WILDs too (the new one in its cell's place), falls into
// the empty cells below it (since 2026-12-19; till then a WILD stayed in its cell)
type BookEventTumbleBoard = {
	index: number;
	type: 'tumbleBoard';
	newSymbols: RawSymbol[][];
	explodingSymbols: Position[];
	newWild: Position;
};

// more free spins (3+ scatters in free spins)
type BookEventFreeSpinRetrigger = {
	index: number;
	type: 'freeSpinRetrigger';
	totalFs: number;
	positions: Position[];
};

// the round reached the max win: it ends
type BookEventWincap = {
	index: number;
	type: 'wincap';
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
	| BookEventSetTotalWin
	| BookEventFreeSpinTrigger
	| BookEventUpdateFreeSpin
	| BookEventCreateBonusSnapshot
	| BookEventFinalWin
	| BookEventSetWin
	| BookEventFreeSpinEnd
	| BookEventUpdateTumbleWin
	| BookEventUpdateGlobalMult
	| BookEventTumbleBoard
	| BookEventFreeSpinRetrigger
	| BookEventWincap
	// customised
	| BookEventCreateBonusSnapshot;

export type Bet = BetType<BookEvent>;
export type BookEventOfType<T> = Extract<BookEvent, { type: T }>;
export type BookEventContext = { bookEvents: BookEvent[] };
