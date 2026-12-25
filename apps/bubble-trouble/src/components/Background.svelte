<script lang="ts">
	import { Container, Rectangle } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { COLORS, zIndexes } from '../game/constants';
	import { SUNKEN_SHIP } from '../game/sunkenShip';
	import { UNDERWATER } from '../game/underwater';
	import LiveScene from './LiveScene.svelte';

	// The user's two moving backgrounds covering the screen (cropped evenly at the sides or the top and bottom, whichever is too
	// long for the screen, stateGame backgroundLayout; LiveScene, drawn in the picture's px): the sea floor on the start screen and
	// in the base game (2026-12-24: "add this background"), and inside the sunken ship in every bonus (2026-12-25: "it should be
	// as the background in every bonus"). They change while the transition's bubbles hide the screen (stateGame.background,
	// bookEventHandlerMap). Until they are loaded: a flat colour.
	const context = getContext();
	const canvas = $derived(context.stateLayoutDerived.canvasSizes());
	const { backgroundLayout } = context.stateGameDerived;
	const SCENES = { sea: UNDERWATER, ship: SUNKEN_SHIP } as const;
</script>

<Rectangle {...canvas} backgroundColor={COLORS.background} zIndex={zIndexes.background.backdrop} />

{#each Object.entries(SCENES) as [name, scene] (name)}
	<Container {...backgroundLayout(scene.rig.picture)} zIndex={zIndexes.background.normal}>
		<LiveScene {scene} shown={context.stateGame.background === name} />
	</Container>
{/each}
