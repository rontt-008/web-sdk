<script lang="ts" module>
	export type EmitterEventSnowman =
		| { type: 'snowmanNoseFall' }
		// a nose juggle now (it juggles by itself now and then; this is for the stories)
		| { type: 'snowmanNoseJuggle' };
</script>

<script lang="ts">
	import { Container, SpineProvider } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { SNOWMAN, SNOWMAN_FEET, SNOWMAN_LOOP_BOUNDS } from '../game/constants';
	import SnowmanSpine from './SnowmanSpine.svelte';

	// The snowman (the user's IDLE/snowman_idle.blend as a Spine skeleton, art-source/snowman-spine.py)
	// bobbing on its stick legs and swinging its arms in its `idle` loop (2 s), standing on the snowy cliff
	// right of the board, where the golem stood, facing the board (the user, 2026-12-02: "add this
	// character on the right where the golem was", then "make him little smaller and move him on the red
	// lines"). Placed by stateGame snowmanLayout: on its spot on the cliff in the background picture. Drawn
	// behind the board frame (Game), as part of the scenery. When a bonus is won (snowmanNoseFall, as the
	// scatters win) it loses its carrot nose and puts it back (the user's snowman_nose_fall.blend: "trigger
	// this when u get a bonus"; SnowmanSpine), and the game waits for that before the free spins begin;
	// not shown (a phone, or not loaded yet), the game doesn't wait. Now and then (~30 s) it takes its
	// nose off and juggles it (the user's snowman_nose_juggle.blend: "trigger it randomly like every
	// 15sec"; SnowmanSpine).
	const LOOP = SNOWMAN_LOOP_BOUNDS;
	const context = getContext();

	// where snowmanLayout puts it, unless the board frame (moved left as far as it can go, boardShift)
	// still reaches it: then drawn smaller, its right end and its soles' height kept
	const layout = $derived.by(() => {
		const place = context.stateGameDerived.snowmanLayout();
		const left = context.stateGameDerived.boardFrameLayout().right + SNOWMAN.gapToFrame;
		if (place.left >= left) return place;
		const scale = Math.max(0, (place.right - left) / LOOP.width);
		const ground = place.y + SNOWMAN_FEET.sole * place.scale;
		return {
			...place,
			x: place.right - (LOOP.x + LOOP.width) * scale,
			y: ground - SNOWMAN_FEET.sole * scale,
			scale,
			left,
		};
	});

	// only on wide screens (phones held sideways have the spin and bet buttons right of the board), with
	// room for it, and once it is loaded (it is lazy, loaded by Game when the screen is wide)
	const shown = $derived(
		context.stateLayoutDerived.layoutType() === 'desktop' &&
			layout.scale * LOOP.width >= SNOWMAN.minWidth &&
			!!context.stateApp.loadedAssets.snowman,
	);

	// the latest nose fall asked for (SnowmanSpine plays it and calls done when it ends)
	let noseFall = $state<{ id: number; done: () => void }>();
	context.eventEmitter.subscribeOnMount({
		snowmanNoseFall: () =>
			new Promise<void>((resolve) => {
				if (!shown) return resolve();
				noseFall = { id: (noseFall?.id ?? 0) + 1, done: resolve };
			}),
		snowmanNoseJuggle: () => {
			noseJuggle += 1;
		},
	});
	// the latest nose juggle asked for
	let noseJuggle = $state(0);
</script>

{#if shown}
	<Container x={layout.x} y={layout.y} scale={layout.scale}>
		<SpineProvider key="snowman">
			<SnowmanSpine {noseFall} {noseJuggle} />
		</SpineProvider>
	</Container>
{/if}
