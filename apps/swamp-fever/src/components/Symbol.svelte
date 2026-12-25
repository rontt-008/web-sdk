<script lang="ts">
	import { untrack } from 'svelte';

	import { Container, SpineProvider, Sprite } from 'pixi-svelte';

	import {
		FLIES,
		FLY_GROWN,
		IDLING,
		SYMBOL_PICTURE,
		SYMBOL_PICTURES,
		SYMBOL_SIZE,
		SYMBOL_SPINES,
	} from '../game/constants';
	import type { SymbolState, RawSymbol } from '../game/types';
	import SymbolSpine from './SymbolSpine.svelte';

	// A symbol: the user's picture (SYMBOL_PICTURES), SYMBOL_PICTURE of a cell big. It lands and wins with its own animations
	// (SYMBOL_SPINES, SymbolSpine), whose end is the oncomplete, and a premium and the flies idle between them (IDLING), but for
	// one that is `still`. Every other state is the still picture, done at once.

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
		loop?: boolean;
	};

	const props: Props = $props();
	const name = $derived(props.rawSymbol.name);
	const play = $derived.by(() => {
		if (props.rawSymbol.eaten) return undefined;
		if (props.state === 'win' && !FLIES.has(name)) return 'hit';
		if (props.state === 'land') return 'land';
		return IDLING.has(name) && !props.still ? 'idle' : undefined;
	});
	const picture = $derived(
		SYMBOL_SIZE * SYMBOL_PICTURE * (name === 'F' || name === 'G' ? FLY_GROWN[name] : 1),
	);

	// (a land and a hit are complete when they end: SymbolSpine)
	$effect(() => {
		void props.state;
		if (play === 'land' || play === 'hit') return;
		untrack(() => props.oncomplete?.());
	});
</script>

<Container x={props.x} y={props.y}>
	{#if play}
		{#key SYMBOL_SPINES[name]}
			<SpineProvider key={SYMBOL_SPINES[name]} height={picture}>
				<SymbolSpine
					{play}
					owner={props.rawSymbol}
					startedAt={props.landStartedAt}
					loop={props.loop}
					oncomplete={() => props.oncomplete?.()}
				/>
			</SpineProvider>
		{/key}
	{:else if !props.rawSymbol.eaten}
		<Sprite key={SYMBOL_PICTURES[name]} anchor={0.5} width={picture} height={picture} />
	{/if}
</Container>
