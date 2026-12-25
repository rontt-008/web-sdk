<script lang="ts" module>
	import { defineMeta } from '@storybook/addon-svelte-csf';

	const { Story } = defineMeta({
		title: 'Components/<Bunny>',
		component: Bunny,
		args: { x: 400, y: 700, scale: 0.42 },
	});
</script>

<script lang="ts">
	import { onDestroy } from 'svelte';
	import { StoryPixiApp } from 'components-storybook';
	import { Rectangle, Text } from 'pixi-svelte';

	import Bunny from '../components/Bunny.svelte';
	import assets from '../game/assets';
	import { SYMBOL_ART } from '../game/constants';
	import type { SymbolName } from '../game/types';
	import WinningBunny from './WinningBunny.svelte';

	// for "throw": a throw every THROW_EVERY ms, each of the next symbol (it flies off on its own here:
	// in the game, the board takes it as it is let go)
	const THROW_EVERY = 3000;
	const SYMBOLS = Object.keys(SYMBOL_ART) as SymbolName[];
	let throws = $state(0);
	const holding = $derived(SYMBOLS[throws % SYMBOLS.length]);
	// for the stills: what it holds
	const HELD: SymbolName = 'H2';

	// for "eye glow": its eyes light up every GLOW_EVERY ms
	const GLOW_EVERY = 2200;
	let glows = $state(0);
	const glowTimer = setInterval(() => (glows += 1), GLOW_EVERY);
	onDestroy(() => clearInterval(glowTimer));
	const timer = setInterval(() => (throws += 1), THROW_EVERY);
	onDestroy(() => clearInterval(timer));

	// for "bite": it takes a bite every BITE_EVERY ms
	const BITE_EVERY = 3000;
	let bites = $state(0);
	const biteTimer = setInterval(() => (bites += 1), BITE_EVERY);
	onDestroy(() => clearInterval(biteTimer));

	// for "throw frames": the throw held at these times (s), in rows
	const FRAMES = [0, 0.2, 0.32, 0.45, 0.6, 0.7, 0.74, 0.78, 0.84, 0.95, 1.2, 1.5];
	const PER_ROW = 6;
	const CELL = { width: 210, height: 340, scale: 0.19 };
	// for "throw closeup": a few of them bigger
	const CLOSE = [0.55, 0.7, 0.74, 0.9];
	const ROOM = 0x2a1f3d;
</script>

<!-- The bunny alone, its idle loop playing (x, y = its feet) -->
<Story name="idle">
	{#snippet template(args)}
		<StoryPixiApp {assets}>
			<Bunny {...args} />
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- Mirrored as in the game, throwing a symbol to the left every 3 s -->
<Story name="throw" args={{ x: 640, y: 700, scale: 0.42, flip: true }}>
	{#snippet template(args)}
		<StoryPixiApp {assets}>
			<Bunny {...args} {throws} {holding} />
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- Mirrored as in the game, its eyes lighting up violet (as multipliers land) again and again, big -->
<Story name="eye glow" args={{ x: 640, y: 1150, scale: 0.75, flip: true }}>
	{#snippet template(args)}
		<StoryPixiApp {assets}>
			<Rectangle width={1400} height={800} backgroundColor={ROOM} />
			<Bunny {...args} {glows} />
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- Mirrored as in the game, taking a bite at the board and chewing (as a carrot lands) again and again, big -->
<Story name="bite" args={{ x: 700, y: 1150, scale: 0.75, flip: true }}>
	{#snippet template(args)}
		<StoryPixiApp {assets}>
			<Rectangle width={1400} height={800} backgroundColor={ROOM} />
			<Bunny {...args} {bites} />
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- Mirrored as in the game, celebrating the win that counts up beside it, a better one each time: it dances, wilder and
     wilder, and as all of it is there leaps with its fist up, does a somersault, or its eyes pop out -->
<Story name="win">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<Rectangle width={1400} height={900} backgroundColor={ROOM} />
			<WinningBunny />
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- The same on its cloud, in the free spins -->
<Story name="win on the cloud">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<Rectangle width={1400} height={900} backgroundColor={ROOM} />
			<WinningBunny cloud />
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- The throw held still at FRAMES' times, mirrored as in the game, to check its poses -->
<Story name="throw frames">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<Rectangle width={1400} height={800} backgroundColor={ROOM} />
			{#each FRAMES as at, k}
				{@const x = 120 + (k % PER_ROW) * CELL.width}
				{@const y = 330 + Math.floor(k / PER_ROW) * CELL.height}
				<Bunny {x} {y} scale={CELL.scale} flip throwAt={at} holding={HELD} />
				<Text
					text={at.toFixed(2) + ' s'}
					x={x - 20}
					y={y + 6}
					style={{ fill: 0xffffff, fontSize: 16, fontFamily: 'monospace' }}
				/>
			{/each}
		</StoryPixiApp>
	{/snippet}
</Story>

<!-- A few frames of the throw bigger, around the fling and release -->
<Story name="throw closeup">
	{#snippet template()}
		<StoryPixiApp {assets}>
			<Rectangle width={1400} height={800} backgroundColor={ROOM} />
			{#each CLOSE as at, k}
				<Bunny x={170 + k * 315} y={560} scale={0.3} flip throwAt={at} holding={HELD} />
				<Text
					text={at.toFixed(2) + ' s'}
					x={140 + k * 315}
					y={570}
					style={{ fill: 0xffffff, fontSize: 18, fontFamily: 'monospace' }}
				/>
			{/each}
		</StoryPixiApp>
	{/snippet}
</Story>
