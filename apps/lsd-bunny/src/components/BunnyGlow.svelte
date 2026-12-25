<script lang="ts">
	import { onDestroy } from 'svelte';
	import { getContextSpine } from 'pixi-svelte';

	import { playOnTop } from '../game/playOnTop';

	// The bunny's eyes lighting up violet as multipliers land (boardPlay playCollect): its `glow`
	// (art-source/bunny-motion.py) once each time `glows` goes up, on top of all else it does.
	type Props = { glows?: number };
	const props: Props = $props();

	const TRACK = 2;
	const spine = getContextSpine();
	onDestroy(() => spine.state.setEmptyAnimation(TRACK, 0));

	let seen = props.glows ?? 0;
	$effect(() => {
		const glows = props.glows ?? 0;
		if (glows > seen) playOnTop(spine, TRACK, 'glow');
		seen = glows;
	});
</script>
