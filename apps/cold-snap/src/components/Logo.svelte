<script lang="ts">
	import { Container, SpineProvider, SpineTrack } from 'pixi-svelte';

	import { getContext } from '../game/context';

	// The Snow Blind logo (the user's IDLE/snow_blind_idle.blend as a Spine skeleton, art-source/
	// logo-spine.py): the ice crystals and snow with the 9 letters of SNOW BLIND each floating on its own,
	// a 4 s loop, on wide screens at the top of the room left of the board (stateGame logoLayout; the free spins counter goes
	// below it). The skeleton's origin is the logo's middle; it is preloaded (the start screen shows it).
	const context = getContext();
	const layout = $derived(context.stateGameDerived.logoLayout());
	const shown = $derived(layout.shown && !!context.stateApp.loadedAssets.logo);
</script>

{#if shown}
	<Container x={layout.x} y={layout.y} scale={layout.scale}>
		<SpineProvider key="logo">
			<SpineTrack trackIndex={0} animationName="idle" loop />
		</SpineProvider>
	</Container>
{/if}
