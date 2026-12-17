<script lang="ts" module>
	import { defineMeta } from '@storybook/addon-svelte-csf';

	// a random round of each mode the base and bonus stories don't cover (math-sdk games/icy_wind
	// export_story_books.py picks them by win size; the MYSTERY BONUS's by kind), and the MYTHIC BONUS's
	// rounds alone (the MYSTERY BONUS's that start it)
	const { Story } = defineMeta({
		title: 'MODES/book',
	});
</script>

<script lang="ts">
	import {
		StoryGameTemplate,
		StoryLocale,
		type TemplateArgs,
		templateArgs,
	} from 'components-storybook';
	import { randomInteger } from 'utils-shared/random';

	import Game from '../components/Game.svelte';
	import { setContext } from '../game/context';
	import { playBet } from '../game/utils';
	import extraBoost from './data/extra_boost_books';
	import superBoost from './data/super_boost_books';
	import snapSpin from './data/snap_spin_books';
	import superBonus from './data/super_bonus_books';
	import mystery from './data/mystery_bonus_books';

	setContext();

	type Book = (typeof extraBoost)[number];
	const hidden = (mystery as Book[]).filter((book) =>
		book.events.some(
			(event) => event.type === 'freeSpinTrigger' && 'bonus' in event && event.bonus === 'hidden',
		),
	);

	const play = (books: Book[], label: string) => async () => {
		const index = randomInteger({ min: 0, max: books.length - 1 });
		const data = books[index];
		console.log(`${label}: book ${data.id} (${data.payoutMultiplier}x), index ${index}`);
		await playBet({ ...data, state: data.events } as Parameters<typeof playBet>[0]);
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
	name="extra boost"
	args={templateArgs({ skipLoadingScreen: true, data: {}, action: play(extraBoost, 'extra boost') })}
	{template}
/>
<Story
	name="super boost"
	args={templateArgs({ skipLoadingScreen: true, data: {}, action: play(superBoost as Book[], 'super boost') })}
	{template}
/>
<Story
	name="snap spin"
	args={templateArgs({ skipLoadingScreen: true, data: {}, action: play(snapSpin as Book[], 'snap spin') })}
	{template}
/>
<Story
	name="super bonus"
	args={templateArgs({ skipLoadingScreen: true, data: {}, action: play(superBonus as Book[], 'super bonus') })}
	{template}
/>
<Story
	name="mystery bonus"
	args={templateArgs({ skipLoadingScreen: true, data: {}, action: play(mystery as Book[], 'mystery bonus') })}
	{template}
/>
<Story
	name="hidden bonus"
	args={templateArgs({ skipLoadingScreen: true, data: {}, action: play(hidden, 'hidden bonus') })}
	{template}
/>
