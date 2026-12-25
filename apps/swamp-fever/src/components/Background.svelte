<script lang="ts">
	import { Container, Rectangle } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { COLORS, zIndexes } from '../game/constants';
	import Swamp from './Swamp.svelte';

	// The user's swamp covering the screen (cropped evenly at the sides or the top and bottom, whichever is too long
	// for the screen, stateGame backgroundLayout), moving (Swamp, drawn in the picture's px; the user, 2026-12-22:
	// "add this bg", IDLE/swamp_idle.blend); the same in the base game, the free spins and on the start screen.
	// Until it is loaded: a flat colour.
	const context = getContext();
	const canvas = $derived(context.stateLayoutDerived.canvasSizes());
	const { x, y, scale } = $derived(context.stateGameDerived.backgroundLayout());
</script>

<Rectangle {...canvas} backgroundColor={COLORS.background} zIndex={zIndexes.background.backdrop} />

<Container {x} {y} {scale} zIndex={zIndexes.background.normal}>
	<Swamp />
</Container>
