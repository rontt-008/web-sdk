<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { Container, Graphics, SpineProvider, SpineTrack } from 'pixi-svelte';

	import type { Cheer } from '../game/cheer.svelte';
	import { CLOUD_BUNNY, THROW_FX } from '../game/constants';
	import { pace } from '../game/payout.svelte';
	import type { SymbolName } from '../game/types';
	import BunnyCheer from './BunnyCheer.svelte';
	import BunnyGlow from './BunnyGlow.svelte';
	import BunnyHeld from './BunnyHeld.svelte';
	import BunnyMove from './BunnyMove.svelte';
	import BunnyThrow from './BunnyThrow.svelte';

	// The bunny riding his cloud in the free spins (the user's cloudbunny.png as a Spine skeleton,
	// art-source/cloud-bunny-spine.py), mirrored to face the board; `alone`: only the cloud, before he is on
	// it. x, y is under the middle of the cloud (the skeleton's origin), at scale 1 it is the picture's full
	// size, 1145 x 1374. He floats up and down (`idle`), lands on it with a bounce each time `lands` goes up,
	// and throws, holds, glows, bites and celebrates as the standing bunny does (Bunny: the same parts, the skeletons' slots,
	// bones and events having the same names). floor: where the floor is, for the cloud's shadow on it.
	type Props = {
		x: number;
		y: number;
		scale: number;
		floor: number;
		alone?: boolean;
		throws?: number;
		holding?: SymbolName | null;
		glows?: number;
		bites?: number;
		cheers?: Cheer;
		lands?: number;
		zIndex?: number;
		onrelease?: (at: { x: number; y: number; size: number }) => void;
	};
	const {
		x,
		y,
		scale,
		floor,
		alone = false,
		throws = 0,
		holding = null,
		glows = 0,
		bites = 0,
		cheers,
		lands = 0,
		zIndex,
		onrelease,
	}: Props = $props();

	// what he throws is bigger in his paw than in the standing bunny's fist, or the paw would hide it
	const held = (THROW_FX.held * CLOUD_BUNNY.held) / CLOUD_BUNNY.scale;

	// the paw's place in the skeleton -> this bunny's parent's units
	const released = (grip: { x: number; y: number }) =>
		onrelease?.({ x: x - scale * grip.x, y: y + scale * grip.y, size: held * scale });

	// the shadow on the floor, softened as the standing bunny's is
	const drawShadow = (graphics: PIXI.Graphics) => {
		const S = CLOUD_BUNNY.shadow;
		graphics.clear();
		for (let k = 0; k < S.rings; k++) {
			const f = 1 - (k / S.rings) * 0.6;
			graphics
				.ellipse(S.x, 0, (S.width / 2) * f, (S.height / 2) * f)
				.fill({ color: S.color, alpha: S.alpha / S.rings });
		}
	};
</script>

<Container {x} {y} {zIndex} scale={{ x: -scale, y: scale }}>
	<Graphics draw={drawShadow} y={(floor - y) / Math.max(scale, 0.001)} />
	<SpineProvider key="cloudBunny">
		<SpineTrack trackIndex={0} animationName="idle" loop />
		{#if alone}
			<SpineTrack trackIndex={4} animationName="cloud" />
		{/if}
		<BunnyThrow {throws} onrelease={released} />
		<BunnyHeld at="held" symbol={holding} size={held} flip />
		<BunnyHeld at="thrown" symbol={holding} size={held} flip />
		<BunnyGlow {glows} />
		<BunnyMove name="bite" times={bites} speed={1 / pace()} />
		<BunnyMove name="land" times={lands} />
		{#if cheers}
			<BunnyCheer {cheers} pace={pace()} />
		{/if}
	</SpineProvider>
</Container>
