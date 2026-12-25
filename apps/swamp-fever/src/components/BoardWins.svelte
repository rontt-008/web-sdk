<script lang="ts">
	import { BoardContext } from 'components-shared';

	import { getContext } from '../game/context';
	import BoardContainer from './BoardContainer.svelte';
	import BoardBase from './BoardBase.svelte';

	// The board's winning symbols while they play their hit (ReelSymbol: SymbolWrap `animating`), on their own over the
	// other symbols and the frame's wood (Game): they jump up well past their cells. The rest is in Board.
	const context = getContext();

	let show = $state(true);

	context.eventEmitter.subscribeOnMount({
		boardShow: () => (show = true),
		boardHide: () => (show = false),
	});
</script>

{#if show}
	<BoardContext animate={true}>
		<BoardContainer>
			<BoardBase />
		</BoardContainer>
	</BoardContext>
{/if}
