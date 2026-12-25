<script lang="ts">
	import { Container } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { boardPlay, cloudScale, collectPoses } from '../game/boardPlay.svelte';
	import { bait } from '../game/bait.svelte';
	import { BOARD_SIZES, HUD, MULTI, MULTI_CLOUD, SPIN_ROWS, countWays } from '../game/constants';
	import BoardContainer from './BoardContainer.svelte';
	import GameText from './GameText.svelte';

	// What shows on the board besides its symbols (board units), all in the game's font and on the frame, casting a
	// shadow on it: the ways on its hills under the reels, jumping up as each reel lands; what the multipliers come to in
	// the middle of its top right cloud, each flying there as it is collected; and in the free spins, which spin it is, in
	// the middle over the reels (the frame's swirls make room for those two: CleanClouds). What the wins pay: WinCloud;
	// what the free spins came to: TotalWin.
	const context = getContext();

	// the ways of the reels that have landed: 0 as a spin starts, the board's once the last one is down (a
	// reel in the bait is once its last symbol is)
	const ways = $derived.by(() => {
		const landed = context.stateGame.board.filter(
			({ reelState }, r) => !reelState.scrolling && !bait.waiting[r],
		);
		if (!landed.length) return 0;
		return countWays(
			landed.map(({ reelState }) => reelState.symbols[0]?.rawSymbol.rows ?? SPIN_ROWS),
		);
	});
	// (the orbs say x1000 without a comma)
	const times = (value: number) => `x${value < 10000 ? value : value.toLocaleString('en-US')}`;
</script>

<BoardContainer>
	<GameText
		x={BOARD_SIZES.width / 2}
		y={BOARD_SIZES.height + HUD.below}
		text={`${ways.toLocaleString('en-US')} WAYS`}
		{...HUD.ways}
		shadow
	/>

	{#if boardPlay.freeSpins}
		<GameText
			x={BOARD_SIZES.width / 2}
			y={-HUD.above}
			text={`FREE SPIN ${boardPlay.freeSpins.current}/${boardPlay.freeSpins.total}`}
			{...HUD.spins}
			shadow
		/>
	{/if}

	{#if boardPlay.multiplier > 0}
		<GameText
			x={MULTI_CLOUD.x}
			y={MULTI_CLOUD.y}
			scale={cloudScale()}
			text={times(boardPlay.multiplier)}
			{...MULTI.text}
			shadow
		/>
	{/if}

	{#each collectPoses() as { id, value, x, y, scale, way, stretch } (id)}
		<Container {x} {y} rotation={way} scale={{ x: 1 + stretch, y: 1 - stretch / 2 }}>
			<Container rotation={-way}>
				<GameText {scale} text={`x${value}`} {...MULTI.text} />
			</Container>
		</Container>
	{/each}
</BoardContainer>
