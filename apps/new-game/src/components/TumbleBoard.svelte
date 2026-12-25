<script lang="ts" module>
	import type { RawSymbol, Position } from '../game/types';

	export type EmitterEventTumbleBoard =
		| { type: 'tumbleBoardShow' }
		| { type: 'tumbleBoardHide' }
		| {
				type: 'tumbleBoardInit';
				addingBoard: RawSymbol[][];
				explodingPositions: Position[];
				newWild: Position;
		  }
		| { type: 'tumbleBoardReset' }
		| { type: 'tumbleBoardRemoveExploded' }
		| { type: 'tumbleBoardWildAppear' }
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
	import {
		SYMBOL_SIZE,
		TUMBLE_FALL,
		LAND_IMPACT_MS,
		WILD_SPAWN,
		REEL_STOP_SOUNDS,
	} from '../game/constants';
	import { getContext } from '../game/context';
	import type { TumbleSymbol } from '../game/stateGame.svelte';

	// The board as it tumbles (tumbleBoard; Snow Blind's), drawn instead of the reels meanwhile: the board
	// as it is (each reel with its padding rows) with the winners already gone (they pulsed and shrank
	// away on the reels, Board's boardWithExplodeSymbols), the new symbols stacked above it. First a WILD
	// spawns in one of the winners' cells (tumbleBoardWildAppear; the user, 2026-12-18: "every hit a wild
	// spawns in a random spot where the symbol was removed before a new symbols drop in", "it appears,
	// doesnt fall down": it doesn't drop in from the top; its skeleton's `spawn` since 2026-12-19, "add this
	// wild mushroom spawn animation", WILD_SPAWN). Then the empty cells close: everything above an
	// empty cell falls into it (TUMBLE_FALL), the WILDs too, the new one from its cell (2026-12-19: "when a
	// mushroom spawns after hit make sure it falls down if it can"; the math's tumble_board), the new
	// symbols falling in from the top; each plays its land as it comes down (started LAND_IMPACT_MS before
	// it gets there, as on the reels), and each reel thuds as its first symbol lands. Once every land has
	// ended, the reels are set to the board it ends as (boardSettle), and the WILD's spawn (if it falls, its
	// land cuts the spawn's last wobble short).

	const context = getContext();

	let show = $state(false);
	// the hit's WILD's spawn: over (it ended, or its land took over: settleSpawn)
	let spawnDone: Promise<void> = Promise.resolve();
	let settleSpawn = () => {};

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
		tumbleBoardInit: ({ addingBoard, explodingPositions, newWild }) => {
			const board = context.stateGameDerived.boardRaw();
			context.stateGame.tumbleBoardBase = board.map((reel, reelIndex) => {
				const tumbleReel = reel.map((rawSymbol, symbolIndex) => {
					const gone = explodingPositions.some(
						(p) => p.reel === reelIndex && p.row === symbolIndex,
					);
					return createTumbleSymbol(getSymbolY(symbolIndex - 1), rawSymbol, gone);
				});
				// the hit's WILD, in one of its cells, not showing yet: in the reel's order in that cell's place
				// (just after the winner that was there), so it falls with the symbols round it
				if (reelIndex === newWild.reel) {
					const wild = createTumbleSymbol(getSymbolY(newWild.row - 1), { name: 'W', wild: true });
					wild.newWild = true;
					wild.hidden = true;
					tumbleReel.splice(newWild.row + 1, 0, wild);
				}
				return tumbleReel;
			});
			context.stateGame.tumbleBoardAdding = board.map((_, reelIndex) => {
				const adding = addingBoard[reelIndex] ?? [];
				return adding.map((rawSymbol, symbolIndex) =>
					createTumbleSymbol(getSymbolY(symbolIndex - 1 - adding.length), rawSymbol),
				);
			});
		},
		tumbleBoardReset: () => {
			spawnDone = Promise.resolve();
			context.stateGame.tumbleBoardAdding = [];
			context.stateGame.tumbleBoardBase = [];
		},
		tumbleBoardRemoveExploded: () => {
			context.stateGame.tumbleBoardBase = context.stateGame.tumbleBoardBase.map((reel) =>
				reel.filter((tumbleSymbol) => !tumbleSymbol.gone),
			);
		},
		// the hit's WILD spawns in its cell (its skeleton's `spawn`; WILD_SPAWN), with a sound as it goes poof;
		// done once everything may start falling (tumbleAfter), the spawn going on meanwhile, then its idle
		tumbleBoardWildAppear: async () => {
			const timeScale = stateBetDerived.timeScale();
			const wild = context.stateGame.tumbleBoardBase
				.flat()
				.find((tumbleSymbol) => tumbleSymbol.newWild);
			if (!wild) return;
			spawnDone = waitForResolve((resolve) => {
				settleSpawn = resolve;
				wild.oncomplete = () => {
					wild.symbolState = 'static';
					resolve();
				};
			});
			wild.symbolState = 'spawn';
			wild.hidden = false;
			await waitForTimeout(WILD_SPAWN.poof / timeScale);
			// (a poof of spores made with ElevenLabs: scripts/generate-sounds.mjs SPAWN_POOF)
			context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_wild_spawn' });
			await waitForTimeout((WILD_SPAWN.tumbleAfter - WILD_SPAWN.poof) / timeScale);
		},
		tumbleBoardSlideDown: async () => {
			const timeScale = stateBetDerived.timeScale();
			await waitForTimeout(TUMBLE_FALL.pause / timeScale);
			// a land starts this long before its symbol gets there, so it thumps down as it arrives
			const lead = LAND_IMPACT_MS / timeScale;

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
						const fall = tumbleSymbol.symbolY.set(to, { duration, delay, easing: quadIn });
						// (the padding rows round the board just move)
						if (symbolIndex === 0 || symbolIndex === reel.length - 1) return fall;
						// its land starts `lead` before it gets there (a premium's, already falling, thumps
						// down as it arrives; the others' is their rest look), and the board settles once
						// every land has ended
						await waitForTimeout(Math.max(0, delay + duration - lead));
						// (the hit's WILD: its land takes over from its spawn)
						if (tumbleSymbol.newWild) settleSpawn();
						const landed = waitForResolve((resolve) => {
							tumbleSymbol.oncomplete = () => {
								tumbleSymbol.symbolState = 'static';
								resolve();
							};
						});
						tumbleSymbol.symbolState = 'land';
						await fall;
						context.stateGameDerived.onSymbolLand({ rawSymbol: tumbleSymbol.rawSymbol });
						// the reel's first symbol down lands with the reel's own sound, as a reel stopping does
						// (a WILD has no landing sound of its own: the user, 2026-12-21, "remove the wild drop
						// sound")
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

			await Promise.all([...getPromises(), spawnDone]);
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
