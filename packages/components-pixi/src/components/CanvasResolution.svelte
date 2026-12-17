<script lang="ts">
	import { getContextApp } from 'pixi-svelte';

	type Props = {
		// the fewest canvas pixels drawn per page pixel
		min: number;
	};

	const props: Props = $props();
	const context = getContextApp();

	// Draws the game at least `min` times the page's pixels, for screens that have fewer (most desktop
	// monitors have 1). The browser then scales the canvas down to the page, which smooths every edge.
	// The GPU's own antialiasing alone leaves edges stepped at 1x, most visibly on small, detailed
	// shapes like a UI's keys. Text is redrawn at the new resolution (Pixi's resolutionChange). It costs
	// up to 4 times the pixels drawn on such screens. Opt in by putting it inside <App>.
	$effect(() => {
		const app = context.stateApp.pixiApplication;
		if (app && app.renderer.resolution < props.min) app.renderer.resolution = props.min;
	});
</script>
