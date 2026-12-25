import {
	UI_THEME_CLEAN,
	LayoutDesktopKeys,
	LayoutPortraitKeys,
	LayoutLandscapeKeys,
	LayoutTabletKeys,
	type UiTheme,
} from 'components-ui-pixi';
import { UI_HTML_THEME_CLEAN, type UiHtmlTheme } from 'components-ui-html';
import { UI_FONT_FAMILY } from 'constants-shared/fonts';
import { LOADING_BAR_THEME_CLEAN, type LoadingBarTheme } from 'components-pixi';

// Mushroom Maniacs' UI (apps/new-game uiTheme, copied as it is; the user, 2026-12-22: "only templates/
// placeholders except the ui from the mushroom game and ui sounds").
//
// The user's Bet Panel design's control bar (2026-12-15, Downloads/Bet Panel-project(1).zip, its "Game
// control bar"): raised keys in dark slots on a slate slab (keys below; LayoutDesktopKeys, and its phone
// versions LayoutPortraitKeys and LayoutLandscapeKeys). The rest of uiTheme (charcoal buttons, outlines)
// is the other games' UI, for what the key layouts don't draw as keys (the replay's). The menus are the
// same design (uiHtmlTheme below); the menu key opens the game rules (GameInfo), as in Snow Blind.
//
// Since 2026-12-22 in the new studio's look (the user: "this is the new ui"; Downloads/Bet
// Panel-project(3).zip): the same design with its green now blue (ACCENT) and the new studio's mark, a
// fishing float, on the bonus key (buyKeyArt). Sizes are unchanged.

const OUTLINE = 0x0a0a0c;
const PANEL = 0x232227;
const BUTTON = 0x34333a;
const WHITE = 0xffffff;
const CREAM = 0xf1ece1;
const LABEL = 0xb8b4c6;
const BLACK = 0x000000;
// the new studio's blue (the design's accent), on the keys and in the menus (ACCENT_CSS)
const ACCENT = 0x2d9cff;

// outlines are drawn in a button's own units, before it is scaled to its size on the bar: these come
// out about 3 px around the small buttons and 4 px around the spin and buy bonus discs
const BUTTON_OUTLINE = 6.8;
const SPIN_OUTLINE = 5;
const BUY_BONUS_OUTLINE = 4.1;

// the loading screen's bar in the same colours: a charcoal track in a near-black outline, filling cream
export const loadingBarTheme: LoadingBarTheme = {
	...LOADING_BAR_THEME_CLEAN,
	outline: OUTLINE,
	outlineWidth: 4,
	track: PANEL,
	trackAlpha: 1,
	fill: CREAM,
	fillShade: 0xd9d3c6,
	shadowAlpha: 0,
	percent: undefined,
};

export const uiTheme: UiTheme = {
	...UI_THEME_CLEAN,
	button: {
		...UI_THEME_CLEAN.button,
		fill: BUTTON,
		fillHovered: 0x403f47,
		fillPressed: 0x2a2930,
		fillActive: CREAM,
		fillDisabled: 0x2a2930,
		icon: WHITE,
		iconActive: PANEL,
		iconDisabled: 0x77757f,
	},
	// a dark spin disc with a white arrow
	spin: {
		...UI_THEME_CLEAN.spin,
		fill: 0x26252a,
		fillHovered: 0x302f35,
		fillPressed: 0x1d1c20,
		fillDisabled: 0x3a3940,
		icon: WHITE,
		outline: OUTLINE,
		outlineWidth: SPIN_OUTLINE,
	},
	// the panels charcoal, greyish lilac labels over white amounts
	label: { panel: PANEL, panelAlpha: 1, label: LABEL, value: WHITE },
	outline: OUTLINE,
	outlineDisabled: OUTLINE,
	outlineWidth: BUTTON_OUTLINE,
	outlineAlpha: 1,
	panelCornerRadius: 0.21,
	shadow: { color: BLACK, highlight: { color: WHITE, alpha: 0.09 } },
	panelBar: {
		outlineWidth: 4,
		divider: 0x36353c,
		well: { fill: 0x111014, border: 0x2e2d33 },
		betWell: 0x131216,
		betLevel: { track: 0x2d2c33, fill: CREAM },
		win: 0xffd34d,
	},
	// the design's keys everywhere: on wide and almost square screens its control bar; on phones held
	// upright a slab of the amounts and the bet over the spin row and a well of menu and sound (in the
	// bonus the keys fold away and the bet's well shows the free spins' count); held sideways (and the
	// miniplayer) a slab right across the bottom and the spin keys in a column on the right
	layouts: {
		desktop: LayoutDesktopKeys,
		// (the phone's keys where the almost square screen is taller than wide: a phone with a short screen,
		// 2026-12-21)
		tablet: LayoutTabletKeys,
		portrait: LayoutPortraitKeys,
		landscape: LayoutLandscapeKeys,
	},
	// the buy bonus button where it isn't a key (no layout here has one: the keys' has the design's art,
	// keys.buyBonusArt): the UI's own icon, white on charcoal
	buyBonus: {
		fill: 0x2c2b31,
		fillHovered: 0x37363d,
		fillPressed: PANEL,
		icon: WHITE,
		ring: { color: OUTLINE, width: BUY_BONUS_OUTLINE },
		// while a bet mode is switched on, it is a white X on the UI's grey that switches it off
		offWhileOn: { fill: BUTTON, fillHovered: 0x403f47, fillPressed: 0x2a2930, icon: WHITE },
	},
	// the control bar's keys, slab and text, as the design: grey keys (#3A4154) and blue ones (+, spin,
	// buy bonus, auto spin running) in near-black slots with a black drop, turbo yellow while it is on,
	// a slate slab with a lighter edge, near-black wells, Lilita One (loaded in assets), greyish-blue
	// labels, white amounts and a win in the turbo's yellow (the design has no win)
	keys: {
		slot: 0x0a0c0f,
		drop: BLACK,
		face: 0x3a4154,
		icon: WHITE,
		iconOff: 0x8b95a8,
		accent: ACCENT,
		accentIcon: 0x0a0c0f,
		turbo: 0xffc93c,
		buyBonusArt: 'buyKeyArt',
		panel: 0x1b1f2a,
		edge: 0x2c3242,
		lip: 0x05070a,
		well: 0x12151c,
		font: { family: 'Lilita One', weight: '400' },
		label: 0x7c86a0,
		value: WHITE,
		win: 0xffc93c,
		// the music and sound keys' volume sliders (the user, 2026-12-23: "theres reworked volume sliders add them";
		// Downloads/Bet Panel-project(4).zip, its "Volume sliders")
		volume: { fill: ACCENT, knob: WHITE, icon: 0xc9d1db, iconOff: 0x6b7488 },
	},
	// mute music and mute sounds buttons beside the menu button, instead of the menu's sound switch
	muteButtons: true,
	// the space bar does exactly what the spin button does (Engine's guideline 228)
	spaceHoldSpins: false,
	hideSoundSwitch: true,
	// no settings menu: the mute buttons have volume sliders
	hideSettings: true,
	// the rules (GameInfo) hold the pay table too, so the menu key opens them straight away, as in Snow
	// Blind (the user, 2026-12-15)
	hidePayTable: true,
};

// The menus as the user's Bet Panel design (2026-12-15, Downloads/Bet Panel-project.zip: its "Game-style
// bet bar" and "Super Boost card"): chunky slate slabs (#1B1F2A, a #2C3242 edge, a hard dark drop),
// recessed wells (#12151C), Lilita One for titles, amounts and buttons, Inter for the words, greyish-blue
// labels, raised blue buttons in dark slots (green until the new studio's look, see above). The game shows
// sharp behind them, dimmed (the user: "you can see the game in the background", then "make background
// slightly darker"); the buy menu's cards are the wide ones (Game's bonusCardLayout 'wide', each in its own
// colour: betModes BONUS_COLORS), the balance and bet panel the wells one, in the UI bar's place (it fades
// out: Game).
const SLAB = '#1B1F2A';
const WELL = '#12151C';
const EDGE = '#2C3242';
const DARK = '#0A0C0F';
const ACCENT_CSS = '#2D9CFF';
const YELLOW = '#FFD60A';
const MENU_LABEL = '#7C86A0';
const SLAB_BORDER = `0.1875rem solid ${EDGE}`;
const SLAB_SHADOW = '0 0.3125rem 0 #05070A, inset 0 -0.25rem 0 rgba(0, 0, 0, 0.3)';

export const uiHtmlTheme: UiHtmlTheme = {
	...UI_HTML_THEME_CLEAN,
	font: {
		body: `'Inter', ${UI_FONT_FAMILY}`,
		heading: "'Lilita One', system-ui, sans-serif",
		headingWeight: 400,
		headingTransform: 'uppercase',
	},
	text: { ...UI_HTML_THEME_CLEAN.text, muted: MENU_LABEL },
	backdrop: 'rgba(0, 0, 0, 0.5)',
	backdropBlur: '0px',
	panel: {
		...UI_HTML_THEME_CLEAN.panel,
		background: SLAB,
		border: SLAB_BORDER,
		radius: '1.125rem',
		shadow: SLAB_SHADOW,
		// the rules (the only solid panel) lie straight on the blurred game, as in Snow Blind (the user,
		// 2026-12-15: "make the rules see-through like snow blind"): no panel behind them, and Snow
		// Blind's darker backdrop and blur for them alone (the other menus keep the game sharp)
		solidBackground: 'transparent',
		solidBorder: 'none',
		solidShadow: 'none',
		solidBorderImage: 'none',
		solidBackdrop: 'rgba(0, 0, 0, 0.65)',
		solidBackdropBlur: '30px',
	},
	card: {
		...UI_HTML_THEME_CLEAN.card,
		background: SLAB,
		border: SLAB_BORDER,
		radius: '1.125rem',
		shadow: SLAB_SHADOW,
		// what a bonus does, on its card and its confirm: white, not the design's grey #A3ACBE (the user,
		// 2026-12-19: "make the text that explains white")
		text: '#FFFFFF',
	},
	meter: { filled: ACCENT_CSS, empty: '#3A4154' },
	dock: {
		...UI_HTML_THEME_CLEAN.dock,
		layout: 'wells',
		panel: SLAB,
		background: WELL,
		label: MENU_LABEL,
		wells: { edge: EDGE, outline: DARK, fill: ACCENT_CSS, up: ACCENT_CSS, down: '#3A4154' },
	},
	// option buttons, round +/- and the close button: the minus key's grey
	control: {
		...UI_HTML_THEME_CLEAN.control,
		background: '#2A2F3B',
		backgroundHovered: '#3A4154',
		border: `0.125rem solid ${DARK}`,
		selectedBackground: ACCENT_CSS,
		selectedText: DARK,
	},
	// buying yellow (the design's Free Spins card, BUY), switching a mode on blue (its Super Boost card,
	// ACTIVATE); dark letters on both
	accent: {
		...UI_HTML_THEME_CLEAN.accent,
		background: YELLOW,
		backgroundHovered: '#FFE04D',
		color: ACCENT_CSS,
		text: DARK,
	},
	activate: {
		...UI_HTML_THEME_CLEAN.activate,
		background: ACCENT_CSS,
		backgroundHovered: '#48A9FF',
		color: ACCENT_CSS,
		text: DARK,
	},
	// the confirm dialog's CANCEL
	danger: '#F25555',
};
