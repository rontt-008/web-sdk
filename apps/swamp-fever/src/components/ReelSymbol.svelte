<script lang="ts">
	import Symbol from './Symbol.svelte';
	import SymbolWrap from './SymbolWrap.svelte';
	import { SYMBOL_SIZE, SYMBOLS_OVER } from '../game/constants';
	import { frogWild, isInSquare } from '../game/frogWild.svelte';
	import { getSymbolX } from '../game/utils';
	import { landStarts, type ReelSymbol } from '../game/stateGame.svelte';

	type Props = {
		reelIndex: number;
		// its row, counted from the reel's top padding row
		symbolIndex: number;
		reelSymbol: ReelSymbol;
	};

	const props: Props = $props();
	// one of the new set on its way down, before its land starts
	const dropping = $derived(
		props.reelSymbol.symbolState === 'static' &&
			props.reelSymbol.symbolY.current <
				(props.reelSymbol.symbolIndexOfBoard + 0.5) * SYMBOL_SIZE - 0.5,
	);
	// not in its place under the frog WILD (FrogWild), who sits on it. The sets fall by behind him.
	const uncovered = $derived(
		Math.abs(
			props.reelSymbol.symbolY.current - (props.reelSymbol.symbolIndexOfBoard + 0.5) * SYMBOL_SIZE,
		) >= 0.5 || !isInSquare(frogWild.covers, { reel: props.reelIndex, row: props.symbolIndex }),
	);
</script>

<!-- a winning symbol is drawn on the unmasked layer over the frame (BoardWins) -->
<SymbolWrap
	x={getSymbolX(props.reelIndex)}
	y={props.reelSymbol.symbolY.current}
	animating={props.reelSymbol.symbolState === 'win'}
	visible={uncovered}
	zIndex={SYMBOLS_OVER.indexOf(props.reelSymbol.rawSymbol.name) + 1}
>
	<Symbol
		state={props.reelSymbol.symbolState}
		rawSymbol={props.reelSymbol.rawSymbol}
		landStartedAt={landStarts[props.reelIndex][props.symbolIndex]}
		still={dropping}
		oncomplete={() => {
			if (props.reelSymbol.symbolState === 'win') props.reelSymbol.oncomplete();
			if (props.reelSymbol.symbolState === 'land') {
				props.reelSymbol.symbolState = 'static';
				props.reelSymbol.oncomplete();
			}
		}}
	/>
</SymbolWrap>
