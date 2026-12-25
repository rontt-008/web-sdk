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
				// a hit's winners play their hits and go (explosion), staying gone till the tumble fills their
				// cells (a wild in two wins is in the list twice: once is enough); `shown`: each win has just
				// been shown on its own (vanish: a placeholder only shrinks away)
				type: 'boardWithExplodeSymbols';
				symbolPositions: Position[];
				shown?: boolean;
		  };
</script>

<script lang="ts">
	import { untrack } from 'svelte';
	import { waitForResolve } from 'utils-shared/wait';
	import { BoardContext } from 'components-shared';

	import { getContext } from '../game/context';
	import BoardContainer from './BoardContainer.svelte';
	import { nudgeBoardOnPress } from '../game/boardNudge.svelte';
	import BoardMask from './BoardMask.svelte';
	import BoardBase from './BoardBase.svelte';

	const context = getContext();

	let show = $state(true);

	context.eventEmitter.subscribeOnMount({
		// Spin pressed (the UI's bet button, Space, a bonus buy): the board dips at once (boardNudge)
		bet: () => nudgeBoardOnPress(),
		stopButtonClick: () => context.stateGameDerived.enhancedBoard.stop(),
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
		boardWithExplodeSymbols: async ({ symbolPositions, shown }) => {
			const unique = new Map(symbolPositions.map((p) => [`${p.reel}:${p.row}`, p]));
			await Promise.all(
				[...unique.values()].map(async (position) => {
					const reelSymbol = context.stateGame.board[position.reel].reelState.symbols[position.row];
					reelSymbol.symbolState = shown ? 'vanish' : 'explosion';
					await waitForResolve((resolve) => (reelSymbol.oncomplete = resolve));
				}),
			);
		},
	});

	context.stateGameDerived.enhancedBoard.readyToSpinEffect();

	// The spin's pop (sfx_btn_spin: since 2026-12-21 an ElevenLabs mushroom cap boop, Snow Blind's pop before;
	// scripts/generate-sounds.mjs SPIN_POP) plays as each spin starts, the
	// old set beginning to fall out (since 2026-12-18 the reels drop instead of spinning): the player's spins,
	// autoplay's too, not as the spin button is pressed (the press is silent, Sound), as in Snow Blind (the
	// user there, 2026-12-06: "make the pop sound when you spin not when u press a spin button"). Not the
	// bonus's free spins (the user, 2026-12-21: "remove pop sound when a spin occurs in bonus only do the pop
	// when u spin"; the reveal sets gameType before the set falls out)
	const fallingOut = $derived(
		context.stateGame.board.some((reel) => reel.reelState.motion === 'fallingOut'),
	);
	$effect(() => {
		if (!fallingOut) return;
		if (untrack(() => context.stateGame.gameType) === 'freegame') return;
		context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_btn_spin' });
	});
</script>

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
