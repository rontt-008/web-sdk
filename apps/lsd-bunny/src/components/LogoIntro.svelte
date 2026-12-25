<script lang="ts">
	import { onDestroy } from 'svelte';
	import { getContextSpine } from 'pixi-svelte';

	import { playOnTop } from '../game/playOnTop';

	// The logo coming in, once, as it appears: its `intro`, added on top of its idle (Logo).
	const TRACK = 1;
	const spine = getContextSpine();
	playOnTop(spine, TRACK, 'intro');
	onDestroy(() => spine.state.setEmptyAnimation(TRACK, 0));
</script>
