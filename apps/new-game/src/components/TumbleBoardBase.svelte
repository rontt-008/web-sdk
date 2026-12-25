<script lang="ts">
	import TumbleSymbol from './TumbleSymbol.svelte';
	import { getContext } from '../game/context';

	const context = getContext();
</script>

<!-- reel by reel; the hit's new WILD over them all (its spawn's sparkles and poof reach past its cell) -->
{#each context.stateGameDerived.tumbleBoardCombined() as tumbleSymbols, reelIndex (reelIndex)}
	{#each tumbleSymbols.filter((tumbleSymbol) => !tumbleSymbol.newWild) as tumbleSymbol}
		<TumbleSymbol {reelIndex} {tumbleSymbol} />
	{/each}
{/each}
{#each context.stateGameDerived.tumbleBoardCombined() as tumbleSymbols, reelIndex (reelIndex)}
	{#each tumbleSymbols.filter((tumbleSymbol) => tumbleSymbol.newWild) as tumbleSymbol}
		<TumbleSymbol {reelIndex} {tumbleSymbol} />
	{/each}
{/each}
