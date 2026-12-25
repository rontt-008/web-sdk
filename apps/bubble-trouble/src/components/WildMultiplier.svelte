<script lang="ts" module>
	import type { TextColor } from './GameText.svelte';

	// A multiplier's colour by how big it is, up to each value: another with every doubling from the 2x a WILD lands with
	const COLORS: [number, TextColor][] = [
		[3, 'yellow'],
		[7, 'green'],
		[15, 'purple'],
		[31, 'pink'],
		[63, 'red'],
		[Infinity, 'white'],
	];
	export const multiplierColor = (multiplier: number) =>
		COLORS.find(([upTo]) => multiplier <= upTo)?.[1];
	export const multiplierText = (multiplier: number) => `${multiplier.toLocaleString('en-US')}×`;
</script>

<script lang="ts">
	import { untrack } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { cubicInOut, cubicOut } from 'svelte/easing';

	import { Container, SpineSlot } from 'pixi-svelte';

	import { WILD } from '../game/constants';
	import { spinPace } from '../game/hurry.svelte';
	import GameText, { gameTextWidth } from './GameText.svelte';

	type Props = { multiplier: number; big?: boolean };

	// A WILD's multiplier, written on it: in its skeleton's slot for it (art-source/wild-spine.py), whose bone is at the number's right
	// edge, so it goes along with his moves. It jumps when it goes up.
	const props: Props = $props();
	const { size, maxWidth, pop: POP } = WILD.label;

	const color = $derived(multiplierColor(props.multiplier));
	const text = $derived(multiplierText(props.multiplier));
	const width = $derived(Math.min(maxWidth, gameTextWidth(text, size)));

	const pop = new Tween(1);
	let last = untrack(() => props.multiplier);
	$effect(() => {
		const now = props.multiplier;
		untrack(async () => {
			if (now === last) return;
			last = now;
			const pace = spinPace();
			await pop.set(POP.grows, { duration: POP.upMs / pace, easing: cubicOut });
			await pop.set(1, { duration: POP.downMs / pace, easing: cubicInOut });
		});
	});
</script>

<SpineSlot slotName="multiplier">
	<!-- (it grows from its middle) -->
	<Container x={-width / 2} scale={pop.current}>
		<GameText {text} {size} {maxWidth} {color} sharp={props.big} />
	</Container>
</SpineSlot>
