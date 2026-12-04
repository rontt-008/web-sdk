<script lang="ts">
	import { onMount } from 'svelte';

	import { EnablePixiExtension } from 'components-pixi';
	import { EnableHotkey } from 'components-shared';
	import { MainContainer, OnPressFullScreen } from 'components-layout';
	import { App } from 'pixi-svelte';
	import { stateModal } from 'state-shared';

	import { UI, UiGameName } from 'components-ui-pixi';
	import { GameVersion, Modals } from 'components-ui-html';

	import { getContext } from '../game/context';
	import { setBetModeMeta } from '../game/betModes';
	import { uiTheme, uiHtmlTheme } from '../game/uiTheme';
	import EnableSound from './EnableSound.svelte';
	import EnableGameActor from './EnableGameActor.svelte';
	import ResumeBet from './ResumeBet.svelte';
	import Sound from './Sound.svelte';
	import Background from './Background.svelte';
	import Snowman from './Snowman.svelte';
	import Logo from './Logo.svelte';
	import LoadingScreen from './LoadingScreen.svelte';
	import BoardFrame from './BoardFrame.svelte';
	import Board from './Board.svelte';
	import TumbleBoard from './TumbleBoard.svelte';
	import WinAmounts from './WinAmounts.svelte';
	import IceBlocks from './IceBlocks.svelte';
	import IceMultipliers from './IceMultipliers.svelte';
	import Anticipations from './Anticipations.svelte';
	import Win from './Win.svelte';
	import FreeSpinIntro from './FreeSpinIntro.svelte';
	import FreeSpinCounter from './FreeSpinCounter.svelte';
	import FreeSpinOutro from './FreeSpinOutro.svelte';
	import SnowTransition from './SnowTransition.svelte';

	const context = getContext();

	// the buy menu's booster, snap spin and three buys (not the SDK's sample modes)
	setBetModeMeta();

	onMount(() => (context.stateLayout.showLoadingScreen = true));

	// while any reel spins (an anticipation too), a press on the screen stops them all as the spin button
	// does (Board), without stopping autoplay
	const reelsSpinning = $derived(
		context.stateGame.board.some((reel) => reel.reelState.motion !== 'stopped'),
	);

	// the snowman stands beside the board only on wide screens (Snowman), so it is loaded once the
	// screen is one
	$effect(() => {
		if (context.stateLayoutDerived.layoutType() === 'desktop') {
			context.stateApp.loadLazyAssets(['snowman']);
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

		<!-- the logo at the top left (wide screens), and the snowman on the cliff right of the board,
		behind the frame -->
		<MainContainer>
			<Logo />
			<Snowman />
		</MainContainer>

		<!-- the symbols between the frame's panel and its ice -->
		<MainContainer>
			<BoardFrame layer="panel" />
		</MainContainer>

		<MainContainer>
			<Board />
			<TumbleBoard />
			<Anticipations />
		</MainContainer>

		<MainContainer>
			<BoardFrame layer="ice" />
		</MainContainer>

		<!-- what each win pays, over the board while its symbols go -->
		<MainContainer>
			<WinAmounts />
		</MainContainer>

		<!-- the ice blocks M drop on symbols, falling from the top of the screen over the frame; the slots in
		the frame's top ice (the spin's win, the multiplier), the ice multipliers -->
		<MainContainer>
			<IceBlocks />
			<IceMultipliers />
		</MainContainer>

		<!-- a press anywhere but on the UI (above it) while the reels spin skips the spin -->
		{#if reelsSpinning}
			<OnPressFullScreen
				onpress={() => context.eventEmitter.broadcast({ type: 'stopButtonClick' })}
			/>
		{/if}

		<!-- Crystal Hollows' charcoal UI, without its custom bonus art (see uiTheme) -->
		<UI theme={uiTheme}>
			<!-- the name at the top left where the logo isn't shown (it is on wide screens, Logo) -->
			{#snippet gameName()}
				{#if !context.stateGameDerived.logoLayout().shown}
					<UiGameName name="COLD SNAP" />
				{/if}
			{/snippet}
			<!-- no logo in the UI's corner (the game draws its own, Logo) -->
			{#snippet logo()}{/snippet}
		</UI>
		<Win />
		<FreeSpinIntro />
		{#if ['desktop', 'landscape'].includes(context.stateLayoutDerived.layoutType())}
			<FreeSpinCounter />
		{/if}
		<FreeSpinOutro />
		<!-- the snowy gale into and out of the free spins, over everything -->
		<SnowTransition />
	{/if}
</App>

<!-- the menus in the UI's black; a replay's card waits for the loading screen to be pressed -->
<Modals theme={uiHtmlTheme} hideReplayCard={context.stateLayout.showLoadingScreen}>
	{#snippet version()}
		<GameVersion version="0.0.0" />
	{/snippet}
</Modals>
