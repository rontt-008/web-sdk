<script lang="ts" module>
	import type { BookEventOfType } from '../game/typesBookEvent';

	export type EmitterEventWinLine =
		| { type: 'winLineShow'; win: BookEventOfType<'winInfo'>['wins'][number] }
		| { type: 'winLineHide' };
</script>

<script lang="ts">
	import { untrack } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut, cubicOut } from 'svelte/easing';

	import { Container } from 'pixi-svelte';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../game/context';
	import { BOARD_SIZES, SYMBOL_SIZE, WIN_LINE } from '../game/constants';
	import { cellMiddle, frogWild, squareMiddle } from '../game/frogWild.svelte';
	import { isHurried, spinPace } from '../game/hurry.svelte';
	import BoardContainer from './BoardContainer.svelte';
	import SwampText, { swampTextWidth } from './SwampText.svelte';
	import WinLineStroke, { pathThrough, type Path, type Point } from './WinLineStroke.svelte';

	// A line win's line (the user, 2026-12-23: "every hit make a line go through the symbols to show the line and pop the win
	// on the line also"): it sweeps through its winning symbols as they start their hit, and what it won pops up on it in the
	// game's lettering as it gets there; both are up till the next line's (bookEventHandlerMap's winInfo). Over the winning
	// symbols only, as they wanted Crystal Hollows' (2026-11-16: "not go end to end").
	const context = getContext();
	const { sweepMs, popMs, fadeMs, overhang, corner, amount: AMOUNT } = WIN_LINE;

	let shown = $state.raw<{ path: Path; label: Point & { maxWidth: number }; amount: string }>();
	const sweep = new Tween(0);
	const pop = new Tween(0);
	const alpha = new Tween(1);

	// Where what it won goes: on the line, in the middle of its symbols, or as near to there as it is all on the board (on
	// an upright phone that is all of the screen). The frog WILD's own lettering is the same, so not on him: on the symbol
	// nearest to there that is clear of him, or where there is none, right next to him, as big as fits there (a line all on
	// him, 3 x 3: at its end)
	const labelOn = ({ points }: Path, middles: Point[], amount: string) => {
		const onLine = (x: number) => {
			const next = Math.max(
				1,
				points.findIndex((point) => point.x >= x),
			);
			const [a, b] = [points[next - 1], points[next]];
			return { x, y: a.y + ((b.y - a.y) * (x - a.x)) / (b.x - a.x) };
		};
		const { left, right } = { left: -AMOUNT.past, right: BOARD_SIZES.width + AMOUNT.past };
		const width = Math.min(AMOUNT.maxWidth, swampTextWidth(amount, AMOUNT.size));
		const onBoard = (x: number) => Math.min(right - width / 2, Math.max(left + width / 2, x));

		const last = middles.length - 1;
		const middle = (middles[0].x + middles[last].x) / 2;
		const nearest = middles
			.map(({ x }) => x)
			.sort((a, b) => Math.abs(a - middle) - Math.abs(b - middle));
		const spots = [middle, ...nearest].map((x) => onLine(onBoard(x)));
		if (!frogWild.square) return { ...spots[0], maxWidth: width };

		const frog = squareMiddle(frogWild.square);
		const reach = (SYMBOL_SIZE * frogWild.square.size) / 2;
		const clear = spots.find(
			({ x, y }) =>
				Math.abs(x - frog.x) > reach + width / 2 || Math.abs(y - frog.y) > reach + AMOUNT.size / 2,
		);
		if (clear) return { ...clear, maxWidth: width };

		const beside = nearest.find((x) => Math.abs(x - frog.x) > reach) ?? Infinity;
		const side = beside < frog.x ? -1 : 1;
		const edge = frog.x + side * (reach - AMOUNT.overFrog);
		const maxWidth = Math.min(width, side < 0 ? edge - left : right - edge);
		const x = edge + (side * maxWidth) / 2;
		const end = points[points.length - 1];
		return x > end.x ? { x, y: end.y, maxWidth } : { ...onLine(x), maxWidth };
	};

	context.eventEmitter.subscribeOnMount({
		winLineShow: ({ win }) => {
			const middles = [...win.positions].sort((a, b) => a.reel - b.reel).map(cellMiddle);
			if (middles.length < 2) return;
			const path = pathThrough(middles, overhang, corner);
			const amount = bookEventAmountToCurrencyString(win.win);
			const label = labelOn(path, middles, amount);
			shown = { path, label, amount };

			const pace = spinPace();
			alpha.set(1, { duration: 0 });
			sweep.set(0, { duration: 0 });
			pop.set(0, { duration: 0 });
			sweep.set(1, { duration: sweepMs / pace, easing: cubicOut });
			// (the sweep is there after this share of its time: cubicOut's inverse)
			const at = path.points.findIndex(({ x }) => x >= label.x);
			const there = at < 0 ? 1 : path.lengths[at] / path.total;
			const delay = (sweepMs * (1 - Math.cbrt(1 - there))) / pace;
			pop.set(1, { duration: popMs / pace, delay, easing: backOut });
		},
		winLineHide: () => {
			alpha.set(0, { duration: fadeMs / spinPace() });
		},
	});

	// (hurried on its way: the rest of it at once at that speed)
	$effect(() => {
		if (!isHurried()) return;
		untrack(() => {
			const pace = spinPace();
			if (sweep.current < 1) sweep.set(1, { duration: sweepMs / pace, easing: cubicOut });
			if (pop.target < 1 || pop.current < 1)
				pop.set(1, { duration: popMs / pace, easing: cubicOut });
		});
	});
</script>

<BoardContainer>
	{#if shown && alpha.current > 0}
		<Container alpha={alpha.current}>
			<WinLineStroke path={shown.path} drawn={sweep.current} />
			<Container x={shown.label.x} y={shown.label.y} scale={pop.current}>
				<SwampText text={shown.amount} size={AMOUNT.size} maxWidth={shown.label.maxWidth} />
			</Container>
		</Container>
	{/if}
</BoardContainer>
