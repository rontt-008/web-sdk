<script lang="ts">
	import { Sprite } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { boardNudgeY, boardShakeX } from '../game/boardNudge.svelte';

	// The board: the user's ice frame, fitted round the symbols (see boardFrameLayout in stateGame), in
	// two layers drawn at the same place: its dark blue panel behind the symbols and its ice over them,
	// so spinning symbols slip under its jagged edge (art-source/board-frame.py); nudged down a little (and jolted as something lands hard)
	// with the board as a spin starts (boardNudge)
	type Props = { layer: 'panel' | 'ice' };

	const props: Props = $props();
	const context = getContext();
	const frame = $derived(context.stateGameDerived.boardFrameLayout());
</script>

<Sprite
	key={props.layer === 'panel' ? 'boardPanel' : 'boardIce'}
	x={frame.x + boardShakeX() * context.stateGameDerived.boardLayout().scale}
	y={frame.y + boardNudgeY() * context.stateGameDerived.boardLayout().scale}
	scale={frame.scale}
/>
