<script lang="ts" module>
	import { defineMeta } from '@storybook/addon-svelte-csf';

	const { Story } = defineMeta({
		title: 'Components/<SymbolRig>',
		component: SymbolRig,
	});
</script>

<script lang="ts">
	import { onDestroy } from 'svelte';
	import { StoryPixiApp } from 'components-storybook';
	import { Container, Rectangle, Text } from 'pixi-svelte';

	import SymbolRig from '../components/SymbolRig.svelte';
	import BoardFxLayer from '../components/BoardFxLayer.svelte';
	import MultiplierSymbol from '../components/MultiplierSymbol.svelte';
	import { EFFECT_TIME, type BoardEffect } from '../game/boardPlay.svelte';
	import assets from '../game/assets';
	import { BALLOON, FONT_FAMILY, SYMBOL_ART } from '../game/constants';
	import type { PictureSymbol } from '../game/types';

	// The symbols' skeletons (art-source/symbols-spine.py). "all symbols": each idling, and every
	// EVERY ms all of them land, then (EVERY later) hit, in turn. "frames": each animation held still at
	// these times, a row a symbol, to look at.
	const SYMBOLS = Object.keys(SYMBOL_ART) as PictureSymbol[];
	const SIZE = 150;
	const PER_ROW = 6;
	const EVERY = 2200;
	let beat = $state(0);
	const timer = setInterval(() => (beat += 1), EVERY);
	onDestroy(() => clearInterval(timer));
	const lands = $derived(Math.ceil(beat / 2));
	const hits = $derived(Math.floor(beat / 2));

	const FRAMES: { animation: 'idle' | 'land' | 'hit'; time: number }[] = [
		{ animation: 'idle', time: 1 },
		{ animation: 'idle', time: 3 },
		{ animation: 'land', time: 0.08 },
		{ animation: 'hit', time: 0.12 },
		{ animation: 'hit', time: 0.34 },
		{ animation: 'hit', time: 0.62 },
	];
	const TWEAK = [0.05, 0.12, 0.2, 0.33, 0.5, 0.8];

	// for "effects": each kind of effect held still at these points of it (0 to 1), a row a kind, and a
	// multiplier inflating as it pops (as balloonPose has it)
	const NOW = 100000;
	const MOMENTS = [0.05, 0.15, 0.3, 0.5, 0.75];
	const KINDS: BoardEffect['kind'][] = ['balloon'];
	const EFFECTS: BoardEffect[] = KINDS.flatMap((kind, row) =>
		MOMENTS.map((t, col) => ({
			id: row * 10 + col,
			kind,
			x: 200 + col * 210,
			y: 150 + row * 210,
			size: 100,
			start: NOW - t * EFFECT_TIME[kind],
			seed: 0.37 + col * 0.11,
		})),
	);
	const INFLATE = [0, 0.3, 0.6, 0.85, 0.99].map((t) => {
		const grow = 1 + (BALLOON.swell - 1) * t * t * t;
		const wobble = 0.08 * t * Math.sin(Math.PI * 6 * t);
		return { x: grow * (1 + wobble), y: grow * (1 - wobble) };
	});
	const ROOM = 0x2a1f3d;
</script>

<!-- every symbol idling, landing and hitting in turn (the wild's hit is its tweak) -->
<Story name="all symbols">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<Rectangle width={1280} height={720} backgroundColor={ROOM} />
			{#each SYMBOLS as name, i (name)}
				<Container x={140 + (i % PER_ROW) * 200} y={180 + Math.floor(i / PER_ROW) * 260}>
					<SymbolRig {name} size={SIZE} {lands} {hits} />
				</Container>
			{/each}
			<Text
				x={20}
				y={680}
				text={beat % 2 ? 'land' : 'hit'}
				style={{ fontFamily: FONT_FAMILY, fontSize: 28, fill: 0xffffff }}
			/>
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- the animations held still: a row a symbol, a column a moment (FRAMES) -->
<Story name="frames">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<Rectangle width={1280} height={1400} backgroundColor={ROOM} />
			{#each SYMBOLS as name, row (name)}
				{#each FRAMES as at, col (col)}
					<Container x={80 + col * 110} y={70 + row * 118}>
						<SymbolRig {name} size={100} {at} />
					</Container>
				{/each}
			{/each}
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- the wild's tweak held still at these times (s), big, and playing every other beat (right) -->
<Story name="wild tweak">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<Rectangle width={1280} height={720} backgroundColor={ROOM} />
			{#each TWEAK as time, i (i)}
				<Container x={170 + (i % 3) * 320} y={185 + Math.floor(i / 3) * 350}>
					<SymbolRig name="W" size={290} at={{ animation: 'hit', time }} />
				</Container>
			{/each}
			<Container x={1150} y={360}>
				<SymbolRig name="W" size={200} {hits} />
			</Container>
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- the board's effects held still (BoardFxLayer): a row a kind (a multiplier's balloon bursting),
	 a column a moment (MOMENTS); and below, a multiplier inflating before it bursts -->
<Story name="effects">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<Rectangle width={1280} height={720} backgroundColor={ROOM} />
			<BoardFxLayer effects={EFFECTS} now={NOW} />
			{#each INFLATE as scale, i (i)}
				<Container x={200 + i * 210} y={450} {scale}>
					<MultiplierSymbol size={100} value={[2, 5, 25, 100, 1000][i]} />
				</Container>
			{/each}
		</StoryPixiApp>
	{/snippet}
</Story>
