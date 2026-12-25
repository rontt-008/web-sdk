<script lang="ts" module>
	export type EmitterEventHitWin =
		| {
				type: 'hitWinShow';
				// what it pays
				amount: number;
				// what it pays before the multiplier, and the multiplier (both or neither)
				base?: number;
				multiplier?: number;
		  }
		// the shown win's parts run together into what it pays (none: at once)
		| { type: 'hitWinMerge' }
		| { type: 'hitWinHide' };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn } from 'svelte/easing';

	import { Container } from 'pixi-svelte';
	import { MainContainer } from 'components-layout';
	import { FadeContainer } from 'components-pixi';
	import { stateBetDerived } from 'state-shared';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';
	import { waitForTimeout } from 'utils-shared/wait';

	import { getContext } from '../game/context';
	import { SYMBOL_SIZE } from '../game/constants';
	import StoneText, { stoneTextWidth, type StoneColor } from './StoneText.svelte';
	import { multiplierColour } from './GlobalMultiplier.svelte';

	// What a hit pays (its ways wins at the multiplier, winInfo's totalWin), in the middle of the board
	// while its winners pulse and go: it pops up and fades out as the board tumbles. In white (the user,
	// 2026-12-19: "make this win message white aswell"; it was the plain stone).
	// At a multiplier above x1 it says what the win pays before it and the multiplier instead (the user,
	// 2026-12-19, on a $25.60 hit at 64x: "make this say the multi and the win like 0.30 x 256x"): "$0.40 × 64×",
	// the amount white, a smaller white × and the multiplier in the sign's colour for it (GlobalMultiplier's
	// multiplierColour), side by side, all drawn smaller together if too wide. Then they merge into what it
	// pays before the next hit (the user, 2026-12-19: "make these merge before showing next hit";
	// hitWinMerge, which the hit waits for): after `hold` ms they slide into the middle, shrinking and
	// fading, and what it pays pops up there with a chime, in the multiplier's colour, not white (the user,
	// 2026-12-21: "when the multi and win merges use different colored font to show the win").

	const LOOK = {
		// a capital's height (layout units)
		size: SYMBOL_SIZE * 0.56,
		// the × between them, of the size
		times: 0.72,
		// between the pieces, of the size
		gap: 0.3,
	};
	// ms before turbo: the parts shown, their slide together, what it pays popping up
	const MERGE = { hold: 650, slide: 260, settle: 300 };
	const POP_MS = 260;

	const context = getContext();

	let show = $state(false);
	// (color: what it pays once merged, the multiplier's colour)
	let shown = $state<{ amount: number; base?: number; multiplier?: number; color?: StoneColor }>({
		amount: 0,
	});
	const scale = new Tween(1);
	// 0 the parts apart, 1 run together in the middle
	const merge = new Tween(0);
	// (a new win or the hide cuts a merge short)
	let generation = 0;

	const pace = () => stateBetDerived.timeScale();
	const pop = () => {
		scale.set(0.6, { duration: 0 });
		scale.set(1, { duration: POP_MS / pace(), easing: backOut });
	};

	type Piece = { text: string; size: number; color: StoneColor; x: number };
	const pieces = $derived.by(() => {
		const { amount, base, multiplier, color = 'white' } = shown;
		const row: Omit<Piece, 'x'>[] =
			base !== undefined && multiplier !== undefined && multiplier > 1
				? [
						{ text: bookEventAmountToCurrencyString(base), size: LOOK.size, color: 'white' },
						{ text: '×', size: LOOK.size * LOOK.times, color: 'white' },
						{ text: `${multiplier}×`, size: LOOK.size, color: multiplierColour(multiplier) },
					]
				: [{ text: bookEventAmountToCurrencyString(amount), size: LOOK.size, color }];
		const widths = row.map((piece) => stoneTextWidth(piece.text, piece.size));
		const gap = LOOK.size * LOOK.gap;
		const width = widths.reduce((sum, w) => sum + w, 0) + gap * (row.length - 1);
		let pen = -width / 2;
		return {
			width,
			list: row.map((piece, i) => {
				const x = pen + widths[i] / 2;
				pen += widths[i] + gap;
				return { ...piece, x };
			}),
		};
	});
	// no wider than most of the frame
	const fit = $derived(
		Math.min(1, (context.stateGameDerived.boardFrameLayout().width * 0.8) / pieces.width),
	);

	context.eventEmitter.subscribeOnMount({
		hitWinShow: ({ amount, base, multiplier }) => {
			generation++;
			merge.set(0, { duration: 0 });
			shown = { amount, base, multiplier };
			show = true;
			pop();
		},
		hitWinMerge: async () => {
			if (!show || pieces.list.length < 2) return;
			const mine = ++generation;
			await waitForTimeout(MERGE.hold / pace());
			if (mine !== generation) return;
			merge.set(1, { duration: MERGE.slide / pace(), easing: cubicIn });
			await waitForTimeout(MERGE.slide / pace());
			if (mine !== generation) return;
			merge.set(0, { duration: 0 });
			shown = {
				amount: shown.amount,
				color: shown.multiplier ? multiplierColour(shown.multiplier) : undefined,
			};
			context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_win_merge' });
			pop();
			await waitForTimeout(MERGE.settle / pace());
		},
		hitWinHide: () => {
			generation++;
			show = false;
		},
	});
</script>

<MainContainer>
	<FadeContainer
		{show}
		x={context.stateGameDerived.boardLayout().x}
		y={context.stateGameDerived.boardLayout().y}
	>
		<Container scale={scale.current * fit}>
			{#each pieces.list as piece, i (i)}
				<Container
					x={piece.x * (1 - merge.current)}
					scale={1 - 0.4 * merge.current}
					alpha={1 - 0.8 * merge.current}
				>
					<StoneText text={piece.text} size={piece.size} color={piece.color} />
				</Container>
			{/each}
		</Container>
	</FadeContainer>
</MainContainer>
