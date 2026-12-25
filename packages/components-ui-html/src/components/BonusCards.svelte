<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { BetModeData } from 'state-shared';

	import BonusCard from './BonusCard.svelte';
	import BonusCardWide from './BonusCardWide.svelte';

	type Props = {
		// each card's bet mode followed by its levels
		groups: BetModeData[][];
		// another card in the menu has levels
		levelRow?: boolean;
		bonusArt?: Snippet<[BetModeData]>;
		// the game's own card instead of the default one
		bonusCard?: Snippet<[{ levels: BetModeData[]; levelRow: boolean }]>;
		// the default card's shape: 'tall' (the picture between its name and price) or 'wide' (the
		// picture on the left, the price and button on the right: BonusCardWide)
		layout?: 'tall' | 'wide';
		// each bonus's own colour and cover picture (a URL) on the wide card, by bet mode
		colors?: Record<string, string>;
		covers?: Record<string, string>;
	};

	const props: Props = $props();
</script>

{#each props.groups as levels (levels[0].mode)}
	{#if props.bonusCard}
		{@render props.bonusCard({ levels, levelRow: props.levelRow ?? false })}
	{:else if props.layout === 'wide'}
		<BonusCardWide
			{levels}
			bonusArt={props.bonusArt}
			color={props.colors?.[levels[0].mode]}
			cover={props.covers?.[levels[0].mode]}
		/>
	{:else}
		<BonusCard {levels} levelRow={props.levelRow} bonusArt={props.bonusArt} />
	{/if}
{/each}
