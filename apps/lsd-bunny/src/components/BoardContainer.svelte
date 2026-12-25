<script lang="ts">
	import type { Snippet } from 'svelte';

	import { Container } from 'pixi-svelte';

	import { boardDipY } from '../game/boardDip.svelte';
	import { getContext } from '../game/context';

	type Props = {
		children: Snippet;
	};

	const props: Props = $props();

	const context = getContext();
	const layout = $derived(context.stateGameDerived.boardLayout());
</script>

<!-- the board's place and scale on screen (stateGame boardLayout), a little lower for a moment as a spin
	 starts (boardDip); what is inside is in board units, from its top left corner -->
<Container
	x={layout.x}
	y={layout.y + boardDipY() * layout.scale}
	pivot={layout.pivot}
	scale={layout.scale}
>
	{@render props.children()}
</Container>
