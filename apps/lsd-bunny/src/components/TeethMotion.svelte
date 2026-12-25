<script lang="ts">
	import { getContextSpine } from 'pixi-svelte';

	// How the teeth's skeleton is posed (ReelTeeth): `time` s into its `bite`, whatever its own ticker says.
	type Props = { time: number };
	const props: Props = $props();

	const spine = getContextSpine();
	const entry = spine.state.setAnimation(0, 'bite', false);
	entry.timeScale = 0;

	$effect.pre(() => {
		entry.trackTime = props.time;
		spine.update(0);
	});
</script>
