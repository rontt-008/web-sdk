<script lang="ts">
	import { onMount } from 'svelte';

	import { EnablePixiExtension } from 'components-pixi';
	import { EnableHotkey } from 'components-shared';
	import { MainContainer, OnPressFullScreen } from 'components-layout';
	import { App, Container } from 'pixi-svelte';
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
	import Bird from './Bird.svelte';
	import Logo from './Logo.svelte';
	import LoadingScreen from './LoadingScreen.svelte';
	import IceBonusCard from './IceBonusCard.svelte';
	import IceConfirmCard from './IceConfirmCard.svelte';
	import BoardFrame from './BoardFrame.svelte';
	import Board from './Board.svelte';
	import TumbleBoard from './TumbleBoard.svelte';
	import WinAmounts from './WinAmounts.svelte';
	import IceBlocks from './IceBlocks.svelte';
	import IceMultipliers from './IceMultipliers.svelte';
	import FrostPulses from './FrostPulses.svelte';
	import Anticipations from './Anticipations.svelte';
	import Win from './Win.svelte';
	import FreeSpinIntro from './FreeSpinIntro.svelte';
	import FreeSpinCounter from './FreeSpinCounter.svelte';
	import FreeSpinOutro from './FreeSpinOutro.svelte';
	import SnowTransition from './SnowTransition.svelte';
	import GameInfo from './GameInfo.svelte';

	const context = getContext();

	// The clock and SNOW BLIND at the top left (UiGameName, 1.5 rem: about NAME_WIDTH px with the gap) ran
	// into the board frame on small sideways screens (the 800 x 450 and 400 x 225 popouts, Engine
	// guideline 195): where the frame starts that close to the screen's left edge and its top, only the
	// clock shows (as RuneFall on phones); the clock alone is about CLOCK_WIDTH px.
	const NAME_WIDTH = 230;
	const CLOCK_WIDTH = 70;
	const NAME_HEIGHT = 34;
	const nameShown = $derived.by(() => {
		const frame = context.stateGameDerived.frameOnScreen();
		return frame.top > NAME_HEIGHT || frame.left > NAME_WIDTH;
	});
	const clockShown = $derived.by(() => {
		const frame = context.stateGameDerived.frameOnScreen();
		return frame.top > NAME_HEIGHT || frame.left > CLOCK_WIDTH;
	});

	// the buy menu's booster, snap spin and three buys (not the SDK's sample modes)
	setBetModeMeta();

	onMount(() => (context.stateLayout.showLoadingScreen = true));

	// while any reel spins (an anticipation too), a press on the screen stops them all as the spin button
	// does (Board), without stopping autoplay
	const reelsSpinning = $derived(
		context.stateGame.board.some((reel) => reel.reelState.motion !== 'stopped'),
	);

	// the snowman stands beside the board, and the bird lands left of it in the bonus, only on wide
	// screens (Snowman, Bird), so they are loaded once the screen is one
	$effect(() => {
		if (context.stateLayoutDerived.layoutType() === 'desktop') {
			context.stateApp.loadLazyAssets(['snowman', 'bird']);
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

		<!-- the logo at the top left (wide screens), the snowman on the cliff right of the board and in
		the bonus the bird on the snow left of it, behind the frame -->
		<MainContainer>
			<Logo />
			<Snowman />
			<Bird />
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
			<!-- (over the blocks, under the multipliers' lettering) -->
			<FrostPulses />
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
				{#if !context.stateGameDerived.logoLayout().shown && clockShown}
					<UiGameName name={nameShown ? 'SNOW BLIND' : ''} />
				{/if}
			{/snippet}
			<!-- no logo in the UI's corner (the game draws its own, Logo) -->
			{#snippet logo()}{/snippet}
		</UI>
		<!-- the free spins counter under the wins' screens, so a big win's dim darkens it too (the user,
			 2026-12-10: "make the spin sign much darker during this"; it was drawn over them); in a
			 Container that is always there, so it stays under them when the layout brings it back -->
		<Container>
			{#if ['desktop', 'landscape'].includes(context.stateLayoutDerived.layoutType())}
				<FreeSpinCounter />
			{/if}
		</Container>
		<Win />
		<FreeSpinIntro />
		<FreeSpinOutro />
		<!-- the snowy gale into and out of the free spins, over everything -->
		<SnowTransition />
	{/if}
</App>

<!-- the menus in the UI's black; a replay's card waits for the loading screen to be pressed; the buy
	 bonus menu's cards are the user's ice cards (IceBonusCard), 3 over 3 (the user, 2026-12-05: "just
	 make them 2 rows 3 ontop 3 down", instead of a sliding row; 2 a row on a screen taller than wide),
	 and its confirm dialog the bonus's card, bigger, with CONFIRM (IceConfirmCard) -->
<Modals
	theme={uiHtmlTheme}
	hideReplayCard={context.stateLayout.showLoadingScreen}
	bonusColumns={context.stateLayoutDerived.layoutType() === 'portrait' ? 2 : 3}
>
	{#snippet version()}
		<GameVersion version="0.0.0" />
	{/snippet}
	{#snippet bonusCard({ levels, levelRow })}
		<IceBonusCard {levels} {levelRow} />
	{/snippet}
	{#snippet bonusConfirm({ betModeData, confirm })}
		<IceConfirmCard {betModeData} onconfirm={confirm} />
	{/snippet}
	<!-- no pay table: the rules hold the symbol wins too (see uiTheme's hidePayTable) -->
	{#snippet gameRules()}
		<GameInfo />
	{/snippet}
</Modals>
