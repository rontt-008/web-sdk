<script lang="ts">
	import { Container } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import LogoArt from './LogoArt.svelte';

	// The game's logo (LogoArt): left of the board, or over it on upright phones, where there's room for it (stateGame
	// logoLayout, in screen px).
	const context = getContext();
	const layout = $derived(context.stateGameDerived.logoLayout());
</script>

<!-- (in a container of its own, so it stays where it is among the screen's layers, also when the screen has grown enough for it) -->
<Container>
	{#if layout.shown}
		<Container x={layout.x} y={layout.y} scale={layout.scale}>
			<LogoArt />
		</Container>
	{/if}
</Container>
