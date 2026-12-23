<script lang="ts">
	import type * as PIXI from 'pixi.js';

	import { Graphics, Text } from 'pixi-svelte';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../game/context';
	import {
		boardPlay,
		cloudScale,
		collectPoses,
		mergePose,
		winTextScale,
	} from '../game/boardPlay.svelte';
	import { BOARD_SIZES, FONT_FAMILY, FRAME, HUD, MULTI, MULTI_CLOUD, countWays } from '../game/constants';
	import BoardContainer from './BoardContainer.svelte';

	// What shows on the board besides its symbols (board units): the ways under the reels (on the frame's
	// clouds below them); the spin's multiplier on the frame's top right cloud (in the ways' font), the
	// multipliers flying there as they are collected and from there into the spin's win at its end; in
	// the free spins, which spin it is and their win multiplier over the reels; a win's amount while its
	// symbols pulse, and the spin's at its end; and the banners (free spins starting, more of them, their
	// total)
	const context = getContext();

	const ways = $derived(countWays(context.stateGame.rows).toLocaleString('en-US'));
	const merging = $derived(mergePose());
	const middle = BOARD_SIZES.width / 2;

	const drawBand = (graphics: PIXI.Graphics) => {
		graphics
			.rect(FRAME.x, BOARD_SIZES.height / 2 - HUD.banner.height / 2, FRAME.width, HUD.banner.height)
			.fill({ color: HUD.banner.color, alpha: HUD.banner.alpha });
	};

	const style = (fontSize: number, fill: number, stroke: number, width: number) => ({
		fontFamily: FONT_FAMILY,
		fontSize,
		fill,
		align: 'center' as const,
		stroke: { color: stroke, width, join: 'round' as const },
	});
</script>

<BoardContainer>
	<Text
		anchor={0.5}
		x={middle}
		y={BOARD_SIZES.height + HUD.below}
		text={`${ways} WAYS`}
		style={style(HUD.fontSize, HUD.ink, HUD.paper, 5)}
	/>

	{#if boardPlay.freeSpins}
		<Text
			anchor={{ x: 0, y: 0.5 }}
			x={HUD.side}
			y={-HUD.above}
			text={`FREE SPIN ${boardPlay.freeSpins.current} / ${boardPlay.freeSpins.total}`}
			style={style(HUD.fontSize, HUD.ink, HUD.paper, 5)}
		/>
		<Text
			anchor={0.5}
			x={middle}
			y={-HUD.above}
			text={`x${boardPlay.multiplier}`}
			style={style(HUD.fontSize * 1.25, HUD.gold, HUD.ink, 6)}
		/>
	{/if}

	{#if boardPlay.spinMultiplier > 0}
		<Text
			anchor={0.5}
			x={MULTI_CLOUD.x}
			y={MULTI_CLOUD.y}
			scale={cloudScale()}
			text={`x${boardPlay.spinMultiplier}`}
			style={style(MULTI.fontSize, HUD.ink, HUD.paper, 6)}
		/>
	{/if}

	{#if boardPlay.winAmount > 0}
		<Text
			anchor={0.5}
			x={middle}
			y={BOARD_SIZES.height / 2}
			scale={winTextScale()}
			text={bookEventAmountToCurrencyString(boardPlay.winAmount)}
			style={style(HUD.winSize, HUD.gold, HUD.ink, 8)}
		/>
	{/if}

	{#each collectPoses() as fly, i (i)}
		<Text
			anchor={0.5}
			x={fly.x}
			y={fly.y}
			scale={fly.scale}
			text={`x${fly.value}`}
			style={style(MULTI.fontSize, HUD.ink, HUD.paper, 6)}
		/>
	{/each}

	{#if merging}
		<Text
			anchor={0.5}
			x={merging.x}
			y={merging.y}
			scale={merging.scale}
			text={`x${merging.value}`}
			style={style(MULTI.fontSize, HUD.ink, HUD.paper, 6)}
		/>
	{/if}

	{#if boardPlay.banner}
		<Graphics draw={drawBand} />
		<Text
			anchor={0.5}
			x={middle}
			y={BOARD_SIZES.height / 2 - (boardPlay.banner.text ? HUD.banner.gap : 0)}
			text={boardPlay.banner.title}
			style={style(HUD.banner.titleSize, HUD.gold, HUD.ink, 8)}
		/>
		{#if boardPlay.banner.text}
			<Text
				anchor={0.5}
				x={middle}
				y={BOARD_SIZES.height / 2 + HUD.banner.gap * 1.6}
				text={boardPlay.banner.text}
				style={style(HUD.banner.textSize, 0xffffff, HUD.ink, 5)}
			/>
		{/if}
	{/if}
</BoardContainer>
