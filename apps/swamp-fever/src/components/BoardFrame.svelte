<script lang="ts">
	import { Sprite } from 'pixi-svelte';

	import { boardNudgeY } from '../game/boardNudge.svelte';
	import { getContext } from '../game/context';
	import { BOARD_FRAME } from '../game/constants';

	// The board: the user's wooden frame (2026-12-22: "heres the board"), fitted round the symbols
	// (boardPictureLayout in stateGame), in two layers drawn at the same place: its teal panel behind the symbols and
	// its wood and moss over them, so falling symbols slip under the frame (art-source/board-frame.py); dipping a little
	// with the board as a spin starts (boardNudge)
	type Props = { layer: 'panel' | 'wood' };

	const props: Props = $props();
	const context = getContext();
	const picture = $derived(context.stateGameDerived.boardPictureLayout());
</script>

<Sprite
	key={props.layer === 'panel' ? 'boardPanel' : 'boardWood'}
	x={picture.x}
	y={picture.y + boardNudgeY() * context.stateGameDerived.boardLayout().scale}
	width={BOARD_FRAME.picture.width * picture.scale}
	height={BOARD_FRAME.picture.height * picture.scale}
/>
