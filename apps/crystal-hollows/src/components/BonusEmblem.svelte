<script lang="ts">
	import assets from '../game/assets';
	import {
		BONUS_MODE,
		SUPER_MODE,
		MYSTERY_MODE,
		BONUS_WILD_START,
		SUPER_WILD_START,
	} from '../game/betModes';
	import { bonusColour, CRYSTAL_FACES } from '../game/bonusLook';
	import RockText from './RockText.svelte';

	type Props = {
		mode: string;
		// its height, in rem
		size: number;
		// lit up, as it is bought (BonusShatter)
		flare?: boolean;
	};

	const props: Props = $props();
	const colour = $derived(bonusColour(props.mode));

	// What a bonus brings, in the game's own symbols: the BOOSTER a heap of FS rocks (more free spins),
	// the BONUS and SUPER BONUS the bat WILD with the multiplier its sticky bats start at, in the
	// bonus's colour, and the MYSTERY BONUS the bat in shadow with a question mark over it.
	const kind = $derived(
		props.mode === BONUS_MODE || props.mode === SUPER_MODE
			? 'wild'
			: props.mode === MYSTERY_MODE
				? 'mystery'
				: 'rocks',
	);
	const multiplier = $derived(props.mode === SUPER_MODE ? SUPER_WILD_START : BONUS_WILD_START);
</script>

<div
	class="emblem {kind}"
	class:flare={props.flare}
	style:--size="{props.size}rem"
	style:--glow={CRYSTAL_FACES[colour].glow}
>
	{#if kind === 'rocks'}
		<img class="rock back left" src={assets.symbolFreeSpins.src} alt="" />
		<img class="rock back right" src={assets.symbolFreeSpins.src} alt="" />
		<img class="rock" src={assets.symbolFreeSpins.src} alt="" />
	{:else}
		<img class="bat" src={assets.symbolWild.src} alt="" />
		{#if kind === 'wild'}
			<span class="multiplier">
				<RockText text="x{multiplier}" {colour} size={props.size * 0.34} />
			</span>
		{:else}
			<span class="question">
				<RockText text="?" colour="logo" size={props.size * 0.62} />
			</span>
		{/if}
	{/if}
</div>

<style lang="scss">
	.emblem {
		position: relative;
		width: calc(var(--size) * 1.5);
		height: var(--size);

		img {
			position: absolute;
			left: 50%;
			top: 50%;
			width: var(--size);
			height: var(--size);
			object-fit: contain;
			translate: -50% -50%;
			filter: drop-shadow(0 0.2rem 0.2rem rgba(0, 0, 0, 0.5));
		}
	}

	/* the FS rocks: one in front, two smaller ones behind it, leaning out */
	.emblem .rock {
		width: calc(var(--size) * 0.92);
		height: calc(var(--size) * 0.92);

		&.back {
			width: calc(var(--size) * 0.66);
			height: calc(var(--size) * 0.66);
			filter: brightness(0.72) drop-shadow(0 0.2rem 0.2rem rgba(0, 0, 0, 0.5));
		}

		&.left {
			left: 21%;
			top: 40%;
			rotate: -16deg;
		}

		&.right {
			left: 79%;
			top: 40%;
			rotate: 14deg;
		}
	}

	.multiplier {
		position: absolute;
		right: 6%;
		bottom: -4%;
	}

	/* the bat in shadow, a dark shape in its ring */
	.mystery .bat {
		filter: grayscale(1) brightness(0.32) contrast(1.3)
			drop-shadow(0 0.2rem 0.2rem rgba(0, 0, 0, 0.5));
	}

	.question {
		position: absolute;
		left: 50%;
		top: 50%;
		translate: -50% -52%;
	}

	/* bought: it swells and lights up in the bonus's colour, once */
	.flare {
		animation: flare 420ms ease-out both;
	}

	@keyframes flare {
		0% {
			transform: scale(1);
			filter: brightness(1);
		}
		35% {
			transform: scale(1.16);
			filter: brightness(1.7) drop-shadow(0 0 0.8rem var(--glow));
		}
		100% {
			transform: scale(1.08);
			filter: brightness(1.3) drop-shadow(0 0 0.5rem var(--glow));
		}
	}
</style>
