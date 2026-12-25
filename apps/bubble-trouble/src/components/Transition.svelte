<script lang="ts" module>
	export type EmitterEventTransition = { type: 'transition' };
</script>

<script lang="ts">
	import { Container, SpineProvider, SpineTrack } from 'pixi-svelte';
	import { waitForResolve } from 'utils-shared/wait';

	import { getContext } from '../game/context';

	// The transition into and out of the bonuses: the user's (2026-12-25: "this is the transition", updated the same day), a Spine of
	// their bubble_transition.blend (art-source/transition.py): glass bubbles rise, turn solid for a moment and hide the screen, and
	// float on off its top, 3.4 s in all. The event resolves at their `swap`, 1.3 s in, with the screen hidden for another 0.16 s:
	// what changes behind them has to change at once. Over everything, at the .blend's own speed. Their sound swells and thins out
	// with them.

	// what they cover, in the skeleton's units: the whole of a 16:9 screen, and this much more past its left and right edges on
	// wider ones. Taller ones show the middle of them.
	const COVERS = { width: 1920 + 2 * 200, height: 1080 };

	const context = getContext();
	const canvas = $derived(context.stateLayoutDerived.canvasSizes());
	const scale = $derived(Math.max(canvas.width / COVERS.width, canvas.height / COVERS.height));

	let playing = $state(false);
	let hidden = () => {};

	context.eventEmitter.subscribeOnMount({
		transition: async () => {
			await waitForResolve((resolve) => {
				hidden = resolve;
				playing = true;
				context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_transition' });
			});
		},
	});

	const listener = {
		event: () => hidden(),
		complete: () => (playing = false),
	};
</script>

<!-- (in a container that is always there, so it stays over the others) -->
<Container x={canvas.width / 2} y={canvas.height / 2} {scale}>
	{#if playing}
		<SpineProvider key="transition">
			<SpineTrack trackIndex={0} animationName="transition" loop={false} {listener} />
		</SpineProvider>
	{/if}
</Container>
