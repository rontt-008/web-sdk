<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { Container, Graphics } from 'pixi-svelte';

	import { THROW_FX } from '../game/constants';
	import { burstPose, flightPose } from '../game/boardPlay.svelte';
	import Symbol from './Symbol.svelte';

	// The bunny's throw over the board (boardPlay playThrow), in MainContainer's units: the symbol flying
	// from its fist to the cell it hits, and the ring bursting where it lands. In front of the bunny.
	const flying = $derived(flightPose());

	const drawBurst = (graphics: PIXI.Graphics) => {
		graphics.clear();
		const ring = burstPose();
		if (!ring) return;
		graphics
			.circle(ring.x, ring.y, ring.radius)
			.stroke({ width: 10 * ring.alpha + 2, color: THROW_FX.ringColor, alpha: ring.alpha });
		graphics.circle(ring.x, ring.y, ring.radius * 0.8).fill({ color: THROW_FX.ringColor, alpha: 0.25 * ring.alpha });
	};
</script>

<Container zIndex={1.5}>
	<Graphics draw={drawBurst} />
	{#if flying}
		<Container x={flying.x} y={flying.y} rotation={flying.rotation}>
			<Symbol name={flying.symbol} size={flying.size} />
		</Container>
	{/if}
</Container>
