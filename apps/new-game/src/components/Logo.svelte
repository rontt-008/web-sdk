<script lang="ts">
	import { Container, SpineProvider, SpineTrack } from 'pixi-svelte';

	import { getContext } from '../game/context';

	// The MUSHROOM MANIACS logo (the user, 2026-12-18: "add this logo to the game"): IDLE/
	// mushroom_maniacs_idle.blend as a Spine skeleton (art-source/logo-spine.py), its letters floating and
	// its two big mushrooms swaying, a 4 s loop. On wide screens left of the board (2026-12-18: "move the
	// logo to the left side"), or, where there's no room for it there, at the top right above the mascot
	// (stateGame logoLayout). In the bonus too: the free spins sign stands under it (FreeSpinCounter; at the
	// top right the logo is made smaller for it).
	// The skeleton's origin is the middle of the user's frames; it is preloaded (the start screen shows it).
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
