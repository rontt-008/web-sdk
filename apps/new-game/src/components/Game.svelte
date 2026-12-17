<script lang="ts">
	import { onMount } from 'svelte';
	import { Tween } from 'svelte/motion';

	import { CanvasResolution, EnablePixiExtension } from 'components-pixi';
	import { EnableHotkey } from 'components-shared';
	import { MainContainer } from 'components-layout';
	import { App, Container } from 'pixi-svelte';
	import { stateModal } from 'state-shared';

	import { UI, UiGameName } from 'components-ui-pixi';
	import { GameVersion, Modals } from 'components-ui-html';

	import { getContext } from '../game/context';
	import { uiTheme, uiHtmlTheme } from '../game/uiTheme';
	import { setBetModeMeta, BONUS_COLORS } from '../game/betModes';
	import BonusArt from './BonusArt.svelte';
	import GameInfo from './GameInfo.svelte';
	import EnableSound from './EnableSound.svelte';
	import EnableGameActor from './EnableGameActor.svelte';
	import ResumeBet from './ResumeBet.svelte';
	import Sound from './Sound.svelte';
	import Background from './Background.svelte';
	import LoadingScreen from './LoadingScreen.svelte';
	import Mascot from './Mascot.svelte';
	import BoardFrame from './BoardFrame.svelte';
	import Board from './Board.svelte';
	import TumbleBoard from './TumbleBoard.svelte';
	import GlobalMultiplier from './GlobalMultiplier.svelte';
	import HitWin from './HitWin.svelte';
	import BoardContainer from './BoardContainer.svelte';
	import Anticipations from './Anticipations.svelte';
	import Win from './Win.svelte';
	import FreeSpinIntro from './FreeSpinIntro.svelte';
	import FreeSpinCounter from './FreeSpinCounter.svelte';
	import FreeSpinOutro from './FreeSpinOutro.svelte';
	import Transition from './Transition.svelte';

	const context = getContext();

	setBetModeMeta();

	// the UI bar fades out under the buy bonus menu and its confirm dialog: the menu's own balance and
	// bet panel takes its place, and the board shows sharp behind the cards
	const buyMenuOpen = $derived(['buyBonus', 'buyBonusConfirm'].includes(stateModal.modal?.name ?? ''));
	const uiAlpha = new Tween(1, { duration: 200 });
	$effect(() => {
		uiAlpha.target = buyMenuOpen ? 0 : 1;
	});

	onMount(() => (context.stateLayout.showLoadingScreen = true));

	// the mascot stands right of the board only on wide screens (Mascot), so it is loaded once the
	// screen is one
	$effect(() => {
		if (context.stateLayoutDerived.layoutType() === 'desktop') {
			context.stateApp.loadLazyAssets(['mascot']);
		}
	});

	context.eventEmitter.subscribeOnMount({
		buyBonusConfirm: () => {
			stateModal.modal = { name: 'buyBonusConfirm' };
		},
	});
</script>

<App>
	<EnableSound />
	<EnableHotkey />
	<EnableGameActor />
	<EnablePixiExtension />
	<!-- drawn at 2x on 1x screens: the control bar's keys were stepped at the edges (the user: "why is
	this so pixelated") -->
	<CanvasResolution min={2} />

	<Background />

	{#if context.stateLayout.showLoadingScreen}
		<LoadingScreen onloaded={() => (context.stateLayout.showLoadingScreen = false)} />
	{:else}
		<ResumeBet />
		<!--
			The reason why <Sound /> is rendered after clicking the loading screen:
			"Autoplay with sound is allowed if: The user has interacted with the domain (click, tap, etc.)."
			Ref: https://developer.chrome.com/blog/autoplay
		-->
		<Sound />

		<MainContainer>
			<Mascot />
		</MainContainer>

		<!-- the board's frame: its panel behind the symbols, its wood over them (BoardFrame); each in its own
		 container, as the board's symbols are mounted again after boardHide (added last to their parent) -->
		<MainContainer>
			<BoardFrame layer="panel" />
		</MainContainer>

		<!-- the reels, and the board as it tumbles after a hit (drawn instead of them meanwhile) -->
		<MainContainer>
			<Board />
			<TumbleBoard />
		</MainContainer>

		<MainContainer>
			<BoardFrame layer="wood" />
		</MainContainer>

		<!-- the multiplier in the frame's sign -->
		<GlobalMultiplier />

		<MainContainer>
			<BoardContainer>
				<Anticipations />
			</BoardContainer>
		</MainContainer>

		<!-- the user's Bet Panel design's keys (see uiTheme) -->
		<Container alpha={uiAlpha.current}>
			<UI theme={uiTheme}>
				{#snippet gameName()}
					<UiGameName name="NEW GAME" />
				{/snippet}
				<!-- no logo yet -->
				{#snippet logo()}{/snippet}
			</UI>
		</Container>
		<HitWin />
		<Win />
		<FreeSpinIntro />
		{#if ['desktop', 'landscape'].includes(context.stateLayoutDerived.layoutType())}
			<FreeSpinCounter />
		{/if}
		<FreeSpinOutro />
		<Transition />
	{/if}
</App>

<!-- the menus in the UI's black; a replay's card waits for the loading screen to be pressed. The buy
 bonus menu's cards are the wide ones, dark, each in its own colour, with the game sharp behind them
 (the user, 2026-12-15: "really clean and modern but dark and you can see the game in the background") -->
<Modals
	theme={uiHtmlTheme}
	hideReplayCard={context.stateLayout.showLoadingScreen}
	bonusCardLayout="wide"
	bonusColors={BONUS_COLORS}
>
	{#snippet version()}
		<GameVersion version="0.0.0" />
	{/snippet}
	{#snippet bonusArt(betModeData)}
		<BonusArt {betModeData} />
	{/snippet}
	{#snippet gameRules()}
		<GameInfo />
	{/snippet}
</Modals>
