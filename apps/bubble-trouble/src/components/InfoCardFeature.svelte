<script lang="ts" module>
	export type InfoCardInfo = {
		// the symbols' stills at the top (their asset keys), the last in front: their middles from the panel's middle, x
		// and y, and their size, all in the panel's width
		pictures: { key: string; x?: number; y?: number; size: number }[];
		// the feature's name under them
		title: string;
		// and under that, smaller, what it does, a line each: up to four, the last one short
		caption: string[];
	};
</script>

<script lang="ts">
	import { Sprite } from 'pixi-svelte';

	import GameText, { gameTextWidth } from './GameText.svelte';

	// What is on a start screen card (LoadingScreen, InfoCard), a feature of the game: its symbols, its name in the
	// lettering's own blue and what it does in white. Heights are in the panel's (`h`), sizes in its width (`w`; GameText's
	// size is a capital's height).

	type Props = InfoCardInfo & {
		// the card's panel
		width: number;
		height: number;
	};

	const props: Props = $props();

	const PICTURES = { y: 0.248 };
	const TITLE = { y: 0.55, size: 0.14, maxWidth: 0.88 };
	// (its last lines go down between the corals: InfoCard)
	const CAPTION = { y: 0.65, size: 0.1, line: 0.075, maxWidth: [0.88, 0.88, 0.8, 0.56] };

	const w = $derived(props.width);
	const h = $derived(props.height);
	// its lines all as big as the widest one can be
	const captionSize = $derived(
		Math.min(
			w * CAPTION.size,
			...props.caption.map((line, i) => (w * CAPTION.maxWidth[i]) / gameTextWidth(line, 1)),
		),
	);
</script>

{#each props.pictures as picture}
	<Sprite
		key={picture.key}
		anchor={0.5}
		x={w * (0.5 + (picture.x ?? 0))}
		y={h * PICTURES.y + w * (picture.y ?? 0)}
		width={w * picture.size}
		height={w * picture.size}
	/>
{/each}

<GameText
	text={props.title}
	x={w / 2}
	y={h * TITLE.y}
	size={w * TITLE.size}
	maxWidth={w * TITLE.maxWidth}
/>

{#each props.caption as line, index}
	<GameText
		text={line}
		x={w / 2}
		y={h * (CAPTION.y + index * CAPTION.line)}
		size={captionSize}
		color="white"
	/>
{/each}
