<script lang="ts">
	import { Container, Rectangle, Sprite } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { COLORS, zIndexes } from '../game/constants';
	import AutumnForest from './AutumnForest.svelte';

	// The user's autumn forest covering the screen (cropped evenly at the sides or the top and bottom,
	// whichever is too long for the screen, stateGame backgroundLayout), its branches swaying and its light
	// rays shifting (AutumnForest, drawn in the picture's px; the user, 2026-12-15: "add
	// IDLE\autumn_forest_idle.blend as the game background"); the same in the base game and the free spins,
	// and on the start screen. (It took the place of the placeholder's flat colours.)
	const context = getContext();
	const canvas = $derived(context.stateLayoutDerived.canvasSizes());
	const { x, y, scale } = $derived(context.stateGameDerived.backgroundLayout());
</script>

<Rectangle {...canvas} backgroundColor={COLORS.background} zIndex={zIndexes.background.backdrop} />

<Container {x} {y} {scale} zIndex={zIndexes.background.normal}>
	<Sprite key="background" />
	<AutumnForest />
</Container>
