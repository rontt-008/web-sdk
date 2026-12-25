<script lang="ts">
	import { getContextSpine } from 'pixi-svelte';

	import { baitTime } from '../game/bait.svelte';

	// What the bait's skeleton plays (Bait): one of its loops, on the beat counted from the bait's start, so all
	// of its lights and the FS symbols' shakes go together.
	type Props = { name: 'column' | 'fs' };
	const props: Props = $props();

	const spine = getContextSpine();
	spine.state.setAnimation(0, props.name, true).trackTime = baitTime();
	// posed at once: left to its own ticker, it could be drawn a frame before that, showing nothing
	spine.update(0);
</script>
