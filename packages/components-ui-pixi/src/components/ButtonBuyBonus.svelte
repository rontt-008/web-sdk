<script lang="ts">
	import { Sprite, Text } from 'pixi-svelte';
	import { UI_FONT_FAMILY } from 'constants-shared/fonts';
	import { Button } from 'components-pixi';
	import { stateModal, stateBet, stateBetDerived } from 'state-shared';

	import UiSprite from './UiSprite.svelte';
	import UiThemeButtonFace from './UiThemeButtonFace.svelte';
	import UiKey from './UiKey.svelte';
	import UiKeyIcon from './UiKeyIcon.svelte';
	import { UI_BASE_FONT_SIZE, UI_BASE_SIZE } from '../constants';
	import { getContext } from '../context';
	import { i18nDerived } from '../i18n/i18nDerived';
	import { getBuyBonusExtraWidth, getPanelCornerRadius, getUiTheme } from '../theme';

	import { KEY_EDGES, KEY_LOOKS } from '../keys';
	import type { UiBigButtonOptions } from '../types';

	// `asKey`: the theme's raised buy bonus key (UiTheme.keys)
	const { key: asKey, ...props }: UiBigButtonOptions = $props();
	const { stateXstateDerived, eventEmitter } = getContext();
	const disabled = $derived(!stateXstateDerived.isIdle());
	const active = $derived(stateBetDerived.activeBetMode()?.type === 'activate');
	const theme = getUiTheme();
	const pill = !!theme?.buyBonus?.pillWidth;
	// switched on, it is the off button (an X, in its own colours), with a theme that asks for it
	// (buyBonus.offWhileOn); otherwise switched on it is lit (the button's active colours)
	const offButton = $derived(active && !!theme?.buyBonus?.offWhileOn);
	const lit = $derived(active && !offButton);

	// a pill keeps the margin a round button's hit area has around its circle
	const sizes = {
		width: UI_BASE_SIZE + getBuyBonusExtraWidth(theme),
		height: UI_BASE_SIZE,
	};

	// (in braces: an arrow returning the assignment makes Svelte warn, assignment_value_stale)
	const openModal = () => {
		stateModal.modal = { name: 'buyBonus' };
	};
	const disableActiveBetMode = () => {
		stateBet.activeBetModeKey = 'BASE';
	};
	// themed, it opens the buy menu, where a bet mode that is switched on (like a booster) is switched
	// off from its card, unless the theme makes it an off button meanwhile (offButton); the default
	// button says DISABLE and switches it off itself
	const onpress = () => {
		eventEmitter.broadcast({ type: 'soundPressGeneral' });

		if (active && (!theme || offButton)) {
			disableActiveBetMode();
		} else {
			openModal();
		}
	};

	// the buy bonus icon on a key without art, and the off button's X, as shares of the key
	const KEY_ICON_SIZE = 0.5;

	const getState = (value: {
		active: boolean;
		disabled: boolean;
		hovered: boolean;
		pressed: boolean;
	}) => {
		if (value.disabled) return 'disabled' as const;
		if (value.pressed) return 'pressed' as const;
		if (value.hovered) return 'hovered' as const;
		if (value.active) return 'active' as const;
		return 'default' as const;
	};
</script>

{#if theme?.keys && asKey}
	{@const keys = theme.keys}
	{@const size = UI_BASE_SIZE * theme.button.scale}
	<!-- the accent key with a shine and the game's art; switched on with offWhileOn, a grey key with an X -->
	<Button {...props} {sizes} {disabled} {onpress}>
		{#snippet children({ center, hovered, pressed })}
			<UiKey
				{...center}
				look={KEY_LOOKS.buyBonus}
				{size}
				face={offButton ? keys.face : keys.accent}
				edges={offButton ? KEY_EDGES.plain : KEY_EDGES.buyBonus}
				slotColor={keys.slot}
				dropColor={keys.drop}
				gloss={!offButton}
				{hovered}
				{pressed}
				{disabled}
			>
				{#snippet children({ faceSize })}
					{#if !offButton && keys.buyBonusArt}
						<Sprite key={keys.buyBonusArt} anchor={0.5} width={faceSize} height={faceSize} />
					{:else}
						<UiKeyIcon
							icon={offButton ? 'menuExit' : 'buyBonus'}
							size={size * KEY_ICON_SIZE}
							color={offButton ? keys.icon : keys.accentIcon}
							background={offButton ? keys.face : keys.accent}
						/>
					{/if}
				{/snippet}
			</UiKey>
		{/snippet}
	</Button>
{:else if theme}
	<Button {...props} {sizes} {disabled} {onpress}>
		{#snippet children({ center, hovered, pressed })}
			{@const colors = (offButton && theme.buyBonus?.offWhileOn) || theme.buyBonus || theme.button}
			<UiThemeButtonFace
				{center}
				{pressed}
				icon={offButton ? 'menuExit' : 'buyBonus'}
				sprite={offButton ? undefined : theme.buyBonus?.sprite}
				spriteOutline={offButton ? undefined : theme.buyBonus?.spriteOutline}
				hideSpriteOutline={disabled || lit}
				text={pill && !offButton ? i18nDerived.buyBonus() : undefined}
				diameter={UI_BASE_SIZE * theme.button.scale}
				width={UI_BASE_SIZE * theme.button.scale + getBuyBonusExtraWidth(theme)}
				cornerRadius={pill
					? getPanelCornerRadius(theme, UI_BASE_SIZE * theme.button.scale)
					: undefined}
				outlineWidth={theme.buyBonus?.ring?.width ?? theme.outlineWidth}
				outline={disabled ? theme.outlineDisabled : (theme.buyBonus?.ring?.color ?? theme.outline)}
				outlineAlpha={theme.buyBonus?.ring ? 1 : undefined}
				fillAlpha={disabled || active ? 1 : theme.buyBonus?.fillAlpha}
				shadow={theme.buyBonus?.shadow}
				fill={disabled
					? theme.button.fillDisabled
					: lit
						? theme.button.fillActive
						: pressed
							? colors.fillPressed
							: hovered
								? colors.fillHovered
								: colors.fill}
				iconColor={disabled
					? theme.button.iconDisabled
					: lit
						? theme.button.iconActive
						: colors.icon}
			/>
		{/snippet}
	</Button>
{:else}
	<Button {...props} {sizes} {disabled} {onpress}>
		{#snippet children({ center, hovered, pressed })}
			{@const state = getState({
				active,
				disabled,
				hovered,
				pressed,
			})}

			<UiSprite
				key="buyBonus"
				{...center}
				anchor={0.5}
				width={sizes.width}
				height={sizes.height}
				{...disabled
					? {
							backgroundColor: 0xaaaaaa,
						}
					: {}}
				{...active
					? {
							borderWidth: 10,
							borderColor: 0xffffff,
						}
					: {}}
			/>

			<Text
				{...center}
				anchor={0.5}
				text={state === 'active' ? i18nDerived.disable() : i18nDerived.buyBonus()}
				style={{
					align: 'center',
					wordWrap: true,
					wordWrapWidth: 200,
					fontFamily: UI_FONT_FAMILY,
					fontWeight: '600',
					fontSize: UI_BASE_FONT_SIZE * 0.9,
					fill: 0xffffff,
				}}
			/>
		{/snippet}
	</Button>
{/if}
