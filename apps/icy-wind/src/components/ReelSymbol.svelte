<script lang="ts">
	import Symbol from './Symbol.svelte';
	import SymbolWrap from './SymbolWrap.svelte';
	import IceGhost from './IceGhost.svelte';
	import { getSymbolX } from '../game/utils';
	import { letterIdle, endLetterIdle } from '../game/letterIdle.svelte';
	import { iceGhostOf } from '../game/iceGhosts';
	import type { ReelSymbol } from '../game/stateGame.svelte';

	type Props = {
		reelIndex: number;
		reelSymbol: ReelSymbol;
	};

	const props: Props = $props();
	// the letter playing its idle now (letterIdle), if this is one of it
	const idleId = $derived(
		letterIdle.name && letterIdle.name === props.reelSymbol.rawSymbol.name ? letterIdle.id : 0,
	);
	// (the free spins symbols already down don't swell on the anticipation's beats: they did, as Crystal
	// Hollows' do, till 2026-12-04, the user: "no popping animation for the fs symbols during it")

	// an ice multiplier's ghost left on this cell (iceGhosts), drawn in its symbol's place (the symbol
	// shrank away under the ice block): on the next spin it scrolls off the board with the reel as the
	// symbol would have
	const ghost = $derived(iceGhostOf(props.reelSymbol));
</script>

<!-- a winning symbol is drawn over the board's mask, so its pulse (or hit and its burst) isn't clipped -->
<SymbolWrap
	x={getSymbolX(props.reelIndex)}
	y={props.reelSymbol.symbolY()}
	animating={props.reelSymbol.symbolState === 'win' || props.reelSymbol.symbolState === 'explosion'}
>
	{#if ghost}
		<IceGhost value={ghost.value} red={ghost.red} />
	{:else}
		<Symbol
			state={props.reelSymbol.symbolState}
			rawSymbol={props.reelSymbol.rawSymbol}
			{idleId}
			idleStartedAt={letterIdle.startedAt}
			onidleend={endLetterIdle}
			oncomplete={() => {
				const state = props.reelSymbol.symbolState;
				if (state === 'win' || state === 'explosion' || state === 'vanish')
					props.reelSymbol.oncomplete();
				if (props.reelSymbol.symbolState === 'land') props.reelSymbol.symbolState = 'static';
			}}
		/>
	{/if}
</SymbolWrap>
