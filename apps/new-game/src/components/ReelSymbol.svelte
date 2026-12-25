<script lang="ts">
	import { Tween } from 'svelte/motion';

	import { Container } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import Symbol from './Symbol.svelte';
	import SymbolWrap from './SymbolWrap.svelte';
	import { getContext } from '../game/context';
	import { SYMBOL_SIZE, WIN_FOCUS } from '../game/constants';
	import { getSymbolX } from '../game/utils';
	import type { ReelSymbol } from '../game/stateGame.svelte';

	type Props = {
		reelIndex: number;
		reelSymbol: ReelSymbol;
	};

	const props: Props = $props();
	const context = getContext();

	// A symbol of the new set still dropping in, before its land starts, is at rest (a premium on its first
	// frame, as it was while the reels spun), not playing its idle on the way down
	const motion = $derived(context.stateGame.board[props.reelIndex].reelState.motion);
	const place = $derived((props.reelSymbol.symbolIndexOfBoard + 0.5) * SYMBOL_SIZE);
	const dropping = $derived(
		props.reelSymbol.symbolState === 'static' &&
			(motion === 'hanging' || motion === 'fallingIn') &&
			props.reelSymbol.symbolY.current < place - 0.5,
	);

	// While a hit's wins are shown (stateGame.winFocus) the symbols not winning just then go darker (WIN_FOCUS:
	// their brightness, fading in `fade` ms), so the win showing stands out (the user, 2026-12-18: "make each
	// hit easier to see / more clearer, one at a time, other symbols become darker"). A tint: it reaches
	// into the premiums' skeletons too (Spine takes its container's colour).
	const ANIMATING = ['win', 'explosion', 'vanish'];
	const animating = $derived(ANIMATING.includes(props.reelSymbol.symbolState));
	const brightness = new Tween(1);
	$effect(() => {
		const target = context.stateGame.winFocus && !animating ? WIN_FOCUS.dim : 1;
		brightness.set(target, { duration: WIN_FOCUS.fade / stateBetDerived.timeScale() });
	});
	const tint = $derived.by(() => {
		const level = Math.round(brightness.current * 255);
		return (level << 16) | (level << 8) | level;
	});
</script>

<!-- a winning symbol pulses on the unmasked layer, so it isn't clipped at the board's edge (and one
 that goes, explosion). As a spin drops a new set in (and the old one out) a symbol is drawn from a cell
 above the board to a cell below it, the mask clipping it at the board's edges, under the frame: it slides
 in from under the top of the frame and out under the bottom (Snow Blind's) -->
<SymbolWrap
	x={getSymbolX(props.reelIndex)}
	y={props.reelSymbol.symbolY.current}
	{animating}
	reachAbove={SYMBOL_SIZE}
	reachBelow={SYMBOL_SIZE}
>
	<Container {tint}>
		<Symbol
			state={dropping ? 'spin' : props.reelSymbol.symbolState}
			rawSymbol={props.reelSymbol.rawSymbol}
			oncomplete={() => {
				if (ANIMATING.includes(props.reelSymbol.symbolState)) props.reelSymbol.oncomplete();
				if (props.reelSymbol.symbolState === 'land') props.reelSymbol.symbolState = 'static';
			}}
		/>
	</Container>
</SymbolWrap>
