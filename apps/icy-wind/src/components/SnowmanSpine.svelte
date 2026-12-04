<script lang="ts">
	import { onDestroy } from 'svelte';
	import { getContextSpine } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import { SNOWMAN_NOSE_FALL_SPEED, SNOWMAN_NOSE_JUGGLE } from '../game/constants';

	type Props = {
		// the latest nose fall asked for (Snowman): each new id plays one, and done() is called when it ends
		noseFall?: { id: number; done: () => void };
		// the latest nose juggle asked for (Snowman, for the stories): each new one plays one, if it is idle
		noseJuggle?: number;
	};

	const props: Props = $props();
	const spine = getContextSpine();

	// The snowman's skeleton (Snowman, art-source/snowman-spine.py): its `idle` loop, and when a nose fall is
	// asked for (the bonus), `nose_fall` once (5.5 s, the user's snowman_nose_fall.blend: its carrot nose
	// drops off and bounces on the ground, it goes sad, squats to pick it up, puts it back and cheers up),
	// SNOWMAN_NOSE_FALL_SPEED times the game's speed (4.4 s), blending in from wherever the idle is and back into it over MIX seconds (the
	// idle's first frame is a few units off the artwork both ends of the nose fall are). Asked for again
	// while it plays, it carries on with the one it is in; both are done when it ends. Now and then
	// (SNOWMAN_NOSE_JUGGLE: every ~30 s, at random) it plays `nose_juggle` once from its idle (5.8 s, the
	// user's snowman_nose_juggle.blend: it takes its carrot nose off, juggles it three times and puts it
	// back), at the .blend's speed as the idle is, blended in and out the same way; not while the nose
	// fall plays, and a nose fall asked for as it juggles takes over from it.
	const MIX = 0.3;

	spine.state.setAnimation(0, 'idle', true);

	let waiting: (() => void)[] = [];
	const finish = () => {
		const done = waiting;
		waiting = [];
		done.forEach((resolve) => resolve());
	};

	const juggle = () => {
		if (spine.state.getCurrent(0)?.animation?.name !== 'idle') return;
		spine.state.setAnimation(0, 'nose_juggle', false).mixDuration = MIX;
		spine.state.addAnimation(0, 'idle', true, 0).mixDuration = MIX;
	};
	let timer: ReturnType<typeof setTimeout> | undefined;
	const juggleLater = () => {
		const { every, spread } = SNOWMAN_NOSE_JUGGLE;
		timer = setTimeout(
			() => {
				juggle();
				juggleLater();
			},
			every + (Math.random() * 2 - 1) * spread,
		);
	};
	juggleLater();

	let juggled = props.noseJuggle ?? 0;
	$effect(() => {
		const request = props.noseJuggle ?? 0;
		if (request === juggled) return;
		juggled = request;
		juggle();
	});

	let played = props.noseFall?.id ?? 0;
	$effect(() => {
		const request = props.noseFall;
		if (!request || request.id === played) return;
		played = request.id;
		waiting.push(request.done);
		if (spine.state.getCurrent(0)?.animation?.name === 'nose_fall') return;
		const entry = spine.state.setAnimation(0, 'nose_fall', false);
		entry.mixDuration = MIX;
		entry.timeScale = stateBetDerived.timeScale() * SNOWMAN_NOSE_FALL_SPEED;
		entry.listener = { complete: finish };
		spine.state.addAnimation(0, 'idle', true, 0).mixDuration = MIX;
	});

	// (taken off the screen while it plays: the game isn't kept waiting)
	onDestroy(() => {
		clearTimeout(timer);
		finish();
		spine.state.clearTracks();
	});
</script>
