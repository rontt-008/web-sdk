import { SYMBOL_SIZE } from './constants';
import type { Position } from './types';

// The frog WILD (FrogWild draws and moves him), 2 x 2 cells, or 3 x 3 once he ate a golden fly: where he is, what he covers,
// his multiplier (1: he has none yet). A square is its top left cell, the row counted from the reel's padding row, as in the
// books, and how many cells it is wide.
export type Square = Position & { size: number };

export const frogWild = $state({
	// his square, or the one he is on his way to; undefined: not on the board
	square: undefined as Square | undefined,
	// the square he sits on, whose symbols aren't drawn (ReelSymbol); undefined while he is in the air
	covers: undefined as Square | undefined,
	multiplier: 1,
});

export const isInSquare = (square: Square | undefined, { reel, row }: Position) =>
	!!square &&
	reel >= square.reel &&
	reel < square.reel + square.size &&
	row >= square.row &&
	row < square.row + square.size;

// in board units
export const squareMiddle = ({ reel, row, size }: Square) => ({
	x: SYMBOL_SIZE * (reel + size / 2),
	y: SYMBOL_SIZE * (row - 1 + size / 2),
});
export const cellMiddle = ({ reel, row }: Position) => ({
	x: SYMBOL_SIZE * (reel + 0.5),
	y: SYMBOL_SIZE * (row - 0.5),
});
