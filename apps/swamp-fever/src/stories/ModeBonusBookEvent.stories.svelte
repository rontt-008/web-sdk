<script lang="ts" module>
	import { defineMeta } from '@storybook/addon-svelte-csf';

	const { Story } = defineMeta({
		title: 'MODE_BONUS/bookEvent',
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
	import { playBookEvent } from '../game/utils';
	import events from './data/bonus_events';

	setContext();

	// a first free spin up to its event of this type: its symbols, and the frog WILD's part in it
	const frogSpinUpTo = (type: string) =>
		events.frogSpin.slice(0, events.frogSpin.findIndex((event) => event.type === type) + 1);
	// one in which he eats a golden fly and grows, all of it
	const goldSpin = events.goldSpin;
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

<Story
	name="frogLand"
	args={templateArgs({
		skipLoadingScreen: true,
		data: frogSpinUpTo('frogLand'),
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: [] });
		},
	})}
	{template}
/>

<Story
	name="frogCatch"
	args={templateArgs({
		skipLoadingScreen: true,
		data: frogSpinUpTo('frogCatch'),
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: [] });
		},
	})}
	{template}
/>

<Story
	name="frogGrow"
	args={templateArgs({
		skipLoadingScreen: true,
		data: goldSpin,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: [] });
		},
	})}
	{template}
/>

<Story
	name="frogMultiplier"
	args={templateArgs({
		skipLoadingScreen: true,
		data: frogSpinUpTo('frogMultiplier'),
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: [] });
		},
	})}
	{template}
/>

<!-- (a free spin that lands more FS, up to the spins they add) -->
<Story
	name="freeSpinRetrigger"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.retrigger,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: [] });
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

<Story
	name="finalWin"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.finalWin,
		action: async (data) => await playBookEvent(data, { bookEvents: [] }),
	})}
	{template}
/>
