<script lang="ts">
	import { backOut } from 'svelte/easing';

	import { fxClock } from '../game/fxClock.svelte';
	import { gameTextLetters, gameTextWidth } from '../game/gameFont';
	import GameText from './GameText.svelte';

	// A line in the game's font whose letters ride a slow wave (`wave`: how high, of their size), its middle on x, y;
	// as GameText, its letters are `size` tall, or smaller if it would be wider than `maxWidth`. With `pops` they pop
	// in one after another as it comes. Written at SIZE and scaled.
	type Props = {
		text: string;
		size: number;
		maxWidth?: number;
		x?: number;
		y?: number;
		wave?: number;
		pops?: boolean;
	};
	const {
		text,
		size,
		maxWidth = Infinity,
		x = 0,
		y = 0,
		wave = 0.045,
		pops = false,
	}: Props = $props();

	const SIZE = 100;
	const POP = { every: 14, time: 240 };
	const born = fxClock.now;

	const letters = $derived(gameTextLetters(text, SIZE));
	const scale = $derived(Math.min(size / SIZE, maxWidth / gameTextWidth(text, SIZE)));
	const riding = (i: number) => Math.sin(fxClock.now / 210 - 0.75 * i);
	const popped = (i: number) => {
		if (!pops) return 1;
		return backOut(Math.min(1, Math.max(0, (fxClock.now - born - i * POP.every) / POP.time)));
	};
</script>

{#each letters as { letter, x: at }, i (i)}
	<GameText
		x={x + at * scale}
		y={y + SIZE * scale * wave * riding(i)}
		scale={scale * popped(i)}
		text={letter}
		size={SIZE}
	/>
{/each}
