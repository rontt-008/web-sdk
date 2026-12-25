import { type SpinningReelSymbolState } from 'utils-slots';
import type config from './config';

export type SymbolName = keyof typeof config.symbols;
export type RawSymbol = {
	name: SymbolName;
	multiplier?: number;
	scatter?: boolean;
	wild?: boolean;
};
export type BetMode = keyof typeof config.betModes;
export type GameType = keyof typeof config.paddingReels;

export const SYMBOL_STATES = [
	'static',
	'spin',
	'land',
	'win',
	'postWinStatic',
	// a winner pulses and shrinks away, then stays gone till the tumble fills its cell
	'explosion',
	// the same without the pulses: its win has just been shown on its own (bookEventHandlerMap winInfo)
	'vanish',
	// the hit's WILD appearing in its cell (its skeleton's `spawn`, TumbleBoard), then its idle
	'spawn',
] as const;

export type SymbolState = SpinningReelSymbolState | (typeof SYMBOL_STATES)[number];

export type Position = {
	reel: number;
	row: number;
};
