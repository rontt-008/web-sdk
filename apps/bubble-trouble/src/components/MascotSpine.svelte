<script lang="ts" module>
	export type EmitterEventMascot =
		| { type: 'mascotHook' }
		| { type: 'mascotBack' }
		| { type: 'mascotMood'; mood: 'shocked' | 'sad' | 'mad' };
</script>

<script lang="ts">
	import { onDestroy } from 'svelte';
	import { UPDATE_PRIORITY } from 'pixi.js';
	import { getContextSpine } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';
	import { waitForTimeout } from 'utils-shared/wait';

	import { getContext } from '../game/context';
	import { MASCOT } from '../game/constants';
	import { drawMoods, updateMoods } from '../game/mascotColours';

	// The pufferfish's skeleton (Mascot, art-source/mascot-spine.py), always at the .blends' speed: his `idle`, 8 s, and now and then,
	// at random, his `bubbles` once (the user, 2026-12-25: "the bubbles one needs to be triggered randomly"): after every
	// MASCOT.idles plays of his idle. Each starts where the other ends, so they follow each other with no blend. The bubbles he
	// blows are a track of their own: the last ones are still on their way up as his idle goes on.
	// When a bonus is won (the user, that day, with his `hook`: "trigger this animation when you get a bonus") he goes over into that
	// from wherever he is: he bites on a hook and is ripped off the top of the screen, at the game's speed, while the chests burst. The
	// bonus doesn't wait for him. He is gone then, till the free spins start ("trigger this animation when the bonus starts and the
	// pufferfish comes back"): his `splash`, he falls back in through the top of the screen, which goes over into his idle. It is drawn
	// for a screen whose top is MASCOT.surface px over him; `splash_far`, added to it, moves that further up or down.
	// His moods (the user, 2026-12-26), once each and then on with his idle: `shocked` as WILDs merge, `sad` after a losing streak or a small
	// bonus, `mad` at a missed bonus (bookEventHandlerMap, playerLuck). The game doesn't wait for them either. His colours change
	// in them (mascotColours).
	// The hook and the splash have sounds (the user, that day: "create sounds with elevenlabs for the transition and the mascot hook
	// and splash animations"), each played as the animation gets to its moment (MASCOT.sounds), so they fit it at any speed. When
	// the player hurries the chests, the transition's bubbles are over him before he bites: what they hide isn't heard.
	const context = getContext();
	const spine = getContextSpine();
	const { state } = spine;

	const pick = () => {
		const [least, most] = MASCOT.idles;
		return least + Math.floor(Math.random() * (most - least + 1));
	};
	// how many more times his idle plays before he blows bubbles
	let idles = 0;

	// what comes after the one playing now, and after that one starts, the next (added, not set: no time is lost between them)
	const queueNext = () => {
		const blows = idles === 0;
		idles = blows ? pick() : idles - 1;
		const next = state.addAnimation(0, blows ? 'bubbles' : 'idle', false, 0);
		next.mixDuration = 0;
		next.listener = {
			start: () => {
				if (blows) state.setAnimation(1, 'bubbles_rise', false).trackTime = next.trackTime;
				queueNext();
			},
		};
	};

	const begin = (animation: 'idle' | 'splash' | 'shocked' | 'sad' | 'mad', blend = 0) => {
		const first = state.setAnimation(0, animation, false);
		first.mixDuration = blend;
		idles = animation === 'idle' ? pick() - 1 : pick();
		queueNext();
		return first;
	};
	begin('idle');

	// (cut off before he has blown them, there are no bubbles to rise)
	const stopBlowing = () => {
		const now = state.getCurrent(0);
		if (now?.animation?.name === 'bubbles' && now.trackTime < MASCOT.blows) state.clearTrack(1);
	};

	// the sounds of the animation he is in, each played as its track gets there; cut short, the rest aren't
	type Sounds = (typeof MASCOT.sounds)['hook' | 'splash'];
	let sounding: { track: ReturnType<typeof begin>; sounds: Sounds; played: number } | undefined;
	const playSounds = () => {
		if (!sounding) return;
		const { track, sounds } = sounding;
		if (state.getCurrent(0) !== track || sounding.played === sounds.length) {
			sounding = undefined;
			return;
		}
		const { at, name } = sounds[sounding.played];
		if (track.trackTime < at) return;
		context.eventEmitter.broadcast({ type: 'soundOnce', name });
		sounding.played += 1;
	};

	let hooked = false;
	context.eventEmitter.subscribeOnMount({
		mascotHook: () => {
			hooked = true;
			stopBlowing();
			const hook = state.setAnimation(0, 'hook', false);
			hook.mixDuration = MASCOT.hookBlend;
			hook.timeScale = stateBetDerived.timeScale();
			sounding = { track: hook, sounds: MASCOT.sounds.hook, played: 0 };
		},
		mascotBack: () => {
			if (!hooked) return;
			hooked = false;
			state.clearTrack(1);
			const splash = begin('splash');
			splash.timeScale = stateBetDerived.timeScale();
			sounding = { track: splash, sounds: MASCOT.sounds.splash, played: 0 };
			const { y, scale } = context.stateGameDerived.mascotLayout();
			const further = state.setAnimation(2, 'splash_far', false);
			further.mixBlend = 3; // (Spine's MixBlend.add)
			further.alpha = (y / scale - MASCOT.surface) / 1000;
			further.timeScale = splash.timeScale;
			further.trackEnd = further.animationEnd;
		},
		transition: () => {
			waitForTimeout(MASCOT.sounds.coveredAfter).then(() => (sounding = undefined));
		},
		mascotMood: ({ mood }) => {
			const now = state.getCurrent(0)?.animation?.name;
			if (hooked || now === 'splash' || now === mood) return;
			stopBlowing();
			begin(mood, MASCOT.moods.blend).timeScale = stateBetDerived.timeScale();
		},
	});

	drawMoods();
	const app = context.stateApp.pixiApplication;
	const beforeDrawing = () => {
		playSounds();
		if (app) updateMoods(app.renderer, spine);
	};
	app?.ticker.add(beforeDrawing, undefined, UPDATE_PRIORITY.LOW + 1);

	onDestroy(() => {
		app?.ticker.remove(beforeDrawing);
		state.clearTracks();
	});
</script>
