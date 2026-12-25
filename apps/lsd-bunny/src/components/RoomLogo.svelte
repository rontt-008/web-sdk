<script lang="ts">
	import { Container, SpineProvider, SpineTrack, Sprite } from 'pixi-svelte';

	import { LOGO } from '../game/constants';
	import { getContext } from '../game/context';

	// The game's logo on the room's wall, left of the board on wide screens (constants LOGO, stateGame logoLayout): it
	// floats there as on the loading screen (Logo's `idle`), only calmer, over the soft shadow it casts on the wall.
	const context = getContext();
	const logo = $derived(context.stateGameDerived.logoLayout());
</script>

{#if logo.shown}
	<Container x={logo.x} y={logo.y} scale={logo.scale}>
		<Sprite key="logoShadow" anchor={0.5} scale={LOGO.shadow.shrink} />
		<SpineProvider key="logo">
			<SpineTrack trackIndex={0} animationName="idle" loop timeScale={LOGO.pace} />
		</SpineProvider>
	</Container>
{/if}
