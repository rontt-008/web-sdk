<script lang="ts">
	import { onDestroy } from 'svelte';
	import { getContextSpine } from 'pixi-svelte';

	import { playOnTop } from '../game/playOnTop';

	// One of the bunny's moves (`name`: his skeleton's animation, added on top of his idle) each time `times`
	// goes up, `speed` times as fast; `now`: he comes up with it already playing (the first time too).
	type Props = { name: string; times?: number; speed?: number; now?: boolean };
	const props: Props = $props();

	const TRACK = 3;
	const spine = getContextSpine();
	onDestroy(() => spine.state.setEmptyAnimation(TRACK, 0));

	let seen = props.now ? 0 : (props.times ?? 0);
	$effect.pre(() => {
		const times = props.times ?? 0;
		if (times > seen) playOnTop(spine, TRACK, props.name).timeScale = props.speed ?? 1;
		seen = times;
	});
</script>
