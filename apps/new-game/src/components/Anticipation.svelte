<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { Rectangle } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import type { Reel } from '../game/stateGame.svelte';
	import { SYMBOL_SIZE } from '../game/constants';
	import { getSymbolX } from '../game/utils';

	// A placeholder anticipation: a faint white column over the reel while it keeps spinning, faded out
	// once it stops.

	type Props = {
		reel: Reel;
		oncomplete: () => void;
	};

	const props: Props = $props();
	const context = getContext();
	const FADE = 200;
	const alpha = new Tween(0, { duration: FADE });

	alpha.target = 0.12;

	$effect(() => {
		if (props.reel.reelState.motion === 'stopped') {
			alpha.set(0, { duration: FADE }).then(() => props.oncomplete());
		}
	});
</script>

<!-- on the board (Game puts the anticipations in a BoardContainer), so in its units -->
<Rectangle
	alpha={alpha.current}
	anchor={{ x: 0.5, y: 0 }}
	x={getSymbolX(props.reel.reelIndex)}
	y={0}
	width={SYMBOL_SIZE}
	height={context.stateGameDerived.boardLayout().height}
	backgroundColor={0xffffff}
/>
