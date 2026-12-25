<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { Container, Graphics, SpineProvider, SpineTrack } from 'pixi-svelte';

	import type { Cheer } from '../game/cheer.svelte';
	import { BUNNY, THROW_FX } from '../game/constants';
	import { pace } from '../game/payout.svelte';
	import type { SymbolName } from '../game/types';
	import BunnyThrow from './BunnyThrow.svelte';
	import BunnyHeld from './BunnyHeld.svelte';
	import BunnyGlow from './BunnyGlow.svelte';
	import BunnyMove from './BunnyMove.svelte';
	import BunnyCheer from './BunnyCheer.svelte';

	// The bunny (the user's bunny.png as a Spine skeleton, art-source/bunny-spine.py) playing its idle
	// loop forever, whatever else it does on top of it, in the game room's light (baked into its picture
	// by the script, for it standing mirrored right of the board). x and y are where its feet stand (the
	// skeleton's origin); at scale 1 it is the drawing's full size, 1024 x 1536. flip mirrors it left to
	// right (round its origin); shadow puts a soft shadow on the floor under its feet (BUNNY.shadow). It
	// throws (towards the board, when flipped) each time `throws` goes up: what it holds (`holding`, a
	// symbol) shows in its fist as it folds its arm and flies off when it lets go, unless the game takes
	// it then (onrelease: where its fist is, in this bunny's parent's units, and how big the symbol is
	// there). throwAt holds the throw still at that time (s), to look at. Its eyes light up violet each
	// time `glows` goes up, and it takes a bite at the board and chews each time `bites` does, as fast as
	// its teeth eat the reel there (payout pace). It celebrates a win as `cheers` (game/cheer) has it. For its jump onto its cloud (game/bonusSmoke): `lift` is how far its feet are over
	// the floor, where its shadow stays; `squash` how much it is squashed down on them (0 to 1); it crouches and
	// springs as `jumps` goes up, and lands from a fall as `drops` does (`dropping`: it comes up falling).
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
		bites?: number;
		cheers?: Cheer;
		lift?: number;
		squash?: number;
		jumps?: number;
		drops?: number;
		dropping?: boolean;
		zIndex?: number;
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
		bites = 0,
		cheers,
		lift = 0,
		squash = 0,
		jumps = 0,
		drops = 0,
		dropping = false,
		zIndex,
		onrelease,
	}: Props = $props();

	// the fist's place in the skeleton -> this bunny's parent's units
	const released = (grip: { x: number; y: number }) =>
		onrelease?.({
			x: x + (flip ? -scale : scale) * grip.x,
			y: y + scale * grip.y,
			size: THROW_FX.held * scale,
		});

	// how high it is off the floor, with its own hops as it celebrates (the skeleton's units)
	let hop = $state(0);
	const high = $derived(lift / scale + hop);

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

<Container {x} {y} {zIndex} scale={{ x: flip ? -scale : scale, y: scale }}>
	{#if shadow}
		<Graphics draw={drawShadow} scale={1 / (1 + 0.0012 * high)} alpha={1 / (1 + 0.002 * high)} />
	{/if}
	<SpineProvider key="bunny" y={-lift / scale} scale={{ x: 1 + 0.45 * squash, y: 1 - squash }}>
		<SpineTrack trackIndex={0} animationName="idle" loop />
		<BunnyThrow {throws} at={throwAt} onrelease={released} />
		<BunnyHeld at="held" symbol={holding} size={THROW_FX.held} {flip} />
		<BunnyHeld at="thrown" symbol={holding} size={THROW_FX.held} {flip} />
		<BunnyGlow {glows} />
		<BunnyMove name="bite" times={bites} speed={1 / pace()} />
		<BunnyMove name="jump" times={jumps} />
		<BunnyMove name="land" times={drops} now={dropping} />
		{#if cheers}
			<BunnyCheer {cheers} pace={pace()} onhop={(up) => (hop = up)} />
		{/if}
	</SpineProvider>
</Container>
