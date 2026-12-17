<script lang="ts">
	import type { BetModeData } from 'state-shared';
	import { createBonusCard } from 'components-ui-html';

	import IceCardFace from './IceCardFace.svelte';

	type Props = {
		// the bonus's bet mode, followed by its levels (Snow Blind's bonuses have none)
		levels: BetModeData[];
		levelRow: boolean;
	};

	const props: Props = $props();
	const card = createBonusCard(() => props.levels);

	// A bonus in the buy bonus menu (Modals' bonusCard; the user, 2026-12-05, of the menu: "make each
	// card have this and use symbols to make them neat") on the user's ice card (IceCardFace): its name,
	// emblem, what it does, its price and its ACTIVATE or BUY button. The menu sets them 3 over 3 (Game's
	// bonusColumns; 2 a row on a screen taller than wide).
</script>

<IceCardFace
	mode={card.betModeData.mode}
	title={card.betModeData.text.title}
	description={card.betModeData.text.description ?? ''}
	price={card.priceText}
	button={card.buttonLabel}
	activate={card.isActivate}
	onpress={card.press}
	disabled={card.disabled}
	unavailable={card.disabled}
/>
