import type { SpinningReelSymbolState } from 'utils-slots';
import type config from './config';

export type SymbolName = (typeof config.symbols)[number];
// the symbols that are pictures (constants SYMBOL_ART): all but the multiplier, which is drawn
export type PictureSymbol = Exclude<SymbolName, 'M'>;
// `rows`: how many symbols its reel shows on its board (the game adds it, so a symbol keeps its size as
// the next spin takes it away; none on what spins by between two boards: constants symbolHeight);
// `multiplier`: a multiplier's (M), from the book
export type RawSymbol = { name: SymbolName; rows?: number; multiplier?: number };
export type BetMode = keyof typeof config.betModes;
export type GameType = 'basegame' | 'freegame';

export type SymbolState = SpinningReelSymbolState;

export type Position = {
	reel: number;
	row: number;
};
