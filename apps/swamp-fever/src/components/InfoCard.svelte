<script lang="ts" module>
	// The user's info card (static/assets/info-card.webp, from art-source/info-card.py): a tall frame of roots round a
	// night swamp, its height over its width and the panel inside it (fractions of it, as info-card.py prints them),
	// where what it shows goes. The swamp's trees start 0.75 down the panel, its water 0.87.
	export const INFO_CARD_ART = {
		aspect: 1.4901,
		panel: { x: 0.0513, y: 0.0374, width: 0.8866, height: 0.9391 },
	};
</script>

<script lang="ts">
	import type { Snippet } from 'svelte';
	import { Container, Sprite } from 'pixi-svelte';

	type Props = {
		// its middle
		x: number;
		y: number;
		// its height follows, keeping its shape
		width: number;
		alpha?: number;
		scale?: number;
		rotation?: number;
		// what is on the panel, laid out in the panel's size from its top left corner
		children?: Snippet<[{ width: number; height: number }]>;
	};

	const props: Props = $props();

	const height = $derived(props.width * INFO_CARD_ART.aspect);
	const panel = $derived({
		x: props.width * INFO_CARD_ART.panel.x,
		y: height * INFO_CARD_ART.panel.y,
		width: props.width * INFO_CARD_ART.panel.width,
		height: height * INFO_CARD_ART.panel.height,
	});
</script>

<Container
	x={props.x}
	y={props.y}
	pivot={{ x: props.width / 2, y: height / 2 }}
	alpha={props.alpha ?? 1}
	scale={props.scale ?? 1}
	rotation={props.rotation ?? 0}
>
	<Sprite key="infoCard" width={props.width} {height} />
	{#if props.children}
		<Container x={panel.x} y={panel.y}>
			{@render props.children({ width: panel.width, height: panel.height })}
		</Container>
	{/if}
</Container>
