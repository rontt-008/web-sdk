<script lang="ts">
	import RockText from './RockText.svelte';
	import type { BonusColour } from '../game/bonusLook';

	type Props = {
		label: string;
		onclick: () => void;
		disabled?: boolean;
		// the label's colour, the bonus's own
		colour?: BonusColour;
		// a darker, plainer stone (CANCEL), so the one that buys stands out
		quiet?: boolean;
		// how wide its label may be, in rem (longer ones, NOT ENOUGH BALANCE, get smaller)
		labelWidth: number;
		'data-test'?: string;
	};

	const props: Props = $props();
</script>

<!-- a button as a slab of the frames' stone: a lit top face over its front, a seam or two, outlined in
the stones' navy, standing on a dark edge; the label in the rock lettering. It sinks as it is pressed -->
<button
	class="stone-button"
	class:quiet={props.quiet}
	disabled={props.disabled}
	data-test={props['data-test']}
	onclick={props.onclick}
>
	<RockText
		text={props.label}
		colour={props.quiet ? 'stone' : (props.colour ?? 'gold')}
		size={1.4}
		maxWidth={props.labelWidth}
		rock={0.7}
	/>
</button>

<style lang="scss">
	.stone-button {
		--lit: #d6d3ee;
		--face: #b0aed7;
		--side: #9698c3;

		box-sizing: border-box;
		width: 100%;
		min-height: 2.3rem;
		padding: 0.15rem 0.5rem 0.25rem;
		border: 0.14rem solid #11152a;
		border-radius: 0.55rem;
		background:
			/* a dark seam and a lit one, across the stone */
			linear-gradient(
				112deg,
				transparent 0 27%,
				rgba(17, 21, 42, 0.28) 27% 28.4%,
				transparent 28.4%
			),
			linear-gradient(
				68deg,
				transparent 0 74%,
				rgba(255, 255, 255, 0.32) 74% 75.2%,
				transparent 75.2%
			),
			/* the lit top face, the front, its lower half in shade */
				linear-gradient(180deg, var(--lit) 0 17%, var(--face) 17% 60%, var(--side) 60% 100%);
		box-shadow:
			inset 0 0.1rem 0 rgba(255, 255, 255, 0.5),
			0 0.2rem 0 #11152a,
			0 0.3rem 0.4rem rgba(0, 0, 0, 0.5);
		cursor: pointer;
		transition:
			transform 80ms ease,
			box-shadow 80ms ease,
			filter 120ms ease;

		&:hover:not(:disabled) {
			filter: brightness(1.1);
		}

		&:active:not(:disabled) {
			transform: translateY(0.14rem);
			box-shadow:
				inset 0 0.1rem 0 rgba(255, 255, 255, 0.5),
				0 0.06rem 0 #11152a,
				0 0.15rem 0.25rem rgba(0, 0, 0, 0.5);
		}

		&:disabled {
			filter: grayscale(0.8) brightness(0.8);
			cursor: not-allowed;
		}

		&:focus-visible {
			outline: 0.15rem solid #8fe4ff;
			outline-offset: 0.15rem;
		}
	}

	.quiet {
		--lit: #8d8fc4;
		--face: #6e70a8;
		--side: #5a5c94;
	}
</style>
