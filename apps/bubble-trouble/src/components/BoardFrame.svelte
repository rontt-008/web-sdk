<script lang="ts">
	import { Sprite } from 'pixi-svelte';

	import { boardNudgeY } from '../game/boardNudge.svelte';
	import { getContext } from '../game/context';
	import { BOARD_FRAME } from '../game/constants';
	import WinFocus from './WinFocus.svelte';

	// The board: the user's driftwood frame (2026-12-25; its second, simpler picture), fitted round the symbols
	// (boardPictureLayout in stateGame), in two layers drawn at the same place: its blue panel behind the symbols and its wood,
	// bolts and corals over them, so falling symbols slip under the frame (art-source/board-frame.py); dipping a little with the
	// board as a spin starts (boardNudge). The panel is darker while the line wins are shown, the wood isn't.
	type Props = { layer: 'panel' | 'wood' };

	const props: Props = $props();
	const context = getContext();
	const layout = $derived(context.stateGameDerived.boardPictureLayout());
</script>

<WinFocus lit={props.layer === 'wood'}>
	<Sprite
		key={props.layer === 'panel' ? 'boardPanel' : 'boardWood'}
		x={layout.x}
		y={layout.y + boardNudgeY() * context.stateGameDerived.boardLayout().scale}
		width={BOARD_FRAME.picture.width * layout.scale}
		height={BOARD_FRAME.picture.height * layout.scale}
	/>
</WinFocus>
