<script lang="ts" module>
	import { defineMeta } from '@storybook/addon-svelte-csf';

	const { Story } = defineMeta({
		title: 'COMPONENTS/<Bird>',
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

	// The bird left of the board (only on a wide screen; it also comes by itself, 10-45 s in): Action flies
	// it in and lands it, as a bonus starts (unless it is there), or takes it away, as the bonus ends (it
	// comes again by itself later).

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
	name="fly in"
	args={templateArgs({
		skipLoadingScreen: true,
		data: {},
		action: async () => eventEmitter.broadcast({ type: 'birdArrive' }),
	})}
	{template}
/>

<Story
	name="leave"
	args={templateArgs({
		skipLoadingScreen: true,
		data: {},
		action: async () => eventEmitter.broadcast({ type: 'birdLeave' }),
	})}
	{template}
/>
