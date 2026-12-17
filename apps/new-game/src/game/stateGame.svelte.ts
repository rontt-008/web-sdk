import _ from 'lodash';
import type { Tween } from 'svelte/motion';

import { stateBet } from 'state-shared';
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
} from './constants';
import { RIG } from './autumnForestRig';

const onSymbolLand = ({ rawSymbol }: { rawSymbol: RawSymbol }) => {
	if (rawSymbol.name === 'S') {
		eventEmitter.broadcast({ type: 'soundScatterCounterIncrease' });
		eventEmitter.broadcast({
			type: 'soundOnce',
			name: SCATTER_LAND_SOUND_MAP[scatterLandIndex()],
		});
	}

	if (rawSymbol.name === 'W') {
		eventEmitter.broadcast({
			type: 'soundOnce',
			name: 'sfx_multiplier_landing',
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
			eventEmitter.broadcast({
				type: 'soundOnce',
				name: 'sfx_reel_stop_1',
				forcePlay: !stateBet.isTurbo,
			});
		},
		onSymbolLand,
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

// a symbol of the board as it tumbles (TumbleBoard): where it is, and whether it won and has gone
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
	// the tumble: each reel's new symbols (top first) over the board as it was
	tumbleBoardAdding: [] as TumbleSymbol[][],
	tumbleBoardBase: [] as TumbleSymbol[][],
	// the round's win before this spin (the UI's win adds the spin's hits to it as they come)
	winBeforeSpin: 0,
	// the multiplier in the frame's sign (GlobalMultiplier): x1 at every base game spin, doubled by each
	// hit; free spins start it at x1 and keep it
	globalMultiplier: 1,
});

// The background picture (the user's autumn forest, AutumnForest) covering the screen, in its px: cropped evenly
// at the sides or the top and bottom, whichever is too long for the screen
const backgroundLayout = () => {
	const canvas = stateLayoutDerived.canvasSizes();
	const { width, height } = RIG.picture;
	const scale = Math.max(canvas.width / width, canvas.height / height);
	return {
		x: (canvas.width - width * scale) / 2,
		y: (canvas.height - height * scale) / 2,
		scale,
	};
};

// The board's frame: the user's pink stone frame (2026-12-16: "replace board with this and make board and
// symbols bigger"; art-source/board-frame.py: board-panel.webp behind the symbols, board-wood.webp over
// them, FRAME_PICTURE px each). Its 5 x 3 cells (FRAME_GRID, in the picture's px: as big as fit its panel,
// 232 px a cell) are the board's; the sign's dark slot in its top (FRAME_SLOT: its middle and size) shows
// the free spins count (FreeSpinCounter).
const FRAME_PICTURE = { width: 1429, height: 1005 };
const FRAME_GRID = { x: 136, y: 202, width: 1160, height: 696 };
const FRAME_SLOT = { x: 709, y: 111.5, width: 396, height: 75 };
// board units (BoardContainer's: SYMBOL_SIZE a cell) per picture px
const FRAME_SCALE = BOARD_SIZES.width / FRAME_GRID.width;

// Where the frame goes, in main layout units: as big as fits in its box, in the middle of it. On wide
// screens left of the middle with the mascot right of it, from the top of the screen to just above the
// UI bar (the user's box of 2026-12-16, drawn on a screenshot, then taller: "make board and symbols
// bigger"; its bar's buy key and spin key stand a little higher, at ~662); on a tablet clear of the UI bar
// at its bottom; on a phone held sideways clear of the game's name (top left), the spin keys (right) and
// the UI bar (bottom); held upright as wide as the screen, in its middle.
const frameBox = () => {
	switch (stateLayoutDerived.layoutType()) {
		case 'desktop':
			return { x: 70, y: 6, width: 982, height: 650 };
		case 'tablet':
			return { x: 10, y: 40, width: 980, height: 820 };
		case 'landscape':
			return { x: 175, y: 50, width: 1245, height: 700 };
		case 'portrait':
			return { x: 8, y: 411, width: 784, height: 600 };
	}
};

// The board (BoardContainer: everything on it is drawn at its scale): its cells' middle, in main units
const boardLayout = () => {
	const box = frameBox();
	const fit = Math.min(box.width / FRAME_PICTURE.width, box.height / FRAME_PICTURE.height);
	const left = box.x + (box.width - FRAME_PICTURE.width * fit) / 2;
	const top = box.y + (box.height - FRAME_PICTURE.height * fit) / 2;
	return {
		x: left + (FRAME_GRID.x + FRAME_GRID.width / 2) * fit,
		y: top + (FRAME_GRID.y + FRAME_GRID.height / 2) * fit,
		scale: fit / FRAME_SCALE,
		anchor: { x: 0.5, y: 0.5 },
		pivot: { x: BOARD_SIZES.width / 2, y: BOARD_SIZES.height / 2 },
		...BOARD_SIZES,
	};
};

// The frame's pictures (BoardFrame): their top left corner, size and scale, in main units
const boardFrameLayout = () => {
	const board = boardLayout();
	const scale = FRAME_SCALE * board.scale;
	return {
		x: board.x - (FRAME_GRID.x + FRAME_GRID.width / 2) * scale,
		y: board.y - (FRAME_GRID.y + FRAME_GRID.height / 2) * scale,
		width: FRAME_PICTURE.width * scale,
		height: FRAME_PICTURE.height * scale,
		scale,
	};
};

// The sign's slot in the frame's top (FreeSpinCounter): its middle and size, in main units
const frameSlotLayout = () => {
	const frame = boardFrameLayout();
	return {
		x: frame.x + FRAME_SLOT.x * frame.scale,
		y: frame.y + FRAME_SLOT.y * frame.scale,
		width: FRAME_SLOT.width * frame.scale,
		height: FRAME_SLOT.height * frame.scale,
	};
};

// The free spins counter's own stone panel (FreeSpinCounter; art-source/fs-panel.py: the frame's sign
// made taller), in main units: its middle, its scale and its slot's middle from there. On desktop above
// the mascot, in the middle of the room right of the frame; on wide phones (landscape) left of the frame;
// FS_PANEL_WIDTH wide, or less to fit the room. (Not drawn on the other layouts: the UI bar counts.)
const FS_PANEL = { width: 521, height: 274 };
const FS_PANEL_SLOT = { x: 261, y: 150, width: 398, height: 158 };
const FS_PANEL_WIDTH = 300;

const fsPanelLayout = () => {
	const frame = boardFrameLayout();
	const main = stateLayoutDerived.mainLayout();
	const landscape = stateLayoutDerived.layoutType() === 'landscape';
	const room = landscape ? frame.x : main.width - (frame.x + frame.width);
	const width = Math.min(FS_PANEL_WIDTH, room * 0.85);
	const scale = width / FS_PANEL.width;
	return {
		x: landscape ? room / 2 : frame.x + frame.width + room / 2,
		y: landscape ? 230 : 150,
		scale,
		slot: {
			x: (FS_PANEL_SLOT.x - FS_PANEL.width / 2) * scale,
			y: (FS_PANEL_SLOT.y - FS_PANEL.height / 2) * scale,
			width: FS_PANEL_SLOT.width * scale,
			height: FS_PANEL_SLOT.height * scale,
		},
	};
};

const tumbleBoardCombined = () =>
	stateGame.tumbleBoardBase.map((tumbleReelBase, reelIndex) => [
		...(stateGame.tumbleBoardAdding[reelIndex] ?? []),
		...tumbleReelBase,
	]);

const boardRaw = () =>
	board.map((reel) => reel.reelState.symbols.map((reelSymbol) => reelSymbol.rawSymbol));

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
	backgroundLayout,
	boardLayout,
	boardFrameLayout,
	frameSlotLayout,
	fsPanelLayout,
	tumbleBoardCombined,
	boardRaw,
	scatterLandIndex,
	enhancedBoard,
	getWinLevelDataByWinLevelAlias,
};
