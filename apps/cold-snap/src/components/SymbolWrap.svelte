<script lang="ts">
	import type { Snippet } from 'svelte';

	import { Container } from 'pixi-svelte';
	import { getContextBoard } from 'components-shared';

	import { SYMBOL_SIZE, BOARD_DIMENSIONS } from '../game/constants';

	type Props = {
		debug?: boolean;
		x: number;
		y: number;
		animating: boolean;
		// drawn from this far above the board's top already (its middle's y; the board's mask clips what's
		// above): a tumbling symbol shows as soon as it starts coming in. 0: only from the board's top on
		reachAbove?: number;
		// and still drawn till this far below the board's bottom (the mask clips what's below): a symbol
		// falling out of it slides out under its edge. 0: gone once its middle is past the bottom
		reachBelow?: number;
		children: Snippet;
	};

	const props: Props = $props();
	const boardContext = getContextBoard();
	const show = $derived(
		(boardContext.animate && props.animating) || (!boardContext.animate && !props.animating),
	);
	const top = $derived(-(props.reachAbove ?? 0));
	const bottom = $derived(SYMBOL_SIZE * BOARD_DIMENSIONS.y + (props.reachBelow ?? 0));
	const inFrame = $derived(props.y >= top && props.y <= bottom);
</script>

{#if props.debug || (show && inFrame)}
	<Container x={props.x} y={props.y}>
		{@render props.children()}
	</Container>
{/if}
