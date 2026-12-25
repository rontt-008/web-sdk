<script lang="ts" module>
	import { defineMeta } from '@storybook/addon-svelte-csf';

	const { Story } = defineMeta({
		title: 'Components/<Symbol>',
		component: Symbol,
		args: {
			x: 100,
			y: 100,
			rawSymbol: { name: 'S', scatter: true },
			state: 'static',
		},
	});
</script>

<script lang="ts">
	import { Container, Text } from 'pixi-svelte';
	import { StoryPixiApp } from 'components-storybook';

	import Symbol from '../components/Symbol.svelte';
	import PremiumHitsLoop from './PremiumHitsLoop.svelte';
	import FsSymbolLoop from './FsSymbolLoop.svelte';
	import LandIdleHitLoop from './LandIdleHitLoop.svelte';
	import { SYMBOL_STATES } from '../game/types';
	import assets from '../game/assets';

	const BASE = 180;

	const SYMBOLS_LEFT = [
		{ name: 'L1' },
		{ name: 'L2' },
		{ name: 'L3' },
		{ name: 'L4' },
		{ name: 'L5' },
	] as const;

	const LETTERS = ['L1', 'L2', 'L3', 'L4', 'L5'] as const;

	const SYMBOLS_RIGHT = [
		{ name: 'S' },
		{ name: 'W', multiplier: 2 },
		{ name: 'H1' },
		{ name: 'H3' },
		{ name: 'H2' },
		{ name: 'H4' },
		{ name: 'H5' },
	] as const;
</script>

<Story name="component">
	{#snippet template(args)}
		<StoryPixiApp {assets}>
			<Symbol {...args} oncomplete={() => console.log('complete')} />
		</StoryPixiApp>
	{/snippet}
</Story>

<Story name="symbols">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<Container scale={0.5}>
				{#each SYMBOLS_LEFT as symbol, rowIndex}
					{#each SYMBOL_STATES as state, columnIndex}
						{@const x = (columnIndex + 1) * BASE}
						{@const y = (rowIndex + 1) * BASE}
						<Text {x} y={y - 100} anchor={{ x: 0.5, y: 0 }} text={`${symbol.name}: ${state}`} />
						<Symbol {x} {y} rawSymbol={symbol} {state} loop />
					{/each}
				{/each}
			</Container>

			<Container scale={0.5} x={550}>
				{#each SYMBOLS_RIGHT as symbol, rowIndex}
					{#each SYMBOL_STATES as state, columnIndex}
						{@const x = (columnIndex + 1) * BASE}
						{@const y = (rowIndex + 1) * BASE}
						<Text {x} y={y - 100} anchor={{ x: 0.5, y: 0 }} text={`${symbol.name}: ${state}`} />
						<Symbol {x} {y} rawSymbol={symbol} {state} loop />
					{/each}
				{/each}
			</Container>
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- the premiums' hits (the user's <name>_hit.blend), on a loop: idle, hit (ends gone), again -->
<Story name="premium hits">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<PremiumHitsLoop />
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- the unframed mushroom symbols (the user's <name>_land/_drop, _idle and _hit .blends), each on a loop: land, idle,
	hit (ends gone), again -->
<Story name="wild land, idle and hit">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<LandIdleHitLoop name="W" />
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- the WILD's spawn (the user's mushroom_wild_spawn.blend: a hit's new WILD appearing), then its idle and hit -->
<Story name="wild spawn, idle and hit">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<LandIdleHitLoop name="W" first="spawn" />
		</StoryPixiApp>
	{/snippet}
</Story>

<Story name="blue log (H4) land, idle and hit">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<LandIdleHitLoop name="H4" />
		</StoryPixiApp>
	{/snippet}
</Story>

<Story name="mossy skull (H5) land, idle and hit">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<LandIdleHitLoop name="H5" />
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- the stone letters A K Q J 10 (the user's rock_<x>_land and _hit .blends), each on a loop: land, rest (its
	still: no idle), hit (ends gone), again -->
<Story name="letters land and hit">
	{#snippet template()}
		<StoryPixiApp {assets}>
			{#each LETTERS as name, i}
				<Container x={(i % 3) * 400} y={Math.floor(i / 3) * 190}>
					<LandIdleHitLoop {name} scale={1} />
				</Container>
			{/each}
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- the FS symbol (the user's fs_drop.blend and fs_hit.blend), on a loop: land, rest, hit, rest, again -->
<Story name="fs land and hit">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<FsSymbolLoop />
		</StoryPixiApp>
	{/snippet}
</Story>
