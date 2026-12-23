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

<!-- The whole game as it would run on Stake Engine, start screen and all, against a mock RGS
(mockRgs.ts) that keeps a balance and answers with rounds from LSD Bunny's math (the story books). "spin"
plays them at the real odds; the others only spins that tumble, only spins that start the free spins, only
top wins (500x and up), or only rounds whose win multipliers multiply. The bonus buy (in the buy menu) plays the free spins. Changing the balance
restarts it. -->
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

<Story name="spin" args={{ balance: 1000 }}>
	{#snippet template(args)}
		{@render play(args.balance, 'real odds')}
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

<Story name="multipliers" args={{ balance: 1000 }}>
	{#snippet template(args)}
		{@render play(args.balance, 'multipliers')}
	{/snippet}
</Story>

<Story name="top wins" args={{ balance: 1000 }}>
	{#snippet template(args)}
		{@render play(args.balance, 'top wins')}
	{/snippet}
</Story>
