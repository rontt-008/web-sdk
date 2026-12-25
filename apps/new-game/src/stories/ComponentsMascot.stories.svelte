<script lang="ts" module>
	import { defineMeta } from '@storybook/addon-svelte-csf';

	const { Story } = defineMeta({
		title: 'COMPONENTS/<Mascot>',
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
	import { eventEmitter } from '../game/eventEmitter';

	// The mascot right of the board (only on a wide screen): Action plays his win reaction, his no-win sigh
	// (a spin that won nothing: a second Action within NO_WIN's cooldown does nothing, as in the game), or
	// his shocked reaction (the bonus), held HELD_FOR ms as through the bonus's start, then back to his idle.
	const HELD_FOR = 2000;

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
	name="win"
	args={templateArgs({
		skipLoadingScreen: true,
		data: {},
		action: async () => eventEmitter.broadcast({ type: 'mascotWin' }),
	})}
	{template}
/>

<Story
	name="no win"
	args={templateArgs({
		skipLoadingScreen: true,
		data: {},
		action: async () => eventEmitter.broadcast({ type: 'mascotNoWin' }),
	})}
	{template}
/>

<Story
	name="shocked"
	args={templateArgs({
		skipLoadingScreen: true,
		data: {},
		action: async () => {
			await eventEmitter.broadcastAsync({ type: 'mascotShocked' });
			await new Promise((resolve) => setTimeout(resolve, HELD_FOR));
			eventEmitter.broadcast({ type: 'mascotIdle' });
		},
	})}
	{template}
/>
