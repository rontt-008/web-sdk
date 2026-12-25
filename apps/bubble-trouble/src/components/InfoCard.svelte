<script lang="ts" module>
	// The user's card (2026-12-25: "this is the card for the beginning to advertise the slot"; static/assets/info-card.webp, from
	// art-source/info-card.py): a slab of sandstone, its height over its width and its flat face (fractions of it, as
	// info-card.py prints them), where what it shows goes. Seaweed and corals stand in the face's lower corners: from 0.72 down
	// it on, they leave 0.8 of its width free, from 0.85 on half.
	export const INFO_CARD_ART = {
		aspect: 1.4985,
		panel: { x: 0.0599, y: 0.0688, width: 0.8734, height: 0.8893 },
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
