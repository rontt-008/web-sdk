<script lang="ts">
	import type { Snippet } from 'svelte';
	import { stateBet, type BetModeData } from 'state-shared';
	import { numberToCurrencyString } from 'utils-shared/amount';

	import { i18nDerived } from '../i18n/i18nDerived';

	type Props = {
		betModeData: BetModeData;
		bonusArt?: Snippet<[BetModeData]>;
		// the bonus's own colour, as on its wide card: its picture's box and its bolts
		color?: string;
		// its cover picture (a URL), as on its wide card: filling its picture's box
		cover?: string;
		// bonusArt is as big as its box is (cqh), over a cover too; without a cover it always may be
		artFits?: boolean;
		confirm: () => void;
		cancel: () => void;
	};

	const props: Props = $props();

	// The buy bonus confirm dialog that goes with the wide cards (Modals' bonusCardLayout 'wide'), as the
	// user's "Super Boost confirm" (their Bet Panel design, 2026-12-15): a chunky slab with its own close
	// key in the corner, the bonus's name big, its picture in a recessed box, VOLATILITY and its bolts,
	// what it does, its price in a recessed well (PER SPIN for a mode switched on, COST for a buy), and
	// CANCEL (red, back to the menu) beside CONFIRM (the bonus's button colour). Its colours from the
	// theme, as the wide card's; the fallbacks are the design's.
	const BOLTS = 5;
	const bolts = $derived(Math.max(0, Math.min(BOLTS, Math.round(props.betModeData.volatility ?? 0))));
	const isActivate = $derived(props.betModeData.type === 'activate');
	const price = $derived(
		numberToCurrencyString(stateBet.betAmount * props.betModeData.costMultiplier, { fixed: true }),
	);
	// a long price (MX$1,000,000.00) gets smaller to stay in its well
	const priceSize = $derived(`${2.25 * Math.min(1, 10 / price.length)}rem`);
	const titleSize = $derived(`${2.125 * Math.min(1, 14 / props.betModeData.text.title.length)}rem`);
</script>

{#snippet key(label: string, onclick: () => void, kind: 'cancel' | 'confirm', dataTest: string)}
	<button class="key {kind}" data-test={dataTest} {onclick}>
		<span class="face">{label}</span>
	</button>
{/snippet}

<section
	class="confirm-wide"
	class:activate={isActivate}
	class:drawn={!!props.bonusArt && (!props.cover || props.artFits)}
	role="dialog"
	aria-label={props.betModeData.text.title}
	style:--card-color={props.color}
>
	<button class="close" aria-label="close" onclick={props.cancel}>
		<span class="face">
			<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" /></svg>
		</span>
	</button>

	<h2 class="title" style:font-size={titleSize}>{props.betModeData.text.title}</h2>

	<div class="art">
		{#if props.cover}
			<img class="cover" src={props.cover} alt="" draggable="false" />
			<div class="cover-shade"></div>
		{/if}
		{#if props.bonusArt}
			{@render props.bonusArt(props.betModeData)}
		{/if}
	</div>

	{#if bolts}
		<div class="volatility">
			<span class="label">{i18nDerived.volatility()}</span>
			<span class="bolts" role="img" aria-label="{i18nDerived.volatility()} {bolts}/{BOLTS}">
				{#each { length: BOLTS } as _, index}
					<svg class="bolt" class:filled={index < bolts} viewBox="0 0 14 16" aria-hidden="true">
						<path d="M8.5 0 1 9h5l-1.5 7L13 6.5H7.8L8.5 0z" />
					</svg>
				{/each}
			</span>
		</div>
	{/if}

	<p class="words">{props.betModeData.text.dialog || props.betModeData.text.description}</p>

	<div class="price-well">
		<span class="label">{isActivate ? i18nDerived.perSpin() : i18nDerived.cost()}</span>
		<span class="price" style:font-size={priceSize}>{price}</span>
	</div>

	<div class="keys">
		{@render key(i18nDerived.cancel(), props.cancel, 'cancel', 'cancel-button')}
		{@render key(i18nDerived.confirm(), props.confirm, 'confirm', 'confirm-button')}
	</div>
</section>

<style lang="scss">
	.confirm-wide {
		/* buying and switching a mode on have their own colour: CONFIRM */
		--type-bg: var(--ui-accent-bg, #4ade80);
		--type-text: var(--ui-accent-text, #0a0c0f);
		--tint: var(--card-color, var(--ui-accent-color, #4ade80));
		--dark: var(--ui-dock-outline, #0a0c0f);

		position: relative;
		z-index: 100;
		box-sizing: border-box;
		width: min(28.5rem, calc(100vw - 1.5rem));
		max-height: calc(100vh - 1.5rem);
		overflow-y: auto;
		display: flex;
		flex-direction: column;
		align-items: stretch;
		gap: 1.125rem;
		padding: 1.5rem;

		font-family: var(--ui-font-heading, inherit);
		font-weight: var(--ui-heading-weight, 400);
		color: var(--ui-text, white);
		text-align: center;
		background: var(--ui-card-bg, #1b1f2a);
		border: var(--ui-card-border, 0.1875rem solid #2c3242);
		border-radius: 1.5rem;
		box-shadow:
			0 0.375rem 0 #05070a,
			inset 0 -0.25rem 0 rgba(0, 0, 0, 0.3);

		&.activate {
			--type-bg: var(--ui-activate-bg, #4ade80);
			--type-text: var(--ui-activate-text, #0a0c0f);
			--tint: var(--card-color, var(--ui-activate-color, #4ade80));
		}
	}

	.title {
		margin: 0;
		padding: 0.25rem 3.25rem 0;
		font: inherit;
		line-height: 1.05;
		letter-spacing: 0.02em;
		text-transform: var(--ui-heading-transform, uppercase);
		text-shadow: 0 0.1875rem 0 #000;
	}

	.art {
		/* (a cover and its shade under the art, over the box's own colour) */
		position: relative;
		isolation: isolate;
		height: 9.375rem;
		display: flex;
		align-items: center;
		justify-content: center;
		border-radius: 1rem;
		background: color-mix(in srgb, var(--tint) 18%, var(--ui-dock-bg, #12151c));
		box-shadow: inset 0 0.25rem 0 rgba(0, 0, 0, 0.45);
		overflow: hidden;
	}

	/* art drawn in the box can be as big as the box is (cqh) */
	.drawn .art {
		container-type: size;
	}

	/* a low window (a phone on its side) hasn't the room for all of this: the box gives way, and the rest moves closer together
	   so that the art still shows whole */
	@media (max-height: 479px) {
		.confirm-wide.drawn {
			gap: 0.75rem;
			padding-block: 1rem;
		}
	}

	.cover,
	.cover-shade {
		position: absolute;
		inset: 0;
		z-index: -1;
		pointer-events: none;
	}

	.cover {
		width: 100%;
		height: 100%;
		object-fit: cover;
	}

	/* the box's recess (its inset shadow, which the cover hides) again */
	.cover-shade {
		box-shadow: inset 0 0.25rem 0 rgba(0, 0, 0, 0.45);
		border-radius: inherit;
	}

	.label {
		font-size: 0.75rem;
		line-height: 1;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--ui-text-muted, #7c86a0);
	}

	.volatility {
		display: flex;
		align-items: center;
		justify-content: center;
		gap: 0.625rem;
		height: 1.25rem;
	}

	.bolts {
		display: flex;
		gap: 0.125rem;
	}

	.bolt {
		width: 0.9375rem;
		height: 1.0625rem;
		fill: var(--ui-meter-empty, #3a4154);

		&.filled {
			fill: var(--tint);
		}
	}

	.words {
		margin: 0;
		padding: 0 0.375rem;
		font-family: var(--ui-font, inherit);
		font-weight: 400;
		font-size: 0.875rem;
		line-height: 1.3125rem;
		color: var(--ui-card-text, #a3acbe);
		white-space: pre-line;
	}

	.price-well {
		align-self: center;
		min-width: 12.5rem;
		box-sizing: border-box;
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 0.375rem;
		padding: 0.625rem 1.5rem 0.75rem;
		border-radius: 0.875rem;
		background: var(--ui-dock-bg, #12151c);
		box-shadow: inset 0 0.1875rem 0 rgba(0, 0, 0, 0.45);
	}

	.price {
		line-height: 1;
		white-space: nowrap;
		color: var(--ui-card-price, white);
		text-shadow: 0 0.083em 0 #000;
		font-variant-numeric: tabular-nums;
	}

	.keys {
		display: grid;
		grid-template-columns: repeat(2, minmax(0, 1fr));
		gap: 0.75rem;
	}

	/* raised keys in dark slots; pressed, they sink */
	.key,
	.close {
		box-sizing: border-box;
		display: flex;
		border: none;
		background: var(--dark);
		font: inherit;
		cursor: pointer;
		transition:
			transform 80ms ease,
			box-shadow 80ms ease,
			filter 150ms ease;

		&:hover {
			filter: brightness(1.1);
		}

		&:focus-visible {
			outline: 3px solid white;
			outline-offset: 2px;
		}
	}

	.key {
		height: 3.625rem;
		padding: 0.25rem;
		border-radius: 1rem;
		box-shadow: 0 0.25rem 0 #000;

		&:active {
			transform: translateY(0.25rem);
			box-shadow: 0 0 0 #000;
		}

		.face {
			display: flex;
			align-items: center;
			justify-content: center;
			width: 100%;
			height: 100%;
			border-radius: 0.75rem;
			box-shadow:
				inset 0 0.1875rem 0 rgba(255, 255, 255, 0.4),
				inset 0 -0.3125rem 0 rgba(0, 0, 0, 0.25);
			font-size: 1.25rem;
			letter-spacing: 0.05em;
			text-transform: uppercase;
			white-space: nowrap;
		}
	}

	.cancel .face {
		background: var(--ui-danger, #f25555);
		color: var(--dark);
	}

	.confirm .face {
		background: var(--type-bg);
		color: var(--type-text);
	}

	.close {
		position: absolute;
		top: 0.875rem;
		right: 0.875rem;
		width: 2.75rem;
		height: 2.75rem;
		padding: 0.1875rem;
		border-radius: 0.75rem;
		box-shadow: 0 0.1875rem 0 #000;

		&:active {
			transform: translateY(0.1875rem);
			box-shadow: 0 0 0 #000;
		}

		.face {
			display: flex;
			align-items: center;
			justify-content: center;
			width: 100%;
			height: 100%;
			border-radius: 0.5625rem;
			color: white;
			background: var(--ui-dock-down, #3a4154);
			box-shadow:
				inset 0 0.125rem 0 rgba(255, 255, 255, 0.18),
				inset 0 -0.25rem 0 rgba(0, 0, 0, 0.3);
		}

		svg {
			width: 1.125rem;
			height: 1.125rem;
			fill: none;
			stroke: currentColor;
			stroke-width: 4;
			stroke-linecap: round;
		}
	}
</style>
