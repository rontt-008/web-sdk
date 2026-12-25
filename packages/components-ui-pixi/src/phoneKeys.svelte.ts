import type { UiLayoutType } from './theme';
import { PORTRAIT_PANEL_FOLD } from './constants';

// Where LayoutPortraitKeys (the Bet Panel design's keys for a phone held upright) is drawn: in its own
// units, PORTRAIT_KEYS.width across (the standard portrait layout's width), against the bottom of the screen
// in its middle, as wide as the screen, or smaller where that would take more than maxShare of the screen's
// height (short screens: a phone's browser bars, the game in a frame). It used to be the standard portrait
// layout (1080 x 1920) shrunk to fit the screen, so on screens wider than 9 : 16 it came out smaller than the
// screen's width, and higher than the game's board expected: the user, 2026-12-21, "for some of the phones
// the board is behind the ui". Games fit their board above `top` (getPortraitKeys).
//   [ BALANCE      WIN     ( - PLAY AMOUNT + ) ]    the slab, slabY up from the bottom
//     turbo       ( SPIN )      auto spin          rowY
//   ( menu  music  sound )        (BUY)            bottomY
export const PORTRAIT_KEYS = {
	width: 1080,
	// how far the keys reach up from the bottom (the slab's top edge)
	height: 655,
	maxShare: 0.4,
};

// How far the keys are folded away (0 to 1): during FREE SPINS they slide down out of sight and the slab
// comes down PORTRAIT_PANEL_FOLD closer to the bottom (LayoutPortraitKeys sets it as it moves), so the game's
// board can come down into the room that leaves, and go back up as they unfold (the user's arrow key)
export const portraitKeysFold = $state({ amount: 0 });

// Screens that get the phone keys: taller than wide. layoutType says tablet for screens between 4 : 5 and
// 13 : 10, so a phone with a short screen (the user's 425 x 525) got the wide screens' bar, tiny on it: the
// tablet layout uses the phone keys too where the screen is taller than wide (LayoutTabletKeys).
export const usePortraitKeys = (
	layoutType: UiLayoutType,
	canvas: { width: number; height: number },
) => layoutType === 'portrait' || (layoutType === 'tablet' && canvas.width < canvas.height);

// The keys' scale, the middle of their bottom edge and their top (the slab's, lower while they are folded
// away: portraitKeysFold), in screen px
export const getPortraitKeys = (canvas: { width: number; height: number }) => {
	const scale = Math.min(
		canvas.width / PORTRAIT_KEYS.width,
		(canvas.height * PORTRAIT_KEYS.maxShare) / PORTRAIT_KEYS.height,
	);
	return {
		scale,
		x: canvas.width * 0.5,
		y: canvas.height,
		top:
			canvas.height -
			(PORTRAIT_KEYS.height - portraitKeysFold.amount * PORTRAIT_PANEL_FOLD) * scale,
	};
};
