<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { Tween } from 'svelte/motion';
	import { Container, Graphics, SpineProvider } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { zIndexes } from '../game/constants';
	import { frogSteal } from '../game/frogSteal.svelte';
	import FrogSpine from './FrogSpine.svelte';

	// The frog sitting on the big lily pad (the user, 2026-12-22: "add the frog idle on the lily pad"), his idle
	// playing over and over (FrogSpine). He is part of the scene: placed on the background's picture (stateGame
	// frogLayout, FROG), behind the board and everything else. Only on wide screens, as Mushroom Maniacs' mascot:
	// phones and tablets have the board or their keys where the pad is. Loaded then (assets.ts, lazy), fading in once
	// the start screen has gone: its cards would half cover him (LoadingScreen). While he takes a symbol off the board
	// (FrogSteal) he is drawn in front of its frame; the other screens load just what that takes, once all the rest is there.
	const context = getContext();

	const wide = $derived(context.stateLayoutDerived.layoutType() === 'desktop');
	const shown = $derived(
		wide && !context.stateLayout.showLoadingScreen && !!context.stateApp.loadedAssets?.frog,
	);
	const layout = $derived(context.stateGameDerived.frogLayout());

	$effect(() => {
		if (wide) context.stateApp.loadLazyAssets(['frog']);
		else if (context.stateApp.loaded) context.stateApp.loadLazyAssets(['frogPeek']);
	});

	const alpha = new Tween(0, { duration: 300 });
	$effect(() => {
		alpha.target = shown ? 1 : 0;
	});

	// A soft shadow on the leaf under him, so he sits on it, in his art's px from his origin (y down): a wide oval
	// under his body and one under each side's feet. Each is `RINGS` ovals stacked, each smaller than the one under
	// it, so it fades out to its edge (no blur filter); alpha: its middle's.
	const RINGS = 14;
	const SHADOW = [
		{ x: 20, y: -14, rx: 480, ry: 46, alpha: 0.5 },
		{ x: -350, y: 2, rx: 200, ry: 26, alpha: 0.4 },
		{ x: 445, y: -2, rx: 175, ry: 26, alpha: 0.4 },
	];
	const drawShadow = (graphics: PIXI.Graphics) => {
		for (const { x, y, rx, ry, alpha } of SHADOW) {
			const ring = 1 - Math.pow(1 - alpha, 1 / RINGS);
			for (let i = 0; i < RINGS; i++) {
				const k = 1 - i / RINGS;
				graphics.ellipse(x, y, rx * k, ry * k).fill({ color: 0x0d2410, alpha: ring });
			}
		}
	};
</script>

{#if shown}
	<Container {...layout} alpha={alpha.current} zIndex={zIndexes.background.frog}>
		<Graphics draw={drawShadow} />
		<SpineProvider key="frog" visible={!frogSteal.on}>
			<FrogSpine />
		</SpineProvider>
	</Container>
{/if}
