<script lang="ts">
	import { Sprite } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { boardNudgeY } from '../game/boardNudge.svelte';

	// The board: the user's pink stone frame (2026-12-16: "replace board with this and make board and
	// symbols bigger"), fitted round the symbols (boardFrameLayout in stateGame), in two layers drawn at the
	// same place: its brown panel behind the symbols and the frame over them, so dropping symbols slip
	// under the branches that reach over the panel (art-source/board-frame.py); dipping a little with the board
	// as a spin starts (boardNudge)
	type Props = { layer: 'panel' | 'wood' };

	const props: Props = $props();
	const context = getContext();
	const frame = $derived(context.stateGameDerived.boardFrameLayout());
</script>

<Sprite
	key={props.layer === 'panel' ? 'boardPanel' : 'boardWood'}
	x={frame.x}
	y={frame.y + boardNudgeY() * context.stateGameDerived.boardLayout().scale}
	scale={frame.scale}
/>
