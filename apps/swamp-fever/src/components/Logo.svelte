<script lang="ts">
	import { Container, SpineProvider, SpineTrack } from 'pixi-svelte';

	import { getContext } from '../game/context';

	// The SWAMP FEVER logo (the user, 2026-12-22: "add this logo to the left"): IDLE/swamp_fever_logo_idle.blend as Spine
	// (art-source/logo-spine.py), its letters floating over the sign, a 4 s loop. Left of the board, or over it on upright
	// phones, where there's room for it (stateGame logoLayout, in screen px). Preloaded: the start screen shows it too.
	const context = getContext();
	const layout = $derived(context.stateGameDerived.logoLayout());
</script>

{#if layout.shown && context.stateApp.loadedAssets?.logo}
	<Container x={layout.x} y={layout.y} scale={layout.scale}>
		<SpineProvider key="logo">
			<SpineTrack trackIndex={0} animationName="idle" loop />
		</SpineProvider>
	</Container>
{/if}
