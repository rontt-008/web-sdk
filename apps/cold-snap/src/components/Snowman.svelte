<script lang="ts" module>
	export type EmitterEventSnowman =
		| { type: 'snowmanNoseFall' }
		// it hides in its snowball (the bonus): resolves once it is in, and it stays hidden till
		// snowmanPopOut
		| { type: 'snowmanHide' }
		| { type: 'snowmanPopOut' }
		// a nose juggle now (it juggles by itself now and then; this is for the stories)
		| { type: 'snowmanNoseJuggle' }
		// a small shocked flinch (a win and its multiplier merging, IceMultipliers)
		| { type: 'snowmanShocked' };
</script>

<script lang="ts">
	import { Container, SpineProvider } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { SNOWMAN, SNOWMAN_FEET, SNOWMAN_LOOP_BOUNDS } from '../game/constants';
	import SnowmanSpine from './SnowmanSpine.svelte';

	// The snowman (the user's IDLE/snowman_idle_sway.blend as a Spine skeleton, art-source/snowman-spine.py)
	// shifting its weight from boot to boot in its `idle_sway` loop (4 s), standing on the snowy cliff
	// right of the board, where the golem stood, facing the board (the user, 2026-12-02: "add this
	// character on the right where the golem was", then "make him little smaller and move him on the red
	// lines"). Placed by stateGame snowmanLayout: on its spot on the cliff in the background picture. Drawn
	// behind the board frame (Game), as part of the scenery. When a bonus is won (snowmanHide, as the
	// scatters win) it takes fright and hides in its snowball like a turtle, and stays hidden through the
	// gale and the free spins intro; as the free spins start it pops back out (snowmanPopOut; the user's
	// snowman_hide.blend, 2026-12-08: "trigger this animation when u get a bonus ... stops when u are in
	// the bonus so he pops out in the bonus"; SnowmanSpine). The game waits till it is in before the gale;
	// not shown (a phone, or not loaded yet), the game doesn't wait. As the bonus ends, once the gale has
	// cleared, it loses its carrot nose and puts it back (snowmanNoseFall, the user's
	// snowman_nose_fall.blend, which played on the bonus before the hide; bookEventHandlerMap
	// freeSpinEnd, not waited for: the user, 2026-12-05, "also play the bonus trigger snowman animation
	// when the bonus ends"). Now and then (~30 s) it takes its nose off and juggles it (the user's
	// snowman_nose_juggle.blend: "trigger it randomly like every 15sec"; SnowmanSpine). When a win and its
	// ice multiplier merge (snowmanShocked, IceMultipliers) it flinches, stares, blinks and gulps (the
	// user's snowman_shocked_natural.blend, 2026-12-10: "add this shocked reaction animation when the win
	// and multi merge"; SnowmanSpine).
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
		snowmanHide: () =>
			new Promise<void>((resolve) => {
				if (!shown) return resolve();
				hide = { id: (hide?.id ?? 0) + 1, hidden: resolve };
			}),
		snowmanPopOut: () => {
			popOut += 1;
		},
		snowmanNoseJuggle: () => {
			noseJuggle += 1;
		},
		snowmanShocked: () => {
			shocked += 1;
		},
	});
	// the latest hide asked for (SnowmanSpine calls hidden once it is in), the latest pop out, nose
	// juggle and shock asked for
	let hide = $state<{ id: number; hidden: () => void }>();
	let popOut = $state(0);
	let noseJuggle = $state(0);
	let shocked = $state(0);
</script>

{#if shown}
	<Container x={layout.x} y={layout.y} scale={layout.scale}>
		<SpineProvider key="snowman">
			<SnowmanSpine {noseFall} {hide} {popOut} {noseJuggle} {shocked} />
		</SpineProvider>
	</Container>
{/if}
