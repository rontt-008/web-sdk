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
	import { playBookEvent } from '../game/utils';
	import events from './data/base_events';

	setContext();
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

<!-- (whole spins, as the events below) the four bonuses, by which 3 chests land. 3 BONUS chests: the BONUS -->
<Story
	name="normalTrigger"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.normalTrigger,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: data });
		},
	})}
	{template}
/>

<!-- 2 BONUS chests and a SUPER BONUS chest: the SUPER BONUS -->
<Story
	name="superTrigger"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.superTrigger,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: data });
		},
	})}
	{template}
/>

<!-- a BONUS chest and 2 SUPER BONUS chests: the EPIC BONUS -->
<Story
	name="epicTrigger"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.epicTrigger,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: data });
		},
	})}
	{template}
/>

<!-- 3 SUPER BONUS chests: the MYTHICAL BONUS -->
<Story
	name="mythicalTrigger"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.mythicalTrigger,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: data });
		},
	})}
	{template}
/>

<!-- with 2 chests on the board a symbol pops, and a third is behind it: the free spins start. Here a BONUS chest, the BONUS -->
<Story
	name="symbolPop"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.symbolPop,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: data });
		},
	})}
	{template}
/>

<!-- a SUPER BONUS chest behind it, with 2 BONUS chests on the board: the SUPER BONUS -->
<Story
	name="symbolPopSuper"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.symbolPopSuper,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: data });
		},
	})}
	{template}
/>

<!-- a SUPER BONUS chest behind it, with one of each on the board: the EPIC BONUS -->
<Story
	name="symbolPopEpic"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.symbolPopEpic,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: data });
		},
	})}
	{template}
/>

<!-- a WILD lands with 2x and is in a win: it doubles -->
<Story
	name="wildHit"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.wildHit,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: data });
		},
	})}
	{template}
/>

<!-- 4 WILDs in a square merge into one of 2 x 2 -->
<Story
	name="wildMerge"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.wildMerge,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: data });
		},
	})}
	{template}
/>

<!-- 9 of them into one of 3 x 3 -->
<Story
	name="wildMergeBig"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.wildMergeBig,
		action: async (data) => {
			for (const event of data) await playBookEvent(event, { bookEvents: data });
		},
	})}
	{template}
/>

<!-- a FEATURE SPIN: always 4 WILDs in a square -->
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

<Story
	name="finalWin"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.finalWin,
		action: async (data) => await playBookEvent(data, { bookEvents: [] }),
	})}
	{template}
/>
