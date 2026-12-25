import {
	UI_THEME_CLEAN,
	LayoutDesktopKeys,
	LayoutPortraitKeys,
	LayoutLandscapeKeys,
	type UiTheme,
} from 'components-ui-pixi';
import { UI_HTML_THEME_CLEAN, type UiHtmlTheme } from 'components-ui-html';
import { UI_FONT_FAMILY } from 'constants-shared/fonts';

// The user's Bet Panel design (their claude.ai canvas, as it was on 2026-12-23): its "Game control bar" on
// every screen, raised keys in dark slots on a slate slab (keys below), and its buy cards, confirm dialog
// and bet panel for the menus (uiHtmlTheme). Built from the shared key layouts New Game uses
// (apps/new-game uiTheme), in the canvas's current colours: blue where New Game is green. The rest of
// uiTheme (charcoal buttons, outlines) is for what the key layouts don't draw as keys (the replay's).

const OUTLINE = 0x0a0a0c;
const PANEL = 0x232227;
const BUTTON = 0x34333a;
const WHITE = 0xffffff;
const CREAM = 0xf1ece1;
const LABEL = 0xb8b4c6;
const BLACK = 0x000000;

// outlines are drawn in a button's own units, before it is scaled to its size on the bar: these come
// out about 3 px around the small buttons and 4 px around the spin and buy bonus discs
const BUTTON_OUTLINE = 6.8;
const SPIN_OUTLINE = 5;
const BUY_BONUS_OUTLINE = 4.1;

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
	// the design's keys everywhere: on wide and almost square screens its control bar, on phones the
	// shared versions of it for upright and sideways
	layouts: {
		desktop: LayoutDesktopKeys,
		tablet: LayoutDesktopKeys,
		portrait: LayoutPortraitKeys,
		landscape: LayoutLandscapeKeys,
	},
	// the buy bonus button where it isn't a key (the replay); while a boost or the feature spin is on, an X that switches it off
	// (as a key, a grey one)
	buyBonus: {
		fill: 0x2c2b31,
		fillHovered: 0x37363d,
		fillPressed: PANEL,
		icon: 0xd3140c,
		ring: { color: OUTLINE, width: BUY_BONUS_OUTLINE },
		offWhileOn: { fill: BUTTON, fillHovered: 0x403f47, fillPressed: 0x2a2930, icon: WHITE },
	},
	// the control bar's keys, slab and text, as the design: grey keys and blue ones (+, spin, buy bonus,
	// auto spin running) in near-black slots, turbo yellow while it is on, near-black wells, Lilita One
	// (loaded in assets). The design has no win: it is in the turbo's yellow
	keys: {
		slot: 0x0a0c0f,
		drop: BLACK,
		face: 0x3a4154,
		icon: WHITE,
		iconOff: 0x8b95a8,
		accent: 0x2d9cff,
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
	},
	// mute music and mute sounds buttons beside the menu button, instead of the menu's sound switch
	muteButtons: true,
	// the space bar does exactly what the spin button does (Engine's guideline 228)
	spaceHoldSpins: false,
	hideSoundSwitch: true,
	// no settings menu: the mute buttons have volume sliders
	hideSettings: true,
	// no pay table yet: the game has no pays (as in Crystal Hollows, the rules can hold them later)
	hidePayTable: true,
};

// The menus as the same design: chunky slate slabs with a hard dark drop, recessed wells, Lilita One for
// titles, amounts and buttons, Inter for the words. The game shows sharp behind them, dimmed; the buy
// menu's cards are the wide ones (Game's bonusCardLayout 'wide'), and its balance and bet panel takes the
// UI bar's place (it fades out: Game).
const SLAB = '#1B1F2A';
const WELL = '#12151C';
const EDGE = '#2C3242';
const DARK = '#0A0C0F';
const BLUE = '#2D9CFF';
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
		// the rules (the only solid panel) lie straight on the darkened, blurred game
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
		text: '#A3ACBE',
	},
	meter: { filled: BLUE, empty: '#3A4154' },
	dock: {
		...UI_HTML_THEME_CLEAN.dock,
		layout: 'wells',
		panel: SLAB,
		background: WELL,
		label: MENU_LABEL,
		wells: { edge: EDGE, outline: DARK, fill: BLUE, up: BLUE, down: '#3A4154' },
	},
	// option buttons, round +/- and the close button: the minus key's grey
	control: {
		...UI_HTML_THEME_CLEAN.control,
		background: '#2A2F3B',
		backgroundHovered: '#3A4154',
		border: `0.125rem solid ${DARK}`,
		selectedBackground: BLUE,
		selectedText: DARK,
	},
	// buying yellow (the design's Free Spins card, BUY), switching a boost on blue (its Super Boost card,
	// ACTIVATE); dark letters on both
	accent: {
		...UI_HTML_THEME_CLEAN.accent,
		background: YELLOW,
		backgroundHovered: '#FFE04D',
		color: BLUE,
		text: DARK,
	},
	activate: {
		...UI_HTML_THEME_CLEAN.activate,
		background: BLUE,
		backgroundHovered: '#57B1FF',
		color: BLUE,
		text: DARK,
	},
	// the confirm dialog's CANCEL
	danger: '#F25555',
};
