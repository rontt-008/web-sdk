<script lang="ts">
	import { Container, Rectangle, Text } from 'pixi-svelte';

	import Symbol from '../components/Symbol.svelte';
	import { SYMBOL_SIZE } from '../game/constants';
	import type { SymbolState } from '../game/types';

	// (the "premium hits" story) the three premiums side by side, `scale` times their size on the board, on a cell
	// grid: each idles IDLE_MS, then plays its hit (Symbol's explosion: it ends gone), the cells stay empty
	// GONE_MS, and the round starts again
	type Props = { scale?: number };
	const props: Props = $props();
	const PREMIUMS = ['H1', 'H2', 'H3'] as const;
	const IDLE_MS = 1500;
	const GONE_MS = 800;
	const scale = $derived(props.scale ?? 2);

	let round = $state(0);
	let symbolState = $state<SymbolState>('static');
	let done = 0;

	$effect(() => {
		round;
		symbolState = 'static';
		done = 0;
		const timer = setTimeout(() => (symbolState = 'explosion'), IDLE_MS);
		return () => clearTimeout(timer);
	});

	// (Symbol completes its rest at once too: only the hits' ends count)
	const complete = () => {
		if (symbolState !== 'explosion' || ++done < PREMIUMS.length) return;
		setTimeout(() => {
			symbolState = 'static';
			round++;
		}, GONE_MS);
	};
</script>

<Container x={SYMBOL_SIZE * scale} y={SYMBOL_SIZE * scale} {scale}>
	{#each PREMIUMS as name, i}
		<Rectangle
			x={i * SYMBOL_SIZE * 1.6}
			anchor={0.5}
			width={SYMBOL_SIZE}
			height={SYMBOL_SIZE}
			borderColor={0x888888}
			borderWidth={1}
			backgroundColor={0x2a2422}
		/>
		<Text
			x={i * SYMBOL_SIZE * 1.6}
			y={-SYMBOL_SIZE * 0.78}
			anchor={0.5}
			text={`${name}: ${symbolState}`}
			style={{ fontSize: 12, fill: 0xffffff }}
		/>
		{#key round}
			<Symbol
				x={i * SYMBOL_SIZE * 1.6}
				y={0}
				rawSymbol={{ name }}
				state={symbolState}
				oncomplete={complete}
			/>
		{/key}
	{/each}
</Container>
