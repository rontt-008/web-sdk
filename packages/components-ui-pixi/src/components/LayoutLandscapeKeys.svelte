<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { stateSound, stateUi } from 'state-shared';
	import { MainContainer } from 'components-layout';
	import { Container, Graphics, Rectangle } from 'pixi-svelte';

	import UiBetSlider from './UiBetSlider.svelte';
	import UiVolumeSlider from './UiVolumeSlider.svelte';
	import type { LayoutUiProps } from '../types';
	import { getContext } from '../context';
	import { getMenuButtons, getUiTheme } from '../theme';
	import { UI_BASE_SIZE } from '../constants';
	import { LANDSCAPE_BAR, getLandscapeBar } from '../landscapeBar';
	import { SLAB_LOOK, drawSlab, drawWell, getKeyColors } from '../keys';

	const props: LayoutUiProps = $props();
	const context = getContext();
	const theme = getUiTheme();
	const menuButtons = $derived(getMenuButtons(props, theme));

	// LayoutDesktopKeys' look (the user's Bet Panel design, 2026-12-15) for small wide screens (a phone
	// held sideways, the miniplayer), on LayoutLandscapeBar's places (landscapeBar.ts), so games fit
	// their board the same way (getLandscapeBarBounds): the spin keys in a column on the right, and a
	// slab along the bottom from one side of the screen to the other:
	//                                                                    auto spin
	//                                                                    ( SPIN )
	//                                                                      turbo
	// [ (menu music sound) BALANCE                 WIN (- BET +) ] (BUY)
	// UNIT is the design's px in the standard layout, for the slab's and the wells' edges.
	const UNIT = 2;
	const { height } = LANDSCAPE_BAR;
	const SLAB = { radius: 40, padding: 12 };
	const WELL_RADIUS = 28;
	const WELL_HEIGHT = height - (SLAB_LOOK.border * UNIT + SLAB.padding) * 2;
	const SOUND_WELL = { key: 88, padding: 13, gap: 12 };
	const BET_KEY = { size: 88, gap: 14 };
	// the bet's label over its amount, above the well's middle, and its slider under them (2026-12-21,
	// the user: "make the ui here alot better for phone users": the words were 8 px on a phone, the bet's
	// label squeezed into its row beside the amount)
	const BET_ROW = { textY: -18, sliderY: 32 };
	const SLIDER_SCALE = 1.8;
	// between the wells and the balance and the win
	const GAP = 28;
	const TEXT = {
		amounts: { label: 30, value: 54, gap: 6 },
		bet: { label: 24, value: 40, gap: 2 },
	};
	const COLUMN = { spin: 290, side: 130 };
	const MENU_ITEM_SPACING = 120;
	// the volume sliders over the music and sound keys, this much bigger for a finger (64 x 230 units
	// otherwise: about 23 x 83 px on a phone)
	const VOLUME_SLIDER_SCALE = 1.7;

	const keys = theme?.keys;
	const colors = getKeyColors(keys);
	const buttonFace = UI_BASE_SIZE * (theme?.button.scale ?? 1);
	const spinFace = UI_BASE_SIZE * (theme?.spin.scale ?? 1);
	const slabInset = SLAB_LOOK.border * UNIT + SLAB.padding;
	const soundWellWidth = SOUND_WELL.padding * 2 + SOUND_WELL.key * 3 + SOUND_WELL.gap * 2;

	const bar = $derived(
		getLandscapeBar({
			theme,
			standard: context.stateLayoutDerived.mainLayoutStandard(),
			canvas: context.stateLayoutDerived.canvasSizes(),
		}),
	);

	// where everything goes along the bar
	const x = $derived.by(() => {
		const slabLeft = bar.left;
		const slabRight = bar.bet.right;
		const soundWellLeft = slabLeft + slabInset;
		const soundKeys = [0, 1, 2].map(
			(index) =>
				soundWellLeft +
				SOUND_WELL.padding +
				SOUND_WELL.key * (index + 0.5) +
				SOUND_WELL.gap * index,
		);
		const betWell = { left: bar.bet.left, right: slabRight - slabInset };
		const decrease = betWell.left + BET_KEY.gap + BET_KEY.size * 0.5;
		const increase = betWell.right - BET_KEY.gap - BET_KEY.size * 0.5;
		const betLeft = decrease + BET_KEY.size * 0.5 + BET_KEY.gap;
		const balanceLeft = soundWellLeft + soundWellWidth + GAP;
		const winRight = betWell.left - GAP;
		const half = (winRight - balanceLeft) * 0.5;
		return {
			slabLeft,
			slabRight,
			soundWellLeft,
			soundKeys,
			betWell,
			decrease,
			increase,
			betLeft,
			betWidth: increase - BET_KEY.size * 0.5 - BET_KEY.gap - betLeft,
			balanceLeft,
			winRight,
			amountWidth: half - GAP * 0.5,
		};
	});

	const drawSlabHere = (graphics: PIXI.Graphics) =>
		drawSlab(graphics, {
			width: x.slabRight - x.slabLeft,
			height,
			radius: SLAB.radius,
			unit: UNIT,
			colors,
		});
	const drawWellHere = (graphics: PIXI.Graphics, width: number) =>
		drawWell(graphics, { width, height: WELL_HEIGHT, radius: WELL_RADIUS, unit: UNIT, color: colors.well });
</script>

<Container x={20}>
	{@render props.gameName()}
</Container>

<Container x={context.stateLayoutDerived.canvasSizes().width - 20}>
	{@render props.logo()}
</Container>

<MainContainer standard alignVertical="bottom">
	<!-- the spin keys, in a column on the right -->
	<Container x={bar.column} y={bar.columnY.autoSpin} scale={COLUMN.side / buttonFace}>
		{@render props.buttonAutoSpin({ anchor: 0.5, key: 'round' })}
	</Container>
	<Container x={bar.column} y={bar.columnY.spin} scale={COLUMN.spin / spinFace}>
		{@render props.buttonBet({ anchor: 0.5, key: true })}
	</Container>
	<Container x={bar.column} y={bar.columnY.turbo} scale={COLUMN.side / buttonFace}>
		{@render props.buttonTurbo({ anchor: 0.5, key: 'round', activeFace: keys?.turbo })}
	</Container>

	<Container y={bar.y}>
		<Container x={(x.slabLeft + x.slabRight) * 0.5}>
			<Graphics draw={drawSlabHere} />
		</Container>

		<!-- menu, music and sound in a well -->
		<Container x={x.soundWellLeft + soundWellWidth * 0.5}>
			<Graphics draw={(graphics) => drawWellHere(graphics, soundWellWidth)} />
		</Container>
		{#if !stateUi.menuOpen}
			<Container x={x.soundKeys[0]} scale={SOUND_WELL.key / buttonFace}>
				{@render props.buttonMenu({ anchor: 0.5, key: 'square' })}
			</Container>
		{/if}
		{#if theme?.muteButtons}
			<UiVolumeSlider
				x={x.soundKeys[1]}
				y={0}
				bind:value={stateSound.volumeValueMusic}
				sound="music"
				buttonSize={SOUND_WELL.key}
			scale={VOLUME_SLIDER_SCALE}
				gap={(height - SOUND_WELL.key) * 0.5 + SOUND_WELL.gap}
			>
				<Container scale={SOUND_WELL.key / buttonFace}>
					{@render props.buttonMuteMusic({ anchor: 0.5, key: 'square' })}
				</Container>
			</UiVolumeSlider>
			<UiVolumeSlider
				x={x.soundKeys[2]}
				y={0}
				bind:value={stateSound.volumeValueSoundEffect}
				sound="effects"
				buttonSize={SOUND_WELL.key}
			scale={VOLUME_SLIDER_SCALE}
				gap={(height - SOUND_WELL.key) * 0.5 + SOUND_WELL.gap}
			>
				<Container scale={SOUND_WELL.key / buttonFace}>
					{@render props.buttonMuteSounds({ anchor: 0.5, key: 'square' })}
				</Container>
			</UiVolumeSlider>
		{/if}

		<!-- the balance on the left, the win on the right -->
		<Container x={x.balanceLeft}>
			{@render props.amountBalance({
				plain: { width: x.amountWidth, align: 'left', keys: TEXT.amounts },
			})}
		</Container>
		<Container x={x.winRight}>
			{@render props.amountWin({
				plain: { width: x.amountWidth, align: 'right', keys: TEXT.amounts },
			})}
		</Container>

		<!-- the bet in a well, between - and +, with its slider -->
		<Container x={(x.betWell.left + x.betWell.right) * 0.5}>
			<Graphics draw={(graphics) => drawWellHere(graphics, x.betWell.right - x.betWell.left)} />
		</Container>
		<Container x={x.decrease} scale={BET_KEY.size / buttonFace}>
			{@render props.buttonDecrease({ anchor: 0.5, key: 'square' })}
		</Container>
		<Container x={x.betLeft + x.betWidth * 0.5} y={BET_ROW.textY}>
			{@render props.amountBet({
				plain: { width: x.betWidth, align: 'center', keys: TEXT.bet },
			})}
		</Container>
		<Container x={x.betLeft} y={BET_ROW.sliderY} scale={SLIDER_SCALE}>
			<UiBetSlider
				x={0}
				y={0}
				width={x.betWidth / SLIDER_SCALE}
				track={colors.slot}
				fill={colors.accent}
			/>
		</Container>
		<Container x={x.increase} scale={BET_KEY.size / buttonFace}>
			{@render props.buttonIncrease({ anchor: 0.5, key: 'square', accent: true })}
		</Container>

		{#if bar.showBuyBonus}
			<Container x={bar.buyBonus} scale={bar.buyBonusScale}>
				{@render props.buttonBuyBonus({ anchor: 0.5, key: true })}
			</Container>
		{/if}
	</Container>
</MainContainer>

{#if stateUi.menuOpen}
	<Rectangle
		eventMode="static"
		cursor="pointer"
		alpha={0.5}
		anchor={0.5}
		backgroundColor={0x000000}
		width={context.stateLayoutDerived.canvasSizes().width}
		height={context.stateLayoutDerived.canvasSizes().height}
		x={context.stateLayoutDerived.canvasSizes().width * 0.5}
		y={context.stateLayoutDerived.canvasSizes().height * 0.5}
		onpointerup={() => (stateUi.menuOpen = false)}
	/>

	<!-- the menu's keys stack up from the menu key, which turns into the close key -->
	<MainContainer standard alignVertical="bottom">
		<Container x={x.soundKeys[0]} y={bar.y}>
			{#each menuButtons as button, index}
				<Container
					scale={SOUND_WELL.key / buttonFace}
					y={-MENU_ITEM_SPACING * (menuButtons.length - index)}
				>
					{@render button({ anchor: 0.5, key: 'square' })}
				</Container>
			{/each}
			<Container scale={SOUND_WELL.key / buttonFace}>
				{@render props.buttonMenuClose({ anchor: 0.5, key: 'square' })}
			</Container>
		</Container>
	</MainContainer>
{/if}
