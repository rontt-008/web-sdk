<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { BetModeData } from 'state-shared';

	import ModalError from './ModalError.svelte';
	import ModalBetMenu from './ModalBetMenu.svelte';
	import ModalBuyBonus from './ModalBuyBonus.svelte';
	import ModalBuyBonusConfirm from './ModalBuyBonusConfirm.svelte';
	import ModalAutoSpin from './ModalAutoSpin.svelte';
	import ModalAutoSpinMessage from './ModalAutoSpinMessage.svelte';
	import ModalPayTable from './ModalPayTable.svelte';
	import ModalGameRules from './ModalGameRules.svelte';
	import ModalSettings from './ModalSettings.svelte';
	import ModalReplay from './ModalReplay.svelte';
	import { UI_HTML_THEME_CLEAN, uiHtmlThemeStyle, type UiHtmlTheme } from '../theme';

	type Props = {
		version: Snippet;
		// the look of every menu; UI_HTML_THEME_CLEAN when left out
		theme?: UiHtmlTheme;
		// a picture for each bonus in the buy bonus menu and its confirm dialog
		bonusArt?: Snippet<[BetModeData]>;
		// the game's own card for each bonus in the buy bonus menu, instead of the default one; it
		// gets the bonus's levels (the bet mode, then the modes whose parent it is) and whether another
		// card has levels, and does what the default card does with createBonusCard
		bonusCard?: Snippet<[{ levels: BetModeData[]; levelRow: boolean }]>;
		// played over the game once a bonus is bought (confirmed), before it starts; it gets the
		// bonus and calls start when the bonus should begin (it begins anyway after 5 seconds)
		bonusBought?: Snippet<[{ betModeData: BetModeData; start: () => void }]>;
		// a CANCEL button joined to the left of CONFIRM in the buy bonus confirm dialog
		cancelButton?: boolean;
		// the game's own buy bonus confirm dialog, instead of the default one (in the same popup); it
		// gets the bonus and what its CONFIRM and CANCEL do
		bonusConfirm?: Snippet<[{ betModeData: BetModeData; confirm: () => void; cancel: () => void }]>;
		// bet modes the buy bonus menu leaves out, e.g. ones the game switches on elsewhere
		hiddenBetModes?: string[];
		// the buy bonus menu's cards in one row that slides sideways (arrows, the wheel, dragging,
		// swiping), as tall as fits, instead of rows shrunk to fit: for big cards or many bonuses
		bonusSlider?: boolean;
		// the buy bonus menu's cards always this many a row (e.g. 3 for six bonuses as 3 over 3),
		// instead of as many as fits them biggest
		bonusColumns?: number;
		// at most this many of them a row (e.g. 3 for six bonuses: 3 over 3 on every wide screen, where all
		// six would fit in one row), fewer only where that makes them clearly bigger: 2 on a phone held upright
		bonusMaxColumns?: number;
		// the menus take the same share of every screen: they grow with one bigger than 1280x720 (where they
		// are the size they were designed at), as the game does, and in the smallest player (400x225) the
		// 'wells' dock's keys shrink with the dock, for bigger cards; left out, they look small on a big screen
		scaleWithScreen?: boolean;
		// the default buy bonus card's shape: 'tall' (the picture between the name and the price) or
		// 'wide' (the picture on the left under the name, volatility bolts, words, price and button
		// on the right), and each bonus's own colour on the wide card, by bet mode
		bonusCardLayout?: 'tall' | 'wide';
		bonusColors?: Record<string, string>;
		// a cover picture's URL for each bonus on the wide card (filling its picture's well, under its
		// name) and its confirm (filling its picture's box), by bet mode
		bonusCovers?: Record<string, string>;
		// bonusArt is drawn as big as its box is (cqh; without covers it always may be), so on a low
		// window the wide cards' confirm keeps more room for it
		bonusArtFits?: boolean;
		// the game's pay table (symbols, paylines) and rules (features, RTP); placeholders when left out
		payTable?: Snippet;
		gameRules?: Snippet;
		// keeps a replay's opening card away, e.g. while the game's loading screen is up
		hideReplayCard?: boolean;
		// the game's own menus, in the same theme (build them from the exported Popup pieces and open
		// them with stateModal.modal = { name: 'game', id })
		children?: Snippet;
	};

	const props: Props = $props();

	// (on the page itself: its font size is every menu's rem)
	$effect(() => {
		if (!props.scaleWithScreen) return;
		const page = document.documentElement;
		page.classList.add('ui-menus-scale');
		return () => page.classList.remove('ui-menus-scale');
	});
</script>

<div class="ui-html-theme" style={uiHtmlThemeStyle(props.theme ?? UI_HTML_THEME_CLEAN)}>
	<ModalError />
	<ModalBetMenu />
	<ModalBuyBonus
		bonusArt={props.bonusArt}
		bonusCard={props.bonusCard}
		hiddenBetModes={props.hiddenBetModes}
		slider={props.bonusSlider}
		columns={props.bonusColumns}
		maxColumns={props.bonusMaxColumns}
		cardLayout={props.bonusCardLayout}
		colors={props.bonusColors}
		covers={props.bonusCovers}
		dockLayout={(props.theme ?? UI_HTML_THEME_CLEAN).dock.layout}
	/>
	<ModalBuyBonusConfirm
		bonusArt={props.bonusArt}
		bonusBought={props.bonusBought}
		cancelButton={props.cancelButton}
		bonusConfirm={props.bonusConfirm}
		layout={props.bonusCardLayout}
		colors={props.bonusColors}
		covers={props.bonusCovers}
		artFits={props.bonusArtFits}
	/>
	<ModalAutoSpin />
	<ModalAutoSpinMessage />
	<ModalPayTable content={props.payTable}>
		{@render props.version()}
	</ModalPayTable>
	<ModalGameRules content={props.gameRules}>
		{@render props.version()}
	</ModalGameRules>
	<ModalSettings />
	<ModalReplay hidden={props.hideReplayCard} />
	{@render props.children?.()}
</div>

<style lang="scss">
	/* 16px on desktops, smaller on phones and small players so the menus fit the screen */
	:global(html) {
		font-size: clamp(8px, min(100vw / 26, 100vh / 30), 16px);
	}

	/* scaleWithScreen: from 1280x720 up the menus take the same share of the screen as there, and on a big
	   screen taller than wide the bonus menu's two wide cards a row (53 x 57 rem) as good as fill it */
	:global(html.ui-menus-scale) {
		font-size: clamp(8px, min(100vw / 26, 100vh / 30), max(16px, min(100vw / 80, 100vh / 45)));
	}

	@media (orientation: portrait) {
		:global(html.ui-menus-scale) {
			font-size: clamp(8px, min(100vw / 26, 100vh / 30), max(16px, min(100vw / 53, 100vh / 57)));
		}
	}

	/* only carries the theme's custom properties down to the menus */
	.ui-html-theme {
		display: contents;
	}
</style>
