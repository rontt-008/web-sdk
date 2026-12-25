<script lang="ts">
	import { Container, SpineProvider } from 'pixi-svelte';

	import { POOF } from '../game/constants';
	import PoofMotion from './PoofMotion.svelte';

	// A puff of smoke (art-source/poof-spine.py): what a symbol `size` big at x, y goes up in, its white tinted.
	// No two are alike: each is turned a little and wider or narrower, every other one mirrored (`seed`, 0 to 1).
	type Props = { x: number; y: number; size: number; tint?: number; seed: number };
	const props: Props = $props();

	const scale = $derived((props.size * POOF.size) / POOF.artSize);
	const flip = $derived((props.seed * 10) % 1 < 0.5 ? -1 : 1);
	const wide = $derived(1 + POOF.vary * (((props.seed * 100) % 1) - 0.5));
</script>

<Container
	x={props.x}
	y={props.y}
	rotation={(props.seed - 0.5) * POOF.turn}
	scale={{ x: scale * flip * wide, y: scale / wide }}
	tint={props.tint ?? 0xffffff}
>
	<SpineProvider key="poof"><PoofMotion /></SpineProvider>
</Container>
