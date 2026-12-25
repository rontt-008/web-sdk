<script lang="ts">
	import { Container, SpineProvider, SpineTrack } from 'pixi-svelte';

	import LogoIntro from './LogoIntro.svelte';

	// The game's logo (art-source/logo-spine.py), its middle at x, y: as it comes up BUNNY hops in, L, S
	// and D fall on it and the smoke, leaves and mushrooms burst out from behind them (`intro`), and from
	// then on it all floats and sways, a hop running through BUNNY now and then (`idle`, under the intro
	// from the start). scale: of the picture (LOGO_ART).
	type Props = { x: number; y: number; scale: number };
	const props: Props = $props();
</script>

<Container x={props.x} y={props.y} scale={props.scale}>
	<SpineProvider key="logo">
		<SpineTrack trackIndex={0} animationName="idle" loop />
		<LogoIntro />
	</SpineProvider>
</Container>
