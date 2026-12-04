<script lang="ts">
	import { OptionsGrid } from 'components-shared';
	import { getContextLayout } from 'utils-layout';
	import { stateBet, stateConfig } from 'state-shared';
	import { numberToCurrencyString } from 'utils-shared/amount';

	import ButtonFace from './ButtonFace.svelte';
	import { i18nDerived } from '../i18n/i18nDerived';

	const { stateLayoutDerived } = getContextLayout();
	const count = $derived(stateLayoutDerived.layoutType() === 'landscape' ? 15 : 18);
	// every RGS bet level if they fit, otherwise ones spread evenly from the lowest to the highest
	const options = $derived.by(() => {
		const levels = stateConfig.betAmountOptions;
		if (levels.length <= count) return levels;
		const indexes = Array.from({ length: count }, (_, i) =>
			Math.round((i * (levels.length - 1)) / (count - 1)),
		);
		return [...new Set(indexes)].map((index) => levels[index]);
	});

	// only the highest bet level is MAX
	const isMaxValue = (value: number) =>
		value === stateConfig.betAmountOptions[stateConfig.betAmountOptions.length - 1];

	// every level in full with exactly two decimals (Stake Engine: never shortened to 1K), so a long
	// one like ¥10,000.00 or 1,000.00 USDT gets smaller letters to fit its button
	const optionText = (value: number) =>
		isMaxValue(value) ? i18nDerived.max() : numberToCurrencyString(value, { fixed: true });
	const fontSize = (text: string) =>
		text.length > 11 ? '0.7rem' : text.length > 8 ? '0.85rem' : '1rem';
</script>

<OptionsGrid
	value={stateBet.betAmount}
	{options}
	onchange={(value) => (stateBet.betAmount = value)}
>
	{#snippet option({ option })}
		{@const text = optionText(option)}
		<ButtonFace
			variant="control"
			height="2.25rem"
			fontSize={fontSize(text)}
			selected={option === stateBet.betAmount}
		>
			{text}
		</ButtonFace>
	{/snippet}
</OptionsGrid>
