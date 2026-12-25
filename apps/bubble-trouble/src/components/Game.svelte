<script lang="ts">
	import { onMount, untrack } from 'svelte';
	import { Tween } from 'svelte/motion';

	import { CanvasResolution, EnablePixiExtension } from 'components-pixi';
	import { EnableHotkey } from 'components-shared';
	import { MainContainer, OnPressFullScreen } from 'components-layout';
	import { App, Container } from 'pixi-svelte';
	import { stateModal } from 'state-shared';

	import { UI, UiGameName } from 'components-ui-pixi';
	import { GameVersion, Modals } from 'components-ui-html';

	import { getContext } from '../game/context';
	import { canHurry, hurrySpin } from '../game/hurry.svelte';
	import { COLORS } from '../game/constants';
	import { uiTheme, uiHtmlTheme } from '../game/uiTheme';
	import { setBetModeMeta, BONUS_COLORS, BONUS_COVERS } from '../game/betModes';
	import Background from './Background.svelte';
	import Board from './Board.svelte';
	import BoardFrame from './BoardFrame.svelte';
	import BoardWins from './BoardWins.svelte';
	import BonusArt from './BonusArt.svelte';
	import { prepareCelebration } from './Celebration.svelte';
	import EnableGameActor from './EnableGameActor.svelte';
	import EnableSound from './EnableSound.svelte';
	import FreeSpinCounter from './FreeSpinCounter.svelte';
	import FreeSpinIntro from './FreeSpinIntro.svelte';
	import FreeSpinOutro from './FreeSpinOutro.svelte';
	import FreeSpinsAdded from './FreeSpinsAdded.svelte';
	import GameInfo from './GameInfo.svelte';
	import LoadingScreen from './LoadingScreen.svelte';
	import Logo from './Logo.svelte';
	import Mascot from './Mascot.svelte';
	import ResumeBet from './ResumeBet.svelte';
	import Sound from './Sound.svelte';
	import SymbolPop from './SymbolPop.svelte';
	import Transition from './Transition.svelte';
	import Wilds from './Wilds.svelte';
	import Win from './Win.svelte';
	import WinLine from './WinLine.svelte';

	const context = getContext();

	// The clock at the top left, and the game's name where the logo isn't shown (UiGameName: at 24 px about NAME_WIDTH px from the
	// screen's left edge, the clock alone CLOCK_WIDTH): smaller where the board or the free spins count comes
	// that close to the corner, down to NAME_SMALLEST px; then only the clock, down to CLOCK_SMALLEST, or
	// neither (Engine guideline 195)
	const NAME_WIDTH = 275;
	const CLOCK_WIDTH = 85;
	const NAME_SMALLEST = 12;
	const CLOCK_SMALLEST = 12;
	const { clockSizeFor } = context.stateGameDerived;
	const nameShown = $derived(
		!context.stateGameDerived.logoLayout().shown && clockSizeFor(NAME_WIDTH) >= NAME_SMALLEST,
	);
	const clockSize = $derived(clockSizeFor(nameShown ? NAME_WIDTH : CLOCK_WIDTH));
	const clockShown = $derived(clockSize >= CLOCK_SMALLEST);

	setBetModeMeta();

	// the UI bar fades out under the bonus menu and its confirm dialog: the menu's own balance and bet panel
	// takes its place, and the board shows sharp behind the cards
	const buyMenuOpen = $derived(
		['buyBonus', 'buyBonusConfirm'].includes(stateModal.modal?.name ?? ''),
	);
	const uiAlpha = new Tween(1, { duration: 200 });
	$effect(() => {
		uiAlpha.target = buyMenuOpen ? 0 : 1;
	});

	onMount(() => (context.stateLayout.showLoadingScreen = true));

	// (before the start screen moves on: it takes a moment)
	$effect.pre(() => {
		const { loaded, pixiApplication } = context.stateApp;
		if (!loaded || !pixiApplication) return;
		untrack(() => prepareCelebration(pixiApplication.renderer, context.stateApp.loadedAssets));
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
	<!-- drawn at 2x on 1x screens: the control bar's keys are stepped at the edges otherwise -->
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

		<Logo />

		<MainContainer>
			<BoardFrame layer="panel" />
		</MainContainer>

		<MainContainer>
			<Board />
		</MainContainer>

		<!-- the frame over the symbols, in its own container so it stays over them -->
		<MainContainer>
			<BoardFrame layer="wood" />
		</MainContainer>

		<!-- the pufferfish right of the board, a fin over its frame -->
		<Mascot />

		<!-- the winning symbols, over the frame too -->
		<MainContainer>
			<BoardWins />
		</MainContainer>

		<!-- the WILDs that went to other squares, or together into big ones -->
		<MainContainer>
			<Wilds />
		</MainContainer>

		<!-- a symbol popping, with a chest behind it -->
		<MainContainer>
			<SymbolPop />
		</MainContainer>

		<!-- the line through them, with what it won on it -->
		<MainContainer>
			<WinLine />
		</MainContainer>

		<FreeSpinCounter />

		<!-- while a spin is on a press anywhere but on the UI (above it) hurries the rest of it, as the spin button does,
		without stopping autoplay; in a Container that is always there, or it would come up over the UI -->
		<Container>
			{#if canHurry()}
				<OnPressFullScreen onpress={hurrySpin} />
			{/if}
		</Container>

		<!-- Mushroom Maniacs' keys (see uiTheme) -->
		<Container alpha={uiAlpha.current}>
			<UI theme={uiTheme}>
				{#snippet gameName()}
					{#if clockShown}
						<UiGameName
							size={clockSize}
							name={nameShown ? 'BUBBLE TROUBLE' : ''}
							outline={COLORS.outline}
						/>
					{/if}
				{/snippet}
				<!-- no logo in the UI's corner (the game draws its own, Logo) -->
				{#snippet logo()}{/snippet}
			</UI>
		</Container>
		<Win />
		<FreeSpinIntro />
		<FreeSpinsAdded />
		<FreeSpinOutro />
		<Transition />
	{/if}
</App>

<!-- Swamp Fever's menus; a replay's card waits for the loading screen to be pressed. The bonus menu's cards are the wide
 ones, each in its own colour, over its own part of the user's backgrounds (BONUS_COVERS) the symbols it is about (BonusArt):
 3 over 3 on every wide screen, and all the menus as big as the screen is. -->
<Modals
	theme={uiHtmlTheme}
	hideReplayCard={context.stateLayout.showLoadingScreen}
	scaleWithScreen
	bonusCardLayout="wide"
	bonusMaxColumns={3}
	bonusColors={BONUS_COLORS}
	bonusCovers={BONUS_COVERS}
	bonusArtFits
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
