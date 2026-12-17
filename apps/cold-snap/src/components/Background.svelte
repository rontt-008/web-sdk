<script lang="ts">
	import { Container, Rectangle, Sprite } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { COLORS } from '../game/constants';
	import NorthernLights from './NorthernLights.svelte';

	// the user's snowy mountains at night covering the screen (cropped evenly at the sides or the top and
	// bottom, whichever is too long for the screen, stateGame backgroundLayout), with the northern lights
	// moving in its sky (NorthernLights, drawn in the picture's px; the user, 2026-12-08: "make this the
	// background", northern_lights_idle.blend: it took the place of the drifting clouds, Clouds); the same
	// in the base game and the free spins, and on the start screen
	const context = getContext();
	const canvas = $derived(context.stateLayoutDerived.canvasSizes());
	const { x, y, scale } = $derived(context.stateGameDerived.backgroundLayout());
</script>

<Rectangle {...canvas} backgroundColor={COLORS.background} zIndex={-3} />

<Container {x} {y} {scale} zIndex={-2}>
	<Sprite key="background" />
	<NorthernLights />
</Container>
