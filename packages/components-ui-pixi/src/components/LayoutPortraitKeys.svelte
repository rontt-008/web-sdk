<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { Tween } from 'svelte/motion';
	import { cubicInOut } from 'svelte/easing';

	import { stateSound, stateUi } from 'state-shared';
	import { FadeContainer } from 'components-pixi';
	import { Container, Graphics, Rectangle } from 'pixi-svelte';
	import { waitForResolve } from 'utils-shared/wait';

	import LabelFreeSpinCounter from './LabelFreeSpinCounter.svelte';
	import ButtonDrawer from './ButtonDrawer.svelte';
	import UiBetSlider from './UiBetSlider.svelte';
	import UiVolumeSlider from './UiVolumeSlider.svelte';
	import type { LayoutUiProps } from '../types';
	import { getContext } from '../context';
	import { getMenuButtons, getUiTheme } from '../theme';
	import { PORTRAIT_PANEL_FOLD, UI_BASE_SIZE } from '../constants';
	import { SLAB_LOOK, drawSlab, drawWell, getKeyColors } from '../keys';
	import { getPortraitKeys, portraitKeysFold } from '../phoneKeys.svelte';

	const props: LayoutUiProps = $props();
	const context = getContext();
	const theme = getUiTheme();
	const menuButtons = $derived(getMenuButtons(props, theme));

	// LayoutDesktopKeys' look (the user's Bet Panel design, 2026-12-15) for tall screens (a phone held
	// upright; and the tablet layout's screens taller than wide, LayoutTabletKeys), in three rows:
	//   [ BALANCE      WIN     ( - PLAY AMOUNT + ) ]     a slab, the bet in a well with its slider
	//     turbo       ( SPIN )      auto spin            keys
	//   ( menu  music  sound )        (BUY)              a well of keys, the buy bonus key
	// The design has no phone version: this is its parts, bigger for fingers. Sizes are in PORTRAIT_KEYS'
	// units (1080 across, drawn as wide as the screen: getPortraitKeys), from the middle (x) and the bottom
	// (y) of the screen; UNIT is the design's px in them, for the slab's and the wells' edges. Tightened and
	// its words made bigger on 2026-12-21 (the user: "make the ui here alot better for phone users"): the
	// labels were 7 px on a phone, the bet's label squeezed into its row beside the amount.
	const UNIT = 2.4;
	const SIDE = 500;
	// (its top edge, y + height / 2, is PORTRAIT_KEYS.height)
	const SLAB = { y: 565, height: 180, radius: 48, padding: 14 };
	const WELL_RADIUS = 34;
	const WELL_HEIGHT = SLAB.height - (SLAB_LOOK.border * UNIT + SLAB.padding) * 2;
	// the bet's well at the slab's right end: its keys and the gap round them, the label over the amount
	// above its middle (textY) and the slider under them (sliderY), the slider's size (the design's times
	// SLIDER_SCALE)
	const BET_WELL = { width: 430, key: 96, gap: 14, textY: -20, sliderY: 38 };
	const SLIDER_SCALE = 2;
	const BALANCE_WIDTH = 250;
	// between the balance, the win and the bet's well
	const GAP = 18;
	const TEXT = {
		amounts: { label: 30, value: 58, gap: 8 },
		bet: { label: 26, value: 46, gap: 2 },
	};

	const ROW_Y = 300;
	const SPIN = 300;
	const SIDE_KEY = { x: 345, size: 150 };

	const BOTTOM_Y = 100;
	const SOUND_WELL = { height: 144, key: 108, padding: 18, gap: 14 };
	const BUY_BONUS = 156;
	const MENU_ITEM_SPACING = 136;
	// the volume sliders over the music and sound keys, this much bigger for a finger (64 x 230 units
	// otherwise: about 23 x 83 px on a phone)
	const VOLUME_SLIDER_SCALE = 1.9;

	const keys = theme?.keys;
	const colors = getKeyColors(keys);
	const buttonFace = UI_BASE_SIZE * (theme?.button.scale ?? 1);
	const spinFace = UI_BASE_SIZE * (theme?.spin.scale ?? 1);

	// from the middle: the slab's inside, the bet's well and what is in it, the balance and the win
	const slabInset = SLAB_LOOK.border * UNIT + SLAB.padding;
	const inside = { left: -SIDE + slabInset, right: SIDE - slabInset };
	const betWell = { left: inside.right - BET_WELL.width, right: inside.right };
	const decrease = betWell.left + BET_WELL.gap + BET_WELL.key * 0.5;
	const increase = betWell.right - BET_WELL.gap - BET_WELL.key * 0.5;
	const betLeft = decrease + BET_WELL.key * 0.5 + BET_WELL.gap;
	const betWidth = increase - BET_WELL.key * 0.5 - BET_WELL.gap - betLeft;
	const balanceLeft = inside.left + GAP;
	const win = { left: balanceLeft + BALANCE_WIDTH + GAP, right: betWell.left - GAP };

	const soundWellWidth = SOUND_WELL.padding * 2 + SOUND_WELL.key * 3 + SOUND_WELL.gap * 2;
	const soundKeys = [0, 1, 2].map(
		(index) =>
			-SIDE + SOUND_WELL.padding + SOUND_WELL.key * (index + 0.5) + SOUND_WELL.gap * index,
	);
	const buyBonusX = SIDE - BUY_BONUS * 0.5;

	// drawn as wide as the screen at its bottom (getPortraitKeys), so its middle and bottom are 0
	const box = $derived(getPortraitKeys(context.stateLayoutDerived.canvasSizes()));
	const middle = 0;
	const bottom = 0;

	// During FREE SPINS the keys slide down out of sight (the drawer folds) and the slab comes down
	// closer to the bottom, its bet's well showing the free spin counter; the arrow key brings them
	// back. The game folds and unfolds it with drawerFold and drawerUnfold (as LayoutPortraitBar).
	const DRAWER_Y = { unfold: 0, fold: 520 };
	const drawerTween = new Tween(stateUi.drawerFold ? DRAWER_Y.fold : DRAWER_Y.unfold, {
		easing: cubicInOut,
	});
	let drawerButtonFadeComplete = $state(() => {});

	context.eventEmitter.subscribeOnMount({
		drawerButtonShow: async () => {
			if (!stateUi.drawerButtonShow) {
				stateUi.drawerButtonShow = true;
				await waitForResolve((resolve) => (drawerButtonFadeComplete = resolve));
			}
		},
		drawerButtonHide: async () => {
			if (stateUi.drawerButtonShow) {
				stateUi.drawerButtonShow = false;
				await waitForResolve((resolve) => (drawerButtonFadeComplete = resolve));
			}
		},
		drawerUnfold: async () => {
			if (stateUi.drawerFold) await drawerTween.set(DRAWER_Y.unfold);
		},
		drawerFold: async () => {
			if (!stateUi.drawerFold) await drawerTween.set(DRAWER_Y.fold);
		},
	});

	const slabY = $derived(
		bottom - SLAB.y + (drawerTween.current / DRAWER_Y.fold) * PORTRAIT_PANEL_FOLD,
	);
	// (for the game's board, which comes down with the slab: getPortraitKeys)
	$effect(() => {
		portraitKeysFold.amount = drawerTween.current / DRAWER_Y.fold;
	});

	const drawSlabHere = (graphics: PIXI.Graphics) =>
		drawSlab(graphics, {
			width: SIDE * 2,
			height: SLAB.height,
			radius: SLAB.radius,
			unit: UNIT,
			colors,
		});
	const drawBetWell = (graphics: PIXI.Graphics) =>
		drawWell(graphics, {
			width: BET_WELL.width,
			height: WELL_HEIGHT,
			radius: WELL_RADIUS,
			unit: UNIT,
			color: colors.well,
		});
	const drawSoundWell = (graphics: PIXI.Graphics) =>
		drawWell(graphics, {
			width: soundWellWidth,
			height: SOUND_WELL.height,
			radius: WELL_RADIUS,
			unit: UNIT,
			color: colors.well,
		});
</script>

<Container x={20}>
	{@render props.gameName()}
</Container>

<Container x={context.stateLayoutDerived.canvasSizes().width - 20}>
	{@render props.logo()}
</Container>

<Container x={box.x} y={box.y} scale={box.scale}>
	<!-- balance, win and the bet on one slab, behind the volume sliders, which open up over it -->
	<Container x={middle} y={slabY}>
		<Graphics draw={drawSlabHere} />
		<Container x={(betWell.left + betWell.right) * 0.5}>
			<Graphics draw={drawBetWell} />
		</Container>

		<Container x={balanceLeft}>
			{@render props.amountBalance({
				plain: { width: BALANCE_WIDTH, align: 'left', keys: TEXT.amounts },
			})}
		</Container>

		<Container x={(win.left + win.right) * 0.5}>
			{@render props.amountWin({
				plain: { width: win.right - win.left, align: 'center', keys: TEXT.amounts },
			})}
		</Container>

		{#if stateUi.freeSpinCounterShow}
			<Container x={(betWell.left + betWell.right) * 0.5}>
				<LabelFreeSpinCounter
					plain={{ width: BET_WELL.width - BET_WELL.gap * 2, align: 'center', keys: TEXT.amounts }}
				/>
			</Container>
		{:else}
			<Container x={decrease} scale={BET_WELL.key / buttonFace}>
				{@render props.buttonDecrease({ anchor: 0.5, key: 'square' })}
			</Container>

			<Container x={betLeft + betWidth * 0.5} y={BET_WELL.textY}>
				{@render props.amountBet({
					plain: { width: betWidth, align: 'center', keys: TEXT.bet },
				})}
			</Container>

			<Container x={betLeft} y={BET_WELL.sliderY} scale={SLIDER_SCALE}>
				<UiBetSlider
					x={0}
					y={0}
					width={betWidth / SLIDER_SCALE}
					track={colors.slot}
					fill={colors.accent}
				/>
			</Container>

			<Container x={increase} scale={BET_WELL.key / buttonFace}>
				{@render props.buttonIncrease({ anchor: 0.5, key: 'square', accent: true })}
			</Container>
		{/if}
	</Container>

	<!-- the keys, which slide away during FREE SPINS -->
	<Container x={middle} y={drawerTween.current}>
		<!-- out of the way of the menu's keys, which stack up over them, while the menu is open -->
		{#if !stateUi.menuOpen}
			<Container x={-SIDE_KEY.x} y={bottom - ROW_Y} scale={SIDE_KEY.size / buttonFace}>
				{@render props.buttonTurbo({ anchor: 0.5, key: 'round', activeFace: keys?.turbo })}
			</Container>

			<Container y={bottom - ROW_Y} scale={SPIN / spinFace}>
				{@render props.buttonBet({ anchor: 0.5, key: true })}
			</Container>

			<Container x={SIDE_KEY.x} y={bottom - ROW_Y} scale={SIDE_KEY.size / buttonFace}>
				{@render props.buttonAutoSpin({ anchor: 0.5, key: 'round' })}
			</Container>
		{/if}

		<!-- menu, music and sound in a well -->
		<Container x={-SIDE + soundWellWidth * 0.5} y={bottom - BOTTOM_Y}>
			<Graphics draw={drawSoundWell} />
		</Container>
		{#if !stateUi.menuOpen}
			<Container x={soundKeys[0]} y={bottom - BOTTOM_Y} scale={SOUND_WELL.key / buttonFace}>
				{@render props.buttonMenu({ anchor: 0.5, key: 'square' })}
			</Container>
		{/if}
		{#if theme?.muteButtons}
			<UiVolumeSlider
				x={soundKeys[1]}
				y={bottom - BOTTOM_Y}
				bind:value={stateSound.volumeValueMusic}
				sound="music"
				buttonSize={SOUND_WELL.key}
			scale={VOLUME_SLIDER_SCALE}
				gap={(SOUND_WELL.height - SOUND_WELL.key) * 0.5 + SOUND_WELL.gap}
			>
				<Container scale={SOUND_WELL.key / buttonFace}>
					{@render props.buttonMuteMusic({ anchor: 0.5, key: 'square' })}
				</Container>
			</UiVolumeSlider>
			<UiVolumeSlider
				x={soundKeys[2]}
				y={bottom - BOTTOM_Y}
				bind:value={stateSound.volumeValueSoundEffect}
				sound="effects"
				buttonSize={SOUND_WELL.key}
			scale={VOLUME_SLIDER_SCALE}
				gap={(SOUND_WELL.height - SOUND_WELL.key) * 0.5 + SOUND_WELL.gap}
			>
				<Container scale={SOUND_WELL.key / buttonFace}>
					{@render props.buttonMuteSounds({ anchor: 0.5, key: 'square' })}
				</Container>
			</UiVolumeSlider>
		{/if}

		<!-- the drawer's arrow key takes its place during FREE SPINS, when it can't be used anyway -->
		{#if !stateUi.drawerButtonShow}
			<Container x={buyBonusX} y={bottom - BOTTOM_Y} scale={BUY_BONUS / buttonFace}>
				{@render props.buttonBuyBonus({ anchor: 0.5, key: true })}
			</Container>
		{/if}
	</Container>

	<!-- the arrow key that brings the keys back during FREE SPINS: in the buy bonus key's place, the
	     same size, taking taps only while it shows -->
	<FadeContainer persistent show={stateUi.drawerButtonShow} oncomplete={drawerButtonFadeComplete}>
		<Container
			x={middle + buyBonusX}
			y={bottom - BOTTOM_Y}
			scale={BUY_BONUS / buttonFace}
			interactiveChildren={stateUi.drawerButtonShow}
		>
			<ButtonDrawer disabled={!stateUi.drawerButtonShow} anchor={0.5} key />
		</Container>
	</FadeContainer>
</Container>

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
	<Container x={box.x} y={box.y} scale={box.scale}>
		<Container x={middle + soundKeys[0]} y={bottom - BOTTOM_Y}>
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
	</Container>
{/if}
