<script lang="ts" module>
	// what a card shows big at the top: a symbol's still (its asset key), `count` of them stacked in a
	// little pyramid (the fewer in the back row, the more in front), or a word in the ice font, with
	// symbols over it if `over` has them (each its key, x from the middle and size in the panel's width, y
	// in its height; the last drawn in front)
	export type InfoCardPicture =
		| { sprite: string }
		| { sprite: string; count: number }
		| { word: string; over?: { key: string; x: number; y: number; size: number }[] };
</script>

<script lang="ts">
	import { Sprite } from 'pixi-svelte';

	import IceText from './IceText.svelte';

	type Props = {
		// the card's panel (InfoCard)
		width: number;
		height: number;
		picture: InfoCardPicture;
		// the feature's name under it
		title: string;
		// and under that, smaller, what it does, a line each
		caption: string[];
	};

	const props: Props = $props();

	// A start screen card's one feature (LoadingScreen), all in the ice font (IceText): its picture big at
	// the top, its name under it and what it does at the bottom, as Crystal Hollows' cards are. Places are
	// in the panel's height (`h`), sizes in its width (`w`; IceText's size is a capital's height). A pyramid
	// of symbols: each `stackSize`, `stackStep` apart in a row, the rows `stackRows` apart. A word (the max
	// win) is short, so its title comes up to `wordY`, the word `wordGap` over it (2026-12-05, the user:
	// "move the max win closer to the number"). The caption's first line `below` the title, the next `line`
	// under it.
	// Each kind of line in its own colour (the user, the same day: "make the max win text different color
	// use multiple colors on different texts so its easier to read"): the picture's word in the ice
	// itself, the title gold, the caption snow white (IceText's color).
	const PICTURE = { y: 0.28, size: 0.78, word: 0.3, stackSize: 0.33, stackStep: 0.3, stackRows: 0.25 };
	const TITLE = { y: 0.6, wordY: 0.5, wordGap: 0.08, size: 0.13, color: 'gold' as const };
	const CAPTION = { below: 0.11, size: 0.068, line: 0.125, color: 'snow' as const };

	const w = $derived(props.width);
	const h = $derived(props.height);
	const size = $derived(w * PICTURE.size);
	// (a word alone brings its title up to it; with symbols over it, the title stays level with the other
	// cards' and the word sits between them: the user, 2026-12-05, of the max win card: "this looks empty
	// add something to it")
	const over = $derived('over' in props.picture ? (props.picture.over ?? []) : []);
	const titleY = $derived('word' in props.picture && !over.length ? h * TITLE.wordY : h * TITLE.y);
	// the pyramid's symbols, the back row first
	const stack = $derived.by(() => {
		if (!('count' in props.picture)) return [];
		const n = props.picture.count;
		const rows = n > 1 ? [Math.floor(n / 2), Math.ceil(n / 2)] : [n];
		return rows.flatMap((inRow, row) =>
			Array.from({ length: inRow }, (_, i) => ({
				x: w / 2 + (i - (inRow - 1) / 2) * w * PICTURE.stackStep,
				y: h * PICTURE.y + (row - (rows.length - 1) / 2) * w * PICTURE.stackRows,
			})),
		);
	});
</script>

{#if 'word' in props.picture}
	{#each over as symbol}
		<Sprite
			key={symbol.key}
			anchor={0.5}
			x={w / 2 + symbol.x * w}
			y={symbol.y * h}
			width={symbol.size * w}
			height={symbol.size * w}
		/>
	{/each}
	<IceText
		text={props.picture.word}
		x={w / 2}
		y={titleY - w * (TITLE.size / 2 + TITLE.wordGap + PICTURE.word / 2)}
		size={w * PICTURE.word}
		maxWidth={w * 0.92}
	/>
{:else if 'count' in props.picture}
	{#each stack as at}
		<Sprite
			key={props.picture.sprite}
			anchor={0.5}
			x={at.x}
			y={at.y}
			width={w * PICTURE.stackSize}
			height={w * PICTURE.stackSize}
		/>
	{/each}
{:else}
	<Sprite
		key={props.picture.sprite}
		anchor={0.5}
		x={w / 2}
		y={h * PICTURE.y}
		width={size}
		height={size}
	/>
{/if}

<IceText
	text={props.title}
	x={w / 2}
	y={titleY}
	size={w * TITLE.size}
	maxWidth={w * 0.94}
	color={TITLE.color}
/>

{#each props.caption as line, index}
	<IceText
		text={line}
		x={w / 2}
		y={titleY + h * CAPTION.below + index * w * CAPTION.line}
		size={w * CAPTION.size}
		maxWidth={w * 0.92}
		color={CAPTION.color}
	/>
{/each}
