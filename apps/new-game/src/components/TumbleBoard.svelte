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
	import { waitForTimeout } from 'utils-shared/wait';
	import { stateBet, stateBetDerived } from 'state-shared';

	import TumbleBoardBase from './TumbleBoardBase.svelte';
	import BoardContainer from './BoardContainer.svelte';
	import BoardMask from './BoardMask.svelte';
	import { getSymbolY } from '../game/utils';
	import { SYMBOL_SIZE, TUMBLE_FALL } from '../game/constants';
	import { getContext } from '../game/context';
	import type { TumbleSymbol } from '../game/stateGame.svelte';

	// The board as it tumbles (tumbleBoard; Snow Blind's), drawn instead of the reels meanwhile: the board
	// as it is (each reel with its padding rows) with the winners already gone (they pulsed and shrank
	// away on the reels, Board's boardWithExplodeSymbols), the new symbols stacked above it. The empty
	// cells close: everything above them falls (TUMBLE_FALL), the new symbols falling in from the top;
	// each reel thuds as its first symbol lands. Then the reels are set to the board it ends as
	// (boardSettle).

	const context = getContext();

	let show = $state(false);

	// (a reel's symbol i, padding rows included, has its middle at getSymbolY(i - 1))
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
						getSymbolY(symbolIndex - 1),
						rawSymbol,
						explodingPositions.some((p) => p.reel === reelIndex && p.row === symbolIndex),
					),
				),
			);
			context.stateGame.tumbleBoardAdding = board.map((_, reelIndex) => {
				const adding = addingBoard[reelIndex] ?? [];
				return adding.map((rawSymbol, symbolIndex) =>
					createTumbleSymbol(getSymbolY(symbolIndex - 1 - adding.length), rawSymbol),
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

			const getPromises = () =>
				context.stateGameDerived.tumbleBoardCombined().flatMap((reel, reelIndex) => {
					const falling = reel.map(
						(tumbleSymbol, symbolIndex) =>
							tumbleSymbol.symbolY.current !== getSymbolY(symbolIndex - 1),
					);
					let thudded = false;

					return reel.map(async (tumbleSymbol, symbolIndex) => {
						if (!falling[symbolIndex]) return;
						const to = getSymbolY(symbolIndex - 1);
						const cells = (to - tumbleSymbol.symbolY.current) / SYMBOL_SIZE;
						const duration = (TUMBLE_FALL.cell * Math.sqrt(cells)) / timeScale;
						const fallingBelow = falling.slice(symbolIndex + 1).filter(Boolean).length;
						const delay =
							(TUMBLE_FALL.reelDelay * reelIndex + TUMBLE_FALL.rowDelay * fallingBelow) / timeScale;
						await tumbleSymbol.symbolY.set(to, { duration, delay, easing: quadIn });
						// (the padding rows round the board just move)
						if (symbolIndex === 0 || symbolIndex === reel.length - 1) return;
						context.stateGameDerived.onSymbolLand({ rawSymbol: tumbleSymbol.rawSymbol });
						// the reel's first symbol down thuds, as a reel stopping does
						if (!thudded) {
							thudded = true;
							context.eventEmitter.broadcast({
								type: 'soundOnce',
								name: 'sfx_reel_stop_1',
								forcePlay: !stateBet.isTurbo,
							});
						}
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
