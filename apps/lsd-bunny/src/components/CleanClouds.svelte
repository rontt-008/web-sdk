<script lang="ts">
	import _ from 'lodash';
	import { Tween } from 'svelte/motion';
	import { Sprite } from 'pixi-svelte';

	import { boardPlay } from '../game/boardPlay.svelte';
	import { FRAME, GRID_ART } from '../game/constants';

	// Clean clouds under what the game writes on the frame (BoardHud): the swirl in the way goes as the writing comes, the
	// cloud's own crayon drawn on through it (constants GRID_ART.clear), and is back once that has gone. The top right
	// one's as the multipliers' numbers set off for it, the middle hill's in the free spins.
	const fade = { duration: 200 };
	const corner = Tween.of(
		() => (boardPlay.multiplier > 0 || !_.isEmpty(boardPlay.balloons) ? 1 : 0),
		fade,
	);
	const hill = Tween.of(() => (boardPlay.freeSpins ? 1 : 0), fade);
	const place = ({ x, y }: { x: number; y: number }) => ({
		x: FRAME.x + x * FRAME.scale,
		y: FRAME.y + y * FRAME.scale,
		scale: FRAME.scale,
	});
</script>

<Sprite key="gridClearCorner" {...place(GRID_ART.clear.corner)} alpha={corner.current} />
<Sprite key="gridClearHill" {...place(GRID_ART.clear.hill)} alpha={hill.current} />
