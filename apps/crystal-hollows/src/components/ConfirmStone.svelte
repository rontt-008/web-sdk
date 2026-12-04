<script lang="ts">
	import { stateBet, type BetModeData } from 'state-shared';
	import { i18nDerived } from 'components-ui-html';
	import { numberToCurrencyString } from 'utils-shared/amount';

	import FitScale from './FitScale.svelte';
	import StoneCard from './StoneCard.svelte';
	import Ledge, { LEDGE_ART } from './Ledge.svelte';
	import BonusEmblem from './BonusEmblem.svelte';
	import RockText from './RockText.svelte';
	import StoneButton from './StoneButton.svelte';
	import { bonusColour } from '../game/bonusLook';

	type Props = {
		betModeData: BetModeData;
		onconfirm: () => void;
		oncancel: () => void;
	};

	const props: Props = $props();
	const colour = $derived(bonusColour(props.betModeData.mode));

	const priceText = $derived(
		numberToCurrencyString(stateBet.betAmount * props.betModeData.costMultiplier, { fixed: true }),
	);

	// the panel's width inside the frame (StoneCard), for fitting the name and the price
	const WIDTH_REM = 25;
	const PANEL_REM = WIDTH_REM * 0.78;
	const BUTTON_REM = 8.2;

	// The ledge (the user's, Ledge) over the card, LEDGE_REM wide, its top at LEDGE_TOP_REM; the ropes
	// from its beam's middle (behind it) to ROPE_INTO_CARD_REM into the card (behind its top stones), the
	// card ROPE_SHOWN_REM below the beam's underside.
	const LEDGE_REM = 40;
	const LEDGE_TOP_REM = 0.2;
	const ROPE_SHOWN_REM = 1.3;
	const ROPE_INTO_CARD_REM = 2;
	const ledgeHeight = LEDGE_REM * LEDGE_ART.aspect;
	const ropeTop = LEDGE_TOP_REM + ledgeHeight * ((LEDGE_ART.beamTop + LEDGE_ART.underside) / 2);
	const cardTop = LEDGE_TOP_REM + ledgeHeight + ROPE_SHOWN_REM;
</script>

<!--
	The buy bonus confirm dialog as the bonus's stone card, bigger, hanging from the user's ledge: its name, its emblem, what it does, its price, and CANCEL (a plain dark stone, so nobody buys
	by accident) beside CONFIRM. On a small window it is scaled down to fit (FitScale). As RuneFall's
	ConfirmTablet.
-->
<div class="confirm-stone">
	<FitScale>
		<div
			class="hang"
			style:--ledge-top="{LEDGE_TOP_REM}rem"
			style:--ledge-width="{LEDGE_REM}rem"
			style:--rope-top="{ropeTop}rem"
			style:--card-top="{cardTop}rem"
			style:--rope-length="{cardTop + ROPE_INTO_CARD_REM - ropeTop}rem"
		>
			<Ledge across />
			<span class="rope left" aria-hidden="true"></span>
			<span class="rope right" aria-hidden="true"></span>

			<div class="card">
				<StoneCard width="{WIDTH_REM}rem" natural>
					<div class="face">
						<RockText
							text={props.betModeData.text.title}
							{colour}
							size={2.6}
							maxWidth={PANEL_REM - 1}
						/>
						<div class="emblem">
							<BonusEmblem mode={props.betModeData.mode} size={7.4} />
						</div>
						<p class="dialog">{props.betModeData.text.dialog}</p>
						<span class="fill"></span>
						<div class="price">
							<RockText text={priceText} size={2.8} maxWidth={PANEL_REM - 1.5} rock={0.85} />
							<span class="multiple">{props.betModeData.costMultiplier}x {i18nDerived.bet()}</span>
						</div>
						<div class="buttons">
							<div>
								<StoneButton
									data-test="cancel-button"
									label={i18nDerived.cancel()}
									onclick={props.oncancel}
									labelWidth={BUTTON_REM - 1.2}
									quiet
								/>
							</div>
							<div>
								<StoneButton
									data-test="confirm-button"
									label={i18nDerived.confirm()}
									onclick={props.onconfirm}
									{colour}
									labelWidth={BUTTON_REM - 1.2}
								/>
							</div>
						</div>
					</div>
				</StoneCard>
			</div>
		</div>
	</FitScale>
</div>

<style lang="scss">
	.confirm-stone {
		position: relative;
		z-index: 100;
	}

	.hang {
		position: relative;
		padding-top: var(--card-top);
	}

	.rope {
		position: absolute;
		z-index: 1;
		top: var(--rope-top);
		width: 0.34rem;
		height: var(--rope-length);
		border-radius: 0.12rem;
		background: repeating-linear-gradient(
			155deg,
			#8f6a44 0 0.15rem,
			#d1ab7c 0.15rem 0.23rem,
			#8f6a44 0.23rem 0.34rem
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

	.face {
		flex: 1;
		display: flex;
		flex-direction: column;
		align-items: center;
		padding: 0.6rem 0.6rem 0.5rem;
		text-align: center;
	}

	.emblem {
		margin-top: 1rem;
	}

	.dialog {
		margin: 1.2rem 0.4rem 0;
		font-size: 1.2rem;
		line-height: 1.4;
		text-wrap: balance;
		/* (a dialog may be split into lines: the mystery bonus's chances) */
		white-space: pre-line;
		color: #d6d3ee;
	}

	.fill {
		flex: 1 0 0.4rem;
	}

	.price {
		display: flex;
		flex-direction: column;
		align-items: center;
	}

	.multiple {
		margin-top: 0.05rem;
		font-size: 0.72rem;
		font-weight: 700;
		letter-spacing: 0.14em;
		color: #8f90c4;
	}

	/* the two stones side by side in the middle, clear of the price above and the frame below */
	.buttons {
		display: flex;
		justify-content: center;
		gap: 1rem;
		margin: 1.1rem 0 0.8rem;

		> * {
			width: 8.2rem;
		}
	}
</style>
