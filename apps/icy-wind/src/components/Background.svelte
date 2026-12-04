<script lang="ts">
	import { Container, Rectangle, Sprite } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { COLORS } from '../game/constants';
	import Clouds from './Clouds.svelte';

	// the user's snowy mountains covering the screen (cropped evenly at the sides or the top and bottom,
	// whichever is too long for the screen, stateGame backgroundLayout), with clouds drifting across its
	// sky (Clouds, drawn in the picture's px); the same in the base game and the free spins
	const context = getContext();
	const canvas = $derived(context.stateLayoutDerived.canvasSizes());
	const { x, y, scale } = $derived(context.stateGameDerived.backgroundLayout());
</script>

<Rectangle {...canvas} backgroundColor={COLORS.background} zIndex={-3} />

<Container {x} {y} {scale} zIndex={-2}>
	<Sprite key="background" />
	<!-- the part of the picture the screen shows, across -->
	<Clouds left={-x / scale} right={(canvas.width - x) / scale} />
</Container>
