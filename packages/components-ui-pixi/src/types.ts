import type { Snippet } from 'svelte';

import type { ButtonProps } from 'components-pixi';

export type EmitterEventUi =
	| { type: 'hotKeySpace' }
	| { type: 'hotKeyEscape' }
	| { type: 'stopButtonClick' }
	| { type: 'stopButtonEnable' }
	// the spin button can't stop (or hurry) the round now: disabled as after a stop, till stopButtonEnable
	// (without the stop's turbo)
	| { type: 'stopButtonDisable' }
	| { type: 'uiShow' }
	| { type: 'uiHide' }
	| { type: 'drawerUnfold' }
	| { type: 'drawerFold' }
	| { type: 'drawerButtonShow' }
	| { type: 'drawerButtonHide' }
	// sound
	| { type: 'soundBetMode'; betModeKey: string }
	| { type: 'soundPressGeneral' }
	| { type: 'soundPressBet' }
	// bet services
	| { type: 'resumeBet' }
	| { type: 'autoBet' }
	| { type: 'bet' };

export type ButtonIcon =
	| 'decrease'
	| 'increase'
	| 'menu'
	| 'turbo'
	| 'autoSpin'
	| 'payTable'
	| 'info'
	| 'settings'
	| 'soundOn'
	| 'soundOff'
	| 'menuExit';

// with a theme that has `keys`: a raised key in a dark slot instead of the round button, its corners
// rounded ('square', or 'bet': the desktop bar's bigger - and +) or round, see keys.ts
export type UiKeyShape = 'square' | 'round' | 'bet';

// what a layout can pass to a round button
export type UiButtonOptions = Partial<Omit<ButtonProps, 'children'>> & {
	// with a theme: the icon alone, without its circle, for a button on a panel (a circle shows behind
	// it while hovered, and while it is switched on)
	bare?: boolean;
	key?: UiKeyShape;
	// a key in the theme's accent colour (like + beside the bet)
	accent?: boolean;
	// a key's face while it is switched on, instead of the accent colour (turbo's)
	activeFace?: number;
};

// what a layout can pass to the spin and buy bonus buttons: `key`, the theme's raised key (see
// UiTheme.keys) instead of the disc
export type UiBigButtonOptions = Partial<Omit<ButtonProps, 'children'>> & { key?: boolean };

// what a layout can pass to the balance, win and bet
export type UiLabelOptions = {
	stacked?: boolean;
	// with a theme: without its own pill, for a label on a panel. The label sits over the value, both
	// lined up on one side (or the middle) of a box this wide (they shrink to fit it); the label is
	// drawn from there, centred vertically. `outline`: both outlined in the panel's colour, for a
	// label on the game's art instead of a panel.
	plain?: {
		width: number;
		align: 'left' | 'right' | 'center';
		outline?: boolean;
		// in the theme's keys font (UiTheme.keys) at these px sizes, `gap` between them; `row`: the label
		// at the left of the box and the value at its right, on one line (they share a baseline)
		keys?: { label: number; value: number; gap: number; row?: boolean };
	};
};

export type LayoutUiProps = {
	gameName: Snippet;
	logo: Snippet;
	amountBalance: Snippet<[UiLabelOptions]>;
	amountWin: Snippet<[UiLabelOptions]>;
	amountBet: Snippet<[UiLabelOptions]>;
	buttonBuyBonus: Snippet<[UiBigButtonOptions]>;
	buttonBet: Snippet<[UiBigButtonOptions]>;
	buttonTurbo: Snippet<[UiButtonOptions]>;
	buttonAutoSpin: Snippet<[UiButtonOptions]>;
	// `arrow` draws an up / down arrow instead of a plus / minus
	buttonIncrease: Snippet<[UiButtonOptions & { arrow?: boolean }]>;
	buttonDecrease: Snippet<[UiButtonOptions & { arrow?: boolean }]>;
	buttonMenu: Snippet<[UiButtonOptions]>;
	buttonMenuClose: Snippet<[UiButtonOptions]>;
	buttonPayTable: Snippet<[UiButtonOptions]>;
	buttonGameRules: Snippet<[UiButtonOptions]>;
	buttonSettings: Snippet<[UiButtonOptions]>;
	buttonSoundSwitch: Snippet<[UiButtonOptions]>;
	buttonMuteMusic: Snippet<[UiButtonOptions]>;
	buttonMuteSounds: Snippet<[UiButtonOptions]>;
};
