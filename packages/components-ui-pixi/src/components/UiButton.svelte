<script lang="ts">
	import { Text } from 'pixi-svelte';
	import { UI_FONT_FAMILY } from 'constants-shared/fonts';
	import { Button, type ButtonProps } from 'components-pixi';

	import UiSprite from './UiSprite.svelte';
	import UiThemeButtonFace from './UiThemeButtonFace.svelte';
	import UiKey from './UiKey.svelte';
	import UiKeyIcon from './UiKeyIcon.svelte';
	import type { UiIconName } from './UiIcon.svelte';
	import type { ButtonIcon, UiKeyShape } from '../types';
	import type { Snippet } from 'svelte';
	import { i18nDerived } from '../i18n/i18nDerived';
	import { UI_BASE_FONT_SIZE } from '../constants';
	import { getUiTheme } from '../theme';
	import { KEY_EDGES, KEY_LOOKS } from '../keys';

	type Props = Omit<ButtonProps, 'children'> & {
		icon: ButtonIcon;
		// drawn instead of `icon` when a theme is used (without one, `icon` names the button's text)
		themeIcon?: UiIconName;
		sizes: { width: number; height: number };
		active?: boolean;
		children?: Snippet;
		variant?: 'dark' | 'light';
		// see UiButtonOptions
		bare?: boolean;
		key?: UiKeyShape;
		accent?: boolean;
		activeFace?: number;
	};

	const {
		icon,
		themeIcon,
		active,
		variant = 'dark',
		bare,
		key,
		accent,
		activeFace,
		children: childrenFromParent,
		...buttonProps
	}: Props = $props();

	const theme = getUiTheme();
	// a bare button's circle while hovered: a faint wash of the outline colour
	const BARE_HOVER_ALPHA = 0.15;
	// a key's icon, as a share of the key: the design's 20 px on its 44 px square keys, 18 on its round
	// ones, 26 on the bet's 56 px - and + (kept in step when they are drawn bigger)
	const KEY_ICON_SIZE = { square: 20 / 44, round: 18 / 44, bet: 26 / 56 };
	const MUTED_ICONS = ['musicOff', 'soundOff'];
</script>

{#if theme?.keys && key}
	{@const keys = theme.keys}
	{@const lit = accent || active}
	<Button {...buttonProps}>
		{#snippet children({ center, hovered, pressed })}
			{@const face = lit ? (active ? (activeFace ?? keys.accent) : keys.accent) : keys.face}
			<UiKey
				{...center}
				look={KEY_LOOKS[key]}
				size={buttonProps.sizes.width * theme.button.scale}
				{face}
				edges={lit ? KEY_EDGES.accent : KEY_EDGES.plain}
				slotColor={keys.slot}
				dropColor={keys.drop}
				{hovered}
				{pressed}
				disabled={buttonProps.disabled}
			>
				<UiKeyIcon
					icon={themeIcon ?? icon}
					size={buttonProps.sizes.width * theme.button.scale * KEY_ICON_SIZE[key]}
					color={lit
						? keys.accentIcon
						: MUTED_ICONS.includes(themeIcon ?? icon)
							? keys.iconOff
							: keys.icon}
					background={face}
				/>
			</UiKey>

			{@render childrenFromParent?.()}
		{/snippet}
	</Button>
{:else if theme}
	<Button {...buttonProps}>
		{#snippet children({ center, hovered, pressed })}
			{@const colors = theme.button}
			<UiThemeButtonFace
				{center}
				{pressed}
				{bare}
				fillAlpha={bare && !active
					? !buttonProps.disabled && (pressed || hovered)
						? BARE_HOVER_ALPHA
						: 0
					: 1}
				icon={themeIcon ?? icon}
				diameter={buttonProps.sizes.width * colors.scale}
				outlineWidth={theme.outlineWidth}
				outline={buttonProps.disabled ? theme.outlineDisabled : theme.outline}
				fill={bare
					? active
						? colors.fillActive
						: theme.outline
					: buttonProps.disabled
						? colors.fillDisabled
						: active
							? colors.fillActive
							: pressed
								? colors.fillPressed
								: hovered
									? colors.fillHovered
									: colors.fill}
				iconColor={buttonProps.disabled
					? colors.iconDisabled
					: active
						? colors.iconActive
						: colors.icon}
			/>

			{@render childrenFromParent?.()}
		{/snippet}
	</Button>
{:else}
	<Button {...buttonProps}>
		{#snippet children({ center, hovered, pressed })}
			<UiSprite
				{...center}
				anchor={0.5}
				width={buttonProps.sizes.width}
				height={buttonProps.sizes.height}
				backgroundColor={variant === 'dark' ? 0x000000 : 0xffffff}
				{...buttonProps.disabled
					? {
							backgroundColor: 0xaaaaaa,
						}
					: {}}
				{...active
					? {
							borderWidth: 10,
							borderColor: variant === 'dark' ? 0xffffff : 0x000000,
						}
					: {}}
			/>

			<Text
				{...center}
				anchor={0.5}
				text={i18nDerived[icon]()}
				style={{
					align: 'center',
					wordWrap: true,
					wordWrapWidth: 200,
					fontFamily: UI_FONT_FAMILY,
					fontWeight: '600',
					fontSize: UI_BASE_FONT_SIZE * 0.9,
					fill: variant === 'dark' ? 0xffffff : 0x000000,
				}}
			/>

			{@render childrenFromParent?.()}
		{/snippet}
	</Button>
{/if}
