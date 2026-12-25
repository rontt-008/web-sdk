<script lang="ts" module>
	import { defineMeta } from '@storybook/addon-svelte-csf';

	const { Story } = defineMeta({
		title: 'FREE SPINS WIN',
		argTypes: {
			won: { control: { type: 'number', min: 0, step: 10 } },
			spins: { control: { type: 'number', min: 1, step: 1 } },
		},
	});
</script>

<script lang="ts">
	import { StoryGameTemplate, StoryLocale } from 'components-storybook';

	import Game from '../components/Game.svelte';
	import { boardPlay } from '../game/boardPlay.svelte';
	import { bonusSmoke } from '../game/bonusSmoke.svelte';
	import config from '../game/config';
	import { setContext } from '../game/context';
	import { playBookEvent } from '../game/utils';

	setContext();

	// how many times the bet each win level starts at (the math's levels of a bonus's total)
	const LEVELS = [0, 1, 5, 10, 20, 50, 100, 500, 2000, config.maxWin];

	// as in the last of the free spins, the bunny on his cloud
	const inFreeSpins = (total: number) => {
		boardPlay.freeSpins = { current: total, total };
		bonusSmoke.riding = true;
	};
	const end = async (won: number, spins: number) => {
		inFreeSpins(spins);
		const winLevel = LEVELS.filter((from) => won >= from).length;
		const amount = Math.round(won * 100);
		await playBookEvent({ index: 0, type: 'freeSpinEnd', amount, winLevel }, { bookEvents: [] });
	};
	const more = async (spins: number) => {
		inFreeSpins(spins);
		const positions = [0, 1, 2].map((reel) => ({ reel, row: 1 }));
		await playBookEvent(
			{ index: 0, type: 'freeSpinRetrigger', totalFs: spins + 5, positions },
			{ bookEvents: [] },
		);
	};
</script>

<!-- What the free spins won, as they end, and more of them won in them (TotalWin), in the game without playing
them: press Action, as often as you like. `won` is in dollars at a $1 bet (any amount can be tried), `spins` how many
free spins there were. -->
{#snippet game(action: () => Promise<void>)}
	<StoryGameTemplate skipLoadingScreen {action}>
		<StoryLocale lang="en">
			<Game />
		</StoryLocale>
	</StoryGameTemplate>
{/snippet}

<Story name="win" args={{ won: 183.3, spins: 8 }}>
	{#snippet template(args)}
		{@render game(() => end(args.won, args.spins))}
	{/snippet}
</Story>

<Story name="small win" args={{ won: 7.4, spins: 8 }}>
	{#snippet template(args)}
		{@render game(() => end(args.won, args.spins))}
	{/snippet}
</Story>

<Story name="big win" args={{ won: 2345.6, spins: 13 }}>
	{#snippet template(args)}
		{@render game(() => end(args.won, args.spins))}
	{/snippet}
</Story>

<Story name="max win" args={{ won: 50000, spins: 8 }}>
	{#snippet template(args)}
		{@render game(() => end(args.won, args.spins))}
	{/snippet}
</Story>

<Story name="more free spins" args={{ spins: 8 }}>
	{#snippet template(args)}
		{@render game(() => more(args.spins))}
	{/snippet}
</Story>
