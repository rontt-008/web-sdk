import _ from 'lodash';
import type { Tween } from 'svelte/motion';

import { stateBet, stateBetDerived } from 'state-shared';
import { PORTRAIT_UI_HEIGHT } from 'components-ui-pixi';
import { createEnhanceBoard, createReelForCascading } from 'utils-slots';
import { createGetWinLevelDataByWinLevelAlias } from 'utils-shared/winLevel';

import type { GameType, RawSymbol, SymbolState } from './types';
import { stateLayoutDerived } from './stateLayout';
import { winLevelMap } from './winLevelMap';
import { eventEmitter } from './eventEmitter';
import { impactOnCell } from './impact';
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
	FREE_SPIN_COUNTER_PICTURE,
	CLIFF_EDGE,
	LOGO_ART,
	BIRD,
	BIRD_BOUNDS,
	BIRD_GROUND,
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
// a symbol landing (its cell, if known: its reel, and its row counted from the top padding row)
type SymbolLand = { rawSymbol: RawSymbol; reel?: number; row?: number };

const onSymbolLand = ({ rawSymbol, reel, row }: SymbolLand) => {
	if (rawSymbol.name === 'S') playScatterSound();
	onBigSymbolLand({ rawSymbol, reel, row });
};

// the board's rows of a reel's result (not the padding rows above and below it)
const isBoardRow = (symbolIndex: number) => symbolIndex >= 1 && symbolIndex <= BOARD_DIMENSIONS.y;

const onBigSymbolLand = ({ rawSymbol, reel, row }: SymbolLand) => {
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
		// it hits the ground hard: the board jolts and frost pulses out from it (impact; the user,
		// 2026-12-10: "A small board shake or frost pulse when the frozen snowman lands"), as it gets
		// there (its land starts LAND_IMPACT_MS before)
		if (reel !== undefined && row !== undefined) {
			setTimeout(
				() => impactOnCell('snowman', reel, row),
				LAND_IMPACT_MS / stateBetDerived.timeScale(),
			);
		}
	}
};

// The reels drop instead of spinning (the user, 2026-12-04: "remove the between spin animation and just
// have a new set of symbols drop", as Crystal Hollows' do): a spin's old set falls out of the board, reel
// after reel, and the new set falls in from above (SPIN_OPTIONS; the reels' symbols are the same objects
// for each new set, only their rawSymbol changes).
const board = _.range(BOARD_DIMENSIONS.x).map((reelIndex) => {
	const reel = createReelForCascading({
		reelIndex,
		symbolHeight: SYMBOL_SIZE,
		initialSymbols: INITIAL_BOARD[reelIndex],
		initialSymbolState: INITIAL_SYMBOL_STATE,
		onReelStopping: () => {
			// each reel's set lands with its own pop as its first symbol (the bottom one) gets there
			// (scripts/generate-sounds.mjs)
			eventEmitter.broadcast({
				type: 'soundOnce',
				name: REEL_STOP_SOUNDS[reelIndex],
				forcePlay: !stateBet.isTurbo,
			});
		},
		// An FS badge's sound plays the moment it comes into view falling in (the user, 2026-12-04:
		// "when a fs symbol drop the sound is delayd trigger the sound soon as it comes", then "play the
		// fs symbol sound right when u see it"); W's and M's the moment their land starts, with what is
		// seen. Only the board's rows.
		onSymbolLand: () => {},
		onSymbolInView: ({ rawSymbol, symbolIndex }) => {
			if (rawSymbol.name === 'S' && isBoardRow(symbolIndex)) playScatterSound();
		},
		onSymbolLandStart: ({ rawSymbol, symbolIndex }) => {
			if (isBoardRow(symbolIndex)) onBigSymbolLand({ rawSymbol, reel: reelIndex, row: symbolIndex });
		},
		// a symbol goes to 'land' this long before it gets to its place, so the letters' and premiums'
		// lands (Symbol) hit the ground as it does; the other symbols' land is their rest look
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
	// how many wins in a row this spin has had (its tumbles' chain; 0 at its start): the winners' pop is a
	// step higher each (sfx_symbols_vanish_k)
	tumbleStep: 0,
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

// The panel's open blue reaches above the cells' top (and below their bottom) under the frame's jagged
// ice: its top edge is at y 110 at its highest (the sides; ~150-175 under the two slots) and its bottom
// at 1096 at its lowest, in the picture's px (board-panel.webp, which runs a few px under the ice;
// measured 2026-12-06). The symbols are clipped there (BoardMask), under the ice, not at the cells' top:
// clipped at the cells' top, they came in a band of empty panel below the ice (feedback, 2026-12-06:
// "symbols dont actually come in from the top of the slot frame, they come in below it"). The ice is
// solid all the way above the panel (the slots too), so it hides them up to there. In board units.
export const PANEL_REACH = {
	above: (FRAME_GRID.y - 110) * FRAME_SCALE.y,
	below: (1096 - FRAME_GRID.y - FRAME_GRID.height) * FRAME_SCALE.y,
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

// The board frame picture's top left on the screen, in screen px: the clock and game name at the
// screen's top left (UiGameName, Game) keep clear of it
const frameOnScreen = () => {
	const frame = boardFrameLayout();
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	return {
		left: canvas.width / 2 + (frame.x - main.width / 2) * main.scale,
		top: canvas.height / 2 + (frame.y - main.height / 2) * main.scale,
	};
};

// The logo (Logo: the user's SNOW BLIND, LOGO_ART), on wide screens at the top left (the user,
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

// The free spins counter in the bonus (FreeSpinCounter): the user's ice panel, FREE_SPIN_COUNTER_ROWS
// symbols wide, left of the board's frame, level with its top (on wide screens under the logo at the top
// left instead, centred under it, underLogo below its bottom). The board leaves it room on wide screens
// (FREE_SPINS_ROOM); where the screen is too narrow for it, it is drawn smaller, its right end kept gap
// from the frame and its left end margin in from the screen's. Its top left, its scale and its
// bottom, in main layout units (the bird stands below it, birdLayout).
const FREE_SPIN_COUNTER = {
	width: SYMBOL_SIZE * FREE_SPIN_COUNTER_ROWS,
	height: (SYMBOL_SIZE * FREE_SPIN_COUNTER_ROWS) / FREE_SPIN_COUNTER_PICTURE.aspect,
	gap: SYMBOL_SIZE * 0.2,
	margin: SYMBOL_SIZE * 0.12,
	underLogo: SYMBOL_SIZE * 0.2,
};
const freeSpinCounterLayout = () => {
	const board = boardLayout();
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	const logo = logoLayout();
	const right = boardFrameLayout().x - FREE_SPIN_COUNTER.gap;
	const screenLeft = main.width / 2 - canvas.width / 2 / main.scale + FREE_SPIN_COUNTER.margin;
	const scale = Math.max(0, Math.min(1, (right - screenLeft) / FREE_SPIN_COUNTER.width));
	const place = (x: number, y: number) => ({
		x,
		y,
		scale,
		bottom: y + FREE_SPIN_COUNTER.height * scale,
	});
	if (logo.shown) {
		return place(
			logo.middle - (FREE_SPIN_COUNTER.width * scale) / 2,
			logo.bottom + FREE_SPIN_COUNTER.underLogo,
		);
	}
	return place(right - FREE_SPIN_COUNTER.width * scale, board.y - board.height * 0.5 * board.scale);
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

// The background picture's px <-> the main layout's units (as the board), where the picture covers the
// screen (backgroundLayout)
const pictureToMain = () => {
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	const background = backgroundLayout();
	return {
		x: (pictureX: number) =>
			main.width / 2 + (background.x + pictureX * background.scale - canvas.width / 2) / main.scale,
		y: (pictureY: number) =>
			main.height / 2 +
			(background.y + pictureY * background.scale - canvas.height / 2) / main.scale,
		toPictureX: (x: number) =>
			(canvas.width / 2 + (x - main.width / 2) * main.scale - background.x) / background.scale,
		// main layout units per picture px
		scale: background.scale / main.scale,
	};
};

// A ground line in the background picture (SNOWMAN_GROUND, BIRD_GROUND) at x, in its px, straight between
// its points
const groundAt = (points: readonly (readonly [number, number])[], x: number) => {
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
// take its arms off the screen (in its idle, as it juggles or in its nose fall), and
// drawn smaller where that would take its left boot (or its fallen carrot) off the cliff.
const snowmanLayout = () => {
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	const picture = pictureToMain();
	const LOOP = SNOWMAN_LOOP_BOUNDS;
	const loopRight = LOOP.x + LOOP.width;
	const reachRight = Math.max(loopRight, SNOWMAN_NOSE_JUGGLE.right, SNOWMAN_NOSE_FALL.right);
	const right = main.width / 2 + canvas.width / 2 / main.scale - SNOWMAN.screenMargin;
	let scale = SNOWMAN.width / SNOWMAN.units;
	const x = Math.min(picture.x(SNOWMAN.spotX), right - reachRight * scale);
	const edge = picture.x(CLIFF_EDGE);
	const place = (x: number, scale: number) => ({
		x,
		y: picture.y(groundAt(SNOWMAN_GROUND, picture.toPictureX(x))) - SNOWMAN_FEET.sole * scale,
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

// Where the bird stands in the bonus (Bird), in main layout units: its origin (x, y: on the ground between
// its feet), its scale (BIRD.height in the background picture, so it fills the user's circle whatever
// the screen), and where its flight in starts (from: off the screen's left edge, higher up by
// BIRD.flight.rise of the way, in its skeleton's units from where it hovers before it lands). At
// BIRD.spotX on its ground in the picture; moved right along it where the screen cuts that off (its
// tail kept on the screen). Clear of the free spins counter above it (on very wide screens the counter,
// under the logo, comes lower, and hid the bird's head): under it, where it is (its feet stay on the
// user's red line), drawn smaller till its crown is clear of it; only where that would make it smaller
// than BIRD.smallest, beside it instead (moved left along the ground till its beak is clear of it, and
// drawn smaller where the screen's edge stops that). Not shown where it is still smaller than that, nor
// where its beak would go behind the board frame.
const birdLayout = () => {
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	const picture = pictureToMain();
	const counter = freeSpinCounterLayout();
	const { stand } = BIRD_BOUNDS;
	const size = (BIRD.height * picture.scale) / -stand.top;
	const screenLeft = main.width / 2 - canvas.width / 2 / main.scale;
	const ground = (x: number) => picture.y(groundAt(BIRD_GROUND, picture.toPictureX(x)));
	const leftmost = screenLeft + BIRD.screenMargin - stand.left * size;
	const clear = { left: counter.x - BIRD.gapToCounter, top: counter.bottom + BIRD.gapToCounter };
	let scale = size;
	let x = Math.max(picture.x(BIRD.spotX), leftmost);
	if (ground(x) + stand.top * scale < clear.top && x + stand.right * scale > clear.left) {
		scale = Math.min(size, (ground(x) - clear.top) / -stand.top);
		if (scale < size * BIRD.smallest) {
			scale = Math.min(
				size,
				(clear.left - screenLeft - BIRD.screenMargin) / (stand.right - stand.left),
			);
			x = clear.left - stand.right * scale;
		}
	}
	const fromX = (screenLeft - x) / scale - BIRD_BOUNDS.fly.right;
	return {
		x,
		y: ground(x),
		scale,
		from: { x: fromX, y: fromX * BIRD.flight.rise },
		shown:
			scale >= size * BIRD.smallest &&
			x + stand.right * scale <= boardFrameLayout().x - BIRD.gapToFrame,
	};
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
	freeSpinCounterLayout,
	frameOnScreen,
	frameSlots,
	screenTopOnBoard,
	backgroundLayout,
	snowmanLayout,
	birdLayout,
	boardRaw,
	tumbleBoardCombined,
	scatterLandIndex,
	enhancedBoard,
	getWinLevelDataByWinLevelAlias,
};
