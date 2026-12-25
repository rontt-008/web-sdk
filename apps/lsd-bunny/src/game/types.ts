import type { SpinningReelSymbolState } from 'utils-slots';
import type config from './config';

export type SymbolName = (typeof config.symbols)[number];
// the symbols that are pictures (constants SYMBOL_ART): all but the multiplier, which is drawn
export type PictureSymbol = Exclude<SymbolName, 'M'>;
// `rows`: how many symbols its reel shows on its board (the game adds it, so a symbol keeps its size as
// the next spin takes it away; none on what spins by between two boards: constants symbolHeight);
// `multiplier`: a multiplier's (M), from the book; `blank`: nothing is drawn (what a reel stops with when it
// is to wait empty for the bait); `part`: of a wild of a whole reel of them (boardPlay playBite), which one from the
// top it is (from 0: that one draws the reel's picture, WildReel, the others nothing)
export type RawSymbol = {
	name: SymbolName;
	rows?: number;
	multiplier?: number;
	blank?: true;
	part?: number;
};
export type BetMode = keyof typeof config.betModes;
export type GameType = 'basegame' | 'freegame';

export type SymbolState = SpinningReelSymbolState;

export type Position = {
	reel: number;
	row: number;
};
