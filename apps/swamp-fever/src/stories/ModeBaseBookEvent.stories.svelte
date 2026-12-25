<script lang="ts" module>
	import { defineMeta } from '@storybook/addon-svelte-csf';

	const { Story } = defineMeta({
		title: 'MODE_BASE/bookEvent',
	});
</script>

<script lang="ts">
	import {
		StoryGameTemplate,
		StoryLocale,
		type TemplateArgs,
		templateArgs,
	} from 'components-storybook';

	import Game from '../components/Game.svelte';
	import { setContext } from '../game/context';
	import { playBookEvent, playBookEvents } from '../game/utils';
	import type { BookEvent } from '../game/typesBookEvent';
	import books from './data/base_books';
	import events from './data/base_events';

	setContext();

	// rounds of the math's that won nothing: one that is a bait (its last reels come down slowly), twice, and two that aren't
	const dead = books
		.map((book) => book.events as BookEvent[])
		.filter((round) => round.some((event) => event.type === 'finalWin' && event.amount === 0));
	const isBait = (round: BookEvent[]) =>
		round.some((event) => event.type === 'reveal' && event.anticipation.some(Boolean));
	const bait = dead.find(isBait)!;
	const [one, another] = dead.filter((round) => !isBait(round));
	const losingStreak = [bait, one, bait, another];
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

<Story
	name="reveal"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.reveal,
		action: async (data) => await playBookEvent(data, { bookEvents: [] }),
	})}
	{template}
/>

<Story
	name="setTotalWin"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.setTotalWin,
		action: async (data) => await playBookEvent(data, { bookEvents: [] }),
	})}
	{template}
/>

<Story
	name="freeSpinTrigger"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.freeSpinTrigger,
		action: async (data) => await playBookEvent(data, { bookEvents: [] }),
	})}
	{template}
/>

<Story
	name="updateFreeSpin"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.updateFreeSpin,
		action: async (data) => await playBookEvent(data, { bookEvents: [] }),
	})}
	{template}
/>

<!-- (whole spins, as the events below) with 2 FS on the board the frog takes a symbol, and a third is behind it: the
free spins start -->
<Story
	name="frogSteal"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.frogSteal,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: data });
		},
	})}
	{template}
/>

<!-- with 3 FS on it: a fourth, the SUPER BONUS instead -->
<Story
	name="frogUpgrade"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.frogUpgrade,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: data });
		},
	})}
	{template}
/>

<!-- with 4 FS on it: a fifth, the HIDDEN BONUS -->
<Story
	name="frogHidden"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.frogHidden,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: data });
		},
	})}
	{template}
/>

<!-- 5 FS that land: the HIDDEN BONUS -->
<Story
	name="hiddenTrigger"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.hiddenTrigger,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: data });
		},
	})}
	{template}
/>

<!-- the frog WILD drops onto a base game spin -->
<Story
	name="frogDrop"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.frogDrop,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: data });
		},
	})}
	{template}
/>

<!-- a FEATURE SPIN: he eats a golden fly, and gets his multiplier last -->
<Story
	name="featureSpin"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.featureSpin,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: data });
		},
	})}
	{template}
/>

<Story
	name="winInfo"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.winInfo,
		action: async (data) => await playBookEvent(data, { bookEvents: [] }),
	})}
	{template}
/>

<Story
	name="setWin"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.setWin,
		action: async (data) => await playBookEvent(data, { bookEvents: [] }),
	})}
	{template}
/>

<Story
	name="freeSpinEnd"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.freeSpinEnd,
		action: async (data) => await playBookEvent(data, { bookEvents: [] }),
	})}
	{template}
/>

<!-- a bonus that won less than 50x: the frog by the board sighs as the screen clears -->
<Story
	name="freeSpinEndSmall"
	args={templateArgs({
		skipLoadingScreen: true,
		data: { ...events.freeSpinEnd, amount: 1240, winLevel: 4 } as BookEvent,
		action: async (data) => await playBookEvent(data, { bookEvents: [] }),
	})}
	{template}
/>

<!-- 4 rounds that win nothing, 2 of them a bait: the frog by the board sighs at the last -->
<Story
	name="losingStreak"
	args={templateArgs({
		skipLoadingScreen: true,
		data: losingStreak,
		action: async (data) => {
			for (const round of data) await playBookEvents(round);
		},
	})}
	{template}
/>

<Story
	name="finalWin"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.finalWin,
		action: async (data) => await playBookEvent(data, { bookEvents: [] }),
	})}
	{template}
/>
