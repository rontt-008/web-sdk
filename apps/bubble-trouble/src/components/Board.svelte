<script lang="ts" module>
	import type { RawSymbol, Position } from '../game/types';

	export type EmitterEventBoard =
		| { type: 'boardSettle'; board: RawSymbol[][] }
		| { type: 'boardShow' }
		| { type: 'boardHide' }
		| {
				type: 'boardWithAnimateSymbols';
				symbolPositions: Position[];
		  };
</script>

<script lang="ts">
	import { untrack } from 'svelte';

	import { stateBetDerived } from 'state-shared';
	import { waitForResolve } from 'utils-shared/wait';
	import { BoardContext } from 'components-shared';

	import { nudgeBoardOnPress } from '../game/boardNudge.svelte';
	import { getContext } from '../game/context';
	import { hurrySpin } from '../game/hurry.svelte';
	import { isUnderWild, wilds } from '../game/wilds.svelte';
	import BoardContainer from './BoardContainer.svelte';
	import BoardMask from './BoardMask.svelte';
	import BoardBase from './BoardBase.svelte';
	import WildSprite from './WildSprite.svelte';

	const context = getContext();

	let show = $state(true);

	context.eventEmitter.subscribeOnMount({
		// Spin pressed (the spin button, Space, a bonus started from the menu): the board dips at once (boardNudge)
		bet: () => nudgeBoardOnPress(),
		// The spin button or Space while a spin is on: as a press on the screen (Game). The turbo the UI turns on with it, till
		// the round is over, is undone at once; turbo the player locked on stays on
		stopButtonClick: () => {
			hurrySpin();
			queueMicrotask(() => stateBetDerived.updateIsTurbo(false, { persistent: false }));
		},
		boardSettle: ({ board }) => context.stateGameDerived.enhancedBoard.settle(board),
		boardShow: () => (show = true),
		boardHide: () => (show = false),
		boardWithAnimateSymbols: async ({ symbolPositions }) => {
			// (the cells a WILD sits on are its own: it wins once for all of them)
			const onWild = symbolPositions.filter(isUnderWild);
			const reelSymbols = symbolPositions
				.filter((cell) => !onWild.includes(cell))
				.map(({ reel, row }) => context.stateGame.board[reel].reelState.symbols[row]);
			// a winner still settling from its land settles first, so they all jump together
			await Promise.all(
				reelSymbols.map(async (reelSymbol) => {
					if (reelSymbol.symbolState !== 'land') return;
					await waitForResolve((resolve) => (reelSymbol.oncomplete = resolve));
				}),
			);
			await Promise.all([
				onWild.length && context.eventEmitter.broadcastAsync({ type: 'wildsWin', cells: onWild }),
				...reelSymbols.map(async (reelSymbol) => {
					reelSymbol.symbolState = 'win';
					await waitForResolve((resolve) => (reelSymbol.oncomplete = resolve));
					reelSymbol.symbolState = 'postWinStatic';
				}),
			]);
		},
	});

	context.stateGameDerived.enhancedBoard.readyToSpinEffect();

	// The spin's pop (sfx_btn_spin) plays as the old set starts to fall out, the player's spins and autoplay's, not as the
	// spin button is pressed (Sound), and not in the free spins (the reveal sets gameType before the set falls out), as in
	// Mushroom Maniacs
	const fallingOut = $derived(
		context.stateGame.board.some((reel) => reel.reelState.motion === 'fallingOut'),
	);
	$effect(() => {
		if (!fallingOut) return;
		if (untrack(() => context.stateGame.gameType) === 'freegame') return;
		context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_btn_spin' });
	});
</script>

<!-- (the winning symbols are drawn over the frame: BoardWins, and the WILDs that aren't their reel's any more: Wilds, but for the
 ones that fall out with their set) -->
{#if show}
	<BoardContext animate={false}>
		<BoardContainer>
			<BoardMask />
			<BoardBase />
			{#each wilds.list.filter(({ leaving }) => leaving) as wild (wild.id)}
				<WildSprite {wild} />
			{/each}
		</BoardContainer>
	</BoardContext>
{/if}
