<script lang="ts">
	import { Container, SpineProvider, SpineTrack } from 'pixi-svelte';

	import type { SmokePose } from '../game/bonusSmoke.svelte';
	import SmokeShape from './SmokeShape.svelte';

	// One cloud (or puff) of the bong's smoke: the user's onlycloud.png as a Spine skeleton
	// (art-source/cloud-spine.py), its lobes swelling and its swirls winding (`idle`). x, y is its middle;
	// kind: which of its shapes it shows (`cloud`, `plain`, `puff_1` ... `puff_3`); scale: of the picture.
	const { kind, x, y, scale, flip, rotation, zIndex }: Omit<SmokePose, 'id'> = $props();
</script>

<Container {x} {y} {rotation} {zIndex} scale={{ x: flip ? -scale : scale, y: scale }}>
	<SpineProvider key="cloud">
		<SpineTrack trackIndex={0} animationName="idle" loop />
		<SmokeShape {kind} />
	</SpineProvider>
</Container>
