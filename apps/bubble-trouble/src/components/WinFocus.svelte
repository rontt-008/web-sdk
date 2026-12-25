<script lang="ts">
	import type { Snippet } from 'svelte';
	import { Tween } from 'svelte/motion';

	import { Container } from 'pixi-svelte';

	import { WIN_FOCUS } from '../game/constants';
	import { getContext } from '../game/context';
	import { spinPace } from '../game/hurry.svelte';

	type Props = { lit: boolean; children: Snippet };

	// Part of the board, darker while the line wins are shown (stateGame.winFocus) unless it is `lit`, one of the line's own (the user,
	// 2026-12-26: "to make the game more clear darken the board when showing the line wins"). A tint, as in Mushroom Maniacs: it
	// reaches into the skeletons too (Spine takes its container's colour).
	const props: Props = $props();
	const context = getContext();

	const brightness = new Tween(1);
	$effect(() => {
		const target = context.stateGame.winFocus && !props.lit ? WIN_FOCUS.dim : 1;
		brightness.set(target, { duration: WIN_FOCUS.fadeMs / spinPace() });
	});
	const tint = $derived.by(() => {
		const level = Math.round(brightness.current * 255);
		return (level << 16) | (level << 8) | level;
	});
</script>

<Container {tint}>
	{@render props.children()}
</Container>
