<script lang="ts">
	import Symbol from './Symbol.svelte';
	import SymbolWrap from './SymbolWrap.svelte';
	import WinFocus from './WinFocus.svelte';
	import { BOARD_DIMENSIONS, CHESTS, CHEST_IN, SYMBOL_SIZE, SYMBOLS_OVER } from '../game/constants';
	import { getContext } from '../game/context';
	import { isUnderWild } from '../game/wilds.svelte';
	import { getSymbolX } from '../game/utils';
	import { landStarts, type ReelSymbol } from '../game/stateGame.svelte';

	type Props = {
		reelIndex: number;
		// its row, counted from the reel's top padding row
		symbolIndex: number;
		reelSymbol: ReelSymbol;
	};

	const props: Props = $props();
	const context = getContext();
	const inWin = $derived(
		!!context.stateGame.winFocus?.some(
			({ reel, row }) => reel === props.reelIndex && row === props.symbolIndex,
		),
	);
	// one of the new set on its way down, before its land starts
	const dropping = $derived(
		props.reelSymbol.symbolState === 'static' &&
			props.reelSymbol.symbolY.current <
				(props.reelSymbol.symbolIndexOfBoard + 0.5) * SYMBOL_SIZE - 0.5,
	);
	// not in its place under a WILD that sits on it (Wilds). The sets fall by behind it.
	const uncovered = $derived(
		Math.abs(
			props.reelSymbol.symbolY.current - (props.reelSymbol.symbolIndexOfBoard + 0.5) * SYMBOL_SIZE,
		) >= 0.5 || !isUnderWild({ reel: props.reelIndex, row: props.symbolIndex }),
	);
	const x = $derived.by(() => {
		const middle = getSymbolX(props.reelIndex);
		if (!CHESTS.has(props.reelSymbol.rawSymbol.name)) return middle;
		if (props.reelIndex === 0) return middle + CHEST_IN * SYMBOL_SIZE;
		if (props.reelIndex === BOARD_DIMENSIONS.x - 1) return middle - CHEST_IN * SYMBOL_SIZE;
		return middle;
	});
</script>

<!-- a winning symbol is drawn on the unmasked layer over the frame (BoardWins) -->
<SymbolWrap
	{x}
	y={props.reelSymbol.symbolY.current}
	animating={props.reelSymbol.symbolState === 'win'}
	visible={uncovered}
	zIndex={SYMBOLS_OVER.indexOf(props.reelSymbol.rawSymbol.name) + 1}
>
	<WinFocus lit={inWin}>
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
	</WinFocus>
</SymbolWrap>
