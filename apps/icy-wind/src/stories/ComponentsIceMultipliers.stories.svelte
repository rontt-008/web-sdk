<script lang="ts" module>
	import { defineMeta } from '@storybook/addon-svelte-csf';

	const { Story } = defineMeta({
		title: 'COMPONENTS/<IceMultipliers>',
	});
</script>

<script lang="ts">
	import {
		StoryGameTemplate,
		StoryLocale,
		type TemplateArgs,
		templateArgs,
	} from 'components-storybook';
	import { stateBet } from 'state-shared';
	import { waitForTimeout } from 'utils-shared/wait';

	import Game from '../components/Game.svelte';
	import { setContext } from '../game/context';
	import { eventEmitter } from '../game/eventEmitter';
	import { stateGame } from '../game/stateGame.svelte';
	import { playBookEvent } from '../game/utils';
	import { INITIAL_BOARD } from '../game/constants';
	import type { BookEvent } from '../game/typesBookEvent';
	import type { RawSymbol } from '../game/types';

	// The ice multipliers on their own (the user, 2026-12-03: "create a component in story book so i can see
	// the action"). Each press of Action plays it on the first board with M where `triggers` says: the
	// spin's win (`win`, in cents of a 1.00 bet) in the left slot, then the M pulse, the ice blocks drop on
	// `blocks` (rows 1-5 from the top), and the blocks all crack at once and show their multipliers (each
	// its `value`, `red` or blue; the M, the frozen snowman, stays whole and has none), which fly into the
	// right slot (the blue ones adding
	// up, then the red ones multiplying that); the win and the multiplier merge and pop up
	// in the middle, and a big win then plays its win screen. Change them in the Controls panel (`data`).

	setContext();

	type IceMultiplier = { reel: number; row: number; value: number; red: boolean };
	type IceArgs = { win: number; triggers: { reel: number; row: number }[]; blocks: IceMultiplier[] };

	// the math's win levels (math-sdk src/config/config.py, "standard"), by the win in bets
	const winLevel = (bets: number) =>
		[0.1, 1, 2, 5, 15, 30, 50, 100, 5000].findIndex((top) => bets < top) + 1 || 10;

	const playIce = async ({ win, triggers, blocks }: IceArgs) => {
		const board: RawSymbol[][] = INITIAL_BOARD.map((reel, reelIndex) =>
			reel.map((symbol, row) =>
				triggers.some((trigger) => trigger.reel === reelIndex && trigger.row === row)
					? { name: 'M', ice: true }
					: symbol,
			),
		);
		const blues = blocks.filter((ice) => !ice.red).map((ice) => ice.value);
		let multiplier = blues.length ? blues.reduce((sum, value) => sum + value, 0) : 1;
		for (const ice of blocks) if (ice.red) multiplier *= ice.value;
		const amount = Math.round(win * multiplier);

		// a fresh start: the board, empty slots, no win
		stateGame.winBeforeSpin = 0;
		stateGame.winPopped = false;
		stateBet.winBookEventAmount = 0;
		eventEmitter.broadcast({ type: 'iceSlotsClear' });
		eventEmitter.broadcast({ type: 'boardSettle', board });
		eventEmitter.broadcast({ type: 'boardShow' });
		await waitForTimeout(400);

		const events: BookEvent[] = [
			{ index: 0, type: 'updateTumbleWin', amount: win },
			{ index: 1, type: 'iceMultipliers', triggers, blocks, multiplier },
			{ index: 2, type: 'multiplyWin', win, multiplier, amount },
			{ index: 3, type: 'setWin', amount, winLevel: winLevel(amount / 100) },
		];
		for (const event of events) {
			await playBookEvent(event, { bookEvents: [] });
			if (event.type === 'updateTumbleWin') await waitForTimeout(600);
		}
	};
</script>

{#snippet template(args: TemplateArgs<any>)}
	<StoryGameTemplate
		skipLoadingScreen={args.skipLoadingScreen}
		action={async () => {
			await args.action?.(args.data);
		}}
	>
		<StoryLocale lang="en">
			<Game />
		</StoryLocale>
	</StoryGameTemplate>
{/snippet}

<!-- one M, two blues (x2 + x3) and a red x2: x10 -->
<Story
	name="action"
	args={templateArgs({
		skipLoadingScreen: true,
		data: {
			win: 50,
			triggers: [{ reel: 2, row: 3 }],
			blocks: [
				{ reel: 0, row: 2, value: 2, red: false },
				{ reel: 3, row: 1, value: 3, red: false },
				{ reel: 4, row: 4, value: 2, red: true },
			],
		},
		action: playIce,
	})}
	{template}
/>

<!-- one M, one blue x5: x5 -->
<Story
	name="action: one block"
	args={templateArgs({
		skipLoadingScreen: true,
		data: {
			win: 120,
			triggers: [{ reel: 1, row: 4 }],
			blocks: [{ reel: 3, row: 2, value: 5, red: false }],
		},
		action: playIce,
	})}
	{template}
/>

<!-- one M (only one a spin: the user, 2026-12-03), three blues (x4 + x10 + x2 = x16) and the reds
multiplying that last (x3, x2): x96, a big win -->
<Story
	name="action: reds last"
	args={templateArgs({
		skipLoadingScreen: true,
		data: {
			win: 40,
			triggers: [{ reel: 3, row: 4 }],
			blocks: [
				{ reel: 0, row: 1, value: 3, red: true },
				{ reel: 2, row: 3, value: 4, red: false },
				{ reel: 4, row: 2, value: 10, red: false },
				{ reel: 1, row: 5, value: 2, red: true },
				{ reel: 3, row: 1, value: 2, red: false },
			],
		},
		action: playIce,
	})}
	{template}
/>

<!-- the biggest multipliers: x250 + x500, then a red x10: x7500, an epic win -->
<Story
	name="action: huge"
	args={templateArgs({
		skipLoadingScreen: true,
		data: {
			win: 30,
			triggers: [{ reel: 2, row: 3 }],
			blocks: [
				{ reel: 0, row: 3, value: 250, red: false },
				{ reel: 4, row: 3, value: 500, red: false },
				{ reel: 2, row: 1, value: 10, red: true },
			],
		},
		action: playIce,
	})}
	{template}
/>
