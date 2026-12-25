import { type SpinningReelSymbolState } from 'utils-slots';
import type config from './config';

export type SymbolName = keyof typeof config.symbols;
// the free spins symbols, the user's treasure chests: BONUS and SUPER BONUS
export type Chest = 'S' | 'SS';
export type RawSymbol = {
	name: SymbolName;
	scatter?: boolean;
	// a WILD's (W), written on it (WildMultiplier)
	multiplier?: number;
	// its cell is empty till the next set: a WILD went from there (Wilds), or the symbol popped (SymbolPop)
	eaten?: boolean;
};
export type BetMode = keyof typeof config.betModes;
export type GameType = keyof typeof config.paddingReels;

export const SYMBOL_STATES = ['static', 'spin', 'land', 'win', 'postWinStatic'] as const;

export type SymbolState = SpinningReelSymbolState | (typeof SYMBOL_STATES)[number];

export type Position = {
	reel: number;
	row: number;
};
