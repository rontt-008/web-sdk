import { eventEmitter } from './eventEmitter';
import { boardImpact } from './boardNudge.svelte';
import { IMPACTS, REEL_WIDTH, SYMBOL_SIZE } from './constants';

// Something landing hard (the user, 2026-12-10: "make More weight in the motion: A small board shake or
// frost pulse when the frozen snowman lands and when a multiplier lands. The multipliers punch harder as
// they merge into the win"): the board jolts (boardNudge's boardImpact, as hard as its kind's IMPACTS
// shake) and frost pulses out from where it hit (FrostPulses).

export type ImpactKind = keyof typeof IMPACTS;

// at (x, y) on the board, in board units
export const impact = (kind: ImpactKind, x: number, y: number) => {
	boardImpact(IMPACTS[kind].shake);
	eventEmitter.broadcast({ type: 'frostPulse', kind, x, y });
};

// on a cell: its reel, and its row counted from the top padding row, as the board's symbols are (the
// middle of the cell: utils' getSymbolX/Y, which this can't import: utils imports the book handlers,
// which import stateGame, which uses this)
export const impactOnCell = (kind: ImpactKind, reel: number, row: number) =>
	impact(kind, REEL_WIDTH * (reel + 0.5), (row - 0.5) * SYMBOL_SIZE);
