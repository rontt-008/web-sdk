<script lang="ts">
	import { stateBet, type BetModeData } from 'state-shared';
	import { i18nDerived } from 'components-ui-html';
	import { numberToCurrencyString } from 'utils-shared/amount';

	import IceCardFace from './IceCardFace.svelte';
	import { MYSTERY_MODE } from '../game/betModes';
	import { MYSTERY_CHANCES, sharePercent } from '../game/bonusLook';

	type Props = {
		betModeData: BetModeData;
		onconfirm: () => void;
	};

	const props: Props = $props();

	// The buy bonus confirm dialog (Modals' bonusConfirm; the user, 2026-12-05: "in these confirm screens
	// use the same activate cards but say confirm"): the bonus's ice card as the menu shows it (IceCardFace),
	// bigger (SIZE), with the dialog's fuller words (what it does; the mystery bonus's chances) and a
	// CONFIRM button in its colour. The popup's X goes back to the menu (no CANCEL in this game). On a small
	// window it is scaled down to fit, MARGIN px clear of the edges.
	const SIZE = 1.6;
	const MARGIN = 16;

	// the MYSTERY BONUS shows only its chances, each bonus's name in its colour (bonusLook; the user,
	// 2026-12-05: "dont say the fs symbols land on 1st and 2nd reel here just say the chances and use
	// different colored font to make it easier to read")
	const lines = $derived(
		props.betModeData.mode === MYSTERY_MODE
			? MYSTERY_CHANCES.map(({ name, share, color, iceColor }) => ({
					name,
					value: sharePercent(share),
					color,
					iceColor,
				}))
			: undefined,
	);

	const priceText = $derived(
		numberToCurrencyString(stateBet.betAmount * props.betModeData.costMultiplier, { fixed: true }),
	);

	// as big as SIZE makes it, or smaller to fit the window
	let inner = $state<HTMLDivElement>();
	let natural = $state({ width: 0, height: 0 });
	let windowSize = $state({ width: 0, height: 0 });
	const fit = $derived(
		Math.min(
			1,
			(windowSize.width - 2 * MARGIN) / (natural.width || 1),
			(windowSize.height - 2 * MARGIN) / (natural.height || 1),
		),
	);
	$effect(() => {
		if (!inner) return;
		const element = inner;
		const update = () => {
			natural = { width: element.offsetWidth, height: element.offsetHeight };
			windowSize = { width: window.innerWidth, height: window.innerHeight };
		};
		const observer = new ResizeObserver(update);
		observer.observe(element);
		window.addEventListener('resize', update);
		update();
		return () => {
			observer.disconnect();
			window.removeEventListener('resize', update);
		};
	});
</script>

<div class="confirm" style:width="{natural.width * fit}px" style:height="{natural.height * fit}px">
	<div class="inner" bind:this={inner} style:transform="scale({fit})">
		<IceCardFace
			mode={props.betModeData.mode}
			title={props.betModeData.text.title}
			description={props.betModeData.text.dialog}
			long
			{lines}
			price={priceText}
			priceNote={props.betModeData.type === 'activate' ? 'PER SPIN' : undefined}
			button={i18nDerived.confirm()}
			activate={props.betModeData.type === 'activate'}
			onpress={props.onconfirm}
			size={SIZE}
			data-test="confirm-button"
		/>
	</div>
</div>

<style lang="scss">
	.confirm {
		position: relative;
		z-index: 100;
	}

	.inner {
		position: absolute;
		left: 0;
		top: 0;
		width: max-content;
		transform-origin: 0 0;
	}
</style>
