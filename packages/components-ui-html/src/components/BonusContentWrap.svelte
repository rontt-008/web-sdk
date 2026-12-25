<script lang="ts">
	import { tick, type Snippet } from 'svelte';

	type Props = {
		cardCount: number;
		// the cards in one row that slides sideways (arrows, the wheel, dragging, swiping) instead of
		// rows scaled to fit; as tall as fits
		slider?: boolean;
		// always this many cards a row (e.g. 3 for 3 over 3), instead of the count that fits them biggest
		columns?: number;
		// at most this many cards a row (e.g. 3: six cards are 3 over 3 on every wide screen, not all in one
		// row), and fewer only where that makes them clearly bigger (CLEARLY_BIGGER): 2 a row on a phone held
		// upright, not one thin column for cards a few px bigger
		maxColumns?: number;
		heading: Snippet;
		dock: Snippet;
		bonusCardsActivate: Snippet;
		bonusCardsBuy: Snippet;
	};

	const props: Props = $props();

	let content = $state<HTMLDivElement>();
	let cards = $state<HTMLDivElement>();
	// the space between the heading and the dock
	let areaWidth = $state(0);
	let areaHeight = $state(0);

	// sizes as laid out, before the scale; offsetWidth would round them to whole pixels, and a row
	// planned that way can come out too narrow for its last card
	const sizeOf = (element: Element) => {
		const style = getComputedStyle(element);
		return { width: parseFloat(style.width) || 0, height: parseFloat(style.height) || 0 };
	};

	let sizes = $state({ card: { width: 0, height: 0 }, gap: 0, padding: 0 });
	// how much bigger than their own size a slider's cards may grow on a big screen
	const SLIDER_GROW = 1.5;
	// with maxColumns: how many times bigger fewer cards a row must make them
	const CLEARLY_BIGGER = 1.25;

	const measure = () => {
		if (!cards) return;
		const cardSizes = [...cards.children].map(sizeOf);
		const style = getComputedStyle(cards);
		sizes = {
			card: {
				width: Math.max(0, ...cardSizes.map((size) => size.width)),
				height: Math.max(0, ...cardSizes.map((size) => size.height)),
			},
			gap: parseFloat(style.columnGap) || 0,
			padding: parseFloat(style.paddingLeft) || 0,
		};
	};

	$effect(() => {
		if (!content || !cards) return;
		const observer = new ResizeObserver(measure);
		observer.observe(content);
		for (const card of cards.children) observer.observe(card);
		return () => observer.disconnect();
	});

	// The number of columns that lets the cards be biggest in the space, preferring more columns
	// (fewer rows) when it makes no difference (or the columns asked for), and the scale that fits
	// them. A slider: one row, as tall as fits (its width slides).
	const layout = $derived.by(() => {
		const count = Math.max(1, props.cardCount);
		const { card, gap, padding } = sizes;

		if (props.slider) {
			const width = count * card.width + (count - 1) * gap + 2 * padding;
			const height = card.height + 2 * padding;
			// no taller than fits; bigger than its own size only while the whole row still fits its
			// window (then nothing slides), and at most SLIDER_GROW times
			const grow = Math.min(SLIDER_GROW, Math.max(1, windowWidth / width || 1));
			return { columns: count, scale: Math.min(grow, areaHeight / height || 1), width, height };
		}

		let best = { columns: count, scale: 0, width: 0, height: 0 };
		const most = Math.min(count, Math.max(1, props.columns ?? props.maxColumns ?? count));
		const fewest = props.columns ? most : 1;
		for (let columns = most; columns >= fewest; columns--) {
			const rows = Math.ceil(count / columns);
			const width = columns * card.width + (columns - 1) * gap + 2 * padding;
			const height = rows * card.height + (rows - 1) * gap + 2 * padding;
			const scale = Math.min(1, areaWidth / width, areaHeight / height);
			const enough = best.scale * (props.maxColumns ? CLEARLY_BIGGER : 1) + 0.001;
			if (scale > enough) best = { columns, scale, width, height };
		}
		return best;
	});

	// Each card learns where it sits along its row, so a game's card can draw something that runs
	// along the whole row, like a line it hangs from: --row-from and --row-to (0 at the row's left end,
	// 1 at its right end, with half the gap on each side of every card) and --row-span (its width
	// with the gap), and data-row-end="first", "last" or "both" at the ends of the row.
	const markRows = () => {
		if (!cards) return;
		const gap = sizes.gap;
		const rows = new Map<number, HTMLElement[]>();
		for (const card of cards.children as HTMLCollectionOf<HTMLElement>) {
			rows.set(card.offsetTop, [...(rows.get(card.offsetTop) ?? []), card]);
		}
		for (const row of rows.values()) {
			const left = Math.min(...row.map((card) => card.offsetLeft)) - gap / 2;
			const right = Math.max(...row.map((card) => card.offsetLeft + card.offsetWidth)) + gap / 2;
			row.forEach((card, index) => {
				const from = card.offsetLeft - gap / 2 - left;
				const span = card.offsetWidth + gap;
				card.style.setProperty('--row-from', String(from / (right - left)));
				card.style.setProperty('--row-to', String((from + span) / (right - left)));
				card.style.setProperty('--row-span', `${span}px`);
				const first = index === 0;
				const last = index === row.length - 1;
				card.dataset.rowEnd = first && last ? 'both' : first ? 'first' : last ? 'last' : '';
			});
		}
	};

	$effect(() => {
		// again whenever the rows change
		void [layout.columns, layout.width, sizes.gap, sizes.card.width];
		tick().then(markRows);
	});

	// The slider: the window the row slides in, whether there is more of it to either side (its arrow
	// shows and that edge fades), and a step of one card (as scaled).
	let slideWindow = $state<HTMLDivElement>();
	let windowWidth = $state(0);
	let more = $state({ left: false, right: false });
	const step = $derived((sizes.card.width + sizes.gap) * layout.scale);
	const updateMore = () => {
		if (!slideWindow) return;
		const { scrollLeft, scrollWidth, clientWidth } = slideWindow;
		more = { left: scrollLeft > 1, right: scrollLeft + clientWidth < scrollWidth - 1 };
	};
	$effect(() => {
		void [layout.width, layout.scale, windowWidth];
		tick().then(updateMore);
	});
	// an arrow moves it as many cards as show, less one (at least one)
	const slide = (direction: number) => {
		if (!slideWindow || !step) return;
		const cards = Math.max(1, Math.floor(slideWindow.clientWidth / step) - 1);
		slideWindow.scrollBy({ left: direction * cards * step, behavior: 'smooth' });
	};
	// the wheel slides it, and a mouse drags it (a press that moved is not a click on a card); fingers
	// swipe it as any scrolling box
	$effect(() => {
		const element = slideWindow;
		if (!element) return;
		let drag: { x: number; left: number; moved: boolean } | null = null;
		let dragged = false;
		const wheel = (event: WheelEvent) => {
			if (Math.abs(event.deltaY) <= Math.abs(event.deltaX)) return;
			if (element.scrollWidth <= element.clientWidth) return;
			event.preventDefault();
			element.scrollLeft += event.deltaY;
		};
		const down = (event: PointerEvent) => {
			if (event.pointerType !== 'mouse' || event.button !== 0) return;
			drag = { x: event.clientX, left: element.scrollLeft, moved: false };
			dragged = false;
		};
		const move = (event: PointerEvent) => {
			if (!drag) return;
			const dx = event.clientX - drag.x;
			if (!drag.moved && Math.abs(dx) < 6) return;
			if (!drag.moved) element.setPointerCapture(event.pointerId);
			drag.moved = true;
			element.scrollLeft = drag.left - dx;
		};
		const up = () => {
			dragged = !!drag?.moved;
			drag = null;
		};
		const click = (event: MouseEvent) => {
			if (!dragged) return;
			dragged = false;
			event.preventDefault();
			event.stopPropagation();
		};
		element.addEventListener('wheel', wheel, { passive: false });
		element.addEventListener('pointerdown', down);
		element.addEventListener('pointermove', move);
		element.addEventListener('pointerup', up);
		element.addEventListener('pointercancel', up);
		element.addEventListener('click', click, true);
		return () => {
			element.removeEventListener('wheel', wheel);
			element.removeEventListener('pointerdown', down);
			element.removeEventListener('pointermove', move);
			element.removeEventListener('pointerup', up);
			element.removeEventListener('pointercancel', up);
			element.removeEventListener('click', click, true);
		};
	});
</script>

{#snippet arrow(direction: number)}
	<button
		class="slide-arrow"
		class:hidden={!(direction < 0 ? more.left : more.right)}
		aria-label={direction < 0 ? 'previous' : 'next'}
		onclick={() => slide(direction)}
	>
		<svg viewBox="0 0 16 16" aria-hidden="true">
			<path d={direction < 0 ? 'M10 3 5 8l5 5' : 'M6 3l5 5-5 5'} />
		</svg>
	</button>
{/snippet}

<div class="bonus-layout">
	<!-- beside the close button, which keeps the cards below clear of it -->
	<h2 class="heading">
		{@render props.heading()}
	</h2>

	{#snippet cardsContent()}
		<div class="bonus-content" bind:this={content} style:transform="scale({layout.scale})">
			<!-- the width for the chosen columns, even when wider than the screen: the scale shrinks it -->
			<div
				class="bonus-cards"
				bind:this={cards}
				style:width={layout.width ? `${Math.ceil(layout.width) + 1}px` : undefined}
			>
				{@render props.bonusCardsActivate()}
				{@render props.bonusCardsBuy()}
			</div>
		</div>
	{/snippet}

	<div
		class="cards-area"
		class:slider={props.slider}
		bind:clientWidth={areaWidth}
		bind:clientHeight={areaHeight}
	>
		{#if props.slider}
			{@render arrow(-1)}
			<!-- the row as scaled, in a window it slides in; its edges fade where there is more -->
			<div
				class="slide-window"
				class:more-left={more.left}
				class:more-right={more.right}
				bind:this={slideWindow}
				bind:clientWidth={windowWidth}
				onscroll={updateMore}
			>
				<div
					class="slide-track"
					style:width="{Math.ceil(layout.width * layout.scale) + 1}px"
					style:height="{Math.ceil(layout.height * layout.scale)}px"
				>
					{@render cardsContent()}
				</div>
			</div>
			{@render arrow(1)}
		{:else}
			{@render cardsContent()}
		{/if}
	</div>

	<div class="dock">
		{@render props.dock()}
	</div>
</div>

<style lang="scss">
	/* over the whole popup; only the cards and the dock take clicks, the rest closes the menu */
	.bonus-layout {
		position: absolute;
		inset: 0;
		z-index: 100;
		box-sizing: border-box;
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 1rem;
		padding: 1rem;
		pointer-events: none;
	}

	.heading {
		flex: none;
		margin: 0.4rem 0 0;
		max-width: calc(100% - 8rem);
		font-size: 2.1rem;
		font-weight: inherit;
		line-height: 1;
		text-align: center;
	}

	.cards-area {
		flex: 1;
		min-height: 0;
		align-self: stretch;
		display: flex;
		align-items: center;
		justify-content: center;
	}

	.bonus-content,
	.dock {
		pointer-events: auto;
	}

	.bonus-content {
		transform-origin: center center;
	}

	/* the slider: arrows either side of the window the row slides in */
	.cards-area.slider {
		gap: 0.5rem;
	}

	.slide-window {
		flex: 1;
		min-width: 0;
		align-self: stretch;
		display: flex;
		align-items: center;
		overflow-x: auto;
		overflow-y: hidden;
		overscroll-behavior-x: contain;
		scrollbar-width: none;
		pointer-events: auto;
		/* the edges with more beyond them fade out */
		--fade-left: 0rem;
		--fade-right: 0rem;
		mask-image: linear-gradient(
			to right,
			transparent 0,
			black var(--fade-left),
			black calc(100% - var(--fade-right)),
			transparent 100%
		);

		&::-webkit-scrollbar {
			display: none;
		}

		&.more-left {
			--fade-left: 2.5rem;
		}

		&.more-right {
			--fade-right: 2.5rem;
		}
	}

	/* as wide as the row is when scaled, so the window scrolls the whole of it; in the middle when it
	   all fits */
	.slide-track {
		flex: none;
		position: relative;
		margin: 0 auto;

		.bonus-content {
			position: absolute;
			left: 0;
			top: 0;
			transform-origin: top left;
		}
	}

	.slide-arrow {
		flex: none;
		cursor: pointer;
		display: flex;
		align-items: center;
		justify-content: center;
		padding: 0;
		color: var(--ui-control-text, white);
		background: var(--ui-control-bg, transparent);
		border: var(--ui-control-border, none);
		border-radius: 50%;
		width: 2.75rem;
		height: 2.75rem;
		pointer-events: auto;
		transition:
			transform 120ms ease,
			background 120ms ease,
			opacity 160ms ease;

		&:hover {
			background: var(--ui-control-bg-hovered, transparent);
			transform: scale(1.06);
		}

		&:active {
			transform: scale(0.95);
		}

		/* keeps its room, so the row doesn't jump as it shows */
		&.hidden {
			opacity: 0;
			pointer-events: none;
		}

		svg {
			display: block;
			width: 1.2rem;
			height: 1.2rem;
			fill: none;
			stroke: currentColor;
			stroke-width: 2.6;
			stroke-linecap: round;
			stroke-linejoin: round;
		}
	}

	.bonus-cards {
		box-sizing: border-box;
		display: flex;
		flex-wrap: wrap;
		justify-content: center;
		/* room for the frame the theme draws around each card; the cards can read it too */
		--row-gap: calc(1.25rem + 2 * var(--ui-card-outset, 0rem));
		gap: var(--row-gap);
		padding: var(--ui-card-outset, 0rem);

		> :global(*) {
			flex: none;
		}
	}

	.dock {
		flex: none;
	}
</style>
