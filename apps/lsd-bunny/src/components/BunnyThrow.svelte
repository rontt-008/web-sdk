<script lang="ts">
	import { onDestroy } from 'svelte';
	import { getContextSpine } from 'pixi-svelte';

	// The bunny's `throw` (art-source/bunny-spine.py) over its idle, on a track above it so its eyes
	// keep spinning: played once each time `throws` goes up, mixed in from the idle and back out to
	// it. onrelease is called as it lets go of what it holds (the skeleton's `release` event) with where
	// its fist is then (the `grip` bone, in the skeleton's place's units, y down), for the game to take
	// it on from there. `at` holds the throw still at that time (s) instead, to look at its poses.
	type Props = { throws?: number; at?: number; onrelease?: (grip: { x: number; y: number }) => void };
	const props: Props = $props();

	const TRACK = 1;
	const MIX_IN = 0.1;
	const MIX_OUT = 0.25;
	const spine = getContextSpine();

	const listener: Parameters<typeof spine.state.addListener>[0] = {
		event: (_entry, event) => {
			if (event.data.name !== 'release') return;
			const grip = spine.skeleton.findBone('grip');
			props.onrelease?.({ x: grip?.worldX ?? 0, y: grip?.worldY ?? 0 });
		},
	};
	spine.state.addListener(listener);
	onDestroy(() => {
		spine.state.removeListener(listener);
		spine.state.setEmptyAnimation(TRACK, 0);
	});

	let thrown = props.throws ?? 0;
	$effect(() => {
		const throws = props.throws ?? 0;
		if (throws === thrown || props.at !== undefined) return;
		thrown = throws;
		const state = spine.state;
		if (state.getCurrent(TRACK)) {
			state.setAnimation(TRACK, 'throw', false).mixDuration = MIX_IN;
		} else {
			state.setEmptyAnimation(TRACK, 0);
			state.addAnimation(TRACK, 'throw', false, 0).mixDuration = MIX_IN;
		}
		state.addEmptyAnimation(TRACK, MIX_OUT, 0);
	});

	$effect(() => {
		if (props.at === undefined) return;
		const entry = spine.state.setAnimation(TRACK, 'throw', false);
		entry.trackTime = props.at;
		entry.timeScale = 0;
	});
</script>
