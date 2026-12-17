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
	// Action plays the nose juggle now, the bonus end's nose fall, the bonus's hide (it stays hidden
	// HIDDEN_FOR ms, as through the gale and the intro, then pops out), or the shock a win and its
	// multiplier merging gives it.
	const HIDDEN_FOR = 4000;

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
	name="hide"
	args={templateArgs({
		skipLoadingScreen: true,
		data: {},
		action: async () => {
			await eventEmitter.broadcastAsync({ type: 'snowmanHide' });
			await new Promise((resolve) => setTimeout(resolve, HIDDEN_FOR));
			eventEmitter.broadcast({ type: 'snowmanPopOut' });
		},
	})}
	{template}
/>

<Story
	name="shocked"
	args={templateArgs({
		skipLoadingScreen: true,
		data: {},
		action: async () => eventEmitter.broadcast({ type: 'snowmanShocked' }),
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
