<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { Graphics, Sprite, Text } from 'pixi-svelte';

	import { FONT_FAMILY, MULTI, MULTI_ART } from '../game/constants';

	// A multiplier symbol (M) for its multiplier (`value`), `size` across (board units), centred on 0, 0:
	// the user's orb for it (constants MULTI_ART), its ball `size` wide and on 0, 0; or, for a multiplier
	// the sheet has none for, drawn: a glowing purple orb with a dark outline, lit from its top left, its
	// multiplier on it in the game's font
	type Props = { size: number; value: number };
	const props: Props = $props();

	const art = $derived(MULTI_ART[props.value]);

	const radius = $derived((props.size * MULTI.orb) / 2);

	const draw = (graphics: PIXI.Graphics) => {
		const r = radius;
		const C = MULTI.colors;
		graphics.clear();
		graphics.circle(0, 0, r * 1.12).fill({ color: C.halo, alpha: 0.3 });
		graphics.circle(0, 0, r).fill(C.dark).stroke({ width: r * 0.1, color: C.ink });
		graphics.circle(-r * 0.05, -r * 0.07, r * 0.84).fill(C.orb);
		graphics.circle(-r * 0.16, -r * 0.2, r * 0.55).fill({ color: C.light, alpha: 0.65 });
		graphics.ellipse(-r * 0.36, -r * 0.46, r * 0.22, r * 0.13).fill({ color: 0xffffff, alpha: 0.85 });
	};
</script>

{#if art}
	<Sprite
		key={art.key}
		anchor={{ x: art.ball.x / art.width, y: art.ball.y / art.height }}
		scale={props.size / art.ball.size}
	/>
{:else}
	<Graphics {draw} />
	<Text
		anchor={0.5}
		y={radius * 0.06}
		text={`x${props.value}`}
		style={{
			fontFamily: FONT_FAMILY,
			fontSize: radius * (props.value >= 100 ? 0.75 : 0.95),
			fill: 0xffffff,
			align: 'center',
			stroke: { color: MULTI.colors.ink, width: radius * 0.16, join: 'round' },
		}}
	/>
{/if}
