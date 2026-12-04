<script lang="ts" module>
	import { defineMeta } from '@storybook/addon-svelte-csf';

	const { Story } = defineMeta({
		title: 'COMPONENTS/<Snowman>',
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

	// The snowman right of the board (only on a wide screen): it juggles its nose by itself every ~30 s;
	// Action plays the nose juggle now, or the bonus's nose fall.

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
	name="nose juggle"
	args={templateArgs({
		skipLoadingScreen: true,
		data: {},
		action: async () => eventEmitter.broadcast({ type: 'snowmanNoseJuggle' }),
	})}
	{template}
/>

<Story
	name="nose fall"
	args={templateArgs({
		skipLoadingScreen: true,
		data: {},
		action: async () => {
			await eventEmitter.broadcastAsync({ type: 'snowmanNoseFall' });
		},
	})}
	{template}
/>
