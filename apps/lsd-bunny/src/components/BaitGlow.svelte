<script lang="ts">
	import { Tween } from 'svelte/motion';

	import { Container, SpineProvider } from 'pixi-svelte';

	import { BAIT } from '../game/constants';
	import BaitLight from './BaitLight.svelte';

	// The light behind an FS that is down (Bait), `size` big: it comes up as it is `on` and goes out again.
	type Props = { x: number; y: number; size: number; on: boolean };
	const props: Props = $props();

	const light = new Tween(0);
	$effect(() => {
		light.set(props.on ? 1 : 0, { duration: props.on ? BAIT.light.in : BAIT.light.out });
	});
</script>

{#if light.current > 0}
	<Container
		x={props.x}
		y={props.y}
		scale={(props.size * BAIT.glow.size) / BAIT.glow.artWidth}
		alpha={light.current}
	>
		<SpineProvider key="bait"><BaitLight name="fs" /></SpineProvider>
	</Container>
{/if}
