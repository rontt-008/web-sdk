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
	import events from './data/base_events';

	setContext();

	// the reveal with two free spins symbols on the first two reels (and no other), so the last three
	// anticipate, one after another (Anticipation; the user, 2026-12-03: "make a custom reel
	// anticipation that fits the game")
	const anticipationReveal = {
		...events.reveal,
		board: events.reveal.board.map((reel, reelIndex) =>
			reel.map((symbol, row) =>
				reelIndex < 2 && row === 3
					? { name: 'S', scatter: true }
					: symbol.name === 'S'
						? { name: 'L1' }
						: symbol,
			),
		),
		anticipation: [0, 0, 1, 2, 3],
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
	name="anticipation"
	args={templateArgs({
		skipLoadingScreen: true,
		data: anticipationReveal,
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

<!-- a big win, 72.5x: its screen climbs BIG WIN, SUPER WIN, MEGA WIN (BigWin; 2026-12-10) -->
<Story
	name="bigWin"
	args={templateArgs({
		skipLoadingScreen: true,
		data: { ...events.setWin, amount: 7250, winLevel: 8 },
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

<!-- a reveal, its first win (its symbols win and go), the win so far and the tumble that fills their cells -->
<Story
	name="tumble"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.tumble,
		action: async (data) => await playBookEvents(data),
	})}
	{template}
/>

<Story
	name="freeSpinRetrigger"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.freeSpinRetrigger,
		action: async (data) => await playBookEvent(data, { bookEvents: [] }),
	})}
	{template}
/>

<!-- an M's ice blocks falling on symbols, cracking and their multipliers flying into the right slot (on any
board) -->
<Story
	name="iceMultipliers"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.iceMultipliers,
		action: async (data) => await playBookEvent(data, { bookEvents: [] }),
	})}
	{template}
/>

<!-- a whole spin with ice multipliers: its reveal, wins and tumbles, the M's ice blocks, the win and the
multiplier merging into the win they make, and its setWin -->
<Story
	name="ice"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.ice,
		action: async (data) => await playBookEvents(data),
	})}
	{template}
/>
