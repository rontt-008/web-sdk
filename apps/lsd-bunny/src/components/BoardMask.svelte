<script lang="ts">
	import { Rectangle } from 'pixi-svelte';

	import { WINDOW } from '../game/constants';
</script>

<!-- the board's window: the reels' symbols show only inside the frame's panel (its clouds, drawn over
	 them, hide what is past its edge) -->
<Rectangle isMask x={WINDOW.x} y={WINDOW.y} width={WINDOW.width} height={WINDOW.height} />
