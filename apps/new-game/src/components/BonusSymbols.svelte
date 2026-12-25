<script lang="ts">
	import type { BetModeData } from 'state-shared';

	import {
		BOOST_MODE,
		BONUS_MODE,
		FEATURE_SPIN_MODE,
		MYSTERY_MODE,
		SUPER_BOOST_MODE,
		SUPER_MODE,
	} from '../game/betModes';

	type Props = {
		betModeData: BetModeData;
	};

	const props: Props = $props();

	// The game's symbols on a bonus's cover (Modals' bonusArt: over its cover in the buy bonus menu's card,
	// above its name, and in its confirm's picture), the user, 2026-12-19: "can u add some symbols from the
	// game the cards like the fs symbol". Their stills (static/assets/symbols, as on the board when still),
	// set out apart (PLACES), with a shadow under them: what each bonus is about. BOOST one FS, SUPER BOOST
	// two (one on every spin), FEATURE SPIN the WILD, BONUS the 3 FS that start it, SUPER BONUS the 4,
	// MYSTERY BONUS a third one in the dark with a ? over the 2 FS its spin lands.
	type Shown = 'fs' | 'wild' | 'mystery';
	// (each URL written out, as in assets.ts: with a template string in it Vite looks beside the code)
	const STILLS = {
		fs: new URL('../../assets/symbols/fs.webp', import.meta.url).href,
		wild: new URL('../../assets/symbols/wild.webp', import.meta.url).href,
	};
	const SHOWN: Record<string, Shown[]> = {
		[BOOST_MODE]: ['fs'],
		[SUPER_BOOST_MODE]: ['fs', 'fs'],
		[FEATURE_SPIN_MODE]: ['wild'],
		[BONUS_MODE]: ['fs', 'fs', 'fs'],
		[SUPER_MODE]: ['fs', 'fs', 'fs', 'fs'],
		[MYSTERY_MODE]: ['mystery', 'fs', 'fs'],
	};
	// where they go, by how many (rem from the middle of a box 8.75 x 7.2 rem, what a card's well has above a
	// two-line name): across, down, size, turn (degrees), in front of the others. Apart enough that only their
	// stone rims touch: overlapped further, one FS's letters ran into the next's ("F.FS.S")
	type Place = { x: number; y: number; size: number; turn: number; front?: boolean };
	const PLACES: Record<number, Place[]> = {
		1: [{ x: 0, y: 0, size: 6.2, turn: 0 }],
		2: [
			{ x: -2.1, y: 0.2, size: 4.5, turn: -8 },
			{ x: 2.1, y: -0.2, size: 4.5, turn: 8 },
		],
		// one on top behind, two in front below (a little high, clear of a two-line name)
		3: [
			{ x: 0, y: -1.75, size: 4.2, turn: 0 },
			{ x: -2.1, y: 0.95, size: 4.2, turn: -8, front: true },
			{ x: 2.1, y: 0.95, size: 4.2, turn: 8, front: true },
		],
		4: [
			{ x: -1.9, y: -1.95, size: 3.8, turn: -6 },
			{ x: 1.9, y: -1.95, size: 3.8, turn: 6 },
			{ x: -1.9, y: 1.3, size: 3.8, turn: 6, front: true },
			{ x: 1.9, y: 1.3, size: 3.8, turn: -6, front: true },
		],
	};

	const shown = $derived(SHOWN[props.betModeData.mode] ?? ['fs']);
	const places = $derived(PLACES[shown.length] ?? PLACES[1]);
</script>

<div class="box">
	{#each shown as kind, index}
		{@const place = places[index]}
		<div
			class="symbol"
			class:mystery={kind === 'mystery'}
			class:front={place.front}
			style:width="{place.size}rem"
			style:height="{place.size}rem"
			style:transform="translate(-50%, -50%) translate({place.x}rem, {place.y}rem) rotate({place.turn}deg)"
		>
			<img src={kind === 'wild' ? STILLS.wild : STILLS.fs} alt="" draggable="false" />
			{#if kind === 'mystery'}
				<span class="question" style:font-size="{place.size * 0.55}rem">?</span>
			{/if}
		</div>
	{/each}
</div>

<style lang="scss">
	.box {
		position: relative;
		flex: none;
		width: 8.75rem;
		height: 7.2rem;
	}

	.symbol {
		position: absolute;
		left: 50%;
		top: 50%;
		display: flex;
		align-items: center;
		justify-content: center;
		pointer-events: none;

		&.front {
			z-index: 1;
		}

		img {
			width: 100%;
			height: 100%;
			object-fit: contain;
			filter: drop-shadow(0 0.3rem 0.35rem rgba(0, 0, 0, 0.55));
		}

		/* the one still to come: the FS in the dark */
		&.mystery img {
			filter: brightness(0) drop-shadow(0 0.3rem 0.35rem rgba(0, 0, 0, 0.55));
			opacity: 0.85;
		}
	}

	.question {
		position: absolute;
		font-family: var(--ui-font-heading, inherit);
		line-height: 1;
		color: white;
		text-shadow: 0 0.12em 0 #000;
	}
</style>
