<script lang="ts" module>
	import type { RawSymbol, Position } from '../game/types';

	export type EmitterEventTumbleBoard =
		| { type: 'tumbleBoardShow' }
		| { type: 'tumbleBoardHide' }
		| { type: 'tumbleBoardInit'; addingBoard: RawSymbol[][]; explodingPositions: Position[] }
		| { type: 'tumbleBoardReset' }
		| { type: 'tumbleBoardRemoveExploded' }
		| { type: 'tumbleBoardSlideDown' };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { quadIn } from 'svelte/easing';

	import { BoardContext } from 'components-shared';
	import { waitForResolve, waitForTimeout } from 'utils-shared/wait';
	import { stateBet, stateBetDerived } from 'state-shared';

	import TumbleBoardBase from './TumbleBoardBase.svelte';
	import BoardContainer from './BoardContainer.svelte';
	import BoardMask from './BoardMask.svelte';
	import { getSymbolY } from '../game/utils';
	import { SYMBOL_SIZE, TUMBLE_FALL, LAND_IMPACT_MS, REEL_STOP_SOUNDS } from '../game/constants';
	import { getContext } from '../game/context';
	import type { TumbleSymbol } from '../game/stateGame.svelte';

	// The board as it tumbles (tumbleBoard), drawn instead of the reels meanwhile: the board as it is
	// (each reel with its padding rows) with the winners already gone (they played their hit on the
	// reels, Board's boardWithExplodeSymbols), the new symbols stacked above it. The empty cells close:
	// everything above them falls (TUMBLE_FALL) and plays its land as it comes down, the new symbols
	// falling in from the top. Then the reels are set to the board it ends as (boardSettle).

	const context = getContext();

	let show = $state(false);

	// (a reel's symbol i, padding rows included, has its middle at getSymbolY(i - 1); the ones above the
	// board, its top padding row and the new symbols stacked over it, ABOVE higher still, so none of them
	// shows over the frame's panel above the cells (the symbols are clipped under its ice since
	// 2026-12-06, PANEL_REACH, BoardMask) and they fall in from under the ice)
	const ABOVE = SYMBOL_SIZE / 2;
	const createTumbleSymbol = (initY: number, rawSymbol: RawSymbol, gone = false) => {
		const tumbleSymbol: TumbleSymbol = $state({
			symbolY: new Tween(initY),
			rawSymbol,
			symbolState: 'static',
			gone,
			oncomplete: () => {},
		});
		return tumbleSymbol;
	};

	context.eventEmitter.subscribeOnMount({
		tumbleBoardShow: () => (show = true),
		tumbleBoardHide: () => (show = false),
		tumbleBoardInit: ({ addingBoard, explodingPositions }) => {
			const board = context.stateGameDerived.boardRaw();
			context.stateGame.tumbleBoardBase = board.map((reel, reelIndex) =>
				reel.map((rawSymbol, symbolIndex) =>
					createTumbleSymbol(
						getSymbolY(symbolIndex - 1) - (symbolIndex === 0 ? ABOVE : 0),
						rawSymbol,
						explodingPositions.some((p) => p.reel === reelIndex && p.row === symbolIndex),
					),
				),
			);
			context.stateGame.tumbleBoardAdding = board.map((_, reelIndex) => {
				const adding = addingBoard[reelIndex] ?? [];
				return adding.map((rawSymbol, symbolIndex) =>
					createTumbleSymbol(getSymbolY(symbolIndex - 1 - adding.length) - ABOVE, rawSymbol),
				);
			});
		},
		tumbleBoardReset: () => {
			context.stateGame.tumbleBoardAdding = [];
			context.stateGame.tumbleBoardBase = [];
		},
		tumbleBoardRemoveExploded: () => {
			context.stateGame.tumbleBoardBase = context.stateGame.tumbleBoardBase.map((reel) =>
				reel.filter((tumbleSymbol) => !tumbleSymbol.gone),
			);
		},
		tumbleBoardSlideDown: async () => {
			const timeScale = stateBetDerived.timeScale();
			await waitForTimeout(TUMBLE_FALL.pause / timeScale);
			// a land starts this long before its symbol gets there, so it thumps down as it arrives
			const lead = LAND_IMPACT_MS / timeScale;

			const getPromises = () =>
				context.stateGameDerived.tumbleBoardCombined().flatMap((reel, reelIndex) => {
					const targetY = (symbolIndex: number) =>
						getSymbolY(symbolIndex - 1) - (symbolIndex === 0 ? ABOVE : 0);
					const falling = reel.map(
						(tumbleSymbol, symbolIndex) => tumbleSymbol.symbolY.current !== targetY(symbolIndex),
					);
					let thudded = false;

					return reel.map(async (tumbleSymbol, symbolIndex) => {
						if (!falling[symbolIndex]) return;
						const to = targetY(symbolIndex);
						const cells = (to - tumbleSymbol.symbolY.current) / SYMBOL_SIZE;
						const duration = (TUMBLE_FALL.cell * Math.sqrt(cells)) / timeScale;
						const fallingBelow = falling.slice(symbolIndex + 1).filter(Boolean).length;
						const delay =
							(TUMBLE_FALL.reelDelay * reelIndex + TUMBLE_FALL.rowDelay * fallingBelow) / timeScale;
						const fall = tumbleSymbol.symbolY.set(to, { duration, delay, easing: quadIn });
						// (the padding rows round the board just move)
						if (symbolIndex === 0 || symbolIndex === reel.length - 1) return fall;

						await waitForTimeout(Math.max(0, delay + duration - lead));
						const landed = waitForResolve((resolve) => {
							tumbleSymbol.oncomplete = () => {
								tumbleSymbol.symbolState = 'static';
								resolve();
							};
						});
						tumbleSymbol.symbolState = 'land';
						context.stateGameDerived.onSymbolLand({
							rawSymbol: tumbleSymbol.rawSymbol,
							reel: reelIndex,
							row: symbolIndex,
						});
						await fall;
						// the reel's first symbol down pops, as the reel's own pop (as when the reels stop)
						if (!thudded) {
							thudded = true;
							context.eventEmitter.broadcast({
								type: 'soundOnce',
								name: REEL_STOP_SOUNDS[reelIndex],
								forcePlay: !stateBet.isTurbo,
							});
						}
						await landed;
					});
				});

			await Promise.all(getPromises());
		},
	});
</script>

{#if show}
	<BoardContext animate={false}>
		<BoardContainer>
			<BoardMask />
			<TumbleBoardBase />
		</BoardContainer>
	</BoardContext>
{/if}
