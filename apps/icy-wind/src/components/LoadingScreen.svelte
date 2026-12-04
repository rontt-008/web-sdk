<script lang="ts">
	import { Container, SpineProvider, SpineTrack } from 'pixi-svelte';
	import { LoadingBar } from 'components-pixi';
	import { MainContainer } from 'components-layout';

	import { getContext } from '../game/context';
	import { LOGO_ART } from '../game/constants';
	import { loadingBarTheme } from '../game/uiTheme';
	import PressToContinue from './PressToContinue.svelte';

	// The start screen: the user's COLD SNAP logo (LOGO_ART, its letters floating; preloaded so it is here
	// almost from the start) big a little above the middle, the shared loading bar under it while the game
	// loads, then press to play

	type Props = {
		onloaded: () => void;
	};

	const props: Props = $props();
	const context = getContext();

	// the logo: fill of the screen's width, at most tall of its height, what shows of it centred at y
	// down the screen; the loading bar BAR.gap under it
	const TITLE = { fill: 0.84, tall: 0.56, y: 0.42 };
	const BAR = { gap: 40, width: 420, height: 18 };
	const ART_HEIGHT = LOGO_ART.above + LOGO_ART.below;

	const main = $derived(context.stateLayoutDerived.mainLayout());
	const title = $derived.by(() => {
		const scale = Math.min(
			(main.width * TITLE.fill) / LOGO_ART.width,
			(main.height * TITLE.tall) / ART_HEIGHT,
		);
		const middle = { x: main.width / 2, y: main.height * TITLE.y };
		return {
			// the skeleton's origin, so that what shows of it is centred on the middle
			x: middle.x - LOGO_ART.shiftX * scale,
			y: middle.y - ((LOGO_ART.below - LOGO_ART.above) / 2) * scale,
			scale,
			bottom: middle.y + (ART_HEIGHT / 2) * scale,
		};
	});
</script>

<MainContainer>
	{#if context.stateApp.loadedAssets?.logo}
		<Container x={title.x} y={title.y} scale={title.scale}>
			<SpineProvider key="logo">
				<SpineTrack trackIndex={0} animationName="idle" loop />
			</SpineProvider>
		</Container>
	{/if}
	{#if !context.stateApp.loaded}
		<LoadingBar
			x={main.width / 2}
			y={title.bottom + BAR.gap}
			width={BAR.width}
			height={BAR.height}
			theme={loadingBarTheme}
		/>
	{/if}
</MainContainer>

{#if context.stateApp.loaded}
	<PressToContinue onpress={() => props.onloaded()} />
{/if}
