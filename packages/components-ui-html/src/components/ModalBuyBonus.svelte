<script lang="ts">
	import type { Snippet } from 'svelte';
	import { Popup } from 'components-shared';
	import { zIndex } from 'constants-shared/zIndex';
	import { stateModal, stateMetaDerived, type BetModeData } from 'state-shared';

	import BonusCards from './BonusCards.svelte';
	import HeadingText from './HeadingText.svelte';
	import BuyBonusDock from './BuyBonusDock.svelte';
	import BonusContentWrap from './BonusContentWrap.svelte';
	import { i18nDerived } from '../i18n/i18nDerived';

	type Props = {
		bonusArt?: Snippet<[BetModeData]>;
		bonusCard?: Snippet<[{ levels: BetModeData[]; levelRow: boolean }]>;
		hiddenBetModes?: string[];
		// the cards in one sliding row (BonusContentWrap's slider)
		slider?: boolean;
		// always this many cards a row, or at most (BonusContentWrap's columns and maxColumns)
		columns?: number;
		maxColumns?: number;
		// the default card's shape and the wide card's colours and cover pictures (BonusCards' layout,
		// colors and covers)
		cardLayout?: 'tall' | 'wide';
		colors?: Record<string, string>;
		covers?: Record<string, string>;
		// the balance and bet dock's layout (the theme's dock.layout)
		dockLayout?: 'stacked' | 'wells';
	};

	const props: Props = $props();

	// one card per bet mode of its own, holding it and its levels (the modes whose parent it is)
	const toGroups = (list: BetModeData[]) =>
		list
			.filter((item) => !item.parent)
			.map((item) => [item, ...list.filter((level) => level.parent === item.mode)]);

	const shown = $derived(
		stateMetaDerived.betModeMetaList().filter((item) => !props.hiddenBetModes?.includes(item.mode)),
	);

	const activateGroups = $derived(toGroups(shown.filter((item) => item.type === 'activate')));

	const buyGroups = $derived(toGroups(shown.filter((item) => item.type === 'buy')));

	// every card keeps room for a level slider when one has it, so the prices line up
	const levelRow = $derived([...activateGroups, ...buyGroups].some((group) => group.length > 1));
</script>

{#if stateModal.modal?.name === 'buyBonus'}
	<Popup zIndex={zIndex.modal} onclose={() => (stateModal.modal = null)}>
		<BonusContentWrap cardCount={activateGroups.length + buyGroups.length} slider={props.slider}
			columns={props.columns}
			maxColumns={props.maxColumns}
		>
			{#snippet heading()}
				<HeadingText>{i18nDerived.buyBonus()}</HeadingText>
			{/snippet}

			{#snippet dock()}
				<BuyBonusDock wells={props.dockLayout === 'wells'} />
			{/snippet}

			{#snippet bonusCardsActivate()}
				<BonusCards
					groups={activateGroups}
					{levelRow}
					bonusArt={props.bonusArt}
					bonusCard={props.bonusCard}
					layout={props.cardLayout}
					colors={props.colors}
					covers={props.covers}
				/>
			{/snippet}

			{#snippet bonusCardsBuy()}
				<BonusCards
					groups={buyGroups}
					{levelRow}
					bonusArt={props.bonusArt}
					bonusCard={props.bonusCard}
					layout={props.cardLayout}
					colors={props.colors}
					covers={props.covers}
				/>
			{/snippet}
		</BonusContentWrap>
	</Popup>
{/if}
