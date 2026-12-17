import { type SpinningReelSymbolState } from 'utils-slots';
import type config from './config';

export type SymbolName = keyof typeof config.symbols;
export type RawSymbol = {
	name: SymbolName;
	multiplier?: number;
	scatter?: boolean;
	wild?: boolean;
	// M, the ice multiplier symbol (its flag in the books)
	ice?: boolean;
};
export type BetMode = keyof typeof config.betModes;
export type GameType = keyof typeof config.paddingReels;

// 'win': a symbol celebrates and stays (the scatters starting free spins); 'explosion': it wins and goes
// (pays anywhere: the winners play their hit, ending gone, and the tumble fills their cells); 'vanish': it
// shrinks away under an ice block falling on it, and stays gone till the next spin (IceBlocks)
export const SYMBOL_STATES = [
	'static',
	'spin',
	'land',
	'win',
	'explosion',
	'vanish',
	'postWinStatic',
] as const;

export type SymbolState = SpinningReelSymbolState | (typeof SYMBOL_STATES)[number];

export type Position = {
	reel: number;
	row: number;
};
