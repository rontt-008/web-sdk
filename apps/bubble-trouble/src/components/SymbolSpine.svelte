<script lang="ts" module>
	// Where each symbol's idle was when its skeleton went, by its owner (its rawSymbol): a winner moves to the layer
	// over the frame (BoardWins), which makes its skeleton anew, and its hit goes on from there (SYMBOL_HIT_MIX)
	// instead of jumping to the still
	const idleLeft = new WeakMap<object, { time: number; at: number }>();
	const LEFT_FOR_MS = 500;
	// (s) into an idle that starts anywhere (loose)
	const IDLE_MIX = 0.3;
</script>

<script lang="ts">
	import { untrack } from 'svelte';
	import { getContextSpine } from 'pixi-svelte';

	import { SYMBOL_HIT_MIX } from '../game/constants';
	import { spinPace } from '../game/hurry.svelte';

	type Props = {
		play?: 'land' | 'idle' | 'hit';
		owner: object;
		// when its land began (performance.now()), if before now
		startedAt?: number;
		loop?: boolean;
		// so far into the hit it starts (s), and another number for each new hit of one that stays where it is (Wilds)
		from?: number;
		turn?: number;
		// its idle starts anywhere in it, so that several don't all blink at once: the WILDs, which are there spin after spin
		loose?: boolean;
		oncomplete?: () => void;
	};

	// A symbol's skeleton (Symbol, WildSprite; art-source/premiums-spine.py, letters-spine.py, wild-spine.py, fs-spine.py), played as
	// Swamp Fever's are:
	// - land, hit: once, at the spin's speed (turbo and a hurried spin play them faster), then oncomplete. The land ends and the hit starts
	//   and ends on the still symbol.
	// - idle (the premiums, the WILD, the chests): over and over from the still, always at its own speed.
	const props: Props = $props();
	const spine = getContextSpine();

	$effect(() => {
		const play = props.play;
		void props.turn;
		// (its symbol is another already, one without this: a finished round's set put on the board as the board is first drawn.
		// It goes right after this.)
		if (!play) return;
		untrack(() => {
			// (it is there already: what it does now takes over from what it did)
			const current = props.loose ? spine.state.getCurrent(0) : null;
			if (play === 'idle') {
				const entry = spine.state.setAnimation(0, 'idle', true);
				if (props.loose) entry.trackTime = Math.random() * entry.animationEnd;
				if (current) entry.mixDuration = IDLE_MIX;
				else spine.update(0);
				return;
			}

			const left = play === 'hit' && !current ? idleLeft.get(props.owner) : undefined;
			const goesOn = !!current || (!!left && performance.now() - left.at < LEFT_FOR_MS);
			if (left && goesOn) {
				// (posed there now: the first frame drawn)
				spine.state.setAnimation(0, 'idle', true).trackTime = left.time;
				spine.update(0);
			}
			idleLeft.delete(props.owner);

			const entry = spine.state.setAnimation(0, play, props.loop ?? false);
			entry.mixDuration = goesOn ? SYMBOL_HIT_MIX : 0;
			entry.timeScale = spinPace();
			if (props.from) entry.trackTime = props.from;
			if (play === 'land' && props.startedAt !== undefined) {
				entry.trackTime = ((performance.now() - props.startedAt) / 1000) * entry.timeScale;
			}
			entry.listener = { complete: () => props.oncomplete?.() };
			// (in its first pose from the first frame it is drawn; not when it goes on from the idle's: Spine drops a mix
			// that is posed before it has begun)
			if (!goesOn) spine.update(0);
		});
	});

	// (hurried on its way)
	$effect(() => {
		const pace = spinPace();
		const current = spine.state.getCurrent(0);
		if (current && current.animation?.name !== 'idle') current.timeScale = pace;
	});

	$effect(() => () => {
		const current = spine.state.getCurrent(0);
		if (current?.animation?.name !== 'idle') return;
		idleLeft.set(props.owner, { time: current.getAnimationTime(), at: performance.now() });
	});
</script>
