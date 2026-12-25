<script lang="ts">
	import { onDestroy } from 'svelte';
	import { getContextSpine } from 'pixi-svelte';

	import { playOnTop } from '../game/playOnTop';

	// The bunny's `throw` (art-source/bunny-motion.py) on top of its idle, which goes on under it: once
	// each time `throws` goes up. onrelease is called as it lets go of what it holds (the skeleton's
	// `release` event) with where its fist is then (the `grip` bone, in the skeleton's place's units, y
	// down), for the game to take it on from there. `at` holds the throw still at that time (s) instead,
	// to look at its poses.
	type Props = {
		throws?: number;
		at?: number;
		onrelease?: (grip: { x: number; y: number }) => void;
	};
	const props: Props = $props();

	const TRACK = 1;
	const spine = getContextSpine();

	// the event comes before the bones are placed for that moment: the fist is looked up right after
	let letGo = false;
	const listener: Parameters<typeof spine.state.addListener>[0] = {
		event: (_entry, event) => {
			if (event.data.name === 'release') letGo = true;
		},
	};
	const after = spine.afterUpdateWorldTransforms;
	spine.afterUpdateWorldTransforms = (object) => {
		after(object);
		if (!letGo) return;
		letGo = false;
		const grip = spine.skeleton.findBone('grip');
		props.onrelease?.({ x: grip?.worldX ?? 0, y: grip?.worldY ?? 0 });
	};
	spine.state.addListener(listener);
	onDestroy(() => {
		spine.afterUpdateWorldTransforms = after;
		spine.state.removeListener(listener);
		spine.state.setEmptyAnimation(TRACK, 0);
	});

	let thrown = props.throws ?? 0;
	$effect(() => {
		const throws = props.throws ?? 0;
		if (throws === thrown || props.at !== undefined) return;
		thrown = throws;
		playOnTop(spine, TRACK, 'throw');
	});

	$effect(() => {
		if (props.at === undefined) return;
		const entry = playOnTop(spine, TRACK, 'throw');
		entry.trackTime = props.at;
		entry.timeScale = 0;
	});
</script>
