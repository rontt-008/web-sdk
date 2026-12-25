<script lang="ts" module>
	// (not to be waited for: the round goes on while he laughs, or sighs)
	export type EmitterEventFrogReaction =
		// the free spins are won
		| { type: 'frogWin' }
		// a losing streak (losingStreak.ts), or a bonus that won little
		| { type: 'frogSad' };
</script>

<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { onDestroy } from 'svelte';
	import { stateBetDerived } from 'state-shared';
	import { getContextSpine } from 'pixi-svelte';

	import { FROG_SAD, FROG_WIN } from '../game/constants';
	import { getContext } from '../game/context';
	import { createFrogSleep } from '../game/frogSleep';
	import { frogSteal, onPad } from '../game/frogSteal.svelte';

	// The frog's skeleton (Frog, art-source/frog-spine.py): his `idle`, 6 s, over and over at the .blend's speed. His `tongue`
	// is played by another one, in his place (FrogSteal), which goes on from where this one is, and back to it.
	//
	// The free spins won (the user, 2026-12-24: "add this when u get a bonus"), he plays `win` once: 3 s, the user's
	// frog_win.blend, at the game's speed, blended in from wherever his idle is. It ends on the idle's first frame, so that
	// carries on from it with no blend. If he has just taken the symbol the last FS was behind, FrogSteal's plays it.
	//
	// The player out of luck (the user, 2026-12-24: "add this if the player has more than 3 deadspins and 2 baits ... and when
	// a bonus pays less than 50x"), he plays `sad` the same way: 4 s, the user's frog_losing_streak.blend, always at the
	// .blend's speed (a sigh; no round waits for it). Only from his idle or his sleep; the free spins won meanwhile, he laughs instead.
	//
	// The player doing nothing for 10 s, and now and then at random, he falls asleep (frogSleep.ts).
	const context = getContext();
	const spine = getContextSpine();
	spine.state.setAnimation(0, 'idle', true);
	onPad.spine = spine;

	const sleep = createFrogSleep(spine);
	$effect(() => {
		const ticker = context.stateApp.pixiApplication?.ticker;
		if (!ticker) return;
		const tick = ({ deltaMS }: PIXI.Ticker) =>
			sleep.tick(deltaMS / 1000, {
				busy: frogSteal.on || !context.stateXstateDerived.isIdle(),
				mayNap: !frogSteal.on && context.stateGame.gameType === 'basegame',
			});
		// (anywhere, whatever it is for; browsers send a move with nothing moved, too, as the page changes under the mouse)
		const stir = (event: Event) => {
			const { type, movementX, movementY } = event as PointerEvent;
			if (type !== 'pointermove' || movementX || movementY) sleep.stir();
		};
		const inputs = ['pointerdown', 'pointermove', 'wheel', 'keydown'];
		const options = { capture: true, passive: true };
		ticker.add(tick);
		inputs.forEach((type) => window.addEventListener(type, stir, options));
		return () => {
			ticker.remove(tick);
			inputs.forEach((type) => window.removeEventListener(type, stir, options));
		};
	});

	context.eventEmitter.subscribeOnMount({
		frogWin: () => {
			if (frogSteal.on) return;
			const win = spine.state.setAnimation(0, 'win', false);
			win.mixDuration = FROG_WIN.mix;
			win.timeScale = stateBetDerived.timeScale();
			spine.state.addAnimation(0, 'idle', true, 0).mixDuration = 0;
		},
		frogSad: () => {
			if (frogSteal.on) return;
			if (spine.state.getCurrent(0)?.animation?.name !== 'idle') {
				sleep.sigh();
				return;
			}
			spine.state.setAnimation(0, 'sad', false).mixDuration = FROG_SAD.mix;
			spine.state.addAnimation(0, 'idle', true, 0).mixDuration = 0;
		},
	});

	onDestroy(() => {
		onPad.spine = undefined;
		spine.state.clearTracks();
	});
</script>
