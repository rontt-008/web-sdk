<script lang="ts">
	import { onMount } from 'svelte';
	import type { BetModeData } from 'state-shared';

	import BonusStone from './BonusStone.svelte';
	import FitScale from './FitScale.svelte';
	import { STONE_CARD_ART } from './StoneCard.svelte';
	import { getContext } from '../game/context';
	import { bonusColour, CRYSTAL_FACES, STONE } from '../game/bonusLook';

	type Props = {
		// the bonus just bought
		betModeData: BetModeData;
		// called when the bonus should start, as the pieces fall away
		onstart: () => void;
	};

	const props: Props = $props();
	const context = getContext();
	const glow = $derived(CRYSTAL_FACES[bonusColour(props.betModeData.mode)].glow);

	// A bonus once bought: its stone card comes up in the middle of the screen, its emblem lights up and
	// cracks run across the card from its middle out, the bonus's light shining through them as it
	// shudders; then it bursts (the game's rock burst, the WILD's sound) into pieces along the cracks
	// that fly out and fall, with chips of stone and crystal and puffs of dust, and the bonus starts. As
	// RuneFall's slate is blown away (BonusGust) and Lazy Evening's towel ripped (BonusRip).
	const POP_MS = 260;
	const CRACK_MS = 460;
	const BURST_MS = 1000;
	// the bonus starts this far into the burst, once the pieces, chips and dust have faded (it takes all
	// this away when it starts)
	const START_AT = 0.92;

	// Where it breaks, in % of the card: a grid of COLUMNS x ROWS pieces, its inner corners moved about
	// a little, each crack between two corners a zigzag (two points pushed off the line, either way).
	// The card's own edges stay straight.
	type Point = [number, number];
	const COLUMNS = 3;
	const ROWS = 4;
	const jitter = (amount: number) => (Math.random() * 2 - 1) * amount;
	const CORNERS: Point[][] = Array.from({ length: ROWS + 1 }, (_, row) =>
		Array.from({ length: COLUMNS + 1 }, (_, column) => {
			const x = (column / COLUMNS) * 100;
			const y = (row / ROWS) * 100;
			return [
				column > 0 && column < COLUMNS ? x + jitter(8) : x,
				row > 0 && row < ROWS ? y + jitter(5) : y,
			];
		}),
	);
	const zigzag = (a: Point, b: Point, straight: boolean): Point[] => {
		if (straight) return [];
		const dx = b[0] - a[0];
		const dy = b[1] - a[1];
		const length = Math.hypot(dx, dy) || 1;
		return [1 / 3, 2 / 3].map((along, index) => {
			const push =
				(index === 0 ? 1 : -1) * (Math.random() < 0.5 ? 1 : -1) * (1.5 + Math.random() * 3);
			return [a[0] + dx * along - (dy / length) * push, a[1] + dy * along + (dx / length) * push];
		});
	};
	// the cracks across (between corners side by side) and down (one above the other)
	const ACROSS = CORNERS.map((corners, row) =>
		corners
			.slice(0, -1)
			.map((corner, column) => zigzag(corner, corners[column + 1], row === 0 || row === ROWS)),
	);
	const DOWN = CORNERS.slice(0, -1).map((corners, row) =>
		corners.map((corner, column) =>
			zigzag(corner, CORNERS[row + 1][column], column === 0 || column === COLUMNS),
		),
	);

	const polygon = (points: Point[]) =>
		`polygon(${points.map(([x, y]) => `${x.toFixed(2)}% ${y.toFixed(2)}%`).join(', ')})`;

	// each piece: its outline, its middle (it turns about it), and where it flies (in % of the card): out
	// from the card's middle, up a little, then falling, turning
	const PIECES = Array.from({ length: ROWS * COLUMNS }, (_, index) => {
		const row = Math.floor(index / COLUMNS);
		const column = index % COLUMNS;
		const topLeft = CORNERS[row][column];
		const topRight = CORNERS[row][column + 1];
		const bottomRight = CORNERS[row + 1][column + 1];
		const bottomLeft = CORNERS[row + 1][column];
		const outline: Point[] = [
			topLeft,
			...ACROSS[row][column],
			topRight,
			...DOWN[row][column + 1],
			bottomRight,
			...[...ACROSS[row + 1][column]].reverse(),
			bottomLeft,
			...[...DOWN[row][column]].reverse(),
		];
		const middle: Point = [
			(topLeft[0] + topRight[0] + bottomRight[0] + bottomLeft[0]) / 4,
			(topLeft[1] + topRight[1] + bottomRight[1] + bottomLeft[1]) / 4,
		];
		const out = [middle[0] - 50, middle[1] - 50];
		const side = out[0] === 0 ? (Math.random() < 0.5 ? -1 : 1) : Math.sign(out[0]);
		return {
			clip: polygon(outline),
			origin: `${middle[0].toFixed(1)}% ${middle[1].toFixed(1)}%`,
			x: out[0] * (1.7 + Math.random() * 0.8) + side * 8,
			up: out[1] * 0.6 - 10 - Math.random() * 10,
			fall: 75 + Math.random() * 45,
			rotate: side * (35 + Math.random() * 70),
		};
	});

	// the cracks to draw, each from its end nearer the middle out, sooner the nearer the middle it starts
	const ART = { width: 620, height: 894 };
	const CRACKS = [
		...CORNERS.slice(1, -1).flatMap((corners, index) =>
			corners
				.slice(0, -1)
				.map((corner, column) => [corner, ...ACROSS[index + 1][column], corners[column + 1]]),
		),
		...CORNERS.slice(0, -1).flatMap((corners, row) =>
			corners
				.slice(1, -1)
				.map((corner, index) => [corner, ...DOWN[row][index + 1], CORNERS[row + 1][index + 1]]),
		),
	].map((points) => {
		const away = ([x, y]: Point) => Math.hypot(x - 50, (y - 50) * 1.44);
		const outward =
			away(points[0]) <= away(points[points.length - 1]) ? points : [...points].reverse();
		return {
			d: `M${outward.map(([x, y]) => `${((x / 100) * ART.width).toFixed(1)} ${((y / 100) * ART.height).toFixed(1)}`).join(' L')}`,
			delay: Math.min(1, away(outward[0]) / 55),
		};
	});

	// chips of stone (and of crystal, in the bonus's colour) thrown out of the cracks, and puffs of dust
	const CRACK_POINTS: Point[] = [
		...ACROSS.slice(1, -1).flat(2),
		...DOWN.flatMap((row) => row.slice(1, -1)).flat(),
	];
	const STONE_CHIPS = [STONE.lit, STONE.face, STONE.side, STONE.shade, STONE.deep];
	const CHIPS = Array.from({ length: 36 }, (_, index) => {
		const [left, top] = CRACK_POINTS[index % CRACK_POINTS.length];
		const angle = Math.atan2(top - 50, left - 50) + jitter(0.9);
		const distance = 9 + Math.random() * 14;
		const corners = 5 + Math.floor(Math.random() * 2);
		return {
			left,
			top,
			size: 0.5 + Math.random() * 0.9,
			crystal: index % 3 === 0,
			colour: STONE_CHIPS[index % STONE_CHIPS.length],
			clip: polygon(
				Array.from({ length: corners }, (_, corner) => {
					const turn = (corner / corners) * Math.PI * 2 + jitter(0.4);
					const reach = 32 + Math.random() * 18;
					return [50 + Math.cos(turn) * reach, 50 + Math.sin(turn) * reach] as Point;
				}),
			),
			x: Math.cos(angle) * distance,
			up: Math.sin(angle) * distance * 0.6 - 3 - Math.random() * 4,
			fall: 12 + Math.random() * 10,
			rotate: jitter(700),
			delay: Math.random() * 0.12,
		};
	});
	const DUST = Array.from({ length: 7 }, () => ({
		left: 20 + Math.random() * 60,
		top: 20 + Math.random() * 60,
		size: 5 + Math.random() * 5,
		x: jitter(4),
		y: 1 + Math.random() * 4,
		delay: Math.random() * 0.15,
	}));

	let flare = $state(false);
	let backdrop: HTMLDivElement;
	let card: HTMLDivElement;
	let shaker: HTMLDivElement;
	let whole: HTMLDivElement;
	let flash: HTMLDivElement;
	// (bound element by element: $state, or Svelte warns that it binds to a non-reactive property)
	const cracks: SVGPathElement[] = $state([]);
	const pieces: HTMLDivElement[] = $state([]);
	const chips: HTMLDivElement[] = $state([]);
	const dusts: HTMLDivElement[] = $state([]);

	const crack = () => {
		flare = true;
		cracks.forEach((path, index) =>
			path.animate([{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }], {
				duration: CRACK_MS * 0.55,
				delay: CRACK_MS * 0.4 * CRACKS[Math.floor(index / 2)].delay,
				easing: 'ease-out',
				fill: 'both',
			}),
		);
		// it shudders, harder as it gives
		shaker.animate(
			[
				{ transform: 'none' },
				{ transform: 'translate(-0.1rem, 0.05rem) rotate(-0.4deg)' },
				{ transform: 'translate(0.12rem, -0.05rem) rotate(0.5deg)' },
				{ transform: 'translate(-0.2rem, 0.08rem) rotate(-0.8deg)' },
				{ transform: 'translate(0.25rem, -0.1rem) rotate(0.9deg)' },
				{ transform: 'translate(-0.3rem, 0.1rem) rotate(-1.1deg)' },
				{ transform: 'translate(0.3rem, 0) rotate(1deg) scale(1.02)' },
			],
			{ duration: CRACK_MS, fill: 'forwards' },
		);
	};

	const burst = () => {
		context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_wild_explode' });
		whole.style.visibility = 'hidden';
		flash.animate(
			[
				{ transform: 'translate(-50%, -50%) scale(0.4)', opacity: 0.95 },
				{ transform: 'translate(-50%, -50%) scale(1.7)', opacity: 0 },
			],
			{ duration: BURST_MS * 0.45, easing: 'ease-out', fill: 'forwards' },
		);
		PIECES.forEach((piece, index) => {
			const element = pieces[index];
			element.style.visibility = 'visible';
			element.animate(
				[
					{ transform: 'none', easing: 'cubic-bezier(0.15, 0.6, 0.35, 1)' },
					{
						transform: `translate(${piece.x * 0.45}%, ${piece.up}%) rotate(${piece.rotate * 0.3}deg)`,
						offset: 0.28,
						easing: 'cubic-bezier(0.55, 0, 0.9, 0.55)',
					},
					{
						transform: `translate(${piece.x}%, ${piece.up + piece.fall}%) rotate(${piece.rotate}deg)`,
					},
				],
				{ duration: BURST_MS, fill: 'forwards' },
			);
			element.animate(
				[{ opacity: 1 }, { opacity: 1, offset: 0.5 }, { opacity: 0, offset: 0.88 }, { opacity: 0 }],
				{
					duration: BURST_MS,
					fill: 'forwards',
				},
			);
		});
		CHIPS.forEach((chip, index) =>
			chips[index].animate(
				[
					{ transform: 'translate(-50%, -50%) rotate(0deg) scale(0.4)', opacity: 0 },
					{ opacity: 1, offset: 0.08 },
					{
						transform: `translate(calc(-50% + ${chip.x * 0.5}rem), calc(-50% + ${chip.up}rem)) rotate(${chip.rotate * 0.35}deg) scale(1)`,
						offset: 0.3,
					},
					{ opacity: 1, offset: 0.5 },
					{ opacity: 0, offset: 0.88 },
					{
						transform: `translate(calc(-50% + ${chip.x}rem), calc(-50% + ${chip.up + chip.fall}rem)) rotate(${chip.rotate}deg) scale(0.9)`,
						opacity: 0,
					},
				],
				{
					duration: BURST_MS * (1 - chip.delay),
					delay: BURST_MS * chip.delay,
					easing: 'cubic-bezier(0.3, 0.3, 0.7, 1)',
					fill: 'both',
				},
			),
		);
		DUST.forEach((dust, index) =>
			dusts[index].animate(
				[
					{ transform: 'translate(-50%, -50%) scale(0.3)', opacity: 0 },
					{ opacity: 0.75, offset: 0.2 },
					{
						transform: `translate(calc(-50% + ${dust.x}rem), calc(-50% + ${dust.y}rem)) scale(1.5)`,
						opacity: 0,
					},
				],
				{
					duration: BURST_MS * (0.88 - dust.delay),
					delay: BURST_MS * dust.delay,
					easing: 'ease-out',
					fill: 'both',
				},
			),
		);
		backdrop.animate([{ opacity: 1 }, { opacity: 0 }], {
			duration: BURST_MS * (START_AT - 0.2),
			delay: BURST_MS * 0.2,
			easing: 'ease-in',
			fill: 'forwards',
		});
	};

	onMount(() => {
		if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
			props.onstart();
			return;
		}

		backdrop.animate([{ opacity: 0 }, { opacity: 1 }], { duration: POP_MS, fill: 'backwards' });
		card.animate(
			[
				{ transform: 'scale(0.6)', opacity: 0 },
				{ transform: 'scale(1.05)', opacity: 1, offset: 0.7 },
				{ transform: 'scale(1)', opacity: 1 },
			],
			{ duration: POP_MS, easing: 'ease-out', fill: 'backwards' },
		);
		const cracking = setTimeout(crack, POP_MS);
		const bursting = setTimeout(burst, POP_MS + CRACK_MS);
		const starting = setTimeout(props.onstart, POP_MS + CRACK_MS + BURST_MS * START_AT);
		return () => {
			clearTimeout(cracking);
			clearTimeout(bursting);
			clearTimeout(starting);
		};
	});
</script>

{#snippet crackLines(drawn: boolean)}
	<svg
		class="cracks"
		class:drawn
		viewBox="0 0 {ART.width} {ART.height}"
		preserveAspectRatio="none"
		style="mask-image: url({STONE_CARD_ART})"
	>
		{#each CRACKS as line, index}
			{#if drawn}
				<path class="dark" d={line.d} />
				<path class="light" d={line.d} />
			{:else}
				<path class="dark" d={line.d} pathLength="1" bind:this={cracks[index * 2]} />
				<path class="light" d={line.d} pathLength="1" bind:this={cracks[index * 2 + 1]} />
			{/if}
		{/each}
	</svg>
{/snippet}

<div class="shatter" aria-hidden="true" style:--glow={glow}>
	<div class="backdrop" bind:this={backdrop}></div>

	<div class="card" bind:this={card}>
		<FitScale>
			<div class="shaker" bind:this={shaker}>
				<div class="whole" bind:this={whole}>
					<BonusStone levels={[props.betModeData]} levelRow={false} picture {flare} />
					{@render crackLines(false)}
				</div>

				{#each PIECES as piece, index}
					<div
						class="piece"
						style:clip-path={piece.clip}
						style:transform-origin={piece.origin}
						bind:this={pieces[index]}
					>
						<BonusStone levels={[props.betModeData]} levelRow={false} picture {flare} />
						{@render crackLines(true)}
					</div>
				{/each}

				<div class="flash" bind:this={flash}></div>

				{#each DUST as dust, index}
					<div
						class="dust"
						style:left="{dust.left}%"
						style:top="{dust.top}%"
						style:width="{dust.size}rem"
						style:height="{dust.size}rem"
						bind:this={dusts[index]}
					></div>
				{/each}

				{#each CHIPS as chip, index}
					<div
						class="chip"
						class:crystal={chip.crystal}
						style:left="{chip.left}%"
						style:top="{chip.top}%"
						style:width="{chip.size}rem"
						style:height="{chip.size}rem"
						style:clip-path={chip.clip}
						style:--colour={chip.colour}
						bind:this={chips[index]}
					></div>
				{/each}
			</div>
		</FitScale>
	</div>
</div>

<style lang="scss">
	.shatter {
		position: absolute;
		inset: 0;
		display: flex;
		align-items: center;
		justify-content: center;
		overflow: hidden;
	}

	.backdrop {
		position: absolute;
		inset: 0;
		background: rgba(0, 0, 0, 0.5);
	}

	.card,
	.shaker,
	.whole {
		position: relative;
	}

	/* the cracks over the card, only where the card's stones and panel are (masked to its picture) */
	.cracks {
		position: absolute;
		/* over the card (BonusStone draws it at z-index 2) */
		z-index: 3;
		inset: 0;
		width: 100%;
		height: 100%;
		pointer-events: none;
		mask-size: 100% 100%;
		filter: drop-shadow(0 0 0.25rem var(--glow));

		path {
			fill: none;
			stroke-linecap: round;
			stroke-linejoin: round;
		}

		/* a dark crack with the bonus's light in it; drawn on from its inner end (the dash) */
		.dark,
		.light {
			stroke-dasharray: 1 1;
			stroke-dashoffset: 1;
		}

		.dark {
			stroke: #110927;
			stroke-width: 11;
		}

		.light {
			stroke: var(--glow);
			stroke-width: 4;
		}

		/* on the pieces: whole, at once */
		&.drawn path {
			stroke-dasharray: none;
			stroke-dashoffset: 0;
		}
	}

	/* the pieces are there from the start, so their pictures are ready, but shown only as it bursts */
	.piece {
		position: absolute;
		inset: 0;
		visibility: hidden;
	}

	.flash {
		position: absolute;
		left: 50%;
		top: 50%;
		width: 22rem;
		height: 22rem;
		border-radius: 50%;
		background: radial-gradient(circle, var(--glow) 0%, transparent 62%);
		mix-blend-mode: screen;
		opacity: 0;
		pointer-events: none;
	}

	.dust {
		position: absolute;
		border-radius: 50%;
		background: radial-gradient(
			circle,
			rgba(201, 198, 230, 0.6) 0%,
			rgba(150, 152, 195, 0.3) 40%,
			transparent 68%
		);
		opacity: 0;
		pointer-events: none;
	}

	/* a chip of the frames' stone, lit along its top; or of crystal, in the bonus's colour */
	.chip {
		position: absolute;
		opacity: 0;
		background:
			linear-gradient(160deg, rgba(255, 255, 255, 0.35) 0 30%, transparent 30%), var(--colour);

		&.crystal {
			background:
				linear-gradient(120deg, #ffffff 0 22%, var(--glow) 22% 64%, rgba(0, 0, 0, 0.25) 64%),
				var(--glow);
		}
	}
</style>
