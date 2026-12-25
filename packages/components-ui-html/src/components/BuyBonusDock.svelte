<script lang="ts">
	import { stateBet, stateConfig } from 'state-shared';
	import { Button, OptionsToggle } from 'components-shared';
	import { getContextEventEmitter } from 'utils-event-emitter';
	import { numberToCurrencyString } from 'utils-shared/amount';

	import ButtonFace from './ButtonFace.svelte';
	import SignIcon from './SignIcon.svelte';
	import HeadingText from './HeadingText.svelte';
	import { i18nDerived } from '../i18n/i18nDerived';
	import type { EmitterEventModal } from '../types';

	type Props = {
		// the chunky panel (the theme's dock.layout 'wells'): the balance and the bet in recessed wells,
		// the bet with a slider over its levels, + over − on the right; the balance over the bet when
		// left out
		wells?: boolean;
	};

	const props: Props = $props();

	const { eventEmitter } = getContextEventEmitter<EmitterEventModal>();

	const BUTTON_SIZE = '2.4rem';

	const balanceText = $derived(numberToCurrencyString(stateBet.balanceAmount, { fixed: true }));
	const betText = $derived(numberToCurrencyString(stateBet.betAmount, { fixed: true }));

	// the wells' amounts get smaller when long, like $1,000,000.00, so they stay inside
	const fit = (text: string, size: number, fullSizeLength: number) =>
		`${size * Math.min(1, fullSizeLength / text.length)}em`;

	// the slider's stop: the bet's level, or for a bet between levels (a resumed round's) the one below
	const options = $derived(stateConfig.betAmountOptions);
	const level = $derived.by(() => {
		const exact = options.indexOf(stateBet.betAmount);
		if (exact !== -1) return exact;
		return Math.max(0, options.filter((option) => option < stateBet.betAmount).length - 1);
	});
	const share = $derived(options.length > 1 ? level / (options.length - 1) : 0);
	const slide = (event: Event & { currentTarget: HTMLInputElement }) => {
		const value = options[Number(event.currentTarget.value)];
		if (value !== undefined) stateBet.betAmount = value;
	};
	const slid = () => eventEmitter.broadcast({ type: 'soundPressGeneral' });

	const changeBet = (value: number) => {
		stateBet.betAmount = value;
		eventEmitter.broadcast({ type: 'soundPressGeneral' });
	};
</script>

<!-- the balance, and the bet the bonus prices are worked out from -->
{#if props.wells}
	<div class="wells">
		<div class="well balance-well">
			<span class="label">{i18nDerived.balance()}</span>
			<span class="big" style:font-size={fit(balanceText, 1.75, 6)}>{balanceText}</span>
		</div>

		<OptionsToggle value={stateBet.betAmount} {options} onchange={changeBet}>
			{#snippet children({ disabledDown, disabledUp, toggleDown, toggleUp })}
				<div class="well bet-well">
					<div class="bet-line">
						<span class="label">{i18nDerived.bet()}</span>
						<span class="big" style:font-size={fit(betText, 1.5, 9)}>{betText}</span>
					</div>
					<div class="slide">
						<input
							class="slider"
							type="range"
							min="0"
							max={Math.max(0, options.length - 1)}
							step="1"
							value={level}
							aria-label={i18nDerived.bet()}
							style:--share={share}
							oninput={slide}
							onchange={slid}
						/>
					</div>
				</div>

				<div class="steps">
					<button
						class="step up"
						data-test="up-button"
						aria-label="plus"
						disabled={disabledUp}
						onclick={toggleUp}
					>
						<span class="key">
							<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14" /></svg>
						</span>
					</button>
					<button
						class="step down"
						data-test="down-button"
						aria-label="minus"
						disabled={disabledDown}
						onclick={toggleDown}
					>
						<span class="key">
							<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14" /></svg>
						</span>
					</button>
				</div>
			{/snippet}
		</OptionsToggle>
	</div>
{:else}
	<div class="dock">
		<div class="balance">
			<span class="label">{i18nDerived.balance()}</span>
			<span class="balance-value">{balanceText}</span>
		</div>

		<OptionsToggle value={stateBet.betAmount} {options} onchange={changeBet}>
			{#snippet children({ disabledDown, disabledUp, toggleDown, toggleUp })}
				<div class="bet">
					<Button data-test="down-button" disabled={disabledDown} onclick={toggleDown}>
						<ButtonFace
							variant="control"
							round
							width={BUTTON_SIZE}
							height={BUTTON_SIZE}
							fontSize="1.4rem"
						>
							<SignIcon sign="minus" />
						</ButtonFace>
					</Button>

					<div class="amount">
						<span class="label">{i18nDerived.bet()}</span>
						<span class="value">
							<HeadingText>{betText}</HeadingText>
						</span>
					</div>

					<Button data-test="up-button" disabled={disabledUp} onclick={toggleUp}>
						<ButtonFace
							variant="control"
							round
							width={BUTTON_SIZE}
							height={BUTTON_SIZE}
							fontSize="1.4rem"
						>
							<SignIcon sign="plus" />
						</ButtonFace>
					</Button>
				</div>
			{/snippet}
		</OptionsToggle>
	</div>
{/if}

<style lang="scss">
	.dock {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 0.45rem;
		/* one panel round the balance and the bet, when the theme has one (dock.panel) */
		padding: var(--ui-dock-panel-padding, 0);
		background: var(--ui-dock-panel, none);
		border: var(--ui-dock-panel-border, none);
		border-radius: var(--ui-dock-radius, 1rem);
	}

	.label {
		font-size: 0.65rem;
		letter-spacing: 0.08em;
		color: var(--ui-dock-label, white);
		font-family: var(--ui-font-heading, inherit);
		font-weight: var(--ui-heading-weight, 800);
		text-transform: var(--ui-heading-transform, none);
	}

	.balance {
		display: flex;
		align-items: baseline;
		gap: 0.5rem;
	}

	.balance-value {
		font-family: var(--ui-font-heading, inherit);
		font-weight: var(--ui-heading-weight, 800);
		font-size: 0.95rem;
	}

	.bet {
		display: flex;
		align-items: center;
		gap: 1.5rem;
		padding: 0.5rem 0.6rem;
		background: var(--ui-dock-bg, rgba(0, 0, 0, 0.6));
		border: var(--ui-dock-border, none);
		border-radius: var(--ui-dock-radius, 1rem);
		box-shadow: var(--ui-dock-shadow, none);
	}

	.amount {
		display: flex;
		flex-direction: column;
		align-items: center;
		min-width: 6rem;
	}

	.value {
		font-size: 1.3rem;
		white-space: nowrap;
	}

	/* The chunky panel, as the user's Bet Panel design (2026-12-15): a slate slab with a hard dark drop
	   and a darker lip inside its bottom, the balance and the bet in recessed wells, the bet with a slider
	   (a dark groove, filled to a white knob), + over − as raised keys in dark slots. Colours from the
	   theme's dock (panel, background for the wells, label) and dock.wells; the fallbacks are the
	   design's. Sizes in em, 1em being the design's 16px; on a screen narrower than it, all of it shrinks. */
	.wells {
		font-size: min(1rem, calc((100vw - 2.5rem) / 29.5));

		--outline: var(--ui-dock-outline, #0a0c0f);
		--fill: var(--ui-dock-fill, #4ade80);

		box-sizing: border-box;
		width: 28.5em;
		display: flex;
		align-items: stretch;
		gap: 0.625em;
		padding: 0.75em;
		font-family: var(--ui-font-heading, inherit);
		font-weight: var(--ui-heading-weight, 400);
		background: var(--ui-dock-panel, #1b1f2a);
		border: 0.1875em solid var(--ui-dock-edge, #2c3242);
		border-radius: 1.125em;
		box-shadow:
			0 0.3125em 0 var(--ui-dock-lip, #05070a),
			inset 0 -0.25em 0 rgba(0, 0, 0, 0.3);

		.label {
			font-size: 0.75em;
			line-height: 1;
			letter-spacing: 0.08em;
			text-transform: uppercase;
		}
	}

	.well {
		box-sizing: border-box;
		display: flex;
		flex-direction: column;
		justify-content: center;
		gap: 0.5em;
		padding: 0.625em 0.875em;
		background: var(--ui-dock-bg, #12151c);
		border-radius: 0.75em;
		box-shadow: inset 0 0.1875em 0 rgba(0, 0, 0, 0.45);
	}

	.balance-well {
		flex: none;
		width: 8.125em;
	}

	.bet-well {
		flex: 1 1 auto;
		min-width: 0;
	}

	/* the amounts big and white, a hard black shadow under them */
	.big {
		line-height: 1;
		white-space: nowrap;
		color: var(--ui-text, white);
		text-shadow: 0 0.0714em 0 #000;
		font-variant-numeric: tabular-nums;
	}

	.bet-line {
		display: flex;
		align-items: baseline;
		justify-content: space-between;
		gap: 0.5em;
	}

	.slide {
		height: 1.75em;
		display: flex;
		align-items: center;
	}

	/* a dark groove, filled up to the white knob */
	.slider {
		--knob: 1em;
		/* (its em, and the keys' below: the browser's own size for a control's text up to the design's size,
		   as it has always been, growing with the dock beyond it: Modals' scaleWithScreen) */
		font-size: max(13.3333px, 0.8333em);

		-webkit-appearance: none;
		appearance: none;
		display: block;
		width: 100%;
		height: 0.75em;
		margin: 0;
		border-radius: 999px;
		background: linear-gradient(
			to right,
			var(--fill) 0,
			var(--fill) calc(var(--knob) / 2 + var(--share) * (100% - var(--knob))),
			var(--outline) calc(var(--knob) / 2 + var(--share) * (100% - var(--knob)))
		);
		box-shadow: inset 0 0.125em 0 rgba(0, 0, 0, 0.6);
		cursor: pointer;
		outline: none;

		&::-webkit-slider-thumb {
			-webkit-appearance: none;
			appearance: none;
			width: var(--knob);
			height: var(--knob);
			border-radius: 50%;
			background: white;
			box-shadow:
				0 0 0 0.1875em var(--outline),
				0 0.25em 0 rgba(0, 0, 0, 0.6);
		}

		&::-moz-range-thumb {
			width: var(--knob);
			height: var(--knob);
			border: none;
			border-radius: 50%;
			background: white;
			box-shadow:
				0 0 0 0.1875em var(--outline),
				0 0.25em 0 rgba(0, 0, 0, 0.6);
		}

		&:focus-visible::-webkit-slider-thumb {
			outline: 3px solid white;
			outline-offset: 2px;
		}
	}

	.steps {
		flex: none;
		display: flex;
		flex-direction: column;
		justify-content: center;
		gap: 0.375em;
	}

	/* a raised key in a dark slot; pressed, it sinks */
	.step {
		font-size: max(13.3333px, 0.8333em);
		box-sizing: border-box;
		display: flex;
		width: 3.5em;
		height: 2.75em;
		padding: 0.1875em;
		border: none;
		border-radius: 0.75em;
		background: var(--outline);
		box-shadow: 0 0.1875em 0 #000;
		cursor: pointer;
		transition:
			transform 80ms ease,
			box-shadow 80ms ease,
			filter 150ms ease;

		&:hover:enabled {
			filter: brightness(1.1);
		}

		&:active:enabled {
			transform: translateY(0.1875em);
			box-shadow: 0 0 0 #000;
		}

		&:disabled {
			opacity: 0.35;
			cursor: not-allowed;
		}

		&:focus-visible {
			outline: 3px solid white;
			outline-offset: 2px;
		}
	}

	.key {
		display: flex;
		align-items: center;
		justify-content: center;
		width: 100%;
		height: 100%;
		border-radius: 0.5625em;
		color: var(--ui-dock-down-icon, white);
		background: var(--ui-dock-down, #3a4154);
		box-shadow:
			inset 0 0.125em 0 rgba(255, 255, 255, 0.18),
			inset 0 -0.25em 0 rgba(0, 0, 0, 0.3);

		svg {
			width: 1.375em;
			height: 1.375em;
			fill: none;
			stroke: currentColor;
			stroke-width: 4;
			stroke-linecap: round;
		}
	}

	/* (Modals' scaleWithScreen) the smallest player, 400 x 225: the keys and the slider as small as the rest of
	   the dock, and the room is the cards'; a phone, which is touched, keeps them as they are */
	@media (max-height: 300px) {
		:global(html.ui-menus-scale) .step,
		:global(html.ui-menus-scale) .slider {
			font-size: 0.8333em;
		}
	}

	.up .key {
		color: var(--ui-dock-up-icon, #0a0c0f);
		background: var(--ui-dock-up, #4ade80);
		box-shadow:
			inset 0 0.125em 0 rgba(255, 255, 255, 0.45),
			inset 0 -0.25em 0 rgba(0, 0, 0, 0.25);
	}
</style>
