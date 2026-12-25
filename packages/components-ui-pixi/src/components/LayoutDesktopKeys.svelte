<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { stateSound, stateUi } from 'state-shared';
	import { MainContainer } from 'components-layout';
	import { Container, Graphics, Rectangle } from 'pixi-svelte';

	import UiVolumeSlider from './UiVolumeSlider.svelte';
	import UiBetSlider from './UiBetSlider.svelte';
	import { getContext } from '../context';
	import { getMenuButtons, getUiTheme } from '../theme';
	import { UI_BASE_SIZE } from '../constants';
	import { drawSlab, drawWell, getKeyColors } from '../keys';
	import {
		BALANCE,
		BET_SLIDER,
		BET_WELL,
		BUY_BONUS,
		KEY,
		KEY_GAP,
		ROW,
		SLAB,
		SOUND_KEY,
		SPIN,
		TEXT,
		WELL,
		WIN_WIDTH,
		getDesktopKeys,
	} from '../desktopKeys';
	import type { LayoutUiProps } from '../types';

	const props: LayoutUiProps = $props();
	const context = getContext();
	const theme = getUiTheme();
	const menuButtons = $derived(getMenuButtons(props, theme));

	// The user's Bet Panel design's "Game control bar" (2026-12-15), along the bottom of the standard
	// layout, centred and only as wide as what is on it:
	// (BUY) [ (menu music sound) balance       win       (- bet + ) (SPIN) auto spin ]
	//                                                       slider          turbo
	// a buy bonus key, then a slate slab (a hard drop under it, a darker line along its bottom inside)
	// holding a recessed well of the menu and sound keys, the balance, the win (not in the design: it
	// has the room for it), a recessed well of the bet between its - and + keys with the bet as a slider
	// under it, the big spin key and the auto spin and turbo keys one over the other. Every button is a
	// raised key (UiTheme.keys, keys.ts). Where everything goes is measured in desktopKeys.ts, so games
	// can place things on or around the bar.
	const MENU_ITEM_SPACING = SOUND_KEY + 14;
	const MENU_ITEM_LIFT = 30;
	const row = ROW;
	const keys = theme?.keys;
	const buttonFace = UI_BASE_SIZE * (theme?.button.scale ?? 1);
	const spinFace = UI_BASE_SIZE * (theme?.spin.scale ?? 1);

	const layoutType = $derived(context.stateLayoutDerived.layoutType());
	const standard = $derived(context.stateLayoutDerived.mainLayoutStandard());
	const bar = $derived(getDesktopKeys({ theme, layoutType, standard }));
	const x = $derived(bar.x);

	const colors = getKeyColors(keys);

	// drawn round x = 0
	const drawSlabHere = (graphics: PIXI.Graphics) =>
		drawSlab(graphics, {
			width: x.slabRight - x.slabLeft,
			height: SLAB.height,
			radius: SLAB.radius,
			y: row,
			colors,
		});
	const drawWellHere = (graphics: PIXI.Graphics, width: number, height = WELL.height) =>
		drawWell(graphics, { width, height, radius: WELL.radius, y: row, color: colors.well });
</script>

<Container x={20}>
	{@render props.gameName()}
</Container>

<Container x={context.stateLayoutDerived.canvasSizes().width - 20}>
	{@render props.logo()}
</Container>

<MainContainer standard alignVertical="bottom">
	<Container x={x.left} y={standard.height} scale={bar.scale}>
		{#if bar.showBuyBonus}
			<Container x={x.buyBonus} y={row} scale={BUY_BONUS / buttonFace}>
				{@render props.buttonBuyBonus({ anchor: 0.5, key: true })}
			</Container>
		{/if}

		<Container x={(x.slabLeft + x.slabRight) * 0.5}>
			<Graphics draw={drawSlabHere} />
		</Container>
		<Container x={x.soundWellLeft + x.soundWellWidth * 0.5}>
			<Graphics draw={(graphics) => drawWellHere(graphics, x.soundWellWidth)} />
		</Container>
		<Container x={x.betWellLeft + BET_WELL.width * 0.5}>
			<Graphics draw={(graphics) => drawWellHere(graphics, BET_WELL.width, BET_WELL.height)} />
		</Container>

		{#if !stateUi.menuOpen}
			<Container x={x.menu} y={row} scale={SOUND_KEY / buttonFace}>
				{@render props.buttonMenu({ anchor: 0.5, key: 'square' })}
			</Container>
		{/if}

		<!-- hovering either mute key opens a volume slider above the bar -->
		{#if bar.showMuteButtons}
			<UiVolumeSlider
				x={x.muteMusic}
				y={row}
				bind:value={stateSound.volumeValueMusic}
				sound="music"
				buttonSize={SOUND_KEY}
				gap={(SLAB.height - SOUND_KEY) * 0.5 + KEY_GAP}
			>
				<Container scale={SOUND_KEY / buttonFace}>
					{@render props.buttonMuteMusic({ anchor: 0.5, key: 'square' })}
				</Container>
			</UiVolumeSlider>

			<UiVolumeSlider
				x={x.muteSounds}
				y={row}
				bind:value={stateSound.volumeValueSoundEffect}
				sound="effects"
				buttonSize={SOUND_KEY}
				gap={(SLAB.height - SOUND_KEY) * 0.5 + KEY_GAP}
			>
				<Container scale={SOUND_KEY / buttonFace}>
					{@render props.buttonMuteSounds({ anchor: 0.5, key: 'square' })}
				</Container>
			</UiVolumeSlider>
		{/if}

		<Container x={x.balance} y={row}>
			{@render props.amountBalance({
				plain: { width: BALANCE.width, align: 'left', keys: TEXT.balance },
			})}
		</Container>

		<Container x={x.win} y={row}>
			{@render props.amountWin({
				plain: { width: WIN_WIDTH, align: 'center', keys: TEXT.balance },
			})}
		</Container>

		<Container x={x.decrease} y={row} scale={BET_WELL.key / buttonFace}>
			{@render props.buttonDecrease({ anchor: 0.5, key: 'bet' })}
		</Container>

		<Container x={x.betLeft} y={row - BET_WELL.rowLift}>
			{@render props.amountBet({
				plain: { width: x.betWidth, align: 'left', keys: TEXT.bet },
			})}
		</Container>

		<UiBetSlider
			x={x.betLeft}
			y={row + BET_WELL.sliderDrop}
			width={x.betWidth}
			track={colors.slot}
			fill={colors.accent}
			look={BET_SLIDER}
		/>

		<Container x={x.increase} y={row} scale={BET_WELL.key / buttonFace}>
			{@render props.buttonIncrease({ anchor: 0.5, key: 'bet', accent: true })}
		</Container>

		<Container x={x.spin} y={row} scale={SPIN / spinFace}>
			{@render props.buttonBet({ anchor: 0.5, key: true })}
		</Container>

		<Container x={x.column} y={row - (KEY + KEY_GAP) * 0.5} scale={KEY / buttonFace}>
			{@render props.buttonAutoSpin({ anchor: 0.5, key: 'round' })}
		</Container>

		<Container x={x.column} y={row + (KEY + KEY_GAP) * 0.5} scale={KEY / buttonFace}>
			{@render props.buttonTurbo({ anchor: 0.5, key: 'round', activeFace: keys?.turbo })}
		</Container>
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

	<!-- the menu's keys stack up above the bar from the menu key, which turns into the close key -->
	<MainContainer standard alignVertical="bottom">
		<Container x={x.left} y={standard.height} scale={bar.scale}>
			<Container x={x.menu} y={row}>
				{#each menuButtons as button, index}
					<Container
						scale={SOUND_KEY / buttonFace}
						y={-SLAB.height * 0.5 -
							MENU_ITEM_LIFT -
							MENU_ITEM_SPACING * (menuButtons.length - 1 - index)}
					>
						{@render button({ anchor: 0.5, key: 'square' })}
					</Container>
				{/each}
				<Container scale={SOUND_KEY / buttonFace}>
					{@render props.buttonMenuClose({ anchor: 0.5, key: 'square' })}
				</Container>
			</Container>
		</Container>
	</MainContainer>
{/if}
