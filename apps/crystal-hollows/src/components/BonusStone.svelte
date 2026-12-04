<script lang="ts">
	import type { BetModeData } from 'state-shared';
	import { createBonusCard, i18nDerived } from 'components-ui-html';

	import StoneCard from './StoneCard.svelte';
	import Ledge, { LEDGE_ART } from './Ledge.svelte';
	import BonusEmblem from './BonusEmblem.svelte';
	import RockText from './RockText.svelte';
	import StoneButton from './StoneButton.svelte';
	import { bonusColour } from '../game/bonusLook';

	type Props = {
		// the bonus's bet mode, followed by its levels (the modes whose parent it is)
		levels: BetModeData[];
		// another card has levels: this one keeps the room for them, so the prices line up
		levelRow: boolean;
		// only shown, off the ledge, and not pressed (as it shatters, BonusShatter)
		picture?: boolean;
		// its emblem lighting up (as it is bought)
		flare?: boolean;
	};

	const props: Props = $props();
	const card = createBonusCard(() => props.levels);
	const colour = $derived(bonusColour(card.betModeData.mode));

	// the panel's width inside the frame (StoneCard), for fitting the name, the price and the button
	const WIDTH_REM = 14.5;
	const PANEL_REM = WIDTH_REM * 0.78;
</script>

<!--
	A bonus in the buy bonus menu as a card of the game's blue stones (StoneCard, the start screen's
	info card), hanging by two ropes from the user's rock ledge along the row (Ledge): its name in the
	rock lettering in its colour, what it does, its emblem (BonusEmblem), its price, and a stone to press.
	Hovered, it swings on its ropes. As RuneFall's slates hang from a branch and Lazy Evening's towels
	from a washing line.
-->
<div
	class="stone"
	class:activate={card.isActivate}
	class:level-row={props.levelRow}
	class:unavailable={card.disabled}
	class:picture={props.picture}
	inert={props.picture}
	style:--ledge-aspect={LEDGE_ART.aspect}
	style:--ledge-underside={LEDGE_ART.underside}
	style:--ledge-beam={(LEDGE_ART.beamTop + LEDGE_ART.underside) / 2}
>
	{#if !props.picture}
		<Ledge />
	{/if}

	<div class="swing">
		{#if !props.picture}
			<span class="rope left" aria-hidden="true"></span>
			<span class="rope right" aria-hidden="true"></span>
		{/if}

		<div class="card">
			<StoneCard width="{WIDTH_REM}rem" natural>
				<div class="face">
					<RockText
						text={card.betModeData.text.title}
						{colour}
						size={1.55}
						maxWidth={PANEL_REM - 0.6}
					/>
					<p class="description">{card.betModeData.text.description}</p>

					<div class="emblem">
						<BonusEmblem mode={card.betModeData.mode} size={5.5} flare={props.flare} />
					</div>

					<div class="price">
						<RockText text={card.priceText} size={1.9} maxWidth={PANEL_REM - 0.8} rock={0.8} />
					</div>
					<div class="multiple">{card.betModeData.costMultiplier}x {i18nDerived.bet()}</div>

					<!-- the bonus's levels, right above the stone that buys or switches on the one picked -->
					{#if card.hasLevels}
						<div class="levels">
							<button
								class="level-arrow"
								aria-label="previous"
								onclick={() => card.select(card.index - 1)}
							>
								<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M10 3 5 8l5 5" /></svg>
							</button>
							{#each card.levels as level, levelIndex (level.mode)}
								<button
									class="level-stop"
									class:current={levelIndex === card.index}
									aria-label={level.text.title}
									aria-current={levelIndex === card.index}
									onclick={() => card.select(levelIndex)}
								></button>
							{/each}
							<button
								class="level-arrow"
								aria-label="next"
								onclick={() => card.select(card.index + 1)}
							>
								<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6 3l5 5-5 5" /></svg>
							</button>
						</div>
					{/if}

					<span class="fill"></span>
					<div class="press">
						<StoneButton
							label={card.buttonLabel}
							onclick={card.press}
							disabled={card.disabled}
							{colour}
							labelWidth={PANEL_REM * 0.82 - 1.2}
						/>
					</div>
				</div>
			</StoneCard>

			<!-- only what stays switched on (a bought bonus is "active" only while it starts) -->
			{#if card.active && card.isActivate}
				<div class="seal"><RockText text="ACTIVE" colour="gold" size={0.95} rock={0.6} /></div>
			{/if}
		</div>
	</div>
</div>

<style lang="scss">
	.stone {
		--swing: -2.5deg;
		/* The ledge along the row (Ledge, drawn by its first card): from a little past the row's ends
		   (the row runs half a gap past its end cards, BonusContentWrap's --row-*), as tall as its width
		   makes it (6.5rem along four cards, half that along two: the ropes are longer under it); and the
		   card's top, below the ledge's points along four cards */
		--ledge-top: 0.3rem;
		--ledge-overhang: 0.6rem;
		--ledge-width: calc(
			var(--row-span) / (var(--row-to) - var(--row-from)) + 2 * var(--ledge-overhang)
		);
		--ledge-height: calc(var(--ledge-width) * var(--ledge-aspect));
		--card-top: 7.7rem;
		/* the ropes come out of the beam's middle, behind it, and it turns about its underside */
		--rope-top: calc(var(--ledge-top) + var(--ledge-height, 6.5rem) * var(--ledge-beam));

		position: relative;
		box-sizing: border-box;
		width: 14.5rem;
		padding: 0 0 0.75rem;

		&.activate {
			--swing: 2.5deg;
		}
	}

	/* hanging from the ledge by its ropes, swinging on them when hovered */
	.swing {
		position: relative;
		padding-top: var(--card-top);
		transform-origin: 50%
			calc(var(--ledge-top) + var(--ledge-height, 6.5rem) * var(--ledge-underside));
		transition:
			transform 0.9s cubic-bezier(0.25, 2.4, 0.45, 1),
			opacity 200ms ease;
	}

	.stone:hover .swing {
		transform: rotate(var(--swing));
	}

	/* the ropes, as the bat's (BatSign): twisted brown with a light strand, a dark edge; they run behind
	   the card's top stones */
	.rope {
		position: absolute;
		z-index: 1;
		top: var(--rope-top);
		width: 0.3rem;
		height: calc(var(--card-top) + 1.7rem - var(--rope-top));
		border-radius: 0.1rem;
		background: repeating-linear-gradient(
			155deg,
			#8f6a44 0 0.13rem,
			#d1ab7c 0.13rem 0.2rem,
			#8f6a44 0.2rem 0.3rem
		);
		box-shadow:
			0 0 0 0.05rem #22160d,
			0.08rem 0.08rem 0 rgba(0, 0, 0, 0.35);

		&.left {
			left: 27%;
		}

		&.right {
			right: 27%;
		}
	}

	.card {
		position: relative;
		z-index: 2;
	}

	/* a bonus that can't be picked (the balance doesn't cover it) is faded, its stone with it; the
	   ledge stays */
	.unavailable .swing {
		opacity: 0.6;
	}

	/* as it shatters: the card alone */
	.picture {
		padding: 0;
		pointer-events: none;

		.swing {
			padding-top: 0;
		}
	}

	.face {
		flex: 1;
		display: flex;
		flex-direction: column;
		align-items: center;
		padding: 0.4rem 0.3rem 0.35rem;
		text-align: center;
	}

	.level-row .face {
		padding-bottom: 0.1rem;
	}

	/* room for three lines */
	.description {
		margin: 0.25rem 0 0;
		height: 2.8rem;
		font-size: 0.72rem;
		line-height: 1.3;
		text-wrap: balance;
		color: #c9c6e6;
	}

	.emblem {
		margin-top: 0.35rem;
	}

	.price {
		margin-top: 0.45rem;
	}

	.multiple {
		margin-top: 0.05rem;
		font-size: 0.66rem;
		font-weight: 700;
		letter-spacing: 0.14em;
		color: #8f90c4;
	}

	.levels {
		display: flex;
		align-items: center;
		gap: 0.35rem;
		margin-top: 0.45rem;
	}

	.level-arrow {
		display: flex;
		align-items: center;
		justify-content: center;
		width: 1.6rem;
		height: 1.6rem;
		padding: 0;
		border: 0.12rem solid #11152a;
		border-radius: 50%;
		background: #9698c3;
		color: #11152a;
		cursor: pointer;

		svg {
			width: 0.8rem;
			height: 0.8rem;
			fill: none;
			stroke: currentColor;
			stroke-width: 2.5;
			stroke-linecap: round;
			stroke-linejoin: round;
		}
	}

	.level-stop {
		width: 0.5rem;
		height: 0.5rem;
		padding: 0;
		border: 0;
		border-radius: 1rem;
		background: #8f90c4;
		opacity: 0.45;
		cursor: pointer;
		transition: width 160ms ease;

		&.current {
			width: 1.3rem;
			opacity: 1;
			background: #ffd34d;
		}
	}

	.fill {
		flex: 1 0 0.5rem;
	}

	/* the stone button, clear of the frame round the panel */
	.press {
		width: 82%;
		margin-bottom: 0.35rem;
	}

	/* what is switched on gets a small stone tag over its card, beside its emblem */
	.seal {
		position: absolute;
		z-index: 3;
		top: 8.1rem;
		right: 0.2rem;
		padding: 0.2rem 0.55rem 0.3rem;
		border: 0.14rem solid #11152a;
		border-radius: 0.45rem;
		background: linear-gradient(180deg, #d6d3ee 0 18%, #b0aed7 18% 60%, #9698c3 60% 100%);
		transform: rotate(12deg);
		box-shadow:
			inset 0 0.1rem 0 rgba(255, 255, 255, 0.5),
			0 0.18rem 0 #11152a,
			0 0.3rem 0.4rem rgba(0, 0, 0, 0.5);
	}
</style>
