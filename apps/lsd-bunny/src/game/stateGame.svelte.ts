import _ from 'lodash';

import { createEnhanceBoard, createReelForSpinning } from 'utils-slots';

import type { GameType, Position, RawSymbol, SymbolState } from './types';
import { stateLayoutDerived } from './stateLayout';
import {
	SPIN_ROWS,
	BOARD_SIZES,
	BOARD_FIT,
	FRAME,
	BUNNY,
	LOGO,
	BACKGROUND,
	INITIAL_BOARD,
	INITIAL_ROWS,
	PADDING_REELS,
	BOARD_DIMENSIONS,
	SPIN_OPTIONS_DEFAULT,
	SPIN_OPTIONS_FAST,
	INITIAL_SYMBOL_STATE,
	REEL_WIDTH,
	SYMBOL_FILL,
	getSymbolX,
	rowHeight,
	symbolHeight,
} from './constants';

// The 6 spinning reels (no sounds yet: onReelStopping and onSymbolLand are where they would go), each
// symbol on them at its own height (symbolHeight). They are made with some of what spins by, as many on
// every reel (how many a lap of a spin has: enough to fill the reel, whatever its height, and the reels
// stop evenly), then given the first board.
const board = _.range(BOARD_DIMENSIONS.x).map((reelIndex) => {
	const reel = createReelForSpinning<RawSymbol, SymbolState>({
		reelIndex,
		symbolHeight: rowHeight(SPIN_ROWS),
		getSymbolHeight: symbolHeight,
		initialSymbols: PADDING_REELS.basegame[reelIndex].slice(0, SPIN_ROWS + 2),
		initialSymbolState: INITIAL_SYMBOL_STATE,
		onReelStopping: () => {},
		onSymbolLand: () => {},
	});

	reel.reelState.spinOptions = () =>
		reel.reelState.spinType === 'fast' ? SPIN_OPTIONS_FAST : SPIN_OPTIONS_DEFAULT;
	reel.setSymbolsWithRawSymbols(INITIAL_BOARD[reelIndex]);

	return reel;
});

export type Reel = (typeof board)[number];
export type ReelSymbol = Reel['reelState']['symbols'][number];

export const stateGame = $state({
	board,
	gameType: 'basegame' as GameType,
	// how many symbols each reel shows (the last board's): the ways, and where its symbols are
	rows: [...INITIAL_ROWS],
});

// a symbol's middle on the board, and how big it is there (board units)
export const cellMiddle = ({ reel, row }: Position) => ({
	x: getSymbolX(reel),
	y: (row - 0.5) * rowHeight(stateGame.rows[reel]),
});
export const cellSize = ({ reel }: Position) =>
	Math.min(REEL_WIDTH, rowHeight(stateGame.rows[reel])) * SYMBOL_FILL;

// Where the board goes (BoardContainer): its frame's picture (FRAME) as big as fits in the screen type's
// BOARD_FIT, at its `x` and centred in that band; x, y is the frame's middle. Everything on it is drawn in
// board units at this scale, from the cells' top left corner.
const boardLayout = () => {
	const main = stateLayoutDerived.mainLayout();
	const fit = BOARD_FIT[stateLayoutDerived.layoutType()];
	const scale = Math.min(
		((fit.bottom - fit.top) * main.height) / FRAME.height,
		(fit.width * main.width) / FRAME.width,
	);

	return {
		x: main.width * fit.x,
		y: (main.height * (fit.top + fit.bottom)) / 2,
		scale,
		pivot: { x: FRAME.x + FRAME.width / 2, y: FRAME.y + FRAME.height / 2 },
		...BOARD_SIZES,
	};
};

// the background picture covering the canvas, centred (see Background)
const backgroundLayout = () => {
	const canvas = stateLayoutDerived.canvasSizes();
	const scale = Math.max(canvas.width / BACKGROUND.width, canvas.height / BACKGROUND.height);
	return {
		x: (canvas.width - BACKGROUND.width * scale) / 2,
		y: (canvas.height - BACKGROUND.height * scale) / 2,
		scale,
	};
};

// the bunny right of the board, mirrored to face it (see BUNNY): x, y = its skeleton's origin, between
// its feet (mirrored, what shows of it runs from -(left + width) to -left)
const bunnyLayout = () => {
	const board = boardLayout();
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	const frameRight = board.x + (FRAME.width / 2) * board.scale + BUNNY.margin;
	const screenRight = main.width / 2 + canvas.width / 2 / main.scale - BUNNY.margin;
	const frameBottom = board.y + (FRAME.height / 2) * board.scale;
	const frameHeight = FRAME.height * board.scale;
	if (stateLayoutDerived.layoutType() === 'desktop') {
		const scale = (BUNNY.desktop.height * frameHeight) / BUNNY.height;
		return {
			x: main.width * BUNNY.desktop.x,
			y: frameBottom - BUNNY.below * scale,
			scale,
			shown: true,
		};
	}
	const scale = Math.min(
		((screenRight - frameRight) * BUNNY.fill) / BUNNY.width,
		frameHeight / BUNNY.height,
	);
	return {
		x:
			(frameRight + screenRight) / 2 +
			(BUNNY.left + BUNNY.width / 2 - BUNNY.shift * BUNNY.width) * scale,
		y: frameBottom - BUNNY.below * scale,
		scale,
		shown: BUNNY.width * scale >= BUNNY.minWidth,
	};
};

// the logo on the wall left of the board (see LOGO): x, y = its middle
const logoLayout = () => {
	const board = boardLayout();
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	const screenLeft = main.width / 2 - canvas.width / 2 / main.scale;
	const frameLeft = board.x - (FRAME.width / 2) * board.scale + LOGO.margin;
	return {
		x: (screenLeft + frameLeft) / 2,
		y: board.y + LOGO.y * FRAME.height * board.scale,
		scale: Math.min((frameLeft - screenLeft) * LOGO.fill, LOGO.most) / LOGO.width,
		shown: stateLayoutDerived.layoutType() === 'desktop',
	};
};

const { enhanceBoard } = createEnhanceBoard();
const enhancedBoard = enhanceBoard({ board: stateGame.board });

export const stateGameDerived = {
	boardLayout,
	backgroundLayout,
	bunnyLayout,
	logoLayout,
	enhancedBoard,
};
