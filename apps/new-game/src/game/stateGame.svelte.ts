import _ from 'lodash';
import { Tween } from 'svelte/motion';
import { cubicInOut } from 'svelte/easing';

import { stateBet, stateBetDerived } from 'state-shared';
import { getLandscapeBarBounds, getPortraitKeys, usePortraitKeys } from 'components-ui-pixi';
import { createEnhanceBoard, createReelForCascading } from 'utils-slots';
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
	SPIN_OPTIONS_BONUS,
	SPIN_OPTIONS_DEFAULT,
	SPIN_OPTIONS_FAST,
	slowDrop,
	INITIAL_SYMBOL_STATE,
	SCATTER_LAND_SOUND_MAP,
	REEL_STOP_SOUNDS,
	MASCOT,
	LOGO_ART,
	FS_SIGN,
	LAND_IMPACT_MS,
} from './constants';
import { RIG } from './autumnForestRig';
import { uiTheme } from './uiTheme';

// a symbol landing (the reels' and a tumble's, TumbleBoard): the FS symbol's sound (a step higher for each
// one this spin). (The WILD has no landing sound of its own since 2026-12-21: a mallet on a hollow log, then
// for a while its reel's plop again, then the user: "remove the wild drop sound". It lands as any symbol does,
// in its reel's set landing)
const onSymbolLand = ({ rawSymbol }: { rawSymbol: RawSymbol }) => {
	if (rawSymbol.name === 'S') {
		eventEmitter.broadcast({ type: 'soundScatterCounterIncrease' });
		eventEmitter.broadcast({
			type: 'soundOnce',
			name: SCATTER_LAND_SOUND_MAP[scatterLandIndex()],
		});
	}
};

// the board's rows of a reel's set (not the padding rows above and below it), counted from the top padding row
const isBoardRow = (symbolIndex: number) => symbolIndex >= 1 && symbolIndex <= BOARD_DIMENSIONS.y;

// a reel with anticipation this spin (it drops slowly, one symbol after another: slowDrop)
const isSlowReel = (reelIndex: number): boolean =>
	board[reelIndex]?.reelState.spinType === 'anticipated';

// The reels drop instead of spinning (the user, 2026-12-18: "remove spinning animation just make a new set of
// symbols drop"; Snow Blind's, Crystal Hollows' before it): a spin's old set falls out of the board, reel after
// reel, and the new set falls in from above (SPIN_OPTIONS; the reels' symbols are the same objects for each new
// set, only their rawSymbol changes).
const board = _.range(BOARD_DIMENSIONS.x).map((reelIndex) => {
	const reel = createReelForCascading({
		reelIndex,
		symbolHeight: SYMBOL_SIZE,
		initialSymbols: INITIAL_BOARD[reelIndex],
		initialSymbolState: INITIAL_SYMBOL_STATE,
		// each reel's set lands with its own sound as its first symbol (the bottom one) gets there
		onReelStopping: () => {
			eventEmitter.broadcast({
				type: 'soundOnce',
				name: REEL_STOP_SOUNDS[reelIndex],
				forcePlay: !stateBet.isTurbo,
			});
		},
		// (a reel with anticipation drops its symbols one by one: each lands with the reel's sound, the bottom
		// one by onReelStopping, the others here)
		onSymbolLand: ({ symbolIndex }) => {
			const aboveTheBottom = isBoardRow(symbolIndex) && symbolIndex < BOARD_DIMENSIONS.y;
			if (!isSlowReel(reelIndex) || !aboveTheBottom) return;
			eventEmitter.broadcast({
				type: 'soundOnce',
				name: REEL_STOP_SOUNDS[reelIndex],
				forcePlay: !stateBet.isTurbo,
			});
		},
		// the FS symbol's sound as its land starts, with what is seen (only the board's rows: the padding rows
		// drop in too, out of sight)
		onSymbolLandStart: ({ rawSymbol, symbolIndex }) => {
			if (isBoardRow(symbolIndex)) onSymbolLand({ rawSymbol });
		},
		// a symbol goes to 'land' this long before it gets to its place, so the premiums' and the FS symbol's
		// lands (Symbol), already falling, thump down as it does; the others' land is their rest look
		landLead: () => LAND_IMPACT_MS / stateBetDerived.timeScale(),
	});

	// (free spins drop slower: SPIN_OPTIONS_BONUS; turbo is turbo in the bonus too; a reel with anticipation
	// drops in slow motion, one symbol after another, after the one before it if that one did too: slowDrop)
	reel.reelState.spinOptions = () => {
		const spinType = reel.reelState.spinType;
		if (spinType === 'fast') return SPIN_OPTIONS_FAST;
		const options = stateGame.gameType === 'freegame' ? SPIN_OPTIONS_BONUS : SPIN_OPTIONS_DEFAULT;
		if (spinType !== 'anticipated') return options;
		return slowDrop(options, { followsSlowReel: isSlowReel(reelIndex - 1) });
	};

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

// a symbol of the board as it tumbles (TumbleBoard): where it is, and whether it won and has gone; the
// WILD the hit makes appear (newWild: drawn over the others, its spawn's sparkles reaching past its cell;
// hidden till it spawns)
export type TumbleSymbol = {
	symbolY: Tween<number>;
	rawSymbol: RawSymbol;
	symbolState: SymbolState;
	gone: boolean;
	newWild?: boolean;
	hidden?: boolean;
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
	// a hit's wins are being shown: the symbols not winning just then are darker (ReelSymbol, WIN_FOCUS)
	winFocus: false,
	// the spin's hits so far (its tumbles' chain): the winners' going is a step higher each
	// (sfx_symbols_vanish_k)
	tumbleStep: 0,
	// the multiplier in the frame's sign (GlobalMultiplier): x1 at every base game spin (a FEATURE SPIN's
	// starts at x16 to x32,768), doubled by each hit; free spins start at the one the spin that started
	// them reached and keep it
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
// the multiplier (GlobalMultiplier).
const FRAME_PICTURE = { width: 1429, height: 1005 };
const FRAME_GRID = { x: 136, y: 202, width: 1160, height: 696 };
const FRAME_SLOT = { x: 709, y: 111.5, width: 396, height: 75 };
// board units (BoardContainer's: SYMBOL_SIZE a cell) per picture px
const FRAME_SCALE = BOARD_SIZES.width / FRAME_GRID.width;

// The screen's left and right edges in main units (on screens wider than 16 : 9 they lie outside the
// main layout, which is in the middle)
const screenSides = () => {
	const main = stateLayoutDerived.mainLayout();
	const half = stateLayoutDerived.canvasSizes().width / 2 / main.scale;
	return { left: main.width / 2 - half, right: main.width / 2 + half };
};

// Screen px to main layout units (MainContainer's: the main layout in the middle of the screen, at its scale)
const toMain = () => {
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	return {
		x: (px: number) => main.width / 2 + (px - canvas.width / 2) / main.scale,
		y: (px: number) => main.height / 2 + (px - canvas.height / 2) / main.scale,
		size: (px: number) => px / main.scale,
	};
};

// Phones (and the tablet layout's screens taller than wide): the UI's keys are drawn at the screen's size
// (components-ui-pixi: getPortraitKeys upright, getLandscapeBarBounds sideways), so the board is fitted in
// screen px into the room they leave (the user, 2026-12-21: "for some of the phones the board is behind the
// ui fix it": the frame had a fixed place in the main layout, which the keys reached into on screens wider
// than 9 : 19.5, e.g. 360 x 640; and "make the ui here alot better for phone users"). PHONE: px kept clear
// at the screen's sides (margin) and its top (top: the clock, Game's PHONE_CLOCK), and between the frame and
// the keys (gap); sideways the frame reaches up to the top, so it keeps clockRoom px from the screen's left
// edge where it can (the clock shows where the frame leaves it room: Game).
const PHONE = { margin: 6, gap: 10, clockRoom: 56 };

// The clock at the screen's top left (Game: UiGameName): CLOCK.phone px on phones (screens up to
// CLOCK.phoneSide px on their short side, not the wide screens' layout; the user, 2026-12-21, of a phone:
// "make the ui here alot better for phone users": it was in big letters at the top), the SDK's 24 px
// elsewhere. clockHeight: the room it takes from the screen's top (a phone's upright frame keeps clear of
// it; Game shows the clock where the frame leaves it this much)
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

// Upright: everything above the keys' slab
const uprightRoom = () => {
	const canvas = stateLayoutDerived.canvasSizes();
	const keys = getPortraitKeys(canvas);
	return {
		left: PHONE.margin,
		right: canvas.width - PHONE.margin,
		top: clockHeight() + 4,
		bottom: keys.top - PHONE.gap,
	};
};

// Sideways: above the slab along the bottom, left of the spin keys' column
const sidewaysRoom = () => {
	const canvas = stateLayoutDerived.canvasSizes();
	const standard = stateLayoutDerived.mainLayoutStandard();
	const bar = getLandscapeBarBounds({ theme: uiTheme, standard, canvas });
	// (the standard layout is drawn against the screen's bottom, in its middle across: MainContainer
	// standard alignVertical bottom)
	const x = (units: number) => canvas.width / 2 + (units - standard.width / 2) * standard.scale;
	const y = (units: number) => canvas.height - (standard.height - units) * standard.scale;
	return {
		left: PHONE.margin,
		right: x(bar.columnLeft) - PHONE.gap,
		top: PHONE.margin,
		bottom: y(bar.top) - PHONE.gap,
	};
};

// The frame on a phone, in screen px: as big as fits in the room. Upright as wide as the room, down on
// the keys (the logo above it: logoLayout); sideways as tall as the room, against the spin keys' column
// where that leaves the logo its room on the left (LOGO_PHONE.minWidth), in the room's middle otherwise.
const phoneFrame = () => {
	const kind = phoneKind();
	const room = kind === 'upright' ? uprightRoom() : sidewaysRoom();
	const fit = Math.min(
		(room.right - room.left) / FRAME_PICTURE.width,
		(room.bottom - room.top) / FRAME_PICTURE.height,
	);
	const width = FRAME_PICTURE.width * fit;
	const height = FRAME_PICTURE.height * fit;
	if (kind === 'upright') {
		return { left: (room.left + room.right - width) / 2, top: room.bottom - height, width, height };
	}
	const top = (room.top + room.bottom - height) / 2;
	const leftRoom = room.right - width - room.left - LOGO_PHONE.gap * 2;
	const left =
		leftRoom >= LOGO_PHONE.minWidth
			? room.right - width
			: Math.min(
					room.right - width,
					Math.max((room.left + room.right - width) / 2, PHONE.clockRoom),
				);
	return { left, top, width, height };
};

// Where the frame goes, in main layout units: as big as fits in its box, in the middle of it. On wide
// screens from the top of the screen to just above the UI bar (DESKTOP_FRAME: the user's box of
// 2026-12-16, drawn on a screenshot, then taller: "make board and symbols bigger"; its bar's buy key and
// spin key stand a little higher, at ~662), in the middle of the screen (the user, 2026-12-18: "move the
// board more to the middle"), or as far right as leaves the mascot his room right of it (MASCOT); on a
// tablet clear of the UI bar at its bottom; on phones in the room the keys leave (phoneFrame).
const DESKTOP_FRAME = { y: 6, height: 650 };

const frameBox = () => {
	if (phoneKind()) {
		const frame = phoneFrame();
		const main = toMain();
		return {
			x: main.x(frame.left),
			y: main.y(frame.top),
			width: main.size(frame.width),
			height: main.size(frame.height),
		};
	}
	switch (stateLayoutDerived.layoutType()) {
		case 'desktop': {
			const width = (FRAME_PICTURE.width * DESKTOP_FRAME.height) / FRAME_PICTURE.height;
			const screen = screenSides();
			const mascotRoom =
				MASCOT.fromFrame +
				(MASCOT.reach.right * MASCOT.height) / MASCOT.reach.top -
				MASCOT.edgeOver;
			const x = Math.min(
				(screen.left + screen.right) / 2 - width / 2,
				screen.right - mascotRoom - width,
			);
			return { x, y: DESKTOP_FRAME.y, width, height: DESKTOP_FRAME.height };
		}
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

// The frame picture's top left on the screen, in screen px: the clock and game name at the screen's top
// left (UiGameName, Game) keep clear of it (Engine guideline 195, as Snow Blind's frameOnScreen)
const frameOnScreen = () => {
	const frame = boardFrameLayout();
	const main = stateLayoutDerived.mainLayout();
	const canvas = stateLayoutDerived.canvasSizes();
	return {
		left: canvas.width / 2 + (frame.x - main.width / 2) * main.scale,
		top: canvas.height / 2 + (frame.y - main.height / 2) * main.scale,
	};
};

// The sign's slot in the frame's top (GlobalMultiplier): its middle and size, in main units
const frameSlotLayout = () => {
	const frame = boardFrameLayout();
	return {
		x: frame.x + FRAME_SLOT.x * frame.scale,
		y: frame.y + FRAME_SLOT.y * frame.scale,
		width: FRAME_SLOT.width * frame.scale,
		height: FRAME_SLOT.height * frame.scale,
	};
};

// The mascot (Mascot): his feet (the skeleton's origin) and scale, the middle of what shows of him and his
// cap's top, in main units: on the ground right of the frame (MASCOT). His feet at MASCOT.groundY, or higher
// where the background shows more of its bottom (narrower screens: it covers the screen, so it is cropped
// less at the top and bottom), so they never stand lower in the picture than its row MASCOT.groundInPicture
// (the user, 2026-12-20, on Stake's 16 : 9 frame: "the mascot is floating ... make him stand on the
// ground"; his boots were on the front of the big mossy boulder there): on the ground behind the boulder,
// as on the user's blue line. Drawn MASCOT.height tall, or less, so his cap stays MASCOT.minTop clear of
// the screen's top (room for the logo above him at its size)
const mascotLayout = () => {
	const frame = boardFrameLayout();
	const main = stateLayoutDerived.mainLayout();
	const background = backgroundLayout();
	const pictureGround =
		main.height / 2 +
		(background.y +
			MASCOT.groundInPicture * background.scale -
			stateLayoutDerived.canvasSizes().height / 2) /
			main.scale;
	const ground = Math.min(MASCOT.groundY, pictureGround);
	const height = Math.min(MASCOT.height, ground - MASCOT.minTop);
	const scale = height / MASCOT.reach.top;
	const x = frame.x + frame.width + MASCOT.fromFrame;
	return {
		x,
		y: ground,
		scale,
		middle: x + ((MASCOT.reach.left + MASCOT.reach.right) / 2) * scale,
		top: ground - height,
	};
};

// Something drawn over the mascot, `width` wide: its middle over his, but kept gap clear of the frame
// and of the screen's right edge
const overMascot = (width: number, gap: number) => {
	const frame = boardFrameLayout();
	return _.clamp(
		mascotLayout().middle,
		frame.x + frame.width + gap + width / 2,
		screenSides().right - gap - width / 2,
	);
};

// The logo in the game (Logo), on desktop. Left of the frame (the user, 2026-12-18: "move the logo to the
// left side"), in the middle of the room between the screen's left edge and the frame, its top `top`
// down (clear of the clock in the corner), `fill` of that room wide (at most maxWidth), where that is at
// least minWidth: on screens about 2 : 1 and wider, the board in the middle. On narrower ones (16 : 9: the
// board stands left to leave the mascot his room) at the top right instead, above the mascot (at least
// aboveMascot clear of his cap; overMascot). The free spins sign stands under it (fsSignLayout); at the top
// right the logo is made smaller for it while it shows (fsSignIn), so the two fit above his cap.
// Its skeleton's origin and scale, in main units, and which side. (Phones and tablets have no room for
// it beside the board: the start screen shows it.)
const LOGO = {
	left: { fill: 0.88, maxWidth: 560, minWidth: 260, top: 60 },
	right: { fill: 0.92, top: 10, aboveMascot: 16, gap: 10 },
};

// On phones (phoneKind) in the room the frame leaves (phoneLogoRoom: upright above it, sideways left of it),
// in its middle, LOGO_PHONE.fill of its width (at most maxWidth px), with the free spins sign under it
// while that shows (the logo made smaller for it: fsSignIn); drawn where it comes out at least minWidth px
// wide (the sign has the room to itself otherwise: fsSignLayout). gap: px between the logo, the sign and the
// room's edges. (The user, 2026-12-21: "make the ui here alot better for phone users": phones had the
// clock and MUSHROOM MANIACS in big system letters at the top and empty forest above the board.)
const LOGO_PHONE = { fill: 0.9, maxWidth: 520, minWidth: 150, gap: 8 };

// the room for the logo on a phone, in screen px
const phoneLogoRoom = () => {
	const frame = phoneFrame();
	if (phoneKind() === 'upright') {
		const room = uprightRoom();
		return { left: room.left, right: room.right, top: room.top, bottom: frame.top - LOGO_PHONE.gap };
	}
	const room = sidewaysRoom();
	return {
		left: room.left + LOGO_PHONE.gap,
		right: frame.left - LOGO_PHONE.gap,
		top: clockHeight() + 4,
		bottom: room.bottom,
	};
};

const phoneLogo = () => {
	// (how tall the logo is for its width, and the sign under it: FS_ROOM.fill of the logo's width)
	const LOGO_TALL = (LOGO_ART.above + LOGO_ART.below) / LOGO_ART.width;
	const SIGN_TALL = (FS_SIGN.height / FS_SIGN.width) * FS_ROOM.fill;
	const room = phoneLogoRoom();
	const width = room.right - room.left;
	const height = room.bottom - room.top;
	const most = Math.min(width * LOGO_PHONE.fill, LOGO_PHONE.maxWidth);
	const alone = Math.max(0, Math.min(most, height / LOGO_TALL));
	const withSign = Math.max(
		0,
		Math.min(most, (height - LOGO_PHONE.gap) / (LOGO_TALL + SIGN_TALL)),
	);
	const logoWidth = alone + (withSign - alone) * fsSignIn.current;
	const block = logoWidth * LOGO_TALL + fsSignIn.current * (LOGO_PHONE.gap + logoWidth * SIGN_TALL);
	const main = toMain();
	const scale = main.size(logoWidth) / LOGO_ART.width;
	return {
		x: main.x((room.left + room.right) / 2) - LOGO_ART.shiftX * scale,
		y: main.y(room.top + (height - block) / 2) + LOGO_ART.above * scale,
		scale,
		side: 'phone' as const,
		shown: alone >= LOGO_PHONE.minWidth,
	};
};

const logoLayout = () => {
	if (phoneKind()) return phoneLogo();
	const frame = boardFrameLayout();
	const screen = screenSides();
	const place = (middle: number, top: number, width: number, side: 'left' | 'right') => {
		const scale = Math.max(0, width / LOGO_ART.width);
		return {
			x: middle - LOGO_ART.shiftX * scale,
			y: top + LOGO_ART.above * scale,
			scale,
			side,
			shown: stateLayoutDerived.layoutType() === 'desktop',
		};
	};
	const leftWidth = Math.min((frame.x - screen.left) * LOGO.left.fill, LOGO.left.maxWidth);
	if (leftWidth >= LOGO.left.minWidth) {
		return place((screen.left + frame.x) / 2, LOGO.left.top, leftWidth, 'left');
	}
	const room = screen.right - (frame.x + frame.width);
	const tall = mascotLayout().top - LOGO.right.aboveMascot - LOGO.right.top;
	// (how tall each is for its width: the logo, and the sign under it, FS_ROOM.fill of the logo's width)
	const logoTall = (LOGO_ART.above + LOGO_ART.below) / LOGO_ART.width;
	const signTall = (FS_SIGN.height / FS_SIGN.width) * FS_ROOM.fill;
	const alone = Math.min(room * LOGO.right.fill, tall / logoTall);
	// (the sign FS_ROOM.gap under it and over his cap: closer to it than the logo alone)
	const tallWithSign = mascotLayout().top - FS_ROOM.gap * 2 - LOGO.right.top;
	const withSign = Math.min(room * LOGO.right.fill, tallWithSign / (logoTall + signTall));
	const width = alone + (withSign - alone) * fsSignIn.current;
	return place(overMascot(width, LOGO.right.gap), LOGO.right.top, width, 'right');
};

// The free spins count's sign (FreeSpinCounter: the user's wooden sign, FS_SIGN; the user, 2026-12-19: "add
// this as the spin count sign"; before it the text alone, 2026-12-18), in main units: its middle, its scale
// and its slot (where the count goes) from its middle. On desktop under the logo (logoLayout), FS_ROOM.fill of
// the logo's width (of what shows of it), FS_ROOM.gap under it: left of the frame in FS_ROOM.leftHeight; at the
// top right down to FS_ROOM.gap over the mascot's cap (the logo makes room for it there). On phones under
// the logo in the room the frame leaves (phoneLogoRoom), or, where the logo isn't drawn, in that room's
// middle, FS_ROOM.phoneFill of its width, if it comes out at least FS_ROOM.phoneMin px tall (the UI's bet
// well counts too). (On the almost square screens' bar not drawn: the bar counts.) Smaller where the room
// is shorter. fsSignIn: how far it is in (0 to 1; the logo's room for it), set as FreeSpinCounter shows and
// hides it.
const FS_ROOM = {
	gap: 8,
	fill: 0.9,
	leftHeight: 300,
	phoneFill: 0.85,
	phoneMin: 36,
};
const fsSignIn = new Tween(0, { duration: 500, easing: cubicInOut });
const fsSignShow = (shown: boolean) => fsSignIn.set(shown ? 1 : 0);

const fsSignLayout = () => {
	const room = (() => {
		const logo = logoLayout();
		if (logo.side === 'phone' && !logo.shown) {
			const phoneRoom = phoneLogoRoom();
			const main = toMain();
			return {
				x: main.x((phoneRoom.left + phoneRoom.right) / 2),
				top: main.y(phoneRoom.top),
				width: main.size((phoneRoom.right - phoneRoom.left) * FS_ROOM.phoneFill),
				height: main.size(Math.max(0, phoneRoom.bottom - phoneRoom.top)),
				middle: true,
			};
		}
		const top = logo.y + LOGO_ART.below * logo.scale + FS_ROOM.gap;
		const bottom =
			logo.side === 'phone'
				? toMain().y(phoneLogoRoom().bottom)
				: logo.side === 'left'
					? top + FS_ROOM.leftHeight
					: mascotLayout().top - FS_ROOM.gap;
		return {
			x: logo.x + LOGO_ART.shiftX * logo.scale,
			top,
			width: LOGO_ART.width * logo.scale * FS_ROOM.fill,
			height: Math.max(0, bottom - top),
			middle: false,
		};
	})();
	const scale = Math.min(room.width / FS_SIGN.width, room.height / FS_SIGN.height);
	const height = FS_SIGN.height * scale;
	return {
		x: room.x,
		y: room.middle ? room.top + room.height / 2 : room.top + height / 2,
		scale,
		// (on the almost square screens' bar, which counts, not drawn; on a phone not where it would be tiny)
		shown: phoneKind()
			? height * stateLayoutDerived.mainLayout().scale >= FS_ROOM.phoneMin
			: stateLayoutDerived.layoutType() === 'desktop',
		slot: {
			x: (FS_SIGN.slot.x - 0.5) * FS_SIGN.width * scale,
			y: (FS_SIGN.slot.y - 0.5) * FS_SIGN.height * scale,
			width: FS_SIGN.slot.width * FS_SIGN.width * scale,
			height: FS_SIGN.slot.height * FS_SIGN.height * scale,
		},
	};
};

// Each reel of the tumble as it ends, top to bottom (its padding rows too): the new symbols on top of the
// ones left (WILDs too, the hit's new one in its cell's place), in order. (The winners that have gone
// aren't in it: they're drawn no more.)
const tumbleBoardCombined = () =>
	stateGame.tumbleBoardBase.map((tumbleReelBase, reelIndex) => [
		...(stateGame.tumbleBoardAdding[reelIndex] ?? []),
		...tumbleReelBase.filter((tumbleSymbol) => !tumbleSymbol.gone),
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
	frameOnScreen,
	clockSize,
	clockHeight,
	frameSlotLayout,
	fsSignLayout,
	fsSignShow,
	mascotLayout,
	logoLayout,
	tumbleBoardCombined,
	boardRaw,
	scatterLandIndex,
	enhancedBoard,
	getWinLevelDataByWinLevelAlias,
};
