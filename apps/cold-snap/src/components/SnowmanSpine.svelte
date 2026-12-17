<script lang="ts">
	import { onDestroy } from 'svelte';
	import { getContextSpine } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import { SNOWMAN_HIDE, SNOWMAN_NOSE_FALL_SPEED, SNOWMAN_NOSE_JUGGLE } from '../game/constants';

	type Props = {
		// the latest nose fall asked for (Snowman): each new id plays one, and done() is called when it ends
		noseFall?: { id: number; done: () => void };
		// the latest hide asked for (Snowman): each new id hides it, and hidden() is called once it is in
		hide?: { id: number; hidden: () => void };
		// the latest pop out asked for (Snowman): each new one pops it out of its hide, if it is hiding
		popOut?: number;
		// the latest nose juggle asked for (Snowman, for the stories): each new one plays one, if it is idle
		noseJuggle?: number;
		// the latest shock asked for (Snowman: a win and its multiplier merging): each new one plays one, if
		// it is idle
		shocked?: number;
	};

	const props: Props = $props();
	const spine = getContextSpine();

	// The snowman's skeleton (Snowman, art-source/snowman-spine.py): its idle loop (IDLE: `idle_sway`, 4 s,
	// the user's IDLE/snowman_idle_sway.blend, 2026-12-10: "replace idle with the provided one": it shifts
	// its weight from boot to boot, glances about and blinks), and when a nose fall is asked for (as the
	// bonus ends), `nose_fall` once (5 s, the user's reworked one: its carrot nose drops off, it goes sad,
	// flicks it up with its boot, catches it, puts it back and cheers up), always SNOWMAN_NOSE_FALL_SPEED
	// times the .blend's speed (4 s), whatever the game's speed, blending in from wherever the idle is and
	// back into it over MIX seconds. Asked for again
	// while it plays, it carries on with the one it is in; both are done when it ends. Now and then
	// (SNOWMAN_NOSE_JUGGLE: every ~30 s, at random) it plays `nose_juggle` once from its idle (5.8 s, the
	// user's snowman_nose_juggle.blend: it takes its carrot nose off, juggles it three times and puts it
	// back), at the .blend's speed as the idle is, blended in and out the same way; not while the nose
	// fall plays, and a nose fall asked for as it juggles takes over from it. Its blinks are its
	// animations' own (the blink this played over the idle now and then was taken out: the user,
	// 2026-12-10, "remove character blinking i added my self when i updated the animations").
	//
	// When a win and its ice multiplier merge it plays `shocked_natural` once from its idle (3 s, the
	// user's snowman_shocked_natural.blend, 2026-12-10: "add this shocked reaction animation when the win
	// and multi merge": it ducks and leans back, eyes wide and mouth an O, stares and blinks twice, gulps,
	// goes "uh-oh", breathes out and settles), at the .blend's speed as the idle is. Its flinch starts
	// 0.1 s in, so it blends in from the idle over only SHOCK_MIX (a longer blend would soften the
	// flinch), and back into the idle over MIX. Only from its idle: not while it juggles (its carrot
	// would jump back onto its face), its nose falls or it hides; asked for again while it is shocked,
	// it carries on with the one it is in.
	//
	// On the bonus it hides (the user's snowman_hide.blend, 2026-12-08: "trigger this animation when u get
	// a bonus ... stops when u are in the bonus so he pops out in the bonus"): `hide` in three parts on
	// track 0, at the game's speed. In: from its idle (MIX) to SNOWMAN_HIDE.hidden (startled, limbs and
	// face in, the drop and the thud), then hidden() is called. Hidden: on to SNOWMAN_HIDE.hold, swaying
	// to a stop, and held there, a still ball, however long the bonus takes to start. Out, when a pop out
	// is asked for: from SNOWMAN_HIDE.hold to its end (it gathers itself, pops out, hops and lands), then
	// its idle (MIX). Asked for while still swaying, it comes to the held pose over SNOWMAN_HIDE.gather
	// first; while still going in, it pops out as soon as it is in. A nose fall asked for takes over
	// from it (and hidden() is called).
	const MIX = 0.3;
	const SHOCK_MIX = 0.1;
	const IDLE = 'idle_sway';

	spine.state.setAnimation(0, IDLE, true);

	let waiting: (() => void)[] = [];
	const finish = () => {
		const done = waiting;
		waiting = [];
		done.forEach((resolve) => resolve());
	};

	const juggle = () => {
		if (spine.state.getCurrent(0)?.animation?.name !== IDLE) return;
		spine.state.setAnimation(0, 'nose_juggle', false).mixDuration = MIX;
		spine.state.addAnimation(0, IDLE, true, 0).mixDuration = MIX;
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

	// the shock (see the top)
	let shook = props.shocked ?? 0;
	$effect(() => {
		const request = props.shocked ?? 0;
		if (request === shook) return;
		shook = request;
		if (spine.state.getCurrent(0)?.animation?.name !== IDLE) return;
		spine.state.setAnimation(0, 'shocked_natural', false).mixDuration = SHOCK_MIX;
		spine.state.addAnimation(0, IDLE, true, 0).mixDuration = MIX;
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
		entry.timeScale = SNOWMAN_NOSE_FALL_SPEED;
		entry.listener = { complete: finish };
		spine.state.addAnimation(0, IDLE, true, 0).mixDuration = MIX;
	});

	// the hide (see the top)
	type Entry = ReturnType<typeof spine.state.setAnimation>;
	let hiddenWaiting: (() => void)[] = [];
	const hiddenNow = () => {
		const done = hiddenWaiting;
		hiddenWaiting = [];
		done.forEach((resolve) => resolve());
	};
	let popPending = false;
	const popOutNow = (mix: number) => {
		popPending = false;
		const entry = spine.state.setAnimation(0, 'hide', false);
		entry.animationStart = SNOWMAN_HIDE.hold;
		entry.mixDuration = mix;
		entry.timeScale = stateBetDerived.timeScale();
		spine.state.addAnimation(0, IDLE, true, 0).mixDuration = MIX;
	};
	// which part of its hide it is in (track 0), if it is hiding
	const hidePart = (entry: Entry | null) => {
		if (entry?.animation?.name !== 'hide') return undefined;
		if (entry.animationStart >= SNOWMAN_HIDE.hold) return 'out';
		return entry.animationEnd <= SNOWMAN_HIDE.hidden ? 'in' : 'hidden';
	};

	let hid = props.hide?.id ?? 0;
	$effect(() => {
		const request = props.hide;
		if (!request || request.id === hid) return;
		hid = request.id;
		hiddenWaiting.push(request.hidden);
		const part = hidePart(spine.state.getCurrent(0));
		if (part === 'in') return;
		if (part === 'hidden') return hiddenNow();
		popPending = false;
		const timeScale = stateBetDerived.timeScale();
		const going = spine.state.setAnimation(0, 'hide', false);
		going.mixDuration = MIX;
		going.timeScale = timeScale;
		going.animationEnd = SNOWMAN_HIDE.hidden;
		going.listener = {
			complete: () => {
				hiddenNow();
				if (popPending) popOutNow(SNOWMAN_HIDE.gather);
			},
			interrupt: hiddenNow,
		};
		// (set up after its end is: the delay is worked out from it)
		const held = spine.state.addAnimation(0, 'hide', false, 0);
		held.mixDuration = 0;
		held.timeScale = timeScale;
		held.animationStart = SNOWMAN_HIDE.hidden;
		held.animationEnd = SNOWMAN_HIDE.hold;
	});

	let popped = props.popOut ?? 0;
	$effect(() => {
		const request = props.popOut ?? 0;
		if (request === popped) return;
		popped = request;
		const current = spine.state.getCurrent(0);
		const part = hidePart(current);
		if (part === 'in') popPending = true;
		if (part !== 'hidden' || !current) return;
		popOutNow(current.getAnimationTime() >= SNOWMAN_HIDE.hold - 1e-4 ? 0 : SNOWMAN_HIDE.gather);
	});

	// (taken off the screen while it plays: the game isn't kept waiting)
	onDestroy(() => {
		clearTimeout(timer);
		finish();
		hiddenNow();
		spine.state.clearTracks();
	});
</script>
