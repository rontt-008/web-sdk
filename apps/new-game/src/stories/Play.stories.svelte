<script lang="ts" module>
	import { defineMeta } from '@storybook/addon-svelte-csf';

	const { Story } = defineMeta({
		title: 'PLAY',
		argTypes: {
			balance: { control: { type: 'number', min: 0, step: 100 } },
		},
	});
</script>

<script lang="ts">
	import { Authenticate } from 'components-shared';
	import { StoryLocale } from 'components-storybook';

	import Game from '../components/Game.svelte';
	import { setContext } from '../game/context';
	import MockRgs from './MockRgs.svelte';
	import type { MockRounds } from './mockRgs';

	setContext();
</script>

<!-- Play the game with its real math (as Snow Blind's PLAY stories; the user, 2026-12-15: "make a component in
the story book that i can spin"): the whole game as it runs on Stake Engine, start screen and all, against a
mock RGS (mockRgs.ts) that keeps a balance, takes each bet at its mode's cost (spins, the boosts, the feature
spin, the buys) and answers with a round from the math (math-sdk/games/new_game, 2026-12-18). Changing the
balance restarts it. -->
{#snippet play(balance: number, rounds: MockRounds)}
	{#key balance}
		<MockRgs {balance} {rounds}>
			<Authenticate>
				<StoryLocale lang="en">
					<Game />
				</StoryLocale>
			</Authenticate>
		</MockRgs>
	{/key}
{/snippet}

<!-- Spin, change the bet, switch on a boost or the feature spin, buy a bonus: every round at the real odds. -->
<Story name="real odds" args={{ balance: 1000 }}>
	{#snippet template(args)}
		{@render play(args.balance, 'real odds')}
	{/snippet}
</Story>

<!-- Every round ends on a big win screen, in turn BIG WIN (15x+), SUPER WIN (30x+), MEGA WIN (50x+), EPIC
WIN (100x+) and EPIC WIN from 1000x, three rounds of each per mode, then round again. The browser console
names each round ("mock rgs: big wins base: book ..., 23.4x"). -->
<Story name="big wins" args={{ balance: 10000 }}>
	{#snippet template(args)}
		{@render play(args.balance, 'big wins')}
	{/snippet}
</Story>

<!-- Every round is a max win, 50,000x the bet: up to 12 per mode, each kind of round in turn (the HIDDEN
BONUS, SUPER FREE SPINS, FREE SPINS, a feature spin). The balance is big enough to buy the mystery bonus
(500x) at the top bet. -->
<Story name="max wins" args={{ balance: 100000 }}>
	{#snippet template(args)}
		{@render play(args.balance, 'max wins')}
	{/snippet}
</Story>
