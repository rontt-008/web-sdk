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
		// the board darkens under the winners while they win (on), and clears again (off)
		| { type: 'boardDim'; on: boolean }
		| {
				// these shrink away under the ice blocks falling on them (IceBlocks); done when they're
				// gone (they stay gone till the next spin)
				type: 'boardWithVanishSymbols';
				symbolPositions: Position[];
		  };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { cubicOut } from 'svelte/easing';
	import { Sprite } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';
	import { waitForResolve } from 'utils-shared/wait';
	import { BoardContext } from 'components-shared';

	import { getContext } from '../game/context';
	import { runLetterIdles } from '../game/letterIdle.svelte';
	import { boardNudgeY, boardShakeX, nudgeBoardOnPress } from '../game/boardNudge.svelte';
	import BoardContainer from './BoardContainer.svelte';
	import BoardMask from './BoardMask.svelte';
	import BoardBase from './BoardBase.svelte';
	import ReelLines from './ReelLines.svelte';

	const context = getContext();

	let show = $state(true);

	// While the winners win (and the FS badges win the bonus) the rest of the board darkens under them
	// (2026-12-10, Engine: "The win messages lack clarity"): a sheet of night between the symbols at rest
	// and those winning (drawn over the mask), fading in and out at the game's speed. It is the board's
	// panel (BoardFrame's) again, made dark (tinted), so it fills the whole inside of the board up under
	// the ice (the user, 2026-12-10: "make it take the whole inside of the board"; it was over the cells
	// only, leaving the panel round them light)
	const DIM = { colour: 0x020a1e, alpha: 0.55, in: 160, out: 240 };
	const dim = new Tween(0);
	const frame = $derived(context.stateGameDerived.boardFrameLayout());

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
		boardDim: ({ on }) => {
			const ms = on ? DIM.in : DIM.out;
			dim.set(on ? 1 : 0, { duration: ms / stateBetDerived.timeScale(), easing: cubicOut });
		},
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

	// The spin's pop (sfx_btn_spin, the user's pop bending up) plays as each spin starts, the old set
	// beginning to fall out: every spin, autoplay's and the free spins' too, not as the spin button is
	// pressed (the user, 2026-12-06: "make the pop sound when you spin not when u press a spin button";
	// the press is silent now, Sound)
	const fallingOut = $derived(
		context.stateGame.board.some((reel) => reel.reelState.motion === 'fallingOut'),
	);
	$effect(() => {
		if (fallingOut) context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_btn_spin' });
	});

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

	<!-- (always there, so it stays between the two; placed as BoardFrame places the panel) -->
	<Sprite
		key="boardPanel"
		x={frame.x + boardShakeX() * context.stateGameDerived.boardLayout().scale}
		y={frame.y + boardNudgeY() * context.stateGameDerived.boardLayout().scale}
		scale={frame.scale}
		tint={DIM.colour}
		alpha={DIM.alpha * dim.current}
		visible={dim.current > 0.001}
	/>

	<BoardContext animate={true}>
		<BoardContainer>
			<BoardBase />
		</BoardContainer>
	</BoardContext>
{/if}
