<script lang="ts">
	import { SpineProvider, SpineTrack } from 'pixi-svelte';

	import { getContext } from '../game/context';

	// The BUBBLE TROUBLE logo in its own px, round its middle (LOGO_ART): the user's (2026-12-25: "add this logo"), a Spine of
	// their IDLE/bubble_trouble_logo_idle.blend (art-source/logo-spine.py). An 8 s loop: its letters float, and the O blows a
	// big bubble that lifts a B out of BUBBLE and pops. On the start screen (LoadingScreen) and by the board (Logo). Preloaded.
	const context = getContext();
</script>

{#if context.stateApp.loadedAssets?.logo}
	<SpineProvider key="logo">
		<SpineTrack trackIndex={0} animationName="idle" loop />
	</SpineProvider>
{/if}
