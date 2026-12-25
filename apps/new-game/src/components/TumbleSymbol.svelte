<script lang="ts">
	import Symbol from './Symbol.svelte';
	import SymbolWrap from './SymbolWrap.svelte';
	import { getSymbolX } from '../game/utils';
	import { SYMBOL_SIZE } from '../game/constants';
	import type { TumbleSymbol } from '../game/stateGame.svelte';

	type Props = {
		reelIndex: number;
		tumbleSymbol: TumbleSymbol;
	};

	const props: Props = $props();
</script>

<!-- a symbol of the tumble, under the board's mask; not one that has won and gone, nor the hit's WILD
before it spawns (hidden) -->
{#if !props.tumbleSymbol.gone && !props.tumbleSymbol.hidden}
	<SymbolWrap
		x={getSymbolX(props.reelIndex)}
		y={props.tumbleSymbol.symbolY.current}
		animating={false}
		reachAbove={SYMBOL_SIZE}
	>
		<Symbol
			state={props.tumbleSymbol.symbolState}
			rawSymbol={props.tumbleSymbol.rawSymbol}
			oncomplete={() => props.tumbleSymbol.oncomplete()}
		/>
	</SymbolWrap>
{/if}
