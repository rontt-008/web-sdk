<script lang="ts">
	import { Container } from 'pixi-svelte';

	import Symbol from './Symbol.svelte';
	import SymbolWrap from './SymbolWrap.svelte';
	import IceGhost from './IceGhost.svelte';
	import ScatterTease from './ScatterTease.svelte';
	import { getSymbolX } from '../game/utils';
	import { getContext } from '../game/context';
	import { SYMBOL_ART, SYMBOL_SIZE } from '../game/constants';
	import { letterIdle, endLetterIdle } from '../game/letterIdle.svelte';
	import {
		endTeaseGlow,
		stateAnticipation,
		teaseGlow,
		teaseShiver,
	} from '../game/anticipation.svelte';
	import { iceGhostOf } from '../game/iceGhosts';
	import type { ReelSymbol } from '../game/stateGame.svelte';

	type Props = {
		reelIndex: number;
		reelSymbol: ReelSymbol;
	};

	const props: Props = $props();
	const context = getContext();

	// An FS badge already down while the reels after it anticipate (2026-12-06, feedback: "no scatter
	// tease effects or sound?"): an icy light and glints behind it (ScatterTease), its glow playing over
	// and over (teaseGlow), and a slight shiver on the anticipation's beats (no swell: the user didn't
	// want the badges popping, 2026-12-04)
	const isScatter = $derived(props.reelSymbol.rawSymbol.name === 'S');
	const teasing = $derived(
		isScatter &&
			stateAnticipation.active &&
			context.stateGame.board[props.reelIndex].reelState.motion === 'stopped',
	);

	// the letter playing its idle now (letterIdle), if this is one of it; a teasing badge its tease's glow
	const idleId = $derived(
		teasing
			? teaseGlow.id
			: letterIdle.name && letterIdle.name === props.reelSymbol.rawSymbol.name
				? letterIdle.id
				: 0,
	);
	const idleStartedAt = $derived(teasing ? teaseGlow.startedAt : letterIdle.startedAt);
	// (tease glows have ids below 0)
	const onidleend = (id: number) => (id < 0 ? endTeaseGlow(id) : endLetterIdle(id));

	// an ice multiplier's ghost left on this cell (iceGhosts), drawn in its symbol's place (the symbol
	// shrank away under the ice block): on the next spin it falls out of the board with the old set as the
	// symbol would have
	const ghost = $derived(iceGhostOf(props.reelSymbol));
</script>

<!-- a winning symbol is drawn over the board's mask, so its pulse (or hit and its burst) isn't clipped.
	As a spin drops a new set in (and the old one out) a symbol is drawn from a cell above the board
	to a cell below it, the mask clipping it at the frame's panel's edges, under its ice: it slides in from
	under the top ice and out under the bottom one (the user, 2026-12-05: "make the symbols come all the
	way from the edge of the board"; they popped in once their middle was past the top) -->
<SymbolWrap
	x={getSymbolX(props.reelIndex)}
	y={props.reelSymbol.symbolY.current}
	animating={props.reelSymbol.symbolState === 'win' || props.reelSymbol.symbolState === 'explosion'}
	reachAbove={SYMBOL_SIZE}
	reachBelow={SYMBOL_SIZE}
>
	{#if ghost}
		<IceGhost value={ghost.value} red={ghost.red} />
	{:else}
		{#if isScatter}
			<ScatterTease active={teasing} size={SYMBOL_SIZE * (SYMBOL_ART.S?.size ?? 1)} />
		{/if}
		<Container rotation={teasing ? teaseShiver(stateAnticipation.time) : 0}>
			<Symbol
				state={props.reelSymbol.symbolState}
				rawSymbol={props.reelSymbol.rawSymbol}
				{idleId}
				{idleStartedAt}
				{onidleend}
				oncomplete={() => {
					const state = props.reelSymbol.symbolState;
					if (state === 'win' || state === 'explosion' || state === 'vanish')
						props.reelSymbol.oncomplete();
					if (props.reelSymbol.symbolState === 'land') props.reelSymbol.symbolState = 'static';
				}}
			/>
		</Container>
	{/if}
</SymbolWrap>
