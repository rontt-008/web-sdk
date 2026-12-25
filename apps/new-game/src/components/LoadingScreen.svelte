<script lang="ts">
	import { Container, SpineProvider, SpineTrack } from 'pixi-svelte';
	import { LoadingBar } from 'components-pixi';
	import { MainContainer } from 'components-layout';

	import { getContext } from '../game/context';
	import { LOGO_ART } from '../game/constants';
	import { loadingBarTheme } from '../game/uiTheme';
	import PressToContinue from './PressToContinue.svelte';

	// The start screen: the user's MUSHROOM MANIACS logo (LOGO_ART, its letters floating; preloaded, so it
	// shows from the start), the UI's loading bar under it while the assets load, then the press text; a
	// press goes straight into the game. The logo: at most `fill` of the screen's width and `tall` of its
	// height, the middle of what shows of it at `middle` of the height; the bar `gap` under it.

	type Props = {
		onloaded: () => void;
	};

	const props: Props = $props();
	const context = getContext();

	const TITLE = { fill: 0.84, tall: 0.55, middle: 0.42, gap: 50 };
	const ART_HEIGHT = LOGO_ART.above + LOGO_ART.below;

	const title = $derived.by(() => {
		const main = context.stateLayoutDerived.mainLayout();
		const scale = Math.min(
			(main.width * TITLE.fill) / LOGO_ART.width,
			(main.height * TITLE.tall) / ART_HEIGHT,
		);
		const middle = { x: main.width * 0.5, y: main.height * TITLE.middle };
		return {
			// (x, y: the skeleton's origin, so that what shows of it is centred on middle)
			x: middle.x - LOGO_ART.shiftX * scale,
			y: middle.y - ((LOGO_ART.below - LOGO_ART.above) / 2) * scale,
			scale,
			bar: { x: middle.x, y: middle.y + (ART_HEIGHT / 2) * scale + TITLE.gap },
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
		<LoadingBar x={title.bar.x} y={title.bar.y} width={420} height={26} theme={loadingBarTheme} />
	{/if}
</MainContainer>

{#if context.stateApp.loaded}
	<PressToContinue onpress={() => props.onloaded()} />
{/if}
