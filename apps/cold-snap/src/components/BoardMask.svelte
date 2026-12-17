<script lang="ts">
	import { Rectangle } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { REEL_WIDTH } from '../game/constants';
	import { PANEL_REACH } from '../game/stateGame.svelte';

	type Props = { debug?: boolean };

	const props: Props = $props();
	const context = getContext();
</script>

{#if props.debug}
	<Rectangle
		alpha={0.5}
		backgroundColor={0xffffff}
		width={context.stateGameDerived.boardLayout().width}
		height={context.stateGameDerived.boardLayout().height}
	/>
{/if}

<!-- the symbols show over the frame's whole panel, from under its top ice to under its bottom ice
	(PANEL_REACH), not only over the cells: they slide in from under the ice -->
<Rectangle
	isMask
	x={-REEL_WIDTH}
	y={-PANEL_REACH.above}
	width={context.stateGameDerived.boardLayout().width + REEL_WIDTH * 2}
	height={context.stateGameDerived.boardLayout().height + PANEL_REACH.above + PANEL_REACH.below}
/>
