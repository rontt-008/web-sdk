<script lang="ts">
	import { Container, Rectangle, Text } from 'pixi-svelte';

	import Symbol from '../components/Symbol.svelte';
	import { SYMBOL_SIZE } from '../game/constants';
	import type { SymbolState } from '../game/types';

	// (the "fs land and hit" story) the FS symbol, `scale` times its size on the board, in a cell between two
	// premiums (as big as they are on the board): it lands (its drop), rests REST_MS, plays its hit (as when it
	// starts free spins: Symbol's win), rests again, and the round starts over
	type Props = { scale?: number };
	const props: Props = $props();
	const REST_MS = 700;
	const scale = $derived(props.scale ?? 2);
	const CELLS = [
		{ name: 'H1', x: -1 },
		{ name: 'S', x: 0 },
		{ name: 'H2', x: 1 },
	] as const;

	let round = $state(0);
	let fsState = $state<SymbolState>('land');

	$effect(() => {
		round;
		fsState = 'land';
	});

	// (Symbol completes its rest at once: only the land's and the hit's ends count)
	const complete = () => {
		if (fsState === 'land') {
			fsState = 'static';
			setTimeout(() => (fsState = 'win'), REST_MS);
		} else if (fsState === 'win') {
			fsState = 'postWinStatic';
			setTimeout(() => round++, REST_MS);
		}
	};
</script>

<Container x={SYMBOL_SIZE * scale * 1.5} y={SYMBOL_SIZE * scale * 1.2} {scale}>
	{#each CELLS as cell}
		<Rectangle
			x={cell.x * SYMBOL_SIZE}
			anchor={0.5}
			width={SYMBOL_SIZE}
			height={SYMBOL_SIZE}
			borderColor={0x888888}
			borderWidth={1}
			backgroundColor={0x2a2422}
		/>
	{/each}
	<Text
		y={-SYMBOL_SIZE * 0.85}
		anchor={0.5}
		text={`S: ${fsState}`}
		style={{ fontSize: 12, fill: 0x222222 }}
	/>
	{#each CELLS as cell}
		{#if cell.name === 'S'}
			{#key round}
				<Symbol x={0} y={0} rawSymbol={{ name: 'S' }} state={fsState} oncomplete={complete} />
			{/key}
		{:else}
			<Symbol x={cell.x * SYMBOL_SIZE} y={0} rawSymbol={{ name: cell.name }} state="static" />
		{/if}
	{/each}
</Container>
