<script lang="ts">
	import { Sprite } from 'pixi-svelte';

	import { FRAME, GRID_ART } from '../game/constants';
	import BoardContainer from './BoardContainer.svelte';
	import CleanClouds from './CleanClouds.svelte';

	type Props = {
		// the clouds only, drawn over the reels
		front?: boolean;
	};

	const props: Props = $props();

	const { pad, shrink } = GRID_ART.shadow;
</script>

<!-- the user's cloud frame round its swirl panel, the reels filling the panel (constants GRID_ART): the
	 whole picture under the reels, its shadow on the room under that, and its clouds again over them
	 (`front`), so the symbols tuck under the rounded corners and the swirls at the sides; those without their
	 swirls where the game writes on them (CleanClouds) -->
<BoardContainer>
	{#if !props.front}
		<Sprite
			key="gridShadow"
			x={FRAME.x - pad * FRAME.scale}
			y={FRAME.y - pad * FRAME.scale}
			scale={FRAME.scale * shrink}
		/>
	{/if}
	<Sprite key={props.front ? 'gridFront' : 'grid'} x={FRAME.x} y={FRAME.y} scale={FRAME.scale} />
	{#if props.front}
		<CleanClouds />
	{/if}
</BoardContainer>
