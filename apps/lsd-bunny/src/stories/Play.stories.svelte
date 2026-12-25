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
	import { FEATURE_MODE } from '../game/betModes';
	import { setContext } from '../game/context';
	import MockRgs from './MockRgs.svelte';
	import type { MockRounds } from './mockRgs';

	setContext();
</script>

<!-- The whole game as it would run on Stake Engine, start screen and all, against a mock RGS
(mockRgs.ts) that keeps a balance and answers with rounds from LSD Bunny's math (the story books). "spin"
plays them at the real odds; the others only spins that tumble, only spins that start the free spins, only
spins that start them with 3, 4, 5 or 6 FS, only top wins (500x and up), only rounds whose win multipliers
multiply, or only spins a carrot lands in (the bunny's teeth eat its reel: a whole reel of wilds). What is in the buy
menu (BOOST, SUPER BOOST, FEATURE SPIN, BONUS, SUPER BONUS and MYSTERY BONUS) plays its own rounds, picked the
same way; "feature spin" starts with the FEATURE SPIN switched on. Changing the balance restarts it. -->
{#snippet play(balance: number, rounds: MockRounds, mode?: string)}
	{#key balance}
		<MockRgs {balance} {rounds} {mode}>
			<Authenticate>
				<StoryLocale lang="en">
					<Game />
				</StoryLocale>
			</Authenticate>
		</MockRgs>
	{/key}
{/snippet}

<Story name="spin" args={{ balance: 1000 }}>
	{#snippet template(args)}
		{@render play(args.balance, 'real odds')}
	{/snippet}
</Story>

<Story name="feature spin" args={{ balance: 10000 }}>
	{#snippet template(args)}
		{@render play(args.balance, 'real odds', FEATURE_MODE)}
	{/snippet}
</Story>

<Story name="tumbles" args={{ balance: 1000 }}>
	{#snippet template(args)}
		{@render play(args.balance, 'tumbles')}
	{/snippet}
</Story>

<Story name="free spins" args={{ balance: 1000 }}>
	{#snippet template(args)}
		{@render play(args.balance, 'free spins')}
	{/snippet}
</Story>

<Story name="3 scatters" exportName="Scatters3" args={{ balance: 1000 }}>
	{#snippet template(args)}
		{@render play(args.balance, '3 scatters')}
	{/snippet}
</Story>

<Story name="4 scatters" exportName="Scatters4" args={{ balance: 1000 }}>
	{#snippet template(args)}
		{@render play(args.balance, '4 scatters')}
	{/snippet}
</Story>

<Story name="5 scatters" exportName="Scatters5" args={{ balance: 1000 }}>
	{#snippet template(args)}
		{@render play(args.balance, '5 scatters')}
	{/snippet}
</Story>

<Story name="6 scatters" exportName="Scatters6" args={{ balance: 1000 }}>
	{#snippet template(args)}
		{@render play(args.balance, '6 scatters')}
	{/snippet}
</Story>

<Story name="multipliers" args={{ balance: 1000 }}>
	{#snippet template(args)}
		{@render play(args.balance, 'multipliers')}
	{/snippet}
</Story>

<Story name="carrots" args={{ balance: 1000 }}>
	{#snippet template(args)}
		{@render play(args.balance, 'carrots')}
	{/snippet}
</Story>

<Story name="top wins" args={{ balance: 1000 }}>
	{#snippet template(args)}
		{@render play(args.balance, 'top wins')}
	{/snippet}
</Story>
