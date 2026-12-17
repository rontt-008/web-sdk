<script lang="ts">
	import { onMount } from 'svelte';

	import { Container, Sprite } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { BACKGROUND_SIZE, CLOUD_BAND, WIND } from '../game/constants';

	// NOT DRAWN since 2026-12-08: the northern lights took its place in the sky (Background,
	// NorthernLights), and its pictures (clouds, skyMask) aren't loaded or built (moved to
	// art-source/clouds/; see assets.ts). Kept to bring back.
	//
	// The user's band of clouds drifting across the sky on the wind, behind the mountains (the sky mask,
	// art-source/clouds.py): copies of it side by side, a little apart, moving slowly and endlessly
	// (one blows off the screen as the next comes in). Drawn in the background picture's px, inside its
	// container (Background); `left` and `right` are the part of the picture the screen shows.

	type Props = { left: number; right: number };

	const props: Props = $props();
	const context = getContext();

	// in the picture's px: the band's height and top (its lowest clouds go behind the mountains), the gap
	// between copies, and its speed a second
	const HEIGHT = 330;
	const TOP = -10;
	const GAP = 40;
	const SPEED = 14;

	const scale = HEIGHT / CLOUD_BAND.height;
	const width = CLOUD_BAND.width * scale;
	const period = width + GAP;

	// how far the wind has blown it (from a random start, so the sky isn't the same every time)
	let travelled = $state(Math.random() * period);

	// the copies the screen shows: copy k's left edge is k periods along, moved by the wind
	const copies = $derived.by(() => {
		const offset = WIND * travelled;
		const shown: { k: number; x: number }[] = [];
		for (let k = Math.floor((props.left - width - offset) / period); ; k++) {
			const x = k * period + offset;
			if (x > props.right) break;
			if (x + width >= props.left) shown.push({ k, x });
		}
		return shown;
	});

	onMount(() => {
		const ticker = context.stateApp.pixiApplication?.ticker;
		if (!ticker) return;
		// (capped, so a tab coming back from the background doesn't make it jump)
		const step = () => (travelled += SPEED * Math.min(0.1, ticker.deltaMS / 1000));
		ticker.add(step);
		return () => ticker.remove(step);
	});
</script>

<Container>
	<!-- the sky: the clouds show only where the picture is sky -->
	<Sprite key="skyMask" isMask width={BACKGROUND_SIZE.width} height={BACKGROUND_SIZE.height} />

	{#each copies as copy (copy.k)}
		<Sprite key="clouds" x={copy.x} y={TOP} {width} height={HEIGHT} />
	{/each}
</Container>
