<script lang="ts">
	import { Container, SpineProvider } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { REEL_WIDTH, SYMBOL_FILL, WINDOW, getSymbolX, symbolHeight } from '../game/constants';
	import { bait, baitFalling, baitLights } from '../game/bait.svelte';
	import { fallPose } from '../game/boardPlay.svelte';
	import BaitGlow from './BaitGlow.svelte';
	import BaitLight from './BaitLight.svelte';
	import BoardContainer from './BoardContainer.svelte';

	// The bait's light (bait.svelte.ts), under the symbols: the column of each reel that is lit, and a light
	// behind every FS that is down while it goes on (BaitGlow). Both are loops of one skeleton
	// (art-source/bait-spine.py), in board units, going on one beat.
	const context = getContext();

	// the FS symbols on the reels at rest, and whether each is lit now (not one still dropping in; one that only falls
	// into a gap takes its light with it)
	const scatters = $derived(
		context.stateGame.board.flatMap(({ reelState }, reel) => {
			if (reelState.scrolling) return [];
			return reelState.symbols
				.filter(
					({ rawSymbol, symbolIndex }) =>
						rawSymbol.name === 'S' &&
						!rawSymbol.blank &&
						symbolIndex > 0 &&
						symbolIndex < reelState.symbols.length - 1,
				)
				.map((symbol) => ({
					id: `${reel}:${symbol.symbolIndex}`,
					x: getSymbolX(reel),
					y: symbol.symbolY() + fallPose(reel, symbol.symbolIndex).y,
					size: Math.min(REEL_WIDTH, symbolHeight(symbol.rawSymbol)) * SYMBOL_FILL,
					on: bait.since !== null && !baitFalling(reel, symbol.symbolIndex),
				}));
		}),
	);
</script>

<BoardContainer>
	{#each baitLights() as { reel, alpha } (reel)}
		<Container x={getSymbolX(reel)} y={WINDOW.y + WINDOW.height / 2} {alpha}>
			<SpineProvider key="bait"><BaitLight name="column" /></SpineProvider>
		</Container>
	{/each}
	{#each scatters as { id, x, y, size, on } (id)}
		<BaitGlow {x} {y} {size} {on} />
	{/each}
</BoardContainer>
