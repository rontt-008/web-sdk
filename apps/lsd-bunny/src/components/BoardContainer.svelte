<script lang="ts">
	import type { Snippet } from 'svelte';

	import { Container } from 'pixi-svelte';

	import { getContext } from '../game/context';

	type Props = {
		children: Snippet;
	};

	const props: Props = $props();

	const context = getContext();
	const layout = $derived(context.stateGameDerived.boardLayout());
</script>

<!-- the board's place and scale on screen (stateGame boardLayout); what is inside is in board units, from
	 its top left corner -->
<Container x={layout.x} y={layout.y} pivot={layout.pivot} scale={layout.scale}>
	{@render props.children()}
</Container>
