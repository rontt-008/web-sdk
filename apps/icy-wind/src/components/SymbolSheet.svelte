<script lang="ts">
	import { onDestroy, onMount } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { BaseSprite, type LoadedSpriteSheet } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import { getContext } from '../game/context';
	import type { SymbolSheetArt } from '../game/constants';

	// A symbol's animation drawn from rendered frames (the free spins symbol's land and win,
	// art-source/free-spins.py), as Crystal Hollows' free spins rock does it: played once at the sheet's
	// fps (at the game's speed, so faster in turbo), each frame fading into the next as its time comes
	// (they are 30 fps), centred on the symbol's place (each frame's box is centred on the still's middle),
	// `size` the still's square; oncomplete when it reaches its last frame (the still, or as good as).

	type Props = {
		sheet: SymbolSheetArt;
		size: number;
		oncomplete?: () => void;
	};

	const props: Props = $props();
	const context = getContext();

	const frames = $derived(
		context.stateApp.loadedAssets?.[props.sheet.key] as LoadedSpriteSheet | undefined,
	);
	const frame = new Tween(0);
	let destroyed = false;

	onMount(() => {
		const count = frames?.length ?? 0;
		if (count < 2) {
			props.oncomplete?.();
			return;
		}
		const ms = ((count - 1) / props.sheet.fps) * 1000;
		frame
			.set(count - 1, { duration: ms / stateBetDerived.timeScale() })
			.then(() => !destroyed && props.oncomplete?.());
	});
	// (taken off before it ends: no late oncomplete for a state it has left)
	onDestroy(() => (destroyed = true));

	const at = (k: number) =>
		frames?.length ? frames[Math.min(frames.length - 1, Math.max(0, k))] : undefined;
	const texture = $derived(at(Math.floor(frame.current)));
	const next = $derived(at(Math.floor(frame.current) + 1));
	const blend = $derived(frame.current - Math.floor(frame.current));
	const width = $derived(props.size * props.sheet.width);
	const height = $derived(props.size * props.sheet.height);
</script>

{#if texture}
	<BaseSprite {texture} anchor={0.5} {width} {height} />
	{#if next && next !== texture && blend > 0}
		<BaseSprite texture={next} anchor={0.5} {width} {height} alpha={blend} />
	{/if}
{/if}
