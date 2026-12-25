import type { BetType } from 'rgs-requests';

import type { RawSymbol, GameType, Position, SymbolName } from './types';

// The book events LSD Bunny's math sends (math-sdk/games/lsd_bunny). Amounts are book amounts (the bet
// times 100). Positions count rows from each reel's top padding symbol.

// a board: each reel's symbols, a padding symbol over and under the 2 to 7 that show. `stickyReels`: the ones that don't
// spin: a carrot turned them wild in a spin before this one, for good (bunnyBite `sticky`)
type BookEventReveal = {
	index: number;
	type: 'reveal';
	board: RawSymbol[][];
	paddingPositions: number[];
	anticipation: number[];
	gameType: GameType;
	stickyReels?: number[];
};

// the board's ways wins (before it tumbles)
type BookEventWinInfo = {
	index: number;
	type: 'winInfo';
	totalWin: number;
	wins: {
		symbol: string;
		kind: number;
		win: number;
		positions: Position[];
		meta: { ways: number; globalMult: number; winWithoutMult: number };
	}[];
};

// the bunny's throw, before the board is evaluated: `symbol` thrown onto the board hits `target` (a `hit`
// symbol); it and every other `hit` (`positions`, the target's too) turn into `symbol` (a wild, on every spin of
// the free spins that 6 FS started)
type BookEventBunnyThrow = {
	index: number;
	type: 'bunnyThrow';
	symbol: SymbolName;
	hit: SymbolName;
	target: Position;
	positions: Position[];
};

// a carrot (C) has landed at `target` (on the spin's board, or with a tumble): the bunny eats its reel, all of which
// (`positions`) are wilds from now on. They win, and go, all together; or, `sticky` (in the free spins from 4 FS on),
// they never go: they win and win, and stay when it spins, to the end of the free spins
type BookEventBunnyBite = {
	index: number;
	type: 'bunnyBite';
	target: Position;
	positions: Position[];
	sticky?: true;
};

// multipliers (M) that have landed (on the spin's board, or with a tumble), each with its `multiplier`;
// the bunny collects them: `multiplier` is what they come to now, with those before them (constants BONUSES: in the
// base game and with 3 FS the spin's added up; with 4 all since the free spins began; with 5 and 6 multiplied)
type BookEventCollectMultipliers = {
	index: number;
	type: 'collectMultipliers';
	positions: (Position & { multiplier: number })[];
	multiplier: number;
};

// the spin's tumbles have ended with a win (`base`) and there is a `multiplier`: it wins `amount`, its win
// times that (setWin follows with it)
type BookEventApplyMultiplier = {
	index: number;
	type: 'applyMultiplier';
	base: number;
	multiplier: number;
	amount: number;
};

// what the spin has won so far, its tumbles included
type BookEventUpdateTumbleWin = {
	index: number;
	type: 'updateTumbleWin';
	amount: number;
};

// the winning symbols go (one that is in two wins, a wild, is in here twice; a sticky reel's never go); newSymbols: each
// reel's new top padding symbol, then the ones that fall in
type BookEventTumbleBoard = {
	index: number;
	type: 'tumbleBoard';
	explodingSymbols: Position[];
	newSymbols: RawSymbol[][];
};

type BookEventSetWin = {
	index: number;
	type: 'setWin';
	amount: number;
	winLevel: number;
};

type BookEventSetTotalWin = {
	index: number;
	type: 'setTotalWin';
	amount: number;
};

// 3 to 6 FS (`positions`) start `totalFs` free spins; how many they are says which bonus (constants BONUSES)
type BookEventFreeSpinTrigger = {
	index: number;
	type: 'freeSpinTrigger';
	totalFs: number;
	positions: Position[];
};

type BookEventFreeSpinRetrigger = {
	index: number;
	type: 'freeSpinRetrigger';
	totalFs: number;
	positions: Position[];
};

// which free spin this is (from 1) of how many
type BookEventUpdateFreeSpin = {
	index: number;
	type: 'updateFreeSpin';
	amount: number;
	total: number;
};

type BookEventFreeSpinEnd = {
	index: number;
	type: 'freeSpinEnd';
	amount: number;
	winLevel: number;
};

type BookEventWincap = {
	index: number;
	type: 'wincap';
	amount: number;
};

type BookEventFinalWin = {
	index: number;
	type: 'finalWin';
	amount: number;
};

export type BookEvent =
	| BookEventReveal
	| BookEventBunnyThrow
	| BookEventBunnyBite
	| BookEventCollectMultipliers
	| BookEventApplyMultiplier
	| BookEventWinInfo
	| BookEventUpdateTumbleWin
	| BookEventTumbleBoard
	| BookEventSetWin
	| BookEventSetTotalWin
	| BookEventFreeSpinTrigger
	| BookEventFreeSpinRetrigger
	| BookEventUpdateFreeSpin
	| BookEventFreeSpinEnd
	| BookEventWincap
	| BookEventFinalWin;

export type Bet = BetType<BookEvent>;
export type BookEventOfType<T> = Extract<BookEvent, { type: T }>;
export type BookEventContext = { bookEvents: BookEvent[] };
