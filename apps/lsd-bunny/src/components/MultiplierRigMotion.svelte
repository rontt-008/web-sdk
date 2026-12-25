<script lang="ts">
	import { getContextSpine } from 'pixi-svelte';

	import { BALLOON, MULTI_ART, SYMBOL_MOTION } from '../game/constants';

	// What a multiplier's balloon plays (MultiplierRig), in its value's skin (x2's for one that has none). On its reel:
	// `land` first if it is `landing`, else straight into its `idle` (looping at `speed`), and `land` again each time
	// `lands` goes up, while what turns on x500 and x1000 does (`spin`, on a track of its own). Its hit goes by the game's
	// clock, not its own: `popping` ms into being collected it is that far into its `swell`, and then, over the reels,
	// `burst` ms into its `burst` (which is all that one plays).
	type Props = {
		value: number;
		landing?: boolean;
		lands?: number;
		speed?: number;
		popping?: number | null;
		burst?: number;
	};
	const props: Props = $props();

	const spine = getContextSpine();
	const track = spine.state;
	const speed = props.speed ?? 1;
	spine.skeleton.setSkinByName(`x${MULTI_ART[props.value] ? props.value : 2}`);
	spine.skeleton.setSlotsToSetupPose();

	const idleAfter = () => {
		const entry = track.addAnimation(0, 'idle', true, 0);
		entry.mixDuration = SYMBOL_MOTION.mix;
		entry.timeScale = speed;
	};
	const land = () => {
		track.setAnimation(0, 'land', false).mixDuration = SYMBOL_MOTION.mix;
		idleAfter();
	};

	const turning = props.burst === undefined ? track.setAnimation(1, 'spin', true) : null;
	if (props.burst !== undefined) {
		track.setAnimation(0, 'burst', false).timeScale = 0;
	} else if (props.landing) {
		land();
	} else {
		track.setAnimation(0, 'idle', true).timeScale = speed;
	}

	let swelling = false;
	$effect.pre(() => {
		const popping = props.popping ?? null;
		if (props.burst === undefined && (popping !== null) !== swelling) {
			swelling = popping !== null;
			const entry = track.setAnimation(0, swelling ? 'swell' : 'idle', !swelling);
			entry.mixDuration = SYMBOL_MOTION.mix;
			entry.timeScale = swelling ? 0 : speed;
			if (turning) turning.timeScale = swelling ? BALLOON.whirl : 1;
		}
		const time = props.burst ?? popping;
		const entry = track.getCurrent(0);
		if (time === null || !entry) return;
		entry.trackTime = time / 1000;
		if (props.burst !== undefined) spine.update(0);
	});
	// posed at once: left to its own ticker, it could be drawn a frame before that, showing nothing
	spine.update(0);

	let lands = props.lands ?? 0;
	$effect(() => {
		const now = props.lands ?? 0;
		const more = now > lands;
		lands = now;
		if (more && !swelling) land();
	});
</script>
