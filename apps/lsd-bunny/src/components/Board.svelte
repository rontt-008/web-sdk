<script lang="ts" module>
	import type { RawSymbol } from '../game/types';

	export type EmitterEventBoard = { type: 'boardSettle'; board: RawSymbol[][] };
</script>

<script lang="ts">
	import { untrack } from 'svelte';

	import { Container, Rectangle } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { TUMBLE, WINDOW } from '../game/constants';
	import { skipBait } from '../game/bait.svelte';
	import { dipBoard } from '../game/boardDip.svelte';
	import { hurryPayout, winShade } from '../game/payout.svelte';
	import { teethPose } from '../game/boardPlay.svelte';
	import BoardContainer from './BoardContainer.svelte';
	import BoardMask from './BoardMask.svelte';
	import ReelSymbol from './ReelSymbol.svelte';
	import ReelTeeth from './ReelTeeth.svelte';

	const context = getContext();
	const teeth = $derived(teethPose());

	context.eventEmitter.subscribeOnMount({
		// (the bait too: what is left of it drops in at once; and a win showing in the middle is over sooner)
		stopButtonClick: () => {
			context.stateGameDerived.enhancedBoard.stop();
			skipBait();
			hurryPayout();
		},
		boardSettle: ({ board }) => context.stateGameDerived.enhancedBoard.settle(board),
	});

	context.stateGameDerived.enhancedBoard.readyToSpinEffect();

	// the board dips a little as the reels set off, once a spin (untracked: else it would go again as each dip ends)
	const spinning = $derived(context.stateGame.board.some(({ reelState }) => reelState.scrolling));
	$effect(() => {
		if (spinning) untrack(dipBoard);
	});
</script>

<!-- the 6 reels, seen through the board's window (BoardMask); a symbol that stays on its reel through a
tumble or a throw keeps its id (boardPlay setReel), and so what is drawn of it here. As some win, the rest go violet
(constants TUMBLE.shade): that lies over them, and the winners over it (ReelSymbol's zIndex). The bunny's teeth come
over it all to eat a carrot's reel (ReelTeeth) -->
<BoardContainer>
	<BoardMask />
	<Container sortableChildren>
		<Rectangle
			{...WINDOW}
			backgroundColor={TUMBLE.shade}
			blendMode="multiply"
			alpha={winShade()}
			zIndex={1}
		/>
		{#each context.stateGame.board as reel, reelIndex (reelIndex)}
			{#each reel.reelState.symbols as reelSymbol (reelSymbol.id)}
				<ReelSymbol {reelIndex} {reelSymbol} />
			{/each}
		{/each}
		{#if teeth}
			<ReelTeeth reel={teeth.reel} time={teeth.time} />
		{/if}
	</Container>
</BoardContainer>
