<script lang="ts">
	import assets from '../game/assets';
	import {
		EXTRA_BOOST_MODE,
		SUPER_BOOST_MODE,
		SNAP_SPIN_MODE,
		BONUS_MODE,
		SUPER_MODE,
		MYSTERY_MODE,
	} from '../game/betModes';
	import type { IceColor } from '../game/iceColors';
	import IceTextHtml from './IceTextHtml.svelte';

	type Props = {
		mode: string;
		// its height, in rem
		size: number;
	};

	const props: Props = $props();

	// What a bonus brings, in the game's own symbols (the buy bonus menu's cards, IceBonusCard; the user,
	// 2026-12-05: "use symbols to make them neat"): the FS badges fanned out, as many as start it (BONUS
	// 3, SUPER BONUS 4), the boosts the same with a gold tag of what they do (EXTRA BOOST: x5 as often;
	// SUPER BOOST: only 4 or more); SNAP SPIN the shatter symbol between two ice blocks with a blue and a
	// red multiplier; MYSTERY BONUS FS on reels 1 and 2 round a dark one with a question mark.
	type Emblem =
		| { kind: 'fs'; count: number; tag?: string }
		| { kind: 'snap' }
		| { kind: 'mystery' };
	const EMBLEMS: Record<string, Emblem> = {
		[EXTRA_BOOST_MODE]: { kind: 'fs', count: 3, tag: 'X5' },
		[SUPER_BOOST_MODE]: { kind: 'fs', count: 4, tag: '4+' },
		[SNAP_SPIN_MODE]: { kind: 'snap' },
		[BONUS_MODE]: { kind: 'fs', count: 3 },
		[SUPER_MODE]: { kind: 'fs', count: 4 },
		[MYSTERY_MODE]: { kind: 'mystery' },
	};
	const emblem = $derived(EMBLEMS[props.mode] ?? { kind: 'fs', count: 3 });

	// the fan: each badge `badge` of the height, `step` of a badge from the next, turned `turn` degrees
	// a step and `drop` of a badge lower a step out from the middle (squared), the middle one in front
	const FAN = { badge: 0.8, step: 0.64, turn: 10, drop: 0.07 };
	const fan = $derived.by(() => {
		if (emblem.kind !== 'fs') return [];
		const n = emblem.count;
		return Array.from({ length: n }, (_, i) => {
			const t = i - (n - 1) / 2;
			return { x: t * FAN.step, y: t * t * FAN.drop, turn: t * FAN.turn, z: 10 - Math.abs(t) * 2 };
		});
	});

	// the shatter symbol's ice blocks: either side, behind it, tilted, each with a multiplier on it
	const BLOCKS: { x: number; turn: number; text: string; color?: IceColor }[] = [
		{ x: -0.62, turn: -12, text: 'X3' },
		{ x: 0.62, turn: 12, text: 'X2', color: 'red' },
	];
</script>

<div class="emblem" style:--size="{props.size}rem" style:--badge="{props.size * FAN.badge}rem">
	{#if emblem.kind === 'fs'}
		{#each fan as at}
			<img
				class="symbol badge"
				src={assets.symbolFreeSpins.src}
				alt=""
				style:--x={at.x}
				style:--y={at.y}
				style:--turn="{at.turn}deg"
				style:z-index={at.z}
			/>
		{/each}
		{#if emblem.tag}
			<span class="tag"><IceTextHtml text={emblem.tag} size={props.size * 0.3} color="gold" /></span>
		{/if}
	{:else if emblem.kind === 'snap'}
		{#each BLOCKS as block}
			<span class="block" style:--x={block.x} style:--turn="{block.turn}deg">
				<img class="block-art" src={assets.iceBlock.src} alt="" />
				<span class="block-multiplier">
					<IceTextHtml text={block.text} size={props.size * 0.2} color={block.color} />
				</span>
			</span>
		{/each}
		<img class="symbol snowman" src={assets.symbolFrozenSnowman.src} alt="" />
	{:else}
		<img class="symbol badge" src={assets.symbolFreeSpins.src} alt="" style:--x={-0.6} style:--turn="-12deg" />
		<img class="symbol badge" src={assets.symbolFreeSpins.src} alt="" style:--x={0.6} style:--turn="12deg" />
		<img class="symbol badge hidden" src={assets.symbolFreeSpins.src} alt="" style:z-index={5} />
		<span class="question"><IceTextHtml text="?" size={props.size * 0.55} /></span>
	{/if}
</div>

<style lang="scss">
	.emblem {
		position: relative;
		width: calc(var(--size) * 2.4);
		height: var(--size);
		pointer-events: none;
	}

	.symbol {
		position: absolute;
		left: 50%;
		top: 50%;
		object-fit: contain;
		filter: drop-shadow(0 0.15rem 0.15rem rgba(0, 10, 40, 0.55));
	}

	/* an FS badge, placed by --x and --y (in badges) and turned --turn */
	.badge {
		width: var(--badge);
		height: var(--badge);
		translate: calc(-50% + var(--x, 0) * var(--badge)) calc(-50% + var(--y, 0) * var(--badge));
		rotate: var(--turn, 0deg);
	}

	/* the gold tag on a boost: low on the right, over the badges */
	.tag {
		position: absolute;
		z-index: 20;
		right: 4%;
		bottom: 2%;
		rotate: -8deg;
	}

	.snowman {
		z-index: 2;
		width: calc(var(--size) * 0.98);
		height: calc(var(--size) * 0.98);
		translate: -50% -50%;
	}

	.block {
		position: absolute;
		left: 50%;
		top: 56%;
		width: calc(var(--size) * 0.66);
		height: calc(var(--size) * 0.66);
		translate: calc(-50% + var(--x) * var(--size)) -50%;
		rotate: var(--turn);
	}

	.block-art {
		width: 100%;
		height: 100%;
		object-fit: contain;
		filter: drop-shadow(0 0.15rem 0.15rem rgba(0, 10, 40, 0.55));
	}

	.block-multiplier {
		position: absolute;
		left: 50%;
		top: 50%;
		translate: -50% -50%;
		display: flex;
	}

	/* the bonus no one knows yet: an FS badge's shape in dark navy, edged with ice light, a question mark
	   over it */
	.hidden {
		translate: -50% -50%;
		filter: brightness(0) invert(12%) sepia(100%) saturate(900%) hue-rotate(190deg)
			drop-shadow(0 0 0.12rem rgba(150, 220, 255, 0.9));
	}

	.question {
		position: absolute;
		z-index: 6;
		left: 50%;
		top: 50%;
		translate: -50% -50%;
		display: flex;
	}
</style>
