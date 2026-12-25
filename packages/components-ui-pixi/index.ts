import UI from './src/components/UI.svelte';
import UiGameName from './src/components/UiGameName.svelte';
// a bottom bar of panels, for a theme's `layouts`
import LayoutDesktopBar from './src/components/LayoutDesktopBar.svelte';
// the controls on boxes in the two bottom corners and the win in the middle, for a theme's `layouts`
import LayoutDesktopCorners from './src/components/LayoutDesktopCorners.svelte';
// a chunky panel right across the bottom with the win and the bet in wells and a spin disc, for a
// theme's `layouts` (its look: UiTheme.shadow and UiTheme.panelBar)
import LayoutDesktopPanel from './src/components/LayoutDesktopPanel.svelte';
// the user's Bet Panel design's control bar: a buy bonus key and a slab of raised keys, the bet as a
// slider, for a theme's `layouts` (its look: UiTheme.keys)
import LayoutDesktopKeys from './src/components/LayoutDesktopKeys.svelte';
// the same keys and slab for phones: upright (LayoutPortraitBar's rows and space) and sideways
// (LayoutLandscapeBar's places), for a theme's `layouts`
import LayoutPortraitKeys from './src/components/LayoutPortraitKeys.svelte';
import LayoutLandscapeKeys from './src/components/LayoutLandscapeKeys.svelte';
// on almost square screens: the phone's keys where taller than wide, the control bar otherwise
import LayoutTabletKeys from './src/components/LayoutTabletKeys.svelte';
// for tall screens: a panel of amounts, the spin row and a pill of menu and sound, for a theme's
// `layouts`
import LayoutPortraitBar from './src/components/LayoutPortraitBar.svelte';
// for small wide screens: a bar along the bottom and a column of spin buttons, for a theme's
// `layouts`
import LayoutLandscapeBar from './src/components/LayoutLandscapeBar.svelte';

// the bet bar's round button face (shadow, outline, highlight, icon), for a game's own buttons to
// match; it takes its look from the theme given to setUiTheme in a component above it
import UiThemeButtonFace from './src/components/UiThemeButtonFace.svelte';
// the bet bar's icons on their own, drawn in code in any colour and size
import UiIcon from './src/components/UiIcon.svelte';

import messagesMap from './src/i18n/messagesMap';
import { i18nDerived } from './src/i18n/i18nDerived';

export * from './src/types';
export type { UiTheme, UiLayoutType } from './src/theme';
export { UI_THEME_CLEAN } from './src/themeClean';
export { setUiTheme } from './src/theme';
export type { UiIconName } from './src/components/UiIcon.svelte';
export { PORTRAIT_UI_HEIGHT, PORTRAIT_PANEL_FOLD } from './src/constants';
// where LayoutDesktopBar's bar is, for games to place things on or around it
export { getDesktopBarBounds } from './src/desktopBar';
// where LayoutDesktopPanel's bar is, for games to place things on or around it
export { getDesktopPanelBounds } from './src/desktopPanel';
// where LayoutDesktopKeys' bar is, for games to place things on or around it
export { getDesktopKeysBounds } from './src/desktopKeys';
// where LayoutLandscapeBar's bar and spin buttons are, for games to fit their board around them
export { getLandscapeBarBounds } from './src/landscapeBar';
// where LayoutPortraitKeys' keys are (as wide as the screen at its bottom), and which screens get them,
// for games to fit their board above them
export { getPortraitKeys, usePortraitKeys, PORTRAIT_KEYS, portraitKeysFold } from './src/phoneKeys.svelte';

export {
	messagesMap,
	i18nDerived,
	UI,
	UiGameName,
	UiThemeButtonFace,
	UiIcon,
	LayoutDesktopBar,
	LayoutDesktopCorners,
	LayoutDesktopPanel,
	LayoutDesktopKeys,
	LayoutPortraitKeys,
	LayoutLandscapeKeys,
	LayoutTabletKeys,
	LayoutPortraitBar,
	LayoutLandscapeBar,
};
