<script lang="ts">
	import { Container, SpineProvider } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { MASCOT } from '../game/constants';
	import MascotSpine from './MascotSpine.svelte';

	// The mascot (the user, 2026-12-16: "add this mascot to the right of the slot"): the grumpy smoking
	// mushroom of IDLE/mushroom_mascot_idle.blend as a Spine skeleton (art-source/mascot-spine.py) in its
	// `idle` loop (breaths, a slow sway, a side-eye glance, a drag on the cigarette, its smoke rising),
	// standing on the forest floor right of the board, in the middle of the room between the board's
	// frame and the main layout's right edge. Drawn behind the board frame (Game), as
	// part of the scenery. Only on wide screens (phones and tablets have no room beside the board) and
	// once it is loaded (it is lazy, loaded by Game when the screen is wide).
	const context = getContext();

	const layout = $derived.by(() => {
		const frame = context.stateGameDerived.boardFrameLayout();
		const frameRight = frame.x + frame.width;
		const scale = MASCOT.height / MASCOT.reach.top;
		const width = (MASCOT.reach.right - MASCOT.reach.left) * scale;
		const room = context.stateLayoutDerived.mainLayout().width - frameRight;
		const left = frameRight + Math.max(MASCOT.minGap, (room - width) * 0.5);
		return { x: left - MASCOT.reach.left * scale, y: MASCOT.groundY, scale };
	});

	const shown = $derived(
		context.stateLayoutDerived.layoutType() === 'desktop' && !!context.stateApp.loadedAssets.mascot,
	);
</script>

{#if shown}
	<Container x={layout.x} y={layout.y} scale={layout.scale}>
		<SpineProvider key="mascot">
			<MascotSpine />
		</SpineProvider>
	</Container>
{/if}
