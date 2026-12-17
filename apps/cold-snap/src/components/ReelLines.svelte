<script lang="ts">
	import { Rectangle } from 'pixi-svelte';

	import { BOARD_DIMENSIONS, BOARD_SIZES, REEL_LINES, REEL_WIDTH } from '../game/constants';

	// The thin gray lines down the board between its reels (the user, 2026-12-02: "make 4 lines gray going
	// down here"), on the panel behind the symbols, from just under the top ice to just above the bottom
	// ice. In board units (drawn in a BoardContainer).
	const lines = Array.from({ length: BOARD_DIMENSIONS.x - 1 }, (_, i) => REEL_WIDTH * (i + 1));
	const height = BOARD_SIZES.height - REEL_LINES.inset * 2;
</script>

{#each lines as x (x)}
	<Rectangle
		{x}
		y={REEL_LINES.inset}
		anchor={{ x: 0.5, y: 0 }}
		width={REEL_LINES.width}
		{height}
		borderRadius={REEL_LINES.width / 2}
		backgroundColor={REEL_LINES.color}
		backgroundAlpha={REEL_LINES.alpha}
	/>
{/each}
