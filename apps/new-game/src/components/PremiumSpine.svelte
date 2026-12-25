<script lang="ts" module>
	// Where each symbol's idle was when its skeleton went, by its owner (Symbol's rawSymbol): a winner moves to
	// the board's top layer, which makes its skeleton anew, and its hit blends in from there (PREMIUM_HIT_MIX)
	// instead of jumping to the idle's frame 1. (The old skeleton goes before the new one starts: the board's
	// bottom layer comes first.)
	const idleLeft = new WeakMap<object, { time: number; at: number }>();
	const LEFT_FOR_MS = 500;
</script>

<script lang="ts">
	import { untrack } from 'svelte';
	import { getContextSpine } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import { PREMIUM_HIT_MIX } from '../game/constants';

	type Props = {
		play: 'rest' | 'land' | 'spawn' | 'idle' | 'hit';
		owner?: object;
		// how fast its hit plays (1: as made), times the game's speed
		hitSpeed?: number;
		oncomplete?: () => void;
	};

	// A premium's skeleton (Symbol), by `play`:
	// - land: its `land` once, at the game's speed (turbo plays it faster), then oncomplete. It starts with the
	//   whole symbol above its cell, already falling (the reels start it LAND_IMPACT_MS before they get there),
	//   and ends on its idle's frame 1 (its setup pose), so the idle goes straight on from it.
	// - idle: its `idle` looped from frame 1, at the normal speed, turbo or not; after the land if that is still
	//   playing (a win starting as the last reel's symbols land: the land isn't cut short, and its end is no
	//   longer this state's oncomplete).
	// - hit: its `hit` once (a winner going: he reacts, comes closer, pops in a burst, his frame fading away), at
	//   the game's speed, then oncomplete; it ends with nothing showing. It starts on the idle's frame 1, so it
	//   blends in over PREMIUM_HIT_MIX s from where the idle is (or was, in the skeleton before this one).
	// - spawn: its `spawn` once (the WILD's only: a hit's new WILD appearing in its cell out of sparkles and a
	//   poof), at the game's speed, then oncomplete; it starts with nothing showing and ends on its idle's frame 1,
	//   so the idle goes straight on from it (as after the land). (A skeleton without one: its setup pose, done.)
	// - rest: held on frame 1 (while its reel spins).
	// A skeleton with no `idle` (the FS symbol's): its idle is its setup pose, where its land and its hit end (after
	// the land, if that is still playing). A hit starting while a land still plays blends in from it.
	const props: Props = $props();
	const spine = getContextSpine();

	$effect(() => {
		const play = props.play;
		untrack(() => {
			const current = spine.state.getCurrent(0);
			// (a land or a spawn cut short isn't this state's end)
			const settling = current?.animation?.name === 'land' || current?.animation?.name === 'spawn';
			if (settling) current.listener = null;
			if (play === 'land') {
				const entry = spine.state.setAnimation(0, 'land', false);
				entry.timeScale = stateBetDerived.timeScale();
				entry.listener = { complete: () => props.oncomplete?.() };
			} else if (play === 'spawn') {
				if (spine.skeleton.data.findAnimation('spawn')) {
					const entry = spine.state.setAnimation(0, 'spawn', false);
					entry.timeScale = stateBetDerived.timeScale();
					entry.listener = { complete: () => props.oncomplete?.() };
				} else {
					spine.state.clearTracks();
					spine.skeleton.setToSetupPose();
					props.oncomplete?.();
				}
			} else if (play === 'idle') {
				const landing = settling && !current.isComplete();
				if (!spine.skeleton.data.findAnimation('idle')) {
					// (the land, if still playing, ends on the setup pose and stays there)
					if (!landing) {
						spine.state.clearTracks();
						spine.skeleton.setToSetupPose();
					}
				} else if (landing) {
					spine.state.addAnimation(0, 'idle', true, 0);
				} else {
					spine.state.setAnimation(0, 'idle', true);
				}
			} else if (play === 'hit') {
				const landing = current?.animation?.name === 'land' && !current.isComplete();
				let from = current?.animation?.name === 'idle' || landing ? current : null;
				const left = props.owner && idleLeft.get(props.owner);
				if (!from && left && performance.now() - left.at < LEFT_FOR_MS) {
					from = spine.state.setAnimation(0, 'idle', true);
					from.trackTime = left.time + (performance.now() - left.at) / 1000;
					spine.state.apply(spine.skeleton);
				}
				const entry = spine.state.setAnimation(0, 'hit', false);
				entry.mixDuration = from ? PREMIUM_HIT_MIX : 0;
				entry.timeScale = stateBetDerived.timeScale() * (props.hitSpeed ?? 1);
				entry.listener = { complete: () => props.oncomplete?.() };
			} else {
				spine.state.clearTracks();
				spine.skeleton.setToSetupPose();
			}
		});
	});

	// (as it goes: where its idle is, for its next skeleton's hit)
	$effect(() => () => {
		const current = spine.state.getCurrent(0);
		if (props.owner && current?.animation?.name === 'idle') {
			idleLeft.set(props.owner, { time: current.trackTime, at: performance.now() });
		}
	});
</script>
