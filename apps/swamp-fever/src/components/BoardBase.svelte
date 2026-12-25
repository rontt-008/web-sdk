<script lang="ts">
	import { Container } from 'pixi-svelte';

	import ReelSymbol from './ReelSymbol.svelte';
	import { getContext } from '../game/context';
	import { isBoardRow } from '../game/stateGame.svelte';

	const context = getContext();

	// Only the board's rows, not each reel's padding symbols above and below it: a spin drops those in and out with the
	// rest, and they would fall all the way through the empty board. The FS symbols and the flies, which reach out of their
	// cells, are over the others (SYMBOLS_OVER).
</script>

<Container sortableChildren>
	{#each context.stateGame.board as reel, reelIndex (reelIndex)}
		{#each reel.reelState.symbols as reelSymbol, symbolIndex}
			{#if isBoardRow(symbolIndex)}
				<ReelSymbol {reelIndex} {symbolIndex} {reelSymbol} />
			{/if}
		{/each}
	{/each}
</Container>
