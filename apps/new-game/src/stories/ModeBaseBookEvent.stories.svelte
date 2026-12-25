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

<!-- a reveal with anticipation on its last two reels: they drop their symbols in slow motion (SLOW_DROP) -->
<Story
	name="reveal with anticipation"
	args={templateArgs({
		skipLoadingScreen: true,
		data: { ...events.reveal, anticipation: [0, 0, 0, 1, 2] },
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

<!-- its first win at 64x: HitWin says what it pays before the multiplier and the multiplier, "$0.20 × 64×",
then they merge into what it pays, $12.80 (2026-12-19) -->
<Story
	name="winInfo at a multiplier"
	args={templateArgs({
		skipLoadingScreen: true,
		data: {
			...events.winInfo,
			totalWin: events.winInfo.wins[0].meta.winWithoutMult * 64,
			wins: events.winInfo.wins.slice(0, 1).map((win) => ({
				...win,
				win: win.meta.winWithoutMult * 64,
				meta: { ...win.meta, globalMult: 64 },
			})),
		},
		action: async (data) => {
			await playBookEvent({ index: 1, type: 'updateGlobalMult', globalMult: 64 }, { bookEvents: [] });
			await playBookEvent(data, { bookEvents: [] });
		},
	})}
	{template}
/>

<!-- both its wins at 64x: each merges in turn, then the whole hit, $19.20 -->
<Story
	name="winInfo at a multiplier, two wins"
	args={templateArgs({
		skipLoadingScreen: true,
		data: {
			...events.winInfo,
			totalWin: events.winInfo.totalWin * 64,
			wins: events.winInfo.wins.map((win) => ({
				...win,
				win: win.meta.winWithoutMult * 64,
				meta: { ...win.meta, globalMult: 64 },
			})),
		},
		action: async (data) => {
			await playBookEvent({ index: 1, type: 'updateGlobalMult', globalMult: 64 }, { bookEvents: [] });
			await playBookEvent(data, { bookEvents: [] });
		},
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

<!-- a big win, 72.5x: its screen climbs BIG WIN, SUPER WIN, MEGA WIN (BigWin; Snow Blind's, 2026-12-18) -->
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

<!-- a big bonus total, 640x (the math's endFeature level 8) -->
<Story
	name="freeSpinEndBig"
	args={templateArgs({
		skipLoadingScreen: true,
		data: { ...events.freeSpinEnd, amount: 64000, winLevel: 8 },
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

<Story
	name="updateTumbleWin"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.updateTumbleWin,
		action: async (data) => await playBookEvent(data, { bookEvents: [] }),
	})}
	{template}
/>

<!-- the multiplier in the frame's sign doubling -->
<Story
	name="updateGlobalMult"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.updateGlobalMult,
		action: async (data) => await playBookEvent(data, { bookEvents: [] }),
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

<Story
	name="wincap"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.wincap,
		action: async (data) => await playBookEvent(data, { bookEvents: [] }),
	})}
	{template}
/>

<!-- a reveal, its first hit (its symbols win and go), the win so far, the multiplier doubling and the
tumble: a WILD pops up in one of their cells, then everything above an empty cell falls into it -->
<Story
	name="tumble"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.tumble,
		action: async (data) => await playBookEvents(data),
	})}
	{template}
/>

<!-- a whole spin of 3 or more hits, the multiplier x1, x2, x4..., to its setWin; the first hit's WILD
falls (a cell below it emptied too) -->
<Story
	name="tumbles"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.tumbles,
		action: async (data) => await playBookEvents(data),
	})}
	{template}
/>

<!-- a FEATURE SPIN (bought in the bonus menu): the sign counts up to its starting multiplier (x64 or
more here) before its symbols drop, then its hits, to its setWin -->
<Story
	name="feature spin"
	args={templateArgs({
		skipLoadingScreen: true,
		data: events.feature,
		action: async (data) => await playBookEvents(data),
	})}
	{template}
/>
