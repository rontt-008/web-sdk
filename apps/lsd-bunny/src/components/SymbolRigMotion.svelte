<script lang="ts">
	import { untrack } from 'svelte';

	import { getContextSpine } from 'pixi-svelte';

	import { baitTime } from '../game/bait.svelte';
	import { SYMBOL_MOTION } from '../game/constants';

	// What a symbol's skeleton plays (SymbolRig): `land` first if it is `landing`, else straight into its
	// `idle` (looping at `speed`); `land` again each time `lands` goes up, `hit` each time `hits` goes up,
	// each blending in from what plays (SYMBOL_MOTION.mix) and back into the idle as it ends. While it is
	// `teasing` (an FS in the bait) its `tease` loops over that, on the beat of the bait's light.
	// `at` holds one of its animations still at that time (s) instead, to look at.
	type Props = {
		landing?: boolean;
		lands?: number;
		hits?: number;
		teasing?: boolean;
		speed?: number;
		at?: { animation: 'idle' | 'land' | 'hit'; time: number };
	};
	const props: Props = $props();

	const spine = getContextSpine();
	const track = spine.state;

	const idleAfter = () => {
		const entry = track.addAnimation(0, 'idle', true, 0);
		entry.mixDuration = SYMBOL_MOTION.mix;
		entry.timeScale = props.speed ?? 1;
	};
	const play = (animation: 'land' | 'hit') => {
		track.setAnimation(0, animation, false).mixDuration = SYMBOL_MOTION.mix;
		idleAfter();
	};
	// the tease has a track of its own over that one (it only turns the parts), so what lands lands on under it
	const tease = (on: boolean) => {
		track.setEmptyAnimation(1, on ? 0 : SYMBOL_MOTION.teaseMix);
		if (!on) return;
		const entry = track.addAnimation(1, 'tease', true, 0);
		entry.mixDuration = SYMBOL_MOTION.teaseMix;
		entry.trackTime = baitTime();
	};

	if (props.at) {
		const entry = track.setAnimation(0, props.at.animation, props.at.animation === 'idle');
		entry.trackTime = props.at.time;
		entry.timeScale = 0;
	} else if (props.landing) {
		play('land');
	} else {
		track.setAnimation(0, 'idle', true).timeScale = props.speed ?? 1;
	}
	// posed at once: left to its own ticker, it could be drawn a frame before that, showing nothing
	spine.update(0);

	let lands = props.lands ?? 0;
	let hits = props.hits ?? 0;
	$effect(() => {
		const now = props.lands ?? 0;
		const more = now > lands;
		lands = now;
		if (more && !props.at) play('land');
	});
	$effect(() => {
		// (it goes back to 0 once the win is over: nothing to play then)
		const now = props.hits ?? 0;
		const more = now > hits;
		hits = now;
		if (more && !props.at) play('hit');
	});
	let teased = false;
	$effect(() => {
		const now = !!props.teasing;
		if (now === teased) return;
		teased = now;
		untrack(() => tease(now));
	});
</script>
