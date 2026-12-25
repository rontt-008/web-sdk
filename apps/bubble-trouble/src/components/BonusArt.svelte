<script lang="ts">
	import type { BetModeData } from 'state-shared';

	import assets from '../game/assets';
	import { BONUS_ART, type BonusPicture } from '../game/betModes';

	type Props = {
		betModeData: BetModeData;
	};

	const props: Props = $props();

	// The game's symbols on a mode's cover (Modals' bonusArt: in the bonus menu's card, above its name, and in its confirm's
	// picture): what each mode is about (BONUS_ART), with a shadow under them, set out apart enough that only their edges touch.
	const pictures = $derived<BonusPicture[]>(BONUS_ART[props.betModeData.mode] ?? ['symbolS']);

	// where they go, by how many (from the middle of a box WIDTH x HEIGHT): across, down, size, turn (degrees); the later ones
	// in front
	type Place = { x: number; y: number; size: number; turn: number };
	const [WIDTH, HEIGHT] = [8.75, 7];
	const PLACES: Record<number, Place[]> = {
		1: [{ x: 0, y: 0, size: 6.2, turn: 0 }],
		2: [
			{ x: -2.15, y: 0.2, size: 4.2, turn: -6 },
			{ x: 2.15, y: -0.2, size: 4.2, turn: 6 },
		],
		3: [
			{ x: 0, y: -1.7, size: 3.6, turn: 0 },
			{ x: -2, y: 1.65, size: 3.6, turn: -5 },
			{ x: 2, y: 1.65, size: 3.6, turn: 5 },
		],
	};
	const places = $derived(PLACES[pictures.length] ?? PLACES[1]);
	const unit = (value: number) => `calc(${value} * var(--unit))`;
</script>

<div class="box">
	<div class="art" style:--height={HEIGHT} style:width={unit(WIDTH)} style:height={unit(HEIGHT)}>
		{#each pictures as picture, index}
			{@const { x, y, size, turn } = places[index]}
			<div
				class="picture"
				class:mystery={picture === 'mystery'}
				style:left={unit(WIDTH / 2 + x - size / 2)}
				style:top={unit(HEIGHT / 2 + y - size / 2)}
				style:width={unit(size)}
				style:height={unit(size)}
				style:transform="rotate({turn}deg)"
			>
				<img src={assets[picture === 'mystery' ? 'symbolS' : picture].src} alt="" />
				{#if picture === 'mystery'}
					<span class="question" style:font-size={unit(size * 0.55)}>?</span>
				{/if}
			</div>
		{/each}
	</div>
</div>

<style lang="scss">
	/* all of what the menu has for it: they get smaller together where that is low (a phone on its side), clear of its edges */
	.box {
		flex: 1;
		align-self: stretch;
		min-height: 0;
		container-type: size;
		display: flex;
		align-items: center;
		justify-content: center;
	}

	.art {
		--unit: min(1rem, calc(90cqh / var(--height)));

		position: relative;
		flex: none;
		pointer-events: none;
	}

	.picture {
		position: absolute;
		display: flex;
		align-items: center;
		justify-content: center;
	}

	img {
		width: 100%;
		height: 100%;
		filter: drop-shadow(0 0.3rem 0.35rem rgba(0, 0, 0, 0.55));
	}

	/* the one still to come: a chest in the dark */
	.mystery img {
		filter: brightness(0) drop-shadow(0 0.3rem 0.35rem rgba(0, 0, 0, 0.55));
		opacity: 0.85;
	}

	.question {
		position: absolute;
		font-family: var(--ui-font-heading, inherit);
		line-height: 1;
		color: white;
		text-shadow: 0 0.12em 0 #000;
	}
</style>
