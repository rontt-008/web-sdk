<script lang="ts">
	import type { Snippet } from 'svelte';

	import { Container } from 'pixi-svelte';
	import { getContextBoard } from 'components-shared';

	import {
		BOARD_DIMENSIONS,
		BOARD_REACH,
		FLY_GROWN,
		SYMBOL_PICTURE,
		SYMBOL_SIZE,
	} from '../game/constants';

	type Props = {
		debug?: boolean;
		x: number;
		y: number;
		animating: boolean;
		// (drawn; out of sight it goes on. Passed on as it is: one made of it in here, a $derived of a $derived, isn't
		// followed any more once the symbol has been off the board, Svelte 5.20)
		visible: boolean;
		// over the other symbols (BoardBase)
		zIndex?: number;
		children: Snippet;
	};

	const props: Props = $props();
	const boardContext = getContextBoard();
	const show = $derived(
		(boardContext.animate && props.animating) || (!boardContext.animate && !props.animating),
	);
	// (by its middle: drawn while any of it can show, BoardMask; the fly is the biggest)
	const biggest = SYMBOL_PICTURE * Math.max(...Object.values(FLY_GROWN));
	const reach = (SYMBOL_SIZE * biggest) / 2 + BOARD_REACH;
	const top = -reach;
	const bottom = SYMBOL_SIZE * BOARD_DIMENSIONS.y + reach;
	const inFrame = $derived(props.y >= top && props.y <= bottom);
</script>

{#if props.debug || (show && inFrame)}
	<Container x={props.x} y={props.y} visible={props.visible} zIndex={props.zIndex ?? 0}>
		{@render props.children()}
	</Container>
{/if}
