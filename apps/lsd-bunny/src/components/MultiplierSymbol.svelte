<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { Graphics, Sprite } from 'pixi-svelte';

	import { MULTI, MULTI_ART } from '../game/constants';
	import GameText from './GameText.svelte';
	import MultiplierRig from './MultiplierRig.svelte';

	// A multiplier symbol (M) for its multiplier (`value`), `size` across (board units), centred on 0, 0: the user's
	// balloon with its number in it, its ball `size` wide and on 0, 0. While `still` it is its picture (constants
	// MULTI_ART), else its skeleton (MultiplierRig: landing, idling, and swelling as it pops, `popping` ms into that); or,
	// for a multiplier the sheet has none for, drawn: a glowing purple orb with a dark outline, lit from its top left, its
	// multiplier on it in the game's font
	type Props = {
		size: number;
		value: number;
		still?: boolean;
		landing?: boolean;
		lands?: number;
		speed?: number;
		popping?: number | null;
	};
	const props: Props = $props();

	const art = $derived(MULTI_ART[props.value]);

	const radius = $derived((props.size * MULTI.orb) / 2);

	const draw = (graphics: PIXI.Graphics) => {
		const r = radius;
		const C = MULTI.colors;
		graphics.clear();
		graphics.circle(0, 0, r * 1.12).fill({ color: C.halo, alpha: 0.3 });
		graphics
			.circle(0, 0, r)
			.fill(C.dark)
			.stroke({ width: r * 0.1, color: C.ink });
		graphics.circle(-r * 0.05, -r * 0.07, r * 0.84).fill(C.orb);
		graphics.circle(-r * 0.16, -r * 0.2, r * 0.55).fill({ color: C.light, alpha: 0.65 });
		graphics
			.ellipse(-r * 0.36, -r * 0.46, r * 0.22, r * 0.13)
			.fill({ color: 0xffffff, alpha: 0.85 });
	};
</script>

{#if art && (props.still ?? true)}
	<Sprite
		key={art.key}
		anchor={{ x: art.ball.x / art.width, y: art.ball.y / art.height }}
		scale={props.size / art.ball.size}
	/>
{:else if art}
	<MultiplierRig
		value={props.value}
		size={props.size}
		landing={props.landing}
		lands={props.lands}
		speed={props.speed}
		popping={props.popping}
	/>
{:else}
	<Graphics {draw} />
	<GameText text={`x${props.value}`} size={radius} maxWidth={radius * 1.7} />
{/if}
