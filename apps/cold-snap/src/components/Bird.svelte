<script lang="ts" module>
	export type EmitterEventBird =
		// it flies in and lands now, unless it is there already (as the free spins start; the stories)
		| { type: 'birdArrive' }
		// a bonus is won: it doesn't come by itself till the bonus is over (it would fly in unseen, under
		// the gale and the intro); its free spins bring it, if it isn't there yet
		| { type: 'birdWait' }
		// the bonus is over: it is gone, and comes again at a random time
		| { type: 'birdLeave' };
</script>

<script lang="ts">
	import { onDestroy } from 'svelte';
	import type { Graphics as PixiGraphics } from 'pixi.js';
	import { Container, Graphics, SpineProvider } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { BIRD, BIRD_CHIRPS, BIRD_SHADOW } from '../game/constants';
	import BirdSpine from './BirdSpine.svelte';

	// The bird (the user, 2026-12-07: "add this bird landing animation and the idle animation every time
	// u are in a bonus at the start he flies here", circling the snow left of the board, under the free
	// spins counter): the user's great tit (bird_land.blend as a Spine skeleton, art-source/bird-spine.py).
	// It comes by itself at a random time (BIRD.visit: 10-45 s after the game is entered or after it
	// left), in the base game, spinning or not, and stays till a bonus is over (the user, 2026-12-07:
	// "have him fly in at a random time and only leave after a bonus so he can fly in while spinning",
	// "like he can come randomly while not in a bonus"); a bonus won before it came brings it as its free
	// spins start (birdArrive, once their intro is pressed away). It flies in from off the screen's left
	// edge, lands on the snow, chirping as its feet touch it ("add a chirp sound when he lands"), and
	// stands there, glancing about, flicking its tail, blinking and chirping now and then (BIRD.chirp;
	// "make him have a chirp randomly"), till the snowy gale at the bonus's end covers the screen
	// (birdLeave). A soft little shadow lies on the snow under it (BIRD_SHADOW; "make a lil shadow for
	// the bird"), coming in and growing as it comes down to land. Placed by stateGame birdLayout. Drawn
	// behind the board frame and the free spins counter, as part of the scenery; only on wide screens, as
	// the snowman (phones held sideways have the spin and bet buttons there), and once it is loaded (it is
	// lazy, loaded by Game with the snowman).
	const context = getContext();
	const layout = $derived(context.stateGameDerived.birdLayout());

	// its visit, from its coming to the end of a bonus; landed once it has (shown again meanwhile, after
	// the screen is turned or resized, it is just standing there)
	let visit = $state<{ id: number; landed: boolean }>();
	let visits = 0;

	// its next coming by itself
	let timer: ReturnType<typeof setTimeout> | undefined;
	const stopWaiting = () => {
		clearTimeout(timer);
		timer = undefined;
	};
	const arrive = () => {
		stopWaiting();
		if (!visit) visit = { id: (visits += 1), landed: false };
	};
	const comeLater = () => {
		stopWaiting();
		const { from, to } = BIRD.visit;
		timer = setTimeout(
			() => {
				timer = undefined;
				// (in a bonus it waits for the bonus's end, which brings it back later; a bonus resumed
				// part way through doesn't tell it one was won)
				if (context.stateGame.gameType !== 'freegame') arrive();
			},
			from + Math.random() * (to - from),
		);
	};
	comeLater();
	onDestroy(stopWaiting);

	context.eventEmitter.subscribeOnMount({
		birdArrive: arrive,
		birdWait: stopWaiting,
		birdLeave: () => {
			visit = undefined;
			comeLater();
		},
	});

	const shown = $derived(
		context.stateLayoutDerived.layoutType() === 'desktop' &&
			layout.shown &&
			!!context.stateApp.loadedAssets.bird,
	);

	// standing there (and seen), it chirps now and then
	$effect(() => {
		if (!shown || !visit?.landed) return;
		let timer: ReturnType<typeof setTimeout>;
		const chirpLater = () => {
			const { from, to } = BIRD.chirp;
			timer = setTimeout(
				() => {
					const name = BIRD_CHIRPS[Math.floor(Math.random() * BIRD_CHIRPS.length)];
					context.eventEmitter.broadcast({ type: 'soundOnce', name });
					chirpLater();
				},
				from + Math.random() * (to - from),
			);
		};
		chirpLater();
		return () => clearTimeout(timer);
	});

	// its shadow: ovals one in another, each a share of its alpha, so they add up to it in the middle
	// and fade out over its edge
	const drawShadow = (graphics: PixiGraphics) => {
		const { x, y, width, height, colour, alpha, layers, inner } = BIRD_SHADOW;
		const each = 1 - (1 - alpha) ** (1 / layers);
		for (let k = 0; k < layers; k++) {
			const size = 1 - ((1 - inner) * k) / (layers - 1);
			graphics.ellipse(x, y, width * size, height * size).fill({ color: colour, alpha: each });
		}
	};
	// how near the ground it is (BirdSpine): 0 flying, 1 standing
	let near = $state(0);
</script>

{#if shown && visit}
	<Container x={layout.x} y={layout.y} scale={layout.scale}>
		<Graphics
			draw={drawShadow}
			alpha={near}
			scale={BIRD_SHADOW.from + (1 - BIRD_SHADOW.from) * near}
		/>
		<!-- (a skeleton of its own for each visit) -->
		{#key visit.id}
			{@const id = visit.id}
			<SpineProvider key="bird">
				<BirdSpine
					from={layout.from}
					landed={visit.landed}
					ontouchdown={() =>
						context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_bird_chirp' })}
					onlanded={() => {
						if (visit?.id === id) visit.landed = true;
					}}
					onnear={(value) => (near = value)}
				/>
			</SpineProvider>
		{/key}
	</Container>
{/if}
