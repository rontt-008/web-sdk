<script lang="ts">
	import { onMount } from 'svelte';

	import { EnablePixiExtension } from 'components-pixi';
	import { EnableHotkey } from 'components-shared';
	import { MainContainer } from 'components-layout';
	import { App } from 'pixi-svelte';

	import { UI, UiGameName } from 'components-ui-pixi';
	import { GameVersion, Modals } from 'components-ui-html';

	import { getContext } from '../game/context';
	import { uiTheme, uiHtmlTheme } from '../game/uiTheme';
	import { setBetModeMeta } from '../game/betModes';
	import EnableGameActor from './EnableGameActor.svelte';
	import ResumeBet from './ResumeBet.svelte';
	import Background from './Background.svelte';
	import LoadingScreen from './LoadingScreen.svelte';
	import BoardFrame from './BoardFrame.svelte';
	import Board from './Board.svelte';
	import BoardHud from './BoardHud.svelte';
	import BoardFx from './BoardFx.svelte';
	import Bunny from './Bunny.svelte';
	import ThrownSymbol from './ThrownSymbol.svelte';
	import { boardPlay, bunnyReleased } from '../game/boardPlay.svelte';

	const context = getContext();
	// the bunny beside the board on wide screens (stateGame bunnyLayout)
	const bunny = $derived(context.stateGameDerived.bunnyLayout());

	// the base spin and the bonus buy in the menus
	setBetModeMeta();

	onMount(() => (context.stateLayout.showLoadingScreen = true));
</script>

<!-- LSD Bunny: 6 reels of 2 to 7 symbols in the cloud frame, wins tumbling, free spins with a growing
	 multiplier (BoardHud shows the ways, the free spins and the banners); the bunny beside it on wide
	 screens, throwing a symbol onto the board that turns every symbol of the kind it hits into it
	 (ThrownSymbol: its flight and the ring where it lands), its eyes flashing as multipliers land (they
	 pop like balloons and fly to the frame's top right cloud and multiply the spin's win at its end:
	 BoardHud, BoardFx; the symbols idle, land and hit as skeletons, a wild going crazy), and
	 the UI of Crystal Hollows, RuneFall and Lazy Evening (uiTheme). No sound yet. -->
<App>
	<EnableHotkey />
	<EnableGameActor />
	<EnablePixiExtension />

	<Background />

	{#if context.stateLayout.showLoadingScreen}
		<LoadingScreen onloaded={() => (context.stateLayout.showLoadingScreen = false)} />
	{:else}
		<ResumeBet />

		<MainContainer>
			{#if bunny.shown}
				<Bunny
					x={bunny.x}
					y={bunny.y}
					scale={bunny.scale}
					flip
					shadow
					throws={boardPlay.throws}
					holding={boardPlay.holding}
					glows={boardPlay.glows}
					onrelease={bunnyReleased}
				/>
			{/if}
			<BoardFrame />
			<Board />
			<BoardFrame front />
			<BoardFx />
			<BoardHud />
			<ThrownSymbol />
		</MainContainer>

		<UI theme={uiTheme}>
			{#snippet gameName()}
				<UiGameName name="LSD BUNNY" />
			{/snippet}
			<!-- no logo in the corner, as in the other games -->
			{#snippet logo()}{/snippet}
		</UI>
	{/if}
</App>

<!-- the menus in the UI's black; a replay's card waits for the loading screen to be pressed -->
<Modals theme={uiHtmlTheme} hideReplayCard={context.stateLayout.showLoadingScreen}>
	{#snippet version()}
		<GameVersion version="0.0.0" />
	{/snippet}
</Modals>
