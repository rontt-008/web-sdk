<script lang="ts" module>
	import type { BookEventOfType } from '../game/typesBookEvent';

	export type EmitterEventWinLine =
		| { type: 'winLineShow'; win: BookEventOfType<'winInfo'>['wins'][number] }
		| { type: 'winLineHide' };
</script>

<script lang="ts">
	import { untrack } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn, cubicOut } from 'svelte/easing';

	import { Container } from 'pixi-svelte';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../game/context';
	import { BOARD_SIZES, SYMBOL_SIZE, WIN_LINE } from '../game/constants';
	import { isHurried, spinPace } from '../game/hurry.svelte';
	import { play } from '../game/play';
	import { cellMiddle, squareMiddle, wildSquares } from '../game/wilds.svelte';
	import BoardContainer from './BoardContainer.svelte';
	import GameText, { gameTextWidth, type TextColor } from './GameText.svelte';
	import { multiplierColor, multiplierText } from './WildMultiplier.svelte';
	import WinLineStroke, { pathThrough, type Path, type Point } from './WinLineStroke.svelte';

	// A line win's line: it rushes through its winning symbols as they start their hit, and what it won pops up on it in the
	// game's lettering, in white (clear on every symbol), as it gets there; both are up till the next line's (bookEventHandlerMap's winInfo). Over the winning
	// symbols only.
	// One that WILDs multiply first says what it won before that and the multiplier, in the colour theirs have, "$0.40 × 8×"; then the two run
	// together into what it won, in that colour (the user, 2026-12-26: "also show the win and multiplier then merge"; as Mushroom
	// Maniacs' hits), and the next line waits for that.
	const context = getContext();
	const { sweepMs, popMs, fadeMs, overhang, corner, amount: AMOUNT, merge: MERGE } = WIN_LINE;

	type Piece = { text: string; size: number; color: TextColor; x: number };
	let shown = $state.raw<{
		path: Path;
		label: Point & { maxWidth: number };
	}>();
	// what is written there, and how wide it is
	let row = $state.raw<{ pieces: Piece[]; width: number }>({ pieces: [], width: 1 });
	const sweep = new Tween(0);
	const pop = new Tween(0);
	const alpha = new Tween(1);
	// how far its pieces have run together, 0 to 1
	let together = $state(0);

	const rowOf = (texts: Omit<Piece, 'x'>[]) => {
		const widths = texts.map(({ text, size }) => gameTextWidth(text, size));
		const gap = AMOUNT.size * AMOUNT.gap;
		const width = widths.reduce((sum, wide) => sum + wide, gap * (texts.length - 1));
		let at = -width / 2;
		const pieces = texts.map((piece, i) => {
			const x = at + widths[i] / 2;
			at += widths[i] + gap;
			return { ...piece, x };
		});
		return { pieces, width };
	};
	const amountRow = (amount: number, color: TextColor = 'white') =>
		rowOf([{ text: bookEventAmountToCurrencyString(amount), size: AMOUNT.size, color }]);
	const multipliedRow = (amount: number, multiplier: number) =>
		rowOf([
			{ text: bookEventAmountToCurrencyString(amount), size: AMOUNT.size, color: 'white' },
			{ text: '×', size: AMOUNT.size * AMOUNT.times, color: 'white' },
			{
				text: multiplierText(multiplier),
				size: AMOUNT.size,
				color: multiplierColor(multiplier) ?? 'white',
			},
		]);

	// Where what it won goes: on the line, in the middle of its symbols, or as near to there as it is all on the board (on
	// an upright phone that is all of the screen). A WILD has its own lettering, so not on one: as near to there as it is
	// clear of them, or if it can't be, clear of the big ones, or right next to the one in its way, as big as fits there (a line
	// all on it, 3 x 3: at its end). One with a multiplier is wider, and goes over or under the line rather than on any WILD.
	const labelOn = ({ points }: Path, middles: Point[], textWidth: number, multiplied: boolean) => {
		const onLine = (x: number) => {
			const next = Math.max(
				1,
				points.findIndex((point) => point.x >= x),
			);
			const [a, b] = [points[next - 1], points[next]];
			return { x, y: a.y + ((b.y - a.y) * (x - a.x)) / (b.x - a.x) };
		};
		const { left, right } = { left: -AMOUNT.past, right: BOARD_SIZES.width + AMOUNT.past };
		const width = Math.min(multiplied ? AMOUNT.rowWidth : AMOUNT.maxWidth, textWidth);
		const onBoard = (x: number) => Math.min(right - width / 2, Math.max(left + width / 2, x));

		const last = middles.length - 1;
		const middle = (middles[0].x + middles[last].x) / 2;
		const nearest = middles
			.map(({ x }) => x)
			.sort((a, b) => Math.abs(a - middle) - Math.abs(b - middle));
		// (further and further from the middle, up to the line's ends)
		const steps = Math.ceil((middle - middles[0].x) / AMOUNT.step);
		const spots = Array.from({ length: steps + 1 }, (_, step) => step * AMOUNT.step)
			.flatMap((away) => [middle - away, middle + away])
			.map((x) => onLine(onBoard(x)));
		const wilds = wildSquares(context.stateGameDerived.boardRaw()).map((square) => ({
			...squareMiddle(square),
			reach: (SYMBOL_SIZE * square.size) / 2,
		}));
		const big = wilds.filter((wild) => wild.reach > SYMBOL_SIZE / 2);
		const clearOf = (those: typeof wilds, among = spots) =>
			among.find(({ x, y }) =>
				those.every(
					(wild) =>
						Math.abs(x - wild.x) > wild.reach + width / 2 ||
						Math.abs(y - wild.y) > wild.reach + AMOUNT.size / 2,
				),
			);
		const offLine = spots
			.flatMap(({ x, y }) => [-AMOUNT.offLine, AMOUNT.offLine].map((off) => ({ x, y: y + off })))
			.filter(({ y }) => y > AMOUNT.size / 2 && y < BOARD_SIZES.height - AMOUNT.size / 2);
		const clear =
			clearOf(wilds) ?? (multiplied ? clearOf(wilds, offLine) : undefined) ?? clearOf(big);
		if (clear) return { ...clear, maxWidth: width };

		const { reach, ...wild } = big.sort(
			(a, b) => Math.abs(a.x - spots[0].x) - Math.abs(b.x - spots[0].x),
		)[0];
		const beside = nearest.find((x) => Math.abs(x - wild.x) > reach) ?? Infinity;
		const side = beside < wild.x ? -1 : 1;
		const edge = wild.x + side * (reach - AMOUNT.overWild);
		const maxWidth = Math.min(width, side < 0 ? edge - left : right - edge);
		const x = edge + (side * maxWidth) / 2;
		const end = points[points.length - 1];
		return x > end.x ? { x, y: end.y, maxWidth } : { ...onLine(x), maxWidth };
	};

	const move = (seconds: number, draw: (share: number) => void = () => {}) =>
		play(context.stateApp.pixiApplication?.ticker, seconds, draw).done;

	context.eventEmitter.subscribeOnMount({
		winLineShow: async ({ win }) => {
			const middles = [...win.positions].sort((a, b) => a.reel - b.reel).map(cellMiddle);
			if (middles.length < 2) return;
			const path = pathThrough(middles, overhang, corner);
			const { multiplier, winWithoutMult } = win.meta;
			const multiplied = multiplier > 1;
			const won = amountRow(win.win, multiplied ? multiplierColor(multiplier) : 'white');
			row = multiplied ? multipliedRow(winWithoutMult, multiplier) : won;
			together = 0;
			const label = labelOn(path, middles, Math.max(row.width, won.width), multiplied);
			shown = { path, label };

			const pace = spinPace();
			alpha.set(1, { duration: 0 });
			sweep.set(0, { duration: 0 });
			pop.set(0, { duration: 0 });
			sweep.set(1, { duration: sweepMs / pace, easing: cubicOut });
			// (the sweep is there after this share of its time: cubicOut's inverse)
			const at = path.points.findIndex(({ x }) => x >= label.x);
			const there = at < 0 ? 1 : path.lengths[at] / path.total;
			const wait = sweepMs * (1 - Math.cbrt(1 - there));
			pop.set(1, { duration: popMs / pace, delay: wait / pace, easing: backOut });
			if (!multiplied) return;

			await move(wait / 1000 + MERGE.holds);
			await move(MERGE.slides, (share) => (together = cubicIn(share)));
			row = won;
			together = 0;
			context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_win_merge' });
			pop.set(0.6, { duration: 0 });
			pop.set(1, { duration: popMs / spinPace(), easing: backOut });
			await move(MERGE.settles);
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
			<Container
				x={shown.label.x}
				y={shown.label.y}
				scale={pop.current * Math.min(1, shown.label.maxWidth / row.width)}
			>
				{#each row.pieces as piece, i (i)}
					<Container
						x={piece.x * (1 - together)}
						scale={1 - 0.4 * together}
						alpha={1 - 0.8 * together}
					>
						<GameText text={piece.text} size={piece.size} color={piece.color} />
					</Container>
				{/each}
			</Container>
		</Container>
	{/if}
</BoardContainer>
