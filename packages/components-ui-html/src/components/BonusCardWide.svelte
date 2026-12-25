<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { BetModeData } from 'state-shared';

	import { createBonusCard } from '../bonusCard.svelte';
	import { i18nDerived } from '../i18n/i18nDerived';

	type Props = {
		// a bet mode, followed by its levels (the modes whose parent it is)
		levels: BetModeData[];
		bonusArt?: Snippet<[BetModeData]>;
		// the card's own colour: the tint of its picture's well and its volatility bolts; the theme's
		// buy or switch-on colour when left out
		color?: string;
		// a cover picture (its URL) filling the well, edge to edge under the name (and bonusArt), its foot
		// darkened so the name reads on it
		cover?: string;
	};

	const props: Props = $props();
	const card = createBonusCard(() => props.levels);

	// A bonus as a wide card (Modals' bonusCardLayout 'wide'), as the user's Super Boost card (their Bet
	// Panel design, 2026-12-15): a chunky slab, its name big in a recessed well on the left over its
	// picture; on the right VOLATILITY and its bolts, what it does, COST and its price, and a raised
	// button in a dark slot (locked, grey, when the balance doesn't cover it). Its colours from the theme
	// (card, text.muted for the labels, accent/activate for the button; dock.wells' outline for the dark
	// of the slot); the fallbacks are the design's.
	const BOLTS = 5;
	const bolts = $derived(Math.max(0, Math.min(BOLTS, Math.round(card.betModeData.volatility ?? 0))));

	// longer names, prices and labels get smaller so they stay in their place
	const fit = (length: number, size: number, fullSizeLength: number) =>
		`${size * Math.min(1, fullSizeLength / Math.max(1, length))}rem`;
	const longestWord = (text: string) => Math.max(...text.split(/\s+/).map((word) => word.length));
	const titleSize = $derived(fit(longestWord(card.betModeData.text.title), 2, 7));
	const priceSize = $derived(fit(card.priceText.length, 1.75, 8));
	// the button is locked (grey, a padlock) while the balance doesn't cover the bonus
	const locked = $derived(card.disabled && !card.active);
	const buttonSize = $derived(fit(card.buttonLabel.length, locked ? 0.875 : 1.0625, 14));
</script>

<div
	class="wide-card"
	class:activate={card.isActivate}
	class:active={card.active}
	style:--card-color={props.color}
>
	<!-- the picture over the name, in a recessed well -->
	<div class="well">
		{#if props.cover}
			<img class="cover" src={props.cover} alt="" draggable="false" />
			<div class="cover-shade"></div>
		{/if}
		<div class="art">
			{#if props.bonusArt}
				{@render props.bonusArt(card.betModeData)}
			{/if}
		</div>
		<h3 class="title" style:font-size={titleSize}>{card.betModeData.text.title}</h3>
	</div>

	<div class="info">
		<div class="top">
			{#if bolts}
				<div class="line">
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

			{#if card.betModeData.text.description}
				<p class="description">{card.betModeData.text.description}</p>
			{/if}
		</div>

		<div class="bottom">
			<!-- the bonus's levels, right above its price -->
			{#if card.hasLevels}
				<div class="stops">
					{#each props.levels as level, levelIndex (level.mode)}
						<button
							class="stop"
							class:current={levelIndex === card.index}
							aria-label={level.text.title}
							aria-current={levelIndex === card.index}
							onclick={() => card.select(levelIndex)}
						></button>
					{/each}
				</div>
			{/if}

			<div class="line price-line">
				<span class="label">{i18nDerived.cost()}</span>
				<span class="price" style:font-size={priceSize}>{card.priceText}</span>
			</div>

			<button class="press" class:locked onclick={card.press} disabled={card.disabled}>
				<span class="face" style:font-size={buttonSize}>
					{#if locked}
						<svg class="lock" viewBox="0 0 24 24" aria-hidden="true">
							<rect x="5" y="11" width="14" height="10" rx="2" />
							<path d="M8 11V8a4 4 0 0 1 8 0v3" />
						</svg>
					{/if}
					{card.buttonLabel}
				</span>
			</button>
		</div>
	</div>
</div>

<style lang="scss">
	.wide-card {
		/* buying and switching a mode on have their own colour: the button and the ring when on */
		--type-bg: var(--ui-accent-bg, #4ade80);
		--type-color: var(--ui-accent-color, #4ade80);
		--type-text: var(--ui-accent-text, #0a0c0f);
		--tint: var(--card-color, var(--type-color));
		--dark: var(--ui-dock-outline, #0a0c0f);

		box-sizing: border-box;
		width: 24.75rem;
		height: 13.5rem;
		display: flex;
		align-items: stretch;
		gap: 0.875rem;
		padding: 0.625rem;

		font-family: var(--ui-font-heading, inherit);
		font-weight: var(--ui-heading-weight, 400);
		color: var(--ui-text, white);
		background: var(--ui-card-bg, #1b1f2a);
		border: var(--ui-card-border, 0.1875rem solid #2c3242);
		border-radius: var(--ui-card-radius, 1.125rem);
		box-shadow: var(--ui-card-shadow, 0 0.3125rem 0 #05070a, inset 0 -0.25rem 0 rgba(0, 0, 0, 0.3));
		/* the ring around the card that is switched on (below), faded in */
		outline: max(3px, 0.1875rem) solid transparent;
		outline-offset: max(3px, 0.1875rem);
		transition: outline-color 200ms ease;

		&.activate {
			--type-bg: var(--ui-activate-bg, #4ade80);
			--type-color: var(--ui-activate-color, #4ade80);
			--type-text: var(--ui-activate-text, #0a0c0f);
		}

		&.active {
			outline-color: var(--type-color);
		}
	}

	/* the picture and the name, in a well tinted with the card's colour */
	.well {
		/* (a cover and its shade under the name and the art, over the well's own colour) */
		position: relative;
		isolation: isolate;
		flex: none;
		width: 10.5rem;
		box-sizing: border-box;
		display: flex;
		flex-direction: column;
		padding: 0.5rem 0.875rem 0.75rem;
		border-radius: 0.75rem;
		background: color-mix(in srgb, var(--tint) 18%, var(--ui-dock-bg, #12151c));
		box-shadow: inset 0 0.1875rem 0 rgba(0, 0, 0, 0.45);
		overflow: hidden;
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

	/* the name's foot darkened, and the well's recess (its inset shadow, which the cover hides) again */
	.cover-shade {
		background: linear-gradient(to top, rgba(0, 0, 0, 0.7) 0%, rgba(0, 0, 0, 0.35) 30%, transparent 60%);
		box-shadow: inset 0 0.1875rem 0 rgba(0, 0, 0, 0.45);
		border-radius: inherit;
	}

	.art {
		flex: 1;
		min-height: 0;
		display: flex;
		align-items: center;
		justify-content: center;
	}

	.title {
		flex: none;
		margin: 0;
		font: inherit;
		line-height: 0.95;
		text-transform: var(--ui-heading-transform, uppercase);
		text-wrap: balance;
		text-shadow: 0 0.09em 0 #000;
	}

	.info {
		flex: 1;
		min-width: 0;
		display: flex;
		flex-direction: column;
		justify-content: space-between;
		padding: 0.25rem 0.125rem 0.125rem 0;
	}

	.top,
	.bottom {
		display: flex;
		flex-direction: column;
		gap: 0.5rem;
	}

	.line {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 0.5rem;
	}

	.price-line {
		align-items: baseline;
	}

	.label {
		font-size: 0.75rem;
		line-height: 1;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--ui-text-muted, #7c86a0);
		white-space: nowrap;
	}

	.bolts {
		display: flex;
		gap: 0.125rem;
	}

	.bolt {
		width: 0.875rem;
		height: 1rem;
		fill: var(--ui-meter-empty, #3a4154);

		&.filled {
			fill: var(--tint);
		}
	}

	/* what the bonus does: bigger than the design's 13 px (the user: "make the text bigger ... that
	   explains the mode", then "slightly bigger") */
	.description {
		margin: 0;
		font-family: var(--ui-font, inherit);
		font-weight: 600;
		font-size: 1.1875rem;
		line-height: 1.4rem;
		color: var(--ui-card-text, #a3acbe);
		white-space: pre-line;
		display: -webkit-box;
		-webkit-box-orient: vertical;
		-webkit-line-clamp: 3;
		line-clamp: 3;
		overflow: hidden;
	}

	.price {
		line-height: 1;
		white-space: nowrap;
		color: var(--ui-card-price, white);
		text-shadow: 0 0.07em 0 #000;
		font-variant-numeric: tabular-nums;
	}

	/* a raised button in a dark slot; pressed, it sinks */
	.press {
		box-sizing: border-box;
		width: 100%;
		height: 2.875rem;
		padding: 0.1875rem;
		border: none;
		border-radius: 0.75rem;
		background: var(--dark);
		box-shadow: 0 0.1875rem 0 #000;
		font: inherit;
		cursor: pointer;
		transition:
			transform 80ms ease,
			box-shadow 80ms ease,
			filter 150ms ease;

		&:hover:enabled {
			filter: brightness(1.1);
		}

		&:active:enabled {
			transform: translateY(0.1875rem);
			box-shadow: 0 0 0 #000;
		}

		&:disabled {
			cursor: not-allowed;
		}

		&:focus-visible {
			outline: 3px solid white;
			outline-offset: 2px;
		}
	}

	.face {
		display: flex;
		align-items: center;
		justify-content: center;
		gap: 0.375rem;
		width: 100%;
		height: 100%;
		border-radius: 0.5625rem;
		background: var(--type-bg);
		color: var(--type-text);
		box-shadow:
			inset 0 0.125rem 0 rgba(255, 255, 255, 0.45),
			inset 0 -0.25rem 0 rgba(0, 0, 0, 0.25);
		letter-spacing: 0.05em;
		text-transform: uppercase;
		white-space: nowrap;
	}

	.locked .face {
		background: #2a2f3b;
		color: #8b95a8;
		box-shadow:
			inset 0 0.125rem 0 rgba(255, 255, 255, 0.08),
			inset 0 -0.25rem 0 rgba(0, 0, 0, 0.3);
	}

	.lock {
		flex: none;
		width: 1em;
		height: 1em;
		fill: none;
		stroke: currentColor;
		stroke-width: 3;
		stroke-linecap: round;
		stroke-linejoin: round;
	}

	/* one stop per level; the picked one stretches into a bar */
	.stops {
		display: flex;
		align-items: center;
		justify-content: flex-end;
		gap: 0.3rem;
	}

	.stop {
		width: 0.5rem;
		height: 0.5rem;
		padding: 0;
		border: none;
		border-radius: 1rem;
		cursor: pointer;
		background: var(--ui-meter-empty, #3a4154);
		transition:
			width 160ms ease,
			background 160ms ease;

		&.current {
			width: 1.3rem;
			background: var(--type-color);
		}
	}
</style>
