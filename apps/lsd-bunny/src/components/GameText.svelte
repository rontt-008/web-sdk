<script lang="ts" module>
	// The soft shadow of a text (`shadow`): faint dark copies of it on top of each other, in rings round a spot a
	// little below it, so it is darkest right under the letters and fades out (all shares of the letters' size)
	export const SHADOW = {
		color: 0x1a0b2b,
		alpha: 0.075,
		x: 0.03,
		y: 0.13,
		rings: [0.05, 0.11, 0.17],
	};
	export const SHADOW_COPIES = SHADOW.rings.flatMap((radius) =>
		Array.from({ length: 6 }, (_, i) => {
			const angle = (Math.PI * i) / 3 + 10 * radius;
			return {
				x: SHADOW.x + radius * Math.cos(angle),
				y: SHADOW.y + radius * Math.sin(angle),
			};
		}),
	);
</script>

<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { BitmapText } from 'pixi-svelte';

	import { gameTextStyle, gameTextWidth, inGameFont, smoothGameFont } from '../game/gameFont';

	// A text in the game's font (gameFont), for everything the game itself writes: the UI's bar and menus have
	// their own (uiTheme). Its letters are `size` tall, outline and all, or smaller if it would be wider than
	// `maxWidth`. Its middle is on x, y unless `anchor` says otherwise. With `shadow` it casts a soft one on what it
	// lies on.
	type Props = {
		text: string;
		size: number;
		maxWidth?: number;
		anchor?: number | PIXI.PointData;
		x?: number;
		y?: number;
		scale?: number;
		shadow?: boolean;
	};
	const {
		text,
		size,
		maxWidth = Infinity,
		anchor = 0.5,
		x = 0,
		y = 0,
		scale = 1,
		shadow = false,
	}: Props = $props();

	smoothGameFont();

	const fit = $derived(Math.min(1, maxWidth / gameTextWidth(text, size)));
	const style = $derived(gameTextStyle(size * fit));
	const unit = $derived(size * fit * scale);
</script>

{#if shadow}
	{#each SHADOW_COPIES as copy, i (i)}
		<BitmapText
			{anchor}
			x={x + copy.x * unit}
			y={y + copy.y * unit}
			{scale}
			alpha={SHADOW.alpha}
			text={inGameFont(text)}
			style={{ ...style, fill: SHADOW.color }}
		/>
	{/each}
{/if}
<BitmapText {anchor} {x} {y} {scale} text={inGameFont(text)} {style} />
