<script lang="ts" module>
	import type { RawSymbol } from '../game/types';

	export type EmitterEventBoard = { type: 'boardSettle'; board: RawSymbol[][] };
</script>

<script lang="ts">
	import { getContext } from '../game/context';
	import BoardContainer from './BoardContainer.svelte';
	import BoardMask from './BoardMask.svelte';
	import ReelSymbol from './ReelSymbol.svelte';

	const context = getContext();

	context.eventEmitter.subscribeOnMount({
		stopButtonClick: () => context.stateGameDerived.enhancedBoard.stop(),
		boardSettle: ({ board }) => context.stateGameDerived.enhancedBoard.settle(board),
	});

	context.stateGameDerived.enhancedBoard.readyToSpinEffect();
</script>

<!-- the 6 reels, seen through the board's window (BoardMask); a symbol that stays on its reel through a
tumble or a throw keeps its id (boardPlay setReel), and so what is drawn of it here -->
<BoardContainer>
	<BoardMask />
	{#each context.stateGame.board as reel, reelIndex (reelIndex)}
		{#each reel.reelState.symbols as reelSymbol (reelSymbol.id)}
			<ReelSymbol {reelIndex} {reelSymbol} />
		{/each}
	{/each}
</BoardContainer>
