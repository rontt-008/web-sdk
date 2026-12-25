<script lang="ts" module>
	import { defineMeta } from '@storybook/addon-svelte-csf';

	const { Story } = defineMeta({
		title: 'Components/<SymbolRig>',
		component: SymbolRig,
	});
</script>

<script lang="ts">
	import { onDestroy, onMount } from 'svelte';
	import { StoryPixiApp } from 'components-storybook';
	import { Container, Rectangle } from 'pixi-svelte';

	import SymbolRig from '../components/SymbolRig.svelte';
	import MultiplierRig from '../components/MultiplierRig.svelte';
	import GameText from '../components/GameText.svelte';
	import assets from '../game/assets';
	import { BALLOON, MULTI_ART, SYMBOL_ART } from '../game/constants';
	import type { PictureSymbol } from '../game/types';

	// The symbols' skeletons (art-source/symbols-spine.py, the FS's fs-spine.py). "all symbols": each idling, and every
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
	const SCATTER = [0.15, 0.36, 0.6, 0.9, 1.25, 1.4];

	// for "effects": multipliers popping, held still at these times (ms into the whole of it), a row a balloon
	const POPPING = [5, 50, 1000];
	const MOMENTS = [0, 85, 180, 290, 310, 330, 350, 420];
	// for "multipliers": they land, and pop POP_AT ms after that, every POP_EVERY ms
	const BALLOONS = Object.keys(MULTI_ART).map(Number);
	const POP_EVERY = 4400;
	const POP_AT = 3000;
	let round = $state(0);
	let since = $state(-POP_AT);
	onMount(() => {
		let frame = 0;
		const step = (now: number) => {
			round = Math.floor(now / POP_EVERY);
			since = (now % POP_EVERY) - POP_AT;
			frame = requestAnimationFrame(step);
		};
		frame = requestAnimationFrame(step);
		return () => cancelAnimationFrame(frame);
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
			<GameText anchor={0} x={20} y={680} text={beat % 2 ? 'land' : 'hit'} size={30} />
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- the animations held still: a row a symbol, a column a moment (FRAMES) -->
<Story name="frames">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<Rectangle width={1280} height={1500} backgroundColor={ROOM} />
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

<!-- the free spins symbol: its hit held still at these times (s), big, and landing and hitting in turn (right) -->
<Story name="free spins symbol">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<Rectangle width={1280} height={720} backgroundColor={ROOM} />
			{#each SCATTER as time, i (i)}
				<Container x={150 + (i % 3) * 290} y={190 + Math.floor(i / 3) * 340}>
					<SymbolRig name="S" size={210} at={{ animation: 'hit', time }} />
				</Container>
			{/each}
			<Container x={1075} y={360}>
				<SymbolRig name="S" size={260} {lands} {hits} />
			</Container>
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- the multiplier balloons: each landing, idling and popping, over and over -->
<Story name="multipliers">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<Rectangle width={1280} height={720} backgroundColor={ROOM} />
			{#each BALLOONS as value, i (value)}
				<Container x={140 + (i % 5) * 250} y={190 + Math.floor(i / 5) * 330}>
					{#if since < BALLOON.swell}
						{#key round}
							<MultiplierRig {value} size={150} landing popping={since < 0 ? null : since} />
						{/key}
					{:else if since < BALLOON.swell + BALLOON.burst}
						<MultiplierRig {value} size={150} burst={since - BALLOON.swell} />
					{/if}
				</Container>
			{/each}
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- multipliers popping (MultiplierRig), held still: a row a balloon (POPPING), a column a moment (MOMENTS) -->
<Story name="effects">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<Rectangle width={1280} height={720} backgroundColor={ROOM} />
			{#each POPPING as value, row (value)}
				{#each MOMENTS as time, col (time)}
					<Container x={90 + col * 157} y={120 + row * 235}>
						{#if time < BALLOON.swell}
							<MultiplierRig {value} size={74} popping={time} />
						{:else}
							<MultiplierRig {value} size={74} burst={time - BALLOON.swell} />
						{/if}
					</Container>
				{/each}
			{/each}
		</StoryPixiApp>
	{/snippet}
</Story>
