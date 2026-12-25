import { SYMBOL_SIZE } from './constants';
import type { Position, RawSymbol } from './types';
import type { BookEvent } from './typesBookEvent';

// The WILDs, the game's main thing (the user, 2026-12-25). One lands with its reel like any symbol, a W with its multiplier on
// it, and is that reel's (ReelSymbol) until it goes somewhere: over to another square with the next free spin, or together
// with the ones it touches into a big one. From then on it is one of these (Wilds draws and moves them).

// A square of the board by its top left cell, the row counted from the reel's padding row, as in the books, and how many cells
// it is wide
export type Square = Position & { size: number };
export type WildSquare = Square & { multiplier: number };

export type Wild = {
	id: number;
	// where it is, or is on its way to
	square: Square;
	multiplier: number;
	// it sits there: the symbols under it aren't drawn (ReelSymbol)
	resting: boolean;
	// it goes with its set, as that falls out of the board (under the frame: Board)
	leaving: boolean;
	// how it is drawn: its middle (board units), how many cells wide, and turned (radians)
	look: { x: number; y: number; cells: number; rotation: number };
	// what it plays, from how far in (s); `turn` goes up with each new hit
	play: 'idle' | 'hit';
	from: number;
	turn: number;
	oncomplete: () => void;
};

export const wilds = $state({ list: [] as Wild[] });

export const isInSquare = (square: Square | undefined, { reel, row }: Position) =>
	!!square &&
	reel >= square.reel &&
	reel < square.reel + square.size &&
	row >= square.row &&
	row < square.row + square.size;

const isSame = (a: Position, b: Position) => a.reel === b.reel && a.row === b.row;

// in board units
export const squareMiddle = ({ reel, row, size }: Square) => ({
	x: SYMBOL_SIZE * (reel + size / 2),
	y: SYMBOL_SIZE * (row - 1 + size / 2),
});
export const cellMiddle = ({ reel, row }: Position) => squareMiddle({ reel, row, size: 1 });

export const isUnderWild = (cell: Position) =>
	wilds.list.some(({ resting, square }) => resting && isInSquare(square, cell));

let ids = 0;
export const addWild = ({ multiplier, ...square }: WildSquare, resting = true): Wild => {
	const id = ++ids;
	wilds.list.push({
		id,
		square,
		multiplier,
		resting,
		leaving: false,
		look: { ...squareMiddle(square), cells: square.size, rotation: 0 },
		play: 'idle',
		from: 0,
		turn: 0,
		oncomplete: () => {},
	});
	// (the one in the list: what is drawn follows that)
	return wilds.list[wilds.list.length - 1];
};
export const removeWilds = (gone: (wild: Wild) => boolean) => {
	wilds.list = wilds.list.filter((wild) => !gone(wild));
};
// the one whose top left cell this is
export const wildAt = (position: Position) =>
	wilds.list.find((wild) => !wild.leaving && isSame(wild.square, position));

// The squares of all the WILDs on the board, the reels' own too
export const wildSquares = (board: RawSymbol[][]): Square[] => [
	...wilds.list.filter(({ leaving }) => !leaving).map(({ square }) => square),
	...board.flatMap((symbols, reel) =>
		symbols.flatMap(({ name, eaten }, row) =>
			name === 'W' && !eaten && row > 0 && row < symbols.length - 1 && !isUnderWild({ reel, row })
				? [{ reel, row, size: 1 }]
				: [],
		),
	),
];

// The WILDs there are after these events of a round, for one that goes on after the page was loaded again
export const wildsAfter = (bookEvents: BookEvent[]): WildSquare[] => {
	let now: WildSquare[] = [];
	const at = (position: Position) => now.find((wild) => isSame(wild, position));

	bookEvents.forEach((event) => {
		// (the spin that wins the free spins has its own)
		if (event.type === 'freeSpinTrigger') now = [];
		if (event.type === 'reveal') {
			if (event.gameType === 'basegame') now = [];
			event.board.forEach((symbols, reel) =>
				symbols.slice(1, -1).forEach(({ name, multiplier = 1 }, index) => {
					const cell = { reel, row: index + 1 };
					if (name === 'W' && !now.some((wild) => isInSquare(wild, cell)))
						now.push({ ...cell, size: 1, multiplier });
				}),
			);
		}
		if (event.type === 'wildMove') {
			// (all at once: one may go where another was)
			const moved = event.moves.map(({ from, to }) => ({ wild: at(from), to }));
			moved.forEach(({ wild, to }) => wild && Object.assign(wild, to));
		}
		if (event.type === 'wildMerge') {
			const { from, position, size, multiplier } = event;
			now = now.filter((wild) => !from.some((part) => isSame(wild, part)));
			now.push({ ...position, size, multiplier });
		}
		if (event.type === 'winInfo') {
			event.wins.forEach((win) =>
				win.wilds?.forEach(({ position, multiplier }) => {
					const wild = at(position);
					if (wild) wild.multiplier = multiplier;
				}),
			);
		}
	});
	return now;
};

// They are there at once
export const showWilds = (squares: WildSquare[]) => {
	wilds.list = [];
	squares.forEach((square) => addWild(square));
};
