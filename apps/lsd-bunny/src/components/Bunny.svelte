<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { Container, Graphics, SpineProvider, SpineTrack } from 'pixi-svelte';

	import { BUNNY, THROW_FX } from '../game/constants';
	import type { SymbolName } from '../game/types';
	import BunnyThrow from './BunnyThrow.svelte';
	import BunnyHeld from './BunnyHeld.svelte';
	import BunnyGlow from './BunnyGlow.svelte';

	// The bunny (the user's bunny.png as a Spine skeleton, art-source/bunny-spine.py) playing its idle
	// loop forever, in the game room's light (baked into its picture by the script, for it standing
	// mirrored right of the board). x and y are where its feet stand (the skeleton's origin); at scale 1
	// it is the drawing's full size, 1024 x 1536. flip mirrors it left to right (round its origin);
	// shadow puts a soft shadow on the floor under its feet (BUNNY.shadow). It throws (towards the
	// board, when flipped) each time `throws` goes up: what it holds (`holding`, a symbol) shows in its
	// fist as it winds up and flies off when it lets go, unless the game takes it then (onrelease: where
	// its fist is, in this bunny's parent's units, and how big the symbol is there). throwAt holds it
	// still in its throw at that time (s), to look at. Its eyes flash purple each time `glows` goes up.
	type Props = {
		x?: number;
		y?: number;
		scale?: number;
		flip?: boolean;
		shadow?: boolean;
		throws?: number;
		throwAt?: number;
		holding?: SymbolName | null;
		glows?: number;
		onrelease?: (at: { x: number; y: number; size: number }) => void;
	};
	const {
		x = 0,
		y = 0,
		scale = 1,
		flip = false,
		shadow = false,
		throws = 0,
		throwAt,
		holding = null,
		glows = 0,
		onrelease,
	}: Props = $props();

	// the fist's place in the skeleton -> this bunny's parent's units
	const released = (grip: { x: number; y: number }) =>
		onrelease?.({
			x: x + (flip ? -scale : scale) * grip.x,
			y: y + scale * grip.y,
			size: THROW_FX.held * scale,
		});

	// the shadow, softened by stacking ellipses that shrink towards its middle (no filter), in the
	// skeleton's units so it scales and flips with it
	const drawShadow = (graphics: PIXI.Graphics) => {
		const S = BUNNY.shadow;
		graphics.clear();
		for (let k = 0; k < S.rings; k++) {
			const f = 1 - (k / S.rings) * 0.6;
			graphics
				.ellipse(S.x, 0, (S.width / 2) * f, (S.height / 2) * f)
				.fill({ color: S.color, alpha: S.alpha / S.rings });
		}
	};
</script>

<Container {x} {y} scale={{ x: flip ? -scale : scale, y: scale }}>
	{#if shadow}
		<Graphics draw={drawShadow} />
	{/if}
	<SpineProvider key="bunny">
		<SpineTrack trackIndex={0} animationName="idle" loop />
		<BunnyThrow {throws} at={throwAt} onrelease={released} />
		<BunnyHeld at="held" symbol={holding} size={THROW_FX.held} {flip} />
		<BunnyHeld at="thrown" symbol={holding} size={THROW_FX.held} {flip} />
		<BunnyGlow {glows} />
	</SpineProvider>
</Container>
