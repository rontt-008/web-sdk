<script lang="ts" module>
	import type { RawSymbol, Position } from '../game/types';

	export type EmitterEventBoard =
		| { type: 'boardSettle'; board: RawSymbol[][] }
		| { type: 'boardShow' }
		| { type: 'boardHide' }
		| {
				type: 'boardWithAnimateSymbols';
				symbolPositions: Position[];
		  }
		| {
				// the winners win and go (their hit, or a pulse and shrink), all at once; done when every
				// one is gone (they stay gone, for the tumble)
				type: 'boardWithExplodeSymbols';
				symbolPositions: Position[];
		  }
		| {
				// these shrink away under the ice blocks falling on them (IceBlocks); done when they're
				// gone (they stay gone till the next spin)
				type: 'boardWithVanishSymbols';
				symbolPositions: Position[];
		  };
</script>

<script lang="ts">
	import { waitForResolve } from 'utils-shared/wait';
	import { BoardContext } from 'components-shared';

	import { getContext } from '../game/context';
	import { runLetterIdles } from '../game/letterIdle.svelte';
	import { nudgeBoardOnPress } from '../game/boardNudge.svelte';
	import BoardContainer from './BoardContainer.svelte';
	import BoardMask from './BoardMask.svelte';
	import BoardBase from './BoardBase.svelte';
	import ReelLines from './ReelLines.svelte';

	const context = getContext();

	let show = $state(true);

	context.eventEmitter.subscribeOnMount({
		// Spin pressed (the UI's bet button, Space, a bonus buy): the board dips at once (boardNudge)
		bet: () => nudgeBoardOnPress(),
		// the spin button (or a press on the screen, Game) while the reels spin: every reel stops at once,
		// the anticipated ones too (the user, 2026-12-04: "during reel anticipation when clicking on the
		// screen or on the spin button it skips the spin"; stop left those spinning on)
		stopButtonClick: () => context.stateGameDerived.enhancedBoard.skip(),
		boardSettle: ({ board }) => context.stateGameDerived.enhancedBoard.settle(board),
		boardShow: () => (show = true),
		boardHide: () => (show = false),
		boardWithAnimateSymbols: async ({ symbolPositions }) => {
			const getPromises = () =>
				symbolPositions.map(async (position) => {
					const reelSymbol = context.stateGame.board[position.reel].reelState.symbols[position.row];
					reelSymbol.symbolState = 'win';
					await waitForResolve((resolve) => (reelSymbol.oncomplete = resolve));
					reelSymbol.symbolState = 'postWinStatic';
				});

			await Promise.all(getPromises());
		},
		boardWithExplodeSymbols: async ({ symbolPositions }) => {
			await Promise.all(
				symbolPositions.map(async (position) => {
					const reelSymbol = context.stateGame.board[position.reel].reelState.symbols[position.row];
					reelSymbol.symbolState = 'explosion';
					await waitForResolve((resolve) => (reelSymbol.oncomplete = resolve));
				}),
			);
		},
		boardWithVanishSymbols: async ({ symbolPositions }) => {
			await Promise.all(
				symbolPositions.map(async (position) => {
					const reelSymbol = context.stateGame.board[position.reel].reelState.symbols[position.row];
					reelSymbol.symbolState = 'vanish';
					await waitForResolve((resolve) => (reelSymbol.oncomplete = resolve));
				}),
			);
		},
	});

	context.stateGameDerived.enhancedBoard.readyToSpinEffect();

	// every ~5 s a letter at rest plays its idle, one at a time (letterIdle)
	$effect(() => runLetterIdles(() => context.stateGame.board));
</script>

<!-- the lines between the reels, behind the symbols (also while the board tumbles, TumbleBoard) -->
<BoardContainer>
	<ReelLines />
</BoardContainer>

{#if show}
	<BoardContext animate={false}>
		<BoardContainer>
			<BoardMask />
			<BoardBase />
		</BoardContainer>
	</BoardContext>

	<BoardContext animate={true}>
		<BoardContainer>
			<BoardBase />
		</BoardContainer>
	</BoardContext>
{/if}
