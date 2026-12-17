<script lang="ts">
	import TumbleSymbol from './TumbleSymbol.svelte';
	import { getContext } from '../game/context';

	const context = getContext();
</script>

<!-- (not each reel's bottom padding row: it never moves, and its top would show over the frame's panel
	below the cells, PANEL_REACH) -->
{#each context.stateGameDerived.tumbleBoardCombined() as tumbleSymbols, reelIndex (reelIndex)}
	{#each tumbleSymbols as tumbleSymbol, symbolIndex}
		{#if symbolIndex < tumbleSymbols.length - 1}
			<TumbleSymbol {reelIndex} {tumbleSymbol} />
		{/if}
	{/each}
{/each}
