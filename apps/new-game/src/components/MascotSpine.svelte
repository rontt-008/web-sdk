<script lang="ts">
	import { getContextSpine } from 'pixi-svelte';

	// The mascot's skeleton (Mascot): its `idle` loop (6 s, the .blend's speed), over and over
	const spine = getContextSpine();
	spine.state.setAnimation(0, 'idle', true);
</script>
