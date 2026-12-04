import _ from 'lodash';
import type { Tween } from 'svelte/motion';

import { stateBet, stateBetDerived } from 'state-shared';
import { PORTRAIT_UI_HEIGHT } from 'components-ui-pixi';
import { createEnhanceBoard, createReelForSpinning } from 'utils-slots';
import { createGetWinLevelDataByWinLevelAlias } from 'utils-shared/winLevel';

import type { GameType, RawSymbol, SymbolState } from './types';
import { stateLayoutDerived } from './stateLayout';
import { winLevelMap } from './winLevelMap';
import { eventEmitter } from './eventEmitter';
import {
	SYMBOL_SIZE,
	BOARD_SIZES,
	INITIAL_BOARD,
	BOARD_DIMENSIONS,
	SPIN_OPTIONS_DEFAULT,
	SPIN_OPTIONS_FAST,
	INITIAL_SYMBOL_STATE,
	SCATTER_LAND_SOUND_MAP,
	REEL_STOP_SOUNDS,
	BACKGROUND_SIZE,
	LAND_IMPACT_MS,
	SNOWMAN,
	SNOWMAN_GROUND,
	SNOWMAN_FEET,
	SNOWMAN_LOOP_BOUNDS,
	SNOWMAN_NOSE_FALL,
	SNOWMAN_NOSE_JUGGLE,
	FREE_SPIN_COUNTER_ROWS,
	CLIFF_EDGE,
	LOGO_ART,
} from './constants';

// an FS badge: the next of the rising FS sounds (each one this spin a step higher)
const playScatterSound = () => {
	eventEmitter.broadcast({ type: 'soundScatterCounterIncrease' });
	eventEmitter.broadcast({
		type: 'soundOnce',
		name: SCATTER_LAND_SOUND_MAP[scatterLandIndex()],
	});
};

// a symbol landing (also as it tumbles in, TumbleBoard): the FS badge's, W's and M's sounds
const onSymbolLand = ({ rawSymbol }: { rawSymbol: RawSymbol }) => {
	if (rawSymbol.name === 'S') playScatterSound();
	onBigSymbolLand({ rawSymbol });
};

// the board's rows of a reel's result (not the padding rows above and below it)
const isBoardRow = (symbolIndex: number) => symbolIndex >= 1 && symbolIndex <= BOARD_DIMENSIONS.y;

const onBigSymbolLand = ({ rawSymbol }: { rawSymbol: RawSymbol }) => {
	if (rawSymbol.name === 'W') {
		eventEmitter.broadcast({
			type: 'soundOnce',
			name: 'sfx_multiplier_landing',
		});
	}

	// the frozen snowman: the user's Hit Pop (2026-12-04: "add this hit pop when the frozen snowman
	// symbol drops")
	if (rawSymbol.name === 'M') {
		eventEmitter.broadcast({
			type: 'soundOnce',
			name: 'sfx_snowman_land',
		});
	}
};

const board = _.range(BOARD_DIMENSIONS.x).map((reelIndex) => {
	const reel = createReelForSpinning({
		reelIndex,
		symbolHeight: SYMBOL_SIZE,
		initialSymbols: INITIAL_BOARD[reelIndex],
		initialSymbolState: INITIAL_SYMBOL_STATE,
		onReelStopping: () => {
			// each reel's symbols land with its own pop (scripts/generate-sounds.mjs)
			eventEmitter.broadcast({
				type: 'soundOnce',
				name: REEL_STOP_SOUNDS[reelIndex],
				forcePlay: !stateBet.isTurbo,
			});
		},
		// An FS badge's sound plays the moment it comes into view on the reel (the user, 2026-12-04:
		// "when a fs symbol drop the sound is delayd trigger the sound soon as it comes", then "play the
		// fs symbol sound right when u see it": an anticipated reel creeps its last symbols in, long
		// before they land); W's and M's the moment their land starts, with what is seen (the reels
		// call onSymbolLand only once they have bounced back, ~0.35 s later). Only the board's rows.
		onSymbolLand: () => {},
		onSymbolInView: ({ rawSymbol, symbolIndex }) => {
			if (rawSymbol.name === 'S' && isBoardRow(symbolIndex)) playScatterSound();
		},
		onSymbolLandStart: ({ rawSymbol, symbolIndex }) => {
			if (isBoardRow(symbolIndex)) onBigSymbolLand({ rawSymbol });
		},
		// a reel's symbols go to 'land' this long before it stops, so the letters' and premiums' lands
		// (Symbol) hit the ground as it does; the other symbols' land is their rest look
		landLead: () => LAND_IMPACT_MS / stateBetDerived.timeScale(),
	});

	reel.reelState.spinOptions = () =>
		reel.reelState.spinType === 'fast' ? SPIN_OPTIONS_FAST : SPIN_OPTIONS_DEFAULT;

	return reel;
});

export type Reel = (typeof board)[number];
export type ReelSymbol = Reel['reelState']['symbols'][number];

export type MultiplierSymbol = {
	initX: number;
	initY: number;
	symbolX: Tween<number>;
	symbolY: Tween<number>;
	rawSymbol: RawSymbol;
	symbolState: SymbolState;
	oncomplete: () => void;
};

// A symbol of the tumble (TumbleBoard: the board as it tumbles, drawn instead of the reels meanwhile):
// its y on the board, and `gone` once it has won and played its hit (its cell is empty till the tumble)
export type TumbleSymbol = {
	symbolY: Tween<number>;
	rawSymbol: RawSymbol;
	symbolState: SymbolState;
	gone: boolean;
	oncomplete: () => void;
};

export const stateGame = $state({
	board,
	gameType: 'basegame' as GameType,
	multiplierBoard: [] as (MultiplierSymbol | undefined)[][],
	scatterCounter: 0,
	// each reel's symbols falling in from above the board, and its symbols as they were (padding rows
	// included), for the tumble
	tumbleBoardAdding: [] as TumbleSymbol[][],
	tumbleBoardBase: [] as TumbleSymbol[][],
	// the round's win before this spin (its last setTotalWin; 0 in the base game): the win shown while
	// the spin tumbles is that plus the spin's win so far (updateTumbleWin)
	winBeforeSpin: 0,
	// the spin's win has just popped up in the middle as its win times the ice multipliers (multiplyWin), so
	// its setWin shows nothing more unless it's a big win
	winPopped: false,
});

// The board: the user's ice frame (art-source/board-frame.py cuts it into board-panel.webp and
// board-ice.webp, FRAME_PICTURE px each). Its 5 x 5 cells (FRAME_GRID, in the picture's px: from just
// under the two slots in the top ice to the bottom ice, side to side) are the board's.
const FRAME_PICTURE = { width: 1192, height: 1194 };
const FRAME_GRID = { x: 77, y: 178, width: 1038, height: 890 };
// The bottom of the frame's solid ice (its icicles hang below it), in the picture's px
const FRAME_ICE_BOTTOM = 1125;
// The two dark slots in the frame's top ice (the user, 2026-12-03: "at the top of the board theres 2 empty
// places on the left is the tumble win and on the right is the multi"; IceMultipliers): their middles and
// the room inside them, in the picture's px (measured from board-ice.webp)
const FRAME_SLOTS = {
	win: { x: 452, y: 108, width: 250, height: 56 },
	multiplier: { x: 753, y: 106, width: 238, height: 56 },
};
// how far the frame reaches above the board's middle, and below it to the bottom of its solid ice, and
// how wide it is, in board units
const FRAME_SCALE = { x: BOARD_SIZES.width / FRAME_GRID.width, y: BOARD_SIZES.height / FRAME_GRID.height };
const FRAME_REACH = {
	above: (FRAME_GRID.y + FRAME_GRID.height / 2) * FRAME_SCALE.y,
	below: (FRAME_ICE_BOTTOM - FRAME_GRID.y - FRAME_GRID.height / 2) * FRAME_SCALE.y,
	width: FRAME_PICTURE.width * FRAME_SCALE.x,
};

// The top of the UI on phones held upright (LayoutPortraitBar, which keeps below PORTRAIT_UI_HEIGHT of
// the standard layout, drawn against the screen's bottom), as a fraction of the main layout's height
const portraitUiTop = () => {
	const canvas = stateLayoutDerived.canvasSizes();
	const main = stateLayoutDerived.mainLayout();
	const canvasY = canvas.height - PORTRAIT_UI_HEIGHT * stateLayoutDerived.mainLayoutStandard().scale;
	return (main.height / 2 + (canvasY - main.y) / main.scale) / main.height;
};

// Where the board goes: as big as fits its frame in its box (fractions of the main layout): the top of
// its ice no higher than box.top, the bottom of its solid ice on box.bottom (the icicles hang on behind
// the UI) and no wider than box.width, centred side to side (on wide screens moved left, boardShift).
// Everything on it (BoardContainer) is drawn at its
// scale; what is placed by it outside (the frame, the anticipation columns, the free spins counter)
// takes its scale into account.
const frameBox = () => {
	switch (stateLayoutDerived.layoutType()) {
		// the top of the screen to just above the UI bar
		case 'desktop':
		case 'landscape':
			return { top: 0, bottom: 0.86, width: 1 };
		// the tablet's main layout is the whole screen when it's square: clear of the bar at its bottom
		case 'tablet':
			return { top: 0.02, bottom: 0.86, width: 0.96 };
		// a phone held upright: as wide as the screen, just above its UI
		case 'portrait':
			return { top: 0.04, bottom: portraitUiTop() - 0.01, width: 0.99 };
	}
};

// How far left of the middle the board goes (main layout units, at the board's scale). Only on wide
// screens, where the snowman stands right of it (Snowman): just far enough for the frame to clear it,
// even leaning over in its nose_fall (snowmanLayout's reachLeft, SNOWMAN.gapToFrame), and no further
// than leaves the free spins counter its room left
// of the frame (FREE_SPINS_ROOM: its panel, its gap to the frame and a margin; see FreeSpinCounter). So
// on very wide screens it stays in the middle.
const FREE_SPINS_ROOM = SYMBOL_SIZE * (FREE_SPIN_COUNTER_ROWS + 0.35);
const boardShift = (scale: number) => {
	if (stateLayoutDerived.layoutType() !== 'desktop') return 0;
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	// the screen's half width, and the frame's reach either side of the board's middle
	const screenHalf = canvas.width / 2 / main.scale;
	const frameX = FRAME_SCALE.x * scale;
	const frameLeft = (FRAME_GRID.x + FRAME_GRID.width / 2) * frameX;
	const frameRight = FRAME_PICTURE.width * frameX - frameLeft;
	const short = main.width / 2 + frameRight + SNOWMAN.gapToFrame - snowmanLayout().reachLeft;
	const most = screenHalf - frameLeft - FREE_SPINS_ROOM;
	return Math.max(0, Math.min(short, most));
};

const boardLayout = () => {
	const main = stateLayoutDerived.mainLayout();
	const box = frameBox();
	const scale = Math.min(
		((box.bottom - box.top) * main.height) / (FRAME_REACH.above + FRAME_REACH.below),
		(box.width * main.width) / FRAME_REACH.width,
	);
	return {
		x: main.width * 0.5 - boardShift(scale),
		y: box.bottom * main.height - FRAME_REACH.below * scale,
		scale,
		anchor: { x: 0.5, y: 0.5 },
		pivot: { x: BOARD_SIZES.width / 2, y: BOARD_SIZES.height / 2 },
		// (its own size, in board units: on screen times scale)
		...BOARD_SIZES,
	};
};

// the frame's two slots (FRAME_SLOTS), in board units (BoardContainer's)
const frameSlots = () => {
	const slot = ({ x, y, width, height }: (typeof FRAME_SLOTS)['win']) => ({
		x: (x - FRAME_GRID.x) * FRAME_SCALE.x,
		y: (y - FRAME_GRID.y) * FRAME_SCALE.y,
		width: width * FRAME_SCALE.x,
		height: height * FRAME_SCALE.y,
	});
	return { win: slot(FRAME_SLOTS.win), multiplier: slot(FRAME_SLOTS.multiplier) };
};

// the top of the screen, in board units (BoardContainer's y; the ice blocks fall from above it, IceBlocks)
const screenTopOnBoard = () => {
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	const board = boardLayout();
	const mainTop = main.height / 2 - canvas.height / 2 / main.scale;
	return (mainTop - board.y) / board.scale + BOARD_SIZES.height / 2;
};

// where the frame pictures' top left goes and their scale (see BoardFrame)
const boardFrameLayout = () => {
	const board = boardLayout();
	const scale = {
		x: (board.width / FRAME_GRID.width) * board.scale,
		y: (board.height / FRAME_GRID.height) * board.scale,
	};
	// board.x/y is the board's centre; the pictures go so their grid is centred there
	const x = board.x - (FRAME_GRID.x + FRAME_GRID.width / 2) * scale.x;
	const y = board.y - (FRAME_GRID.y + FRAME_GRID.height / 2) * scale.y;
	return {
		x,
		y,
		scale,
		right: x + FRAME_PICTURE.width * scale.x,
		bottom: y + FRAME_PICTURE.height * scale.y,
	};
};

// The logo (Logo: the user's COLD SNAP, LOGO_ART), on wide screens at the top left (the user,
// 2026-12-04: "put it top left"), as Crystal Hollows': in the room left of the board frame (from margin
// inside the screen's left edge to gap left of the frame), top below the screen's top edge, fill of the
// room's width, at most maxWidth; not shown where that would be narrower than minWidth. The free spins
// counter goes below it (FreeSpinCounter).
const LOGO = {
	...LOGO_ART,
	fill: 0.96,
	maxWidth: SYMBOL_SIZE * 3.4,
	minWidth: SYMBOL_SIZE * 1.6,
	gap: SYMBOL_SIZE * 0.08,
	margin: SYMBOL_SIZE * 0.1,
	top: SYMBOL_SIZE * 0.3,
};
const logoLayout = () => {
	const frame = boardFrameLayout();
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	const left = main.width / 2 - canvas.width / 2 / main.scale + LOGO.margin;
	const right = frame.x - LOGO.gap;
	const width = Math.min(LOGO.maxWidth, (right - left) * LOGO.fill);
	const scale = width / LOGO.width;
	const top = main.height / 2 - canvas.height / 2 / main.scale + LOGO.top;
	return {
		// (x: the skeleton's origin, so that what shows of it is centred in the room, at middle)
		x: (left + right) / 2 - LOGO.shiftX * scale,
		middle: (left + right) / 2,
		y: top + LOGO.above * scale,
		bottom: top + (LOGO.above + LOGO.below) * scale,
		width,
		scale,
		shown: stateLayoutDerived.layoutType() === 'desktop' && width >= LOGO.minWidth,
	};
};

// The background picture covering the screen (Background): its scale and its top left, in screen px
// (cropped evenly at the sides or the top and bottom, whichever is too long for the screen)
const backgroundLayout = () => {
	const canvas = stateLayoutDerived.canvasSizes();
	const scale = Math.max(
		canvas.width / BACKGROUND_SIZE.width,
		canvas.height / BACKGROUND_SIZE.height,
	);
	return {
		x: (canvas.width - BACKGROUND_SIZE.width * scale) / 2,
		y: (canvas.height - BACKGROUND_SIZE.height * scale) / 2,
		scale,
	};
};

// The snowman's ground (SNOWMAN_GROUND) at x, in the background picture's px, straight between its points
const snowmanGround = (x: number) => {
	const points = SNOWMAN_GROUND;
	if (x <= points[0][0]) return points[0][1];
	for (let i = 1; i < points.length; i++) {
		const [x0, y0] = points[i - 1];
		const [x1, y1] = points[i];
		if (x <= x1) return y0 + ((y1 - y0) * (x - x0)) / (x1 - x0);
	}
	return points[points.length - 1][1];
};

// Where the snowman stands (Snowman), in main layout units, whatever the board does: its origin (x, y:
// between its boots, on the ground), its scale, its loop box's left and right and how far left it leans
// in its nose_fall (reachLeft). SNOWMAN.width wide, its
// soles' middle on its ground in the background picture at SNOWMAN.spotX; moved left where that would
// take its arms off the screen (in its idle or as it juggles), and drawn smaller where that would take
// its left boot (or its fallen carrot) off the cliff.
const snowmanLayout = () => {
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	const background = backgroundLayout();
	// the background picture's px <-> the main layout's units (as the board)
	const toMainX = (pictureX: number) =>
		main.width / 2 + (background.x + pictureX * background.scale - canvas.width / 2) / main.scale;
	const toMainY = (pictureY: number) =>
		main.height / 2 + (background.y + pictureY * background.scale - canvas.height / 2) / main.scale;
	const toPictureX = (x: number) =>
		(canvas.width / 2 + (x - main.width / 2) * main.scale - background.x) / background.scale;
	const LOOP = SNOWMAN_LOOP_BOUNDS;
	const loopRight = LOOP.x + LOOP.width;
	const reachRight = Math.max(loopRight, SNOWMAN_NOSE_JUGGLE.right);
	const right = main.width / 2 + canvas.width / 2 / main.scale - SNOWMAN.screenMargin;
	let scale = SNOWMAN.width / LOOP.width;
	const x = Math.min(toMainX(SNOWMAN.spotX), right - reachRight * scale);
	const edge = toMainX(CLIFF_EDGE);
	const place = (x: number, scale: number) => ({
		x,
		y: toMainY(snowmanGround(toPictureX(x))) - SNOWMAN_FEET.sole * scale,
		scale,
		left: x + LOOP.x * scale,
		right: x + loopRight * scale,
		reachLeft: x + SNOWMAN_NOSE_FALL.left * scale,
	});
	// (its left boot, and its carrot when it falls off, on the snow)
	const onCliff = Math.min(SNOWMAN_FEET.left, SNOWMAN_NOSE_FALL.carrot);
	if (x + onCliff * scale >= edge) return place(x, scale);
	scale = Math.min(scale, (right - edge) / (reachRight - onCliff));
	return place(edge - onCliff * scale, scale);
};

const boardRaw = () =>
	board.map((reel) => reel.reelState.symbols.map((reelSymbol) => reelSymbol.rawSymbol));

// each reel as it tumbles: the symbols falling in above what's left of it
const tumbleBoardCombined = () =>
	stateGame.tumbleBoardBase.map((tumbleReelBase, reelIndex) => [
		...(stateGame.tumbleBoardAdding[reelIndex] ?? []),
		...tumbleReelBase,
	]);

const scatterLandIndex = () => {
	if (stateGame.scatterCounter > 5) return 5;
	if (stateGame.scatterCounter < 1) return 1;
	return stateGame.scatterCounter as 1 | 2 | 3 | 4 | 5;
};

const { enhanceBoard } = createEnhanceBoard();
const enhancedBoard = enhanceBoard({ board: stateGame.board });

export const { getWinLevelDataByWinLevelAlias } = createGetWinLevelDataByWinLevelAlias({
	winLevelMap,
});

export const stateGameDerived = {
	onSymbolLand,
	boardLayout,
	boardFrameLayout,
	logoLayout,
	frameSlots,
	screenTopOnBoard,
	backgroundLayout,
	snowmanLayout,
	boardRaw,
	tumbleBoardCombined,
	scatterLandIndex,
	enhancedBoard,
	getWinLevelDataByWinLevelAlias,
};
