<script lang="ts">
	import { untrack } from 'svelte';

	import { Container, SpineProvider, Sprite } from 'pixi-svelte';

	import {
		CHESTS,
		CHEST_PICTURE,
		IDLING,
		SYMBOL_PICTURE,
		SYMBOL_PICTURES,
		SYMBOL_SIZE,
		SYMBOL_SPINES,
		WILD,
	} from '../game/constants';
	import type { SymbolState, RawSymbol } from '../game/types';
	import SymbolSpine from './SymbolSpine.svelte';
	import WildMultiplier from './WildMultiplier.svelte';

	// A symbol: its picture (SYMBOL_PICTURES), SYMBOL_PICTURE of a cell big, a WILD (WILD.picture) and a chest (CHEST_PICTURE) a
	// little bigger. The premiums, the letters and the chests land and
	// win with the user's animations (SYMBOL_SPINES, SymbolSpine), whose end is the oncomplete, and a premium, a WILD and a chest idle
	// between them (IDLING), but for one that is `still`. Every other state is the still picture, done at once. A WILD is never
	// the still picture: its multiplier (WildMultiplier) changes.

	type Props = {
		x?: number;
		y?: number;
		state: SymbolState;
		rawSymbol: RawSymbol;
		// when its land began (performance.now()), if before it was drawn
		landStartedAt?: number;
		// on its way down onto the board, not landing yet: it doesn't idle
		still?: boolean;
		oncomplete?: () => void;
	};

	const props: Props = $props();
	const spine = $derived(SYMBOL_SPINES[props.rawSymbol.name]);
	const isWild = $derived(props.rawSymbol.name === 'W');
	const picture = $derived.by(() => {
		if (isWild) return SYMBOL_SIZE * WILD.picture;
		return SYMBOL_SIZE * (CHESTS.has(props.rawSymbol.name) ? CHEST_PICTURE : SYMBOL_PICTURE);
	});
	const play = $derived.by(() => {
		if (props.rawSymbol.eaten) return undefined;
		if (props.state === 'win') return 'hit';
		if (props.state === 'land') return 'land';
		return IDLING.has(props.rawSymbol.name) && (!props.still || isWild) ? 'idle' : undefined;
	});

	// (a land and a hit are complete when they end: SymbolSpine)
	$effect(() => {
		void props.state;
		if (play === 'land' || play === 'hit') return;
		untrack(() => props.oncomplete?.());
	});
</script>

<Container x={props.x} y={props.y}>
	{#if play}
		{#key spine}
			<SpineProvider key={spine} height={picture}>
				<SymbolSpine
					{play}
					owner={props.rawSymbol}
					startedAt={props.landStartedAt}
					oncomplete={() => props.oncomplete?.()}
				/>
				{#if isWild}
					<WildMultiplier multiplier={props.rawSymbol.multiplier ?? 1} />
				{/if}
			</SpineProvider>
		{/key}
	{:else if !props.rawSymbol.eaten}
		<Sprite
			key={SYMBOL_PICTURES[props.rawSymbol.name]}
			anchor={0.5}
			width={picture}
			height={picture}
		/>
	{/if}
</Container>
