import _ from 'lodash';

import { stateBet } from 'state-shared';
import {
	getDesktopKeysBounds,
	getLandscapeBarBounds,
	getPortraitKeys,
	usePortraitKeys,
} from 'components-ui-pixi';
import { createEnhanceBoard, createReelForCascading } from 'utils-slots';
import { createGetWinLevelDataByWinLevelAlias } from 'utils-shared/winLevel';

import type { GameType, Position, RawSymbol } from './types';
import { stateLayoutDerived } from './stateLayout';
import { winLevelMap } from './winLevelMap';
import { eventEmitter } from './eventEmitter';
import {
	SYMBOL_SIZE,
	BOARD_SIZES,
	BOARD_FRAME,
	BOARD_HIDDEN,
	COUNTER_TAB,
	FLIES,
	FROG,
	FS_SIGN,
	LOGO_ART,
	INITIAL_BOARD,
	BOARD_DIMENSIONS,
	SPIN_OPTIONS_BONUS,
	SPIN_OPTIONS_DEFAULT,
	SPIN_OPTIONS_FAST,
	dropAfter,
	slowDrop,
	INITIAL_SYMBOL_STATE,
	SCATTER_LAND_SOUND_MAP,
	REEL_STOP_SOUNDS,
	LAND_IMPACT_MS,
} from './constants';
import { uiTheme } from './uiTheme';
import { PAD, PICTURE } from './swamp';
import { dropPace, spinPace, startAnticipation } from './hurry.svelte';

// the board's rows of a reel (not the padding rows above and below it), counted from the top padding row
export const isBoardRow = (symbolIndex: number) =>
	symbolIndex >= 1 && symbolIndex <= BOARD_DIMENSIONS.y;

// a reel with anticipation this spin (it drops slowly, one symbol after another: slowDrop)
const isSlowReel = (reelIndex: number): boolean =>
	board[reelIndex]?.reelState.spinType === 'anticipated';

// how a reel drops this spin
const dropOptions = (reelIndex: number) => {
	const spinType = board[reelIndex].reelState.spinType;
	if (spinType === 'fast') return SPIN_OPTIONS_FAST;
	const options = stateGame.gameType === 'freegame' ? SPIN_OPTIONS_BONUS : SPIN_OPTIONS_DEFAULT;
	return spinType === 'anticipated' ? slowDrop(options) : options;
};

// When each symbol last started to land (performance.now()), by reel and row (the padding rows' too): one that comes into
// view after that joins its land where it is by then (SymbolSpine)
export const landStarts: number[][] = INITIAL_BOARD.map(() => []);

// The reels drop instead of spinning (SPIN_OPTIONS): a spin's old set falls out of the board, reel after reel, and the
// new set falls in from above. (A reel's symbols are the same objects for each new set, only their rawSymbol changes.)
// The sounds are Mushroom Maniacs', at its moments.
const board = _.range(BOARD_DIMENSIONS.x).map((reelIndex) => {
	const reelLands = () =>
		eventEmitter.broadcast({
			type: 'soundOnce',
			name: REEL_STOP_SOUNDS[reelIndex],
			forcePlay: !stateBet.isTurbo,
		});

	const reel = createReelForCascading({
		reelIndex,
		symbolHeight: SYMBOL_SIZE,
		initialSymbols: INITIAL_BOARD[reelIndex],
		initialSymbolState: INITIAL_SYMBOL_STATE,
		// (as its first symbol, the bottom one, gets there)
		onReelStopping: () => {
			reelLands();
			if (isSlowReel(reelIndex + 1)) startAnticipation();
		},
		// (a reel with anticipation drops its symbols one by one: each of the others lands with its sound too)
		onSymbolLand: ({ symbolIndex }) => {
			if (isSlowReel(reelIndex) && symbolIndex >= 1 && symbolIndex < BOARD_DIMENSIONS.y)
				reelLands();
		},
		// a symbol starts its land already falling, and hits the board as it gets to its place
		landLead: () => LAND_IMPACT_MS / spinPace(),
		// (faster once the player hurries the spin, the symbols already falling too)
		dropPace: () => dropPace(_.range(reelIndex + 1).some(isSlowReel)),
		// the scatter's sound with what is seen, a step higher for each one this spin (no other symbol has a landing
		// sound of its own)
		onSymbolLandStart: ({ rawSymbol, symbolIndex }) => {
			landStarts[reelIndex][symbolIndex] = performance.now();
			if (rawSymbol.name !== 'S' || !isBoardRow(symbolIndex)) return;
			eventEmitter.broadcast({ type: 'soundScatterCounterIncrease' });
			eventEmitter.broadcast({
				type: 'soundOnce',
				name: SCATTER_LAND_SOUND_MAP[scatterLandIndex()],
			});
		},
	});

	reel.reelState.spinOptions = () => {
		const options = dropOptions(reelIndex);
		const waits = reelIndex > 0 && (isSlowReel(reelIndex) || isSlowReel(reelIndex - 1));
		if (!waits) return options;
		return dropAfter(options, {
			previous: dropOptions(reelIndex - 1),
			atOnce: board[reelIndex - 1].reelState.spinType === 'fast',
		});
	};

	return reel;
});

export type Reel = (typeof board)[number];
export type ReelSymbol = Reel['reelState']['symbols'][number];

export const stateGame = $state({
	board,
	gameType: 'basegame' as GameType,
	scatterCounter: 0,
});

// The board's frame (BoardFrame: the solid part of its picture, BOARD_FRAME), in board units (SYMBOL_SIZE a
// cell): its size, and where the middle of the cells is in it
const FRAME_SCALE = SYMBOL_SIZE / BOARD_FRAME.grid.cell;
const FRAME = {
	width: BOARD_FRAME.box.width * FRAME_SCALE,
	height: BOARD_FRAME.box.height * FRAME_SCALE,
	x: (BOARD_FRAME.grid.x - BOARD_FRAME.box.x) * FRAME_SCALE + BOARD_SIZES.width / 2,
	y: (BOARD_FRAME.grid.y - BOARD_FRAME.box.y) * FRAME_SCALE + BOARD_SIZES.height / 2,
};

// Phones (and the tablet layout's screens taller than wide) have the UI's keys at the screen's size
// (components-ui-pixi: getPortraitKeys upright, getLandscapeBarBounds sideways), the others the control bar
// (getDesktopKeysBounds). The board is fitted in screen px into the room they leave. PHONE: px kept clear between
// the board and the spin keys' column (gap); sideways the board reaches up to the top, so it keeps clockRoom px from
// the screen's left edge where it can (the clock shows where it leaves it room: Game).
const PHONE = { gap: 6, clockRoom: 56 };

// The clock at the screen's top left (Game: UiGameName): CLOCK.phone px on phones (up to CLOCK.phoneSide px
// on their short side), the SDK's 24 px elsewhere; clockHeight: the room it takes from the screen's top
const CLOCK = { phone: 14, normal: 24, phoneSide: 600, height: 1.75 };
const clockSize = () => {
	const canvas = stateLayoutDerived.canvasSizes();
	const phone =
		stateLayoutDerived.layoutType() !== 'desktop' &&
		Math.min(canvas.width, canvas.height) <= CLOCK.phoneSide;
	return phone ? CLOCK.phone : CLOCK.normal;
};
const clockHeight = () => clockSize() * CLOCK.height;

// what the phone layouts leave for the game, in screen px: phoneKind says which
const phoneKind = () => {
	const layoutType = stateLayoutDerived.layoutType();
	if (usePortraitKeys(layoutType, stateLayoutDerived.canvasSizes())) return 'upright' as const;
	if (layoutType === 'landscape') return 'sideways' as const;
	return undefined;
};

// The room the board has, in screen px, up to what it stops at on each side. Where that is the screen's edge or the
// keys (hidden), some of the frame's wood may go out of sight there (BOARD_HIDDEN): past the edge, behind the keys.
type Room = {
	left: number;
	right: number;
	top: number;
	bottom: number;
	hidden: { left?: boolean; right?: boolean; top?: boolean; bottom?: boolean };
};

// Upright: from under the clock to the keys, the screen's whole width
const uprightRoom = (): Room => {
	const canvas = stateLayoutDerived.canvasSizes();
	return {
		left: 0,
		right: canvas.width,
		top: clockHeight() + 4,
		bottom: getPortraitKeys(canvas).top,
		hidden: { left: true, right: true, bottom: true },
	};
};

// (the bars are drawn in the standard layout, against the screen's bottom, in its middle across: MainContainer
// standard alignVertical bottom)
const standardToScreen = () => {
	const canvas = stateLayoutDerived.canvasSizes();
	const standard = stateLayoutDerived.mainLayoutStandard();
	return {
		x: (units: number) => canvas.width / 2 + (units - standard.width / 2) * standard.scale,
		y: (units: number) => canvas.height - (standard.height - units) * standard.scale,
	};
};

// Sideways: from the screen's top to the slab along the bottom, left of the spin keys' column
const sidewaysRoom = (): Room => {
	const bar = getLandscapeBarBounds({
		theme: uiTheme,
		standard: stateLayoutDerived.mainLayoutStandard(),
		canvas: stateLayoutDerived.canvasSizes(),
	});
	const { x, y } = standardToScreen();
	return {
		left: PHONE.clockRoom,
		right: x(bar.columnLeft) - PHONE.gap,
		top: 0,
		bottom: y(bar.top),
		hidden: { top: true, bottom: true },
	};
};

// Wide screens and tablets: from the screen's top to the control bar; on wide ones up to the big lily pad, which
// stays in sight with the frog on it (the user, 2026-12-22: "the lily pad needs to be more seen")
const wideRoom = (): Room => {
	const canvas = stateLayoutDerived.canvasSizes();
	const layoutType = stateLayoutDerived.layoutType();
	const bar = getDesktopKeysBounds({
		theme: uiTheme,
		layoutType,
		standard: stateLayoutDerived.mainLayoutStandard(),
	});
	const besidePad = layoutType === 'desktop';
	return {
		left: 0,
		right: besidePad ? padLeft() - LILY.gap : canvas.width,
		top: 0,
		bottom: standardToScreen().y(bar.top),
		hidden: { left: true, right: !besidePad, top: true, bottom: true },
	};
};

const room = () => {
	const kind = phoneKind();
	if (kind === 'upright') return uprightRoom();
	if (kind === 'sideways') return sidewaysRoom();
	return wideRoom();
};

// The background picture (the user's swamp, Swamp) covering the screen, in its px: cropped evenly at the sides or
// the top and bottom, whichever is too long for the screen; on wide screens less at the right where that would cut
// into the big lily pad (PAD), LILY.edge px (the picture's) kept past it
const LILY = { edge: 24, gap: 8 };
const backgroundLayout = () => {
	const canvas = stateLayoutDerived.canvasSizes();
	const { width, height } = PICTURE;
	const scale = Math.max(canvas.width / width, canvas.height / height);
	const even = (canvas.width - width * scale) / 2;
	const padShown = canvas.width - (PAD.x + PAD.width + LILY.edge) * scale;
	return {
		x:
			stateLayoutDerived.layoutType() === 'desktop'
				? Math.max(canvas.width - width * scale, Math.min(even, padShown))
				: even,
		y: (canvas.height - height * scale) / 2,
		scale,
	};
};

// The frog on the big lily pad (Frog), in screen px: he moves and scales with the background picture
const frogLayout = () => {
	const background = backgroundLayout();
	return {
		x: background.x + (PAD.x + PAD.width / 2 + FROG.x) * background.scale,
		y: background.y + (PAD.y + PAD.height / 2 + FROG.y) * background.scale,
		scale: FROG.scale * background.scale,
	};
};

// Where he comes in to take a symbol off the board (FrogSteal) on the screens that don't have him on the lily pad, in screen
// px: his place, as frogLayout's, facing right there (`mirrored`) or left, and how far to the side of it he is out of sight
// (`away`). From the screen's side, in front of the board's frame: on sideways phones left of the board, on the bar, as big as
// fits under the logo; elsewhere over the lower corner of the board that is further from the symbol's reel.
// In his art's px: how tall and wide he gets (reaching `over` px of the screen onto the frame), how much of him, from his
// middle, is between it and the screen's edge, and how far that is from his lips; in cells, how tall he is in the corner and
// how far over the frame's lower edge he sits.
const PEEK = {
	tall: 989,
	lips: 940,
	sideways: { tall: 900, wide: 1360, over: 26, middle: 380 },
	corner: { cells: 2.3, middle: 190, lift: 0.18 },
};
const frogPeekLayout = ({ reel }: Position) => {
	const frame = frameOnScreen();
	const fromLeft = (x: number, y: number, scale: number) => ({
		x,
		y,
		scale,
		mirrored: true,
		away: -x - PEEK.lips * scale,
	});

	if (phoneKind() === 'sideways') {
		const { tall, wide, over, middle } = PEEK.sideways;
		const logo = logoLayout();
		const { bottom } = room();
		const top = logo.shown ? logo.y + LOGO_ART.below * logo.scale : 0;
		const scale = Math.min((frame.x + over) / wide, (bottom - top) / tall);
		return fromLeft(middle * scale, bottom, scale);
	}

	const { cells, middle, lift } = PEEK.corner;
	const cell = BOARD_FRAME.grid.cell * frame.scale;
	const scale = (cells * cell) / PEEK.tall;
	const bottom = frame.y + BOARD_FRAME.box.height * frame.scale - lift * cell;
	const left = fromLeft(middle * scale, bottom, scale);
	if (reel > (BOARD_DIMENSIONS.x - 1) / 2) return left;
	const x = stateLayoutDerived.canvasSizes().width - left.x;
	return { ...left, x, mirrored: false, away: -left.away };
};

// The big lily pad's left edge, in screen px
const padLeft = () => {
	const background = backgroundLayout();
	return background.x + PAD.x * background.scale;
};

// The logo (Logo), in screen px. Left of the board (the user, 2026-12-22: "add this logo to the left"), in the middle of
// the room there, under the clock: `fill` of the room's width, at most `tall` of the screen's height. On upright phones
// the board takes the whole width, so it is over the board instead, in the height the board leaves (uprightLogoHeight).
// Drawn where it comes out at least `smallest` wide; elsewhere the game's name is by the clock (Game).
const LOGO = {
	fill: 0.92,
	tall: 0.32,
	gap: 8,
	smallest: 120,
	upright: { fill: 0.72, tall: 0.8 },
};
const LOGO_HEIGHT = (LOGO_ART.above + LOGO_ART.below) / LOGO_ART.width; // (for its width)

// how tall the logo is over an upright phone's board, which leaves `spare` px of its room's height (0: not drawn)
const uprightLogoHeight = (spare: number) => {
	const width = Math.min(
		stateLayoutDerived.canvasSizes().width * LOGO.upright.fill,
		(spare * LOGO.upright.tall) / LOGO_HEIGHT,
	);
	return width >= LOGO.smallest ? width * LOGO_HEIGHT : 0;
};

const logoLayout = () => {
	const canvas = stateLayoutDerived.canvasSizes();
	const frame = frameOnScreen();
	const place = (middle: number, top: number, width: number) => {
		const scale = Math.max(0, width) / LOGO_ART.width;
		return {
			x: middle - LOGO_ART.shiftX * scale,
			y: top + LOGO_ART.above * scale,
			scale,
			shown: width >= LOGO.smallest,
		};
	};
	if (phoneKind() === 'upright') {
		return place(canvas.width / 2, frame.logo.top, frame.logo.height / LOGO_HEIGHT);
	}
	return place(
		frame.x / 2,
		clockHeight() + LOGO.gap,
		Math.min(frame.x * LOGO.fill, (canvas.height * LOGO.tall) / LOGO_HEIGHT),
	);
};

// The free spins count's sign (FreeSpinCounter; the user, 2026-12-23: "add this spin counter during a bonus on the left"),
// in screen px: under the logo and as wide, down to `gap` over the bar at the bottom, at most `widest` px (its picture is
// a small one). Not where the logo isn't left of the board: too little room there (the count is on the frame then:
// counterLayout), or an upright phone, whose keys show the count themselves.
const SIGN = { gap: 8, widest: 400 };
const fsSignLayout = () => {
	const logo = logoLayout();
	const top = logo.y + LOGO_ART.below * logo.scale + SIGN.gap;
	const scale = Math.min(
		(LOGO_ART.width * logo.scale) / FS_SIGN.width,
		SIGN.widest / FS_SIGN.width,
		(room().bottom - SIGN.gap - top) / FS_SIGN.height,
	);
	return {
		x: frameOnScreen().x / 2,
		y: top + (FS_SIGN.height / 2) * scale,
		scale,
		shown: logo.shown && phoneKind() !== 'upright',
	};
};

// The board's frame (its solid part), in screen px: as big as fits its room, with what may be out of sight of its
// wood taken off (the user, 2026-12-22: "make the board and symbols as big as u can"). Across, in the screen's
// middle, or as near it as the room lets it; up and down, in the room's middle, or lower where that leaves the clock
// room above it. On upright phones the logo is over it (logo: where), the height left shared out above, between and
// below them.
const frameOnScreen = () => {
	const { left, right, top, bottom, hidden } = room();
	const { width, height } = BOARD_FRAME.box;
	const off = {
		left: hidden.left ? BOARD_HIDDEN.side : 0,
		right: hidden.right ? BOARD_HIDDEN.side : 0,
		top: hidden.top ? BOARD_HIDDEN.top : 0,
		bottom: hidden.bottom ? BOARD_HIDDEN.bottom : 0,
	};
	const scale = Math.min(
		(right - left) / (width - off.left - off.right),
		(bottom - top) / (height - off.top - off.bottom),
	);
	const middle = (stateLayoutDerived.canvasSizes().width - width * scale) / 2;
	const highest = top - off.top * scale;
	const lowest = bottom + off.bottom * scale - height * scale;
	const spare = lowest - highest;
	const logoHeight = phoneKind() === 'upright' ? uprightLogoHeight(spare) : 0;
	const share = (spare - logoHeight) / 3;
	return {
		x: _.clamp(middle, left - off.left * scale, right + off.right * scale - width * scale),
		y: logoHeight
			? lowest - share
			: Math.max((highest + lowest) / 2, Math.min(clockHeight(), lowest)),
		// screen px a px of the frame's picture
		scale,
		logo: { top: highest + share, height: logoHeight },
	};
};

// The board (BoardContainer: everything on it is drawn at its scale): the middle of its cells, in main layout units
const boardLayout = () => {
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	const frame = frameOnScreen();
	const scale = frame.scale / FRAME_SCALE / main.scale;
	return {
		x: main.width / 2 + (frame.x - canvas.width / 2) / main.scale + FRAME.x * scale,
		y: main.height / 2 + (frame.y - canvas.height / 2) / main.scale + FRAME.y * scale,
		scale,
		anchor: { x: 0.5, y: 0.5 },
		pivot: { x: BOARD_SIZES.width / 2, y: BOARD_SIZES.height / 2 },
		...BOARD_SIZES,
	};
};

// The board's frame (its solid part), in main layout units
const boardFrameLayout = () => {
	const { x, y, scale } = boardLayout();
	return {
		x: x - FRAME.x * scale,
		y: y - FRAME.y * scale,
		width: FRAME.width * scale,
		height: FRAME.height * scale,
		scale,
	};
};

// The frame's whole picture (BoardFrame): its top left corner and its scale, in main layout units
const boardPictureLayout = () => {
	const frame = boardFrameLayout();
	const scale = FRAME_SCALE * frame.scale;
	return { x: frame.x - BOARD_FRAME.box.x * scale, y: frame.y - BOARD_FRAME.box.y * scale, scale };
};

// Where a point of the board is on the screen, in px, and how big a board unit is there: `x` and `y` are in board units, from
// its cells' top left corner
const boardToScreen = ({ x, y }: { x: number; y: number }) => {
	const frame = frameOnScreen();
	const scale = frame.scale / FRAME_SCALE;
	return {
		x: frame.x + (FRAME.x + x - BOARD_SIZES.width / 2) * scale,
		y: frame.y + (FRAME.y + y - BOARD_SIZES.height / 2) * scale,
		scale,
	};
};

// The free spins count's tab (FreeSpinCounter), where there is no room for its sign (fsSignLayout): its middle, size and
// scale, in main layout units. On the frame's top beam, lower on it where the beam's top is past the screen's.
const counterLayout = () => {
	const main = stateLayoutDerived.mainLayout();
	const frame = boardFrameLayout();
	const beam = frame.y + (COUNTER_TAB.beam - BOARD_FRAME.box.y) * FRAME_SCALE * frame.scale;
	const screenTop = main.height / 2 - stateLayoutDerived.canvasSizes().height / 2 / main.scale;
	return {
		x: frame.x + frame.width / 2,
		y: Math.max(beam, screenTop + (COUNTER_TAB.height / 2 + COUNTER_TAB.gap) * frame.scale),
		scale: frame.scale,
		shown: phoneKind() !== 'upright' && !fsSignLayout().shown,
	};
};

// How big the clock can be, or the clock and the game's name (Game), at the screen's top left, in px: `width` is how
// far it reaches from the screen's left edge at 24 px. Up to clockSize(), smaller where it would run into the board's
// frame or the free spins count's tab on it (kept clear all the time, so it doesn't change as the count comes and
// goes): left of them, or above them.
const clockSizeFor = (width: number) => {
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	const besides = (x: number, y: number) =>
		Math.max(
			((canvas.width / 2 + (x - main.width / 2) * main.scale) * 24) / width,
			(canvas.height / 2 + (y - main.height / 2) * main.scale) / CLOCK.height,
		);
	const frame = boardFrameLayout();
	const tab = counterLayout();
	const sizes = [clockSize(), besides(frame.x, frame.y)];
	if (tab.shown) {
		sizes.push(
			besides(
				tab.x - (COUNTER_TAB.width / 2) * tab.scale,
				tab.y - (COUNTER_TAB.height / 2) * tab.scale,
			),
		);
	}
	return Math.floor(Math.min(...sizes));
};

const boardRaw = () =>
	board.map((reel) => reel.reelState.symbols.map((reelSymbol) => reelSymbol.rawSymbol));

// a letter where a fly was: there are none on a board between rounds
const withoutFly = (symbol: RawSymbol, reelIndex: number, row: number): RawSymbol =>
	FLIES.has(symbol.name)
		? { name: (['L1', 'L2', 'L3', 'L4', 'L5'] as const)[(reelIndex + row) % 5] }
		: symbol;

// The board's empty cells (RawSymbol eaten) get their symbols back: when the board stays without the frog WILD
const refillBoard = () =>
	board.forEach((reel, reelIndex) =>
		reel.reelState.symbols.forEach((symbol, row) => {
			const { eaten, ...rawSymbol } = symbol.rawSymbol;
			if (eaten) symbol.rawSymbol = withoutFly(rawSymbol, reelIndex, row);
		}),
	);

// a round's last set, once it is over (a page loaded again)
const boardAfterRound = (rawBoard: RawSymbol[][]) =>
	rawBoard.map((reel, reelIndex) => reel.map((symbol, row) => withoutFly(symbol, reelIndex, row)));

const scatterLandIndex = () => _.clamp(stateGame.scatterCounter, 1, 5) as 1 | 2 | 3 | 4 | 5;

const { enhanceBoard } = createEnhanceBoard();
const enhancedBoard = enhanceBoard({ board: stateGame.board });

export const { getWinLevelDataByWinLevelAlias } = createGetWinLevelDataByWinLevelAlias({
	winLevelMap,
});

export const stateGameDerived = {
	backgroundLayout,
	frogLayout,
	frogPeekLayout,
	logoLayout,
	fsSignLayout,
	boardLayout,
	boardFrameLayout,
	boardPictureLayout,
	boardToScreen,
	counterLayout,
	clockSizeFor,
	boardRaw,
	refillBoard,
	boardAfterRound,
	scatterLandIndex,
	enhancedBoard,
	getWinLevelDataByWinLevelAlias,
};
