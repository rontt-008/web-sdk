<script lang="ts">
	import ReelSymbol from './ReelSymbol.svelte';
	import { getContext } from '../game/context';
	import { BOARD_DIMENSIONS } from '../game/constants';

	const context = getContext();

	// Only the board's rows: not each reel's padding symbols above and below it. A spin drops them in and
	// out with the rest, and they would fall all the way through the board (the one below is the first of
	// the new set to drop in, through the empty reel to its place under it; the one above the last to fall
	// out): a line of symbols clipping through, as Crystal Hollows' did before its fix.
	const onBoard = (row: number) => row >= 0 && row < BOARD_DIMENSIONS.y;
</script>

{#each context.stateGame.board as reel, reelIndex (reelIndex)}
	{#each reel.reelState.symbols as reelSymbol}
		{#if onBoard(reelSymbol.symbolIndexOfBoard)}
			<ReelSymbol {reelIndex} {reelSymbol} />
		{/if}
	{/each}
{/each}
