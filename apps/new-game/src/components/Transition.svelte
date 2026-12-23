<script lang="ts" module>
	export type EmitterEventTransition = { type: 'transition' };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { CanvasSizeRectangle } from 'components-layout';

	import { getContext } from '../game/context';

	// A placeholder transition into and out of the free spins: a short dip to black. The event resolves
	// while the screen is black, so what changes behind it isn't seen.

	const context = getContext();
	const DIP = 250;
	const alpha = new Tween(0);

	context.eventEmitter.subscribeOnMount({
		transition: async () => {
			await alpha.set(1, { duration: DIP });
			alpha.set(0, { duration: DIP });
		},
	});
</script>

{#if alpha.current > 0}
	<CanvasSizeRectangle backgroundColor={0x000000} backgroundAlpha={alpha.current} />
{/if}
