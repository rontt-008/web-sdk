<script lang="ts">
	import { Container, Rectangle, Sprite } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import BackgroundFx from './BackgroundFx.svelte';

	const context = getContext();

	const canvas = $derived(context.stateLayoutDerived.canvasSizes());
	const layout = $derived(context.stateGameDerived.backgroundLayout());
</script>

<Rectangle {...canvas} backgroundColor={0x161021} zIndex={-3} />

<!-- the room (art-source/background.png, its lamp taken out) covering the screen, centred, in its own
	 px, and what moves in it: the window's sky and light, the lamp, the bong's smoke -->
<Container x={layout.x} y={layout.y} scale={layout.scale} zIndex={-2}>
	<Sprite key="background" />
	<BackgroundFx />
</Container>
