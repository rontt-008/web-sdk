<script lang="ts">
	import { getContextSpine } from 'pixi-svelte';

	import { SYMBOL_MOTION } from '../game/constants';
	import { pace } from '../game/payout.svelte';

	// What a whole reel of wilds' skeleton plays (WildReel): `show` as it comes, from when the teeth are shut on it (as
	// fast as they go: payout pace), then its `idle`; `hit` each time `hits` goes up. `bunny`: without the card.
	type Props = { hits?: number; bunny?: boolean };
	const props: Props = $props();

	const spine = getContextSpine();
	const track = spine.state;
	const idleAfter = () => {
		track.addAnimation(0, 'idle', true, 0).mixDuration = SYMBOL_MOTION.mix;
	};

	const card = spine.skeleton.findSlot('card');
	if (props.bunny && card) card.color.a = 0;

	track.setAnimation(0, 'show', false).timeScale = 1 / pace();
	idleAfter();
	// posed at once: left to its own ticker, it could be drawn a frame before that, showing already
	spine.update(0);

	let hits = props.hits ?? 0;
	$effect(() => {
		// (it goes back to 0 once the win is over: nothing to play then)
		const now = props.hits ?? 0;
		const more = now > hits;
		hits = now;
		if (!more) return;
		track.setAnimation(0, 'hit', false).mixDuration = SYMBOL_MOTION.mix;
		idleAfter();
	});
</script>
