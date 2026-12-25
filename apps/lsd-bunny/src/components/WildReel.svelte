<script lang="ts">
	import { SpineProvider } from 'pixi-svelte';

	import { REEL_HEIGHT, WILD_REEL } from '../game/constants';
	import WildReelMotion from './WildReelMotion.svelte';
	import WildReelWays from './WildReelWays.svelte';

	// A whole reel of wilds: the user's picture of it (art-source/wildreel-spine.py), as tall as the reel, its middle on
	// 0, 0, the bunny on it springing out as the teeth open on it (ReelTeeth), idling, and going crazy each time `hits`
	// goes up: it has won. On it is how many `ways` it counts for: as many as the reel shows symbols. `bunny`: only its
	// bunny (WildBunnies).
	type Props = { ways?: number; hits?: number; bunny?: boolean };
	const props: Props = $props();
</script>

<SpineProvider key="wildReel" scale={REEL_HEIGHT / WILD_REEL.height}>
	{#if props.ways}
		<WildReelWays ways={props.ways} />
	{/if}
	<WildReelMotion hits={props.hits} bunny={props.bunny} />
</SpineProvider>
