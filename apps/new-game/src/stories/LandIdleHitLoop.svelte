<script lang="ts">
	import { Container, Rectangle, Text } from 'pixi-svelte';

	import Symbol from '../components/Symbol.svelte';
	import { SYMBOL_SIZE } from '../game/constants';
	import type { SymbolState } from '../game/types';

	// (the "<symbol> land, idle and hit" stories) an unframed mushroom symbol (`name`: the wild, H4, H5) or a stone
	// letter (L1-L5: no idle, it rests as its still), `scale` times its size on the board, in a cell between two
	// framed premiums (as big as they are on the board): it lands (its drop), idles IDLE_MS, plays its hit (as when
	// it wins: Symbol's explosion, it ends gone), the cell stays empty GONE_MS, and the round starts over. `first`
	// 'spawn': it spawns instead of landing (the WILD's spawn, as a hit's new WILD in the tumble)
	type Props = {
		name?: 'W' | 'H4' | 'H5' | 'L1' | 'L2' | 'L3' | 'L4' | 'L5';
		scale?: number;
		first?: 'land' | 'spawn';
	};
	const props: Props = $props();
	const IDLE_MS = 2500;
	const GONE_MS = 800;
	const scale = $derived(props.scale ?? 2);
	const name = $derived(props.name ?? 'W');
	const NEIGHBOURS = [
		{ name: 'H1', x: -1 },
		{ name: 'H2', x: 1 },
	] as const;

	let round = $state(0);
	let symbolState = $state<SymbolState>('land');

	$effect(() => {
		round;
		symbolState = props.first ?? 'land';
	});

	// (Symbol completes its idle at once: only the land's, the spawn's and the hit's ends count)
	const complete = () => {
		if (symbolState === 'land' || symbolState === 'spawn') {
			symbolState = 'static';
			setTimeout(() => (symbolState = 'explosion'), IDLE_MS);
		} else if (symbolState === 'explosion') {
			setTimeout(() => round++, GONE_MS);
		}
	};
</script>

<Container x={SYMBOL_SIZE * scale * 1.5} y={SYMBOL_SIZE * scale * 1.2} {scale}>
	{#each [-1, 0, 1] as x}
		<Rectangle
			x={x * SYMBOL_SIZE}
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
		text={`${name}: ${symbolState}`}
		style={{ fontSize: 12, fill: 0x222222 }}
	/>
	{#each NEIGHBOURS as cell}
		<Symbol x={cell.x * SYMBOL_SIZE} y={0} rawSymbol={{ name: cell.name }} state="static" />
	{/each}
	{#key round}
		<Symbol x={0} y={0} rawSymbol={{ name }} state={symbolState} oncomplete={complete} />
	{/key}
</Container>
