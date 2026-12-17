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

	setContext();
</script>

<!-- Play the game (the user, 2026-12-15: "make a component in the story book that i can spin"; as Snow
Blind's PLAY stories): the whole game as it runs on Stake Engine, start screen and all, against a mock RGS
(mockRgs.ts) that keeps a balance, takes each bet at its mode's cost and answers with a round from the
SDK sample's books (the game has no math of its own yet). Spin, change the bet, switch on a boost, buy a
bonus. Changing the balance restarts it. -->
<Story name="spin" args={{ balance: 1000 }}>
	{#snippet template(args)}
		{#key args.balance}
			<MockRgs balance={args.balance}>
				<Authenticate>
					<StoryLocale lang="en">
						<Game />
					</StoryLocale>
				</Authenticate>
			</MockRgs>
		{/key}
	{/snippet}
</Story>
