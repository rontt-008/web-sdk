import type { UiLayoutType, UiTheme } from './theme';

// The measurements of LayoutDesktopKeys, the user's Bet Panel design's "Game control bar" (2026-12-15),
// in its px: a buy bonus key, then a slab holding everything else, centred along the bottom of the
// standard layout and only as wide as what is on it:
// (BUY) [ (menu music sound) balance       win       (- bet + ) (SPIN) auto spin ]
//                                                       slider          turbo
// The design has no win; it is here in the room it left between the balance and the bet. Sizes are
// before the whole bar is scaled by SCALE, or less where that would not fit across the standard layout
// (the tablet's standard layout is square, 1920 x 1920, so it is
// bigger there).
const SCALE: Partial<Record<UiLayoutType, number>> = { desktop: 1.2, tablet: 1.4 };
// the bar's box: its padding round the buy key and the slab, and its height
const PADDING = 12;
const HEIGHT = 154;
// from the bottom of the screen to the bar's box, keeping the spin key's drop on screen
const BOTTOM = 6;
// the middle of the bar, up from the bottom of the standard layout
export const ROW = -(BOTTOM + HEIGHT * 0.5);

export const BUY_BONUS = 124;
// between the buy key and the slab
const BUY_BONUS_GAP = 14;
// the slab: its edge, its padding, its corners, the gap between what is on it, its height
export const SLAB = { border: 3, padding: 14, radius: 22, gap: 12, height: 130 };
// keys: the square and round ones, the spin key, and the gap between keys side by side (and between
// auto spin and turbo)
export const KEY = 44;
// the menu, music and sound keys, bigger than the design's 44 (the user, 2026-12-15: "the 3 buttons on
// the left" bigger)
export const SOUND_KEY = 56;
export const SPIN = 148;
export const KEY_GAP = 8;
// the wells: the sound well's padding, and its height
export const WELL = { height: 80, padding: 10, radius: 14 };
// the balance's and the win's text boxes (the design's balance is as wide as its text, 8 px either
// side; these leave room for big amounts, which shrink to fit them), sized for the bigger amounts
export const BALANCE = { padding: 8, width: 196 };
export const WIN_WIDTH = 200;
// the bet's well, bigger since the user's updated design (Downloads/Bet Panel-project(2).zip,
// 2026-12-15): its size, its padding (also between its keys and the bet), its - and + keys; the label
// and value's row and the slider are this far above and below its middle
export const BET_WELL = { width: 380, height: 96, padding: 14, key: 68, rowLift: 20, sliderDrop: 20 };
// a bet slider's look: its track, its knob (a white dot in a dark ring, its shadow this far down) and
// how tall the area that takes the pointer is. The phones' (SLIDER) is the design's first one, the
// desktop bar's (BET_SLIDER) its updated, bigger one
export type SliderLook = { height: number; knob: number; ring: number; knobDrop: number; hitHeight: number };
export const SLIDER: SliderLook = { height: 10, knob: 14, ring: 3, knobDrop: 3, hitHeight: 24 };
export const BET_SLIDER: SliderLook = { height: 14, knob: 22, ring: 3, knobDrop: 4, hitHeight: 32 };
// the amounts' text, in px: label, value and the gap between them
export const TEXT = {
	// bigger than the design's 12 and 32 (the user: "make balance and win text bigger")
	balance: { label: 22, value: 38, gap: 8 },
	// the BET label bigger than the design's 15 (the user: "make the BET text bigger")
	bet: { label: 22, value: 32, gap: 8, row: true },
};

type DesktopKeysOptions = {
	theme: UiTheme | undefined;
	layoutType: UiLayoutType;
	// the standard layout's size
	standard: { width: number; height: number };
};

// where everything on the bar goes (`x`), from the bar's left end, and where that is (`x.left`): the
// bar centred in the standard layout
export const getDesktopKeys = ({ theme, layoutType, standard }: DesktopKeysOptions) => {
	const showBuyBonus = !theme?.hideBuyBonusOn?.includes(layoutType);
	const showMuteButtons = !!theme?.muteButtons;

	const buyBonus = PADDING + BUY_BONUS * 0.5;
	const slabLeft = showBuyBonus ? PADDING + BUY_BONUS + BUY_BONUS_GAP : PADDING;
	const contentLeft = slabLeft + SLAB.border + SLAB.padding;

	const soundWellLeft = contentLeft;
	const menu = soundWellLeft + WELL.padding + SOUND_KEY * 0.5;
	const muteMusic = menu + SOUND_KEY + KEY_GAP;
	const muteSounds = muteMusic + SOUND_KEY + KEY_GAP;
	const lastKey = showMuteButtons ? muteSounds : menu;
	const soundWellWidth = lastKey + SOUND_KEY * 0.5 + WELL.padding - soundWellLeft;

	const balance = soundWellLeft + soundWellWidth + SLAB.gap + BALANCE.padding;
	const winLeft = balance + BALANCE.width + BALANCE.padding + SLAB.gap;
	const win = winLeft + WIN_WIDTH * 0.5;

	const betWellLeft = winLeft + WIN_WIDTH + SLAB.gap;
	const decrease = betWellLeft + BET_WELL.padding + BET_WELL.key * 0.5;
	const increase = betWellLeft + BET_WELL.width - BET_WELL.padding - BET_WELL.key * 0.5;
	const betLeft = decrease + BET_WELL.key * 0.5 + BET_WELL.padding;
	const betWidth = increase - BET_WELL.key * 0.5 - BET_WELL.padding - betLeft;

	const spin = betWellLeft + BET_WELL.width + SLAB.gap + SPIN * 0.5;
	const column = spin + SPIN * 0.5 + SLAB.gap + KEY * 0.5;
	const slabRight = column + KEY * 0.5 + SLAB.padding + SLAB.border;
	const width = slabRight + PADDING;
	const scale = Math.min(SCALE[layoutType] ?? SCALE.desktop!, standard.width / width);

	return {
		scale,
		width,
		showBuyBonus,
		showMuteButtons,
		x: {
			left: (standard.width - width * scale) * 0.5,
			buyBonus,
			slabLeft,
			slabRight,
			soundWellLeft,
			soundWellWidth,
			menu,
			muteMusic,
			muteSounds,
			balance,
			win,
			betWellLeft,
			decrease,
			betLeft,
			betWidth,
			increase,
			spin,
			column,
		},
	};
};

// the bar's two ends and the top and bottom of its slab, in the standard layout
export const getDesktopKeysBounds = (options: DesktopKeysOptions) => {
	const bar = getDesktopKeys(options);
	const bottom = options.standard.height;
	return {
		left: bar.x.left,
		right: bar.x.left + bar.width * bar.scale,
		top: bottom + (ROW - SLAB.height * 0.5) * bar.scale,
		bottom: bottom + (ROW + SLAB.height * 0.5) * bar.scale,
	};
};
