<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { Container, SpineProvider } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import MascotSpine from './MascotSpine.svelte';

	// The mascot, the user's grumpy pufferfish, floating in the water right of the board (stateGame mascotLayout), in front of
	// its frame and behind the winning symbols (Game). Only where there is room for him: not on phones, whose keys are there.
	// Loaded then (assets.ts, lazy), fading in once the start screen has gone.
	const context = getContext();

	const layout = $derived(context.stateGameDerived.mascotLayout());
	const ready = $derived(layout.shown && !!context.stateApp.loadedAssets?.mascot);

	$effect(() => {
		if (layout.shown) context.stateApp.loadLazyAssets(['mascot']);
	});

	const alpha = new Tween(0, { duration: 300 });
	$effect(() => {
		alpha.target = ready ? 1 : 0;
	});
</script>

<!-- (in a container of its own, so he stays where he is among the screen's layers: he comes up late, once he has loaded) -->
<Container>
	{#if ready}
		<Container x={layout.x} y={layout.y} scale={layout.scale} alpha={alpha.current}>
			<SpineProvider key="mascot">
				<MascotSpine />
			</SpineProvider>
		</Container>
	{/if}
</Container>
