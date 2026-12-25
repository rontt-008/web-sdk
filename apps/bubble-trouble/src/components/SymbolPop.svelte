<script lang="ts" module>
	import type { Chest, Position } from '../game/types';

	// (the symbol's cell, its row counted from the padding row, and which chest is behind it)
	export type EmitterEventSymbolPop = { type: 'symbolPop'; position: Position; symbol: Chest };
</script>

<script lang="ts">
	import { Container } from 'pixi-svelte';
	import { waitForResolve } from 'utils-shared/wait';

	import { getContext } from '../game/context';
	import { CHESTS, LAND_IMPACT_MS, SCATTER_LAND_SOUND_MAP, SYMBOL_POP } from '../game/constants';
	import { cellMiddle } from '../game/wilds.svelte';
	import { spinPace } from '../game/hurry.svelte';
	import { play } from '../game/play';
	import { isBoardRow, landStarts } from '../game/stateGame.svelte';
	import type { RawSymbol } from '../game/types';
	import BoardContainer from './BoardContainer.svelte';
	import Symbol from './Symbol.svelte';

	// A third chest behind a symbol of the board (symbolPop): the symbol shakes and pops, and the chest lands from behind it: the
	// free spins start. A placeholder: Swamp Fever's frog takes the symbol with his tongue there. The round goes on once the
	// chest has landed.
	const context = getContext();

	let popping = $state.raw<RawSymbol>();
	let at = $state({ x: 0, y: 0 });
	let look = $state({ scale: 1, rotation: 0, alpha: 1 });

	type ScatterCount = keyof typeof SCATTER_LAND_SOUND_MAP;
	const sound = (
		name: 'sfx_wild_grab' | 'sfx_wild_bite' | (typeof SCATTER_LAND_SOUND_MAP)[ScatterCount],
	) => context.eventEmitter.broadcast({ type: 'soundOnce', name, forcePlay: true });
	const countScatters = () =>
		context.stateGameDerived
			.boardRaw()
			.flatMap((reel) => reel.filter(({ name }, row) => CHESTS.has(name) && isBoardRow(row)))
			.length;

	context.eventEmitter.subscribeOnMount({
		symbolPop: async ({ position: cell, symbol: chest }) => {
			const ticker = context.stateApp.pixiApplication?.ticker;
			const symbol = context.stateGame.board[cell.reel].reelState.symbols[cell.row];
			const { shakes, grows, turns, times, pops, bursts } = SYMBOL_POP;

			at = cellMiddle(cell);
			look = { scale: 1, rotation: 0, alpha: 1 };
			popping = { ...symbol.rawSymbol };
			symbol.rawSymbol = { ...symbol.rawSymbol, eaten: true };
			sound('sfx_wild_grab');
			await play(ticker, shakes, (share) => {
				look = {
					scale: 1 + grows * share,
					rotation: turns * share * Math.sin(2 * Math.PI * times * share),
					alpha: 1,
				};
			}).done;

			// (the chest lands from where it hits the board: it was there all the time)
			sound('sfx_wild_bite');
			const landed = waitForResolve((resolve) => {
				landStarts[cell.reel][cell.row] = performance.now() - LAND_IMPACT_MS / spinPace();
				symbol.rawSymbol = { name: chest, scatter: true };
				symbol.oncomplete = resolve;
				symbol.symbolState = 'land';
			});
			sound(SCATTER_LAND_SOUND_MAP[Math.min(5, countScatters()) as ScatterCount]);
			const popped = play(ticker, pops, (share) => {
				look = { scale: 1 + grows + (bursts - 1 - grows) * share, rotation: 0, alpha: 1 - share };
			}).done;
			await Promise.all([landed, popped]);
			popping = undefined;
		},
	});
</script>

<BoardContainer>
	{#if popping}
		<Container {...at} {...look}>
			<Symbol rawSymbol={popping} state="static" still />
		</Container>
	{/if}
</BoardContainer>
