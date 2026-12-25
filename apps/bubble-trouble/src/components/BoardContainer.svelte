<script lang="ts">
	import type { Snippet } from 'svelte';

	import { Container } from 'pixi-svelte';

	import { boardNudgeY } from '../game/boardNudge.svelte';
	import { getContext } from '../game/context';

	type Props = {
		children: Snippet;
	};

	const props: Props = $props();

	const context = getContext();
	const board = $derived(context.stateGameDerived.boardLayout());
</script>

<!-- (dipping a little as a spin starts, with the frame: boardNudge) -->
<Container
	x={board.x}
	y={board.y + boardNudgeY() * board.scale}
	scale={board.scale}
	pivot={board.pivot}
>
	{@render props.children()}
</Container>
