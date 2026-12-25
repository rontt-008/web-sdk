<script lang="ts" module>
	// Where each premium's idle was when its skeleton went, by its owner (its rawSymbol): a winner moves to the layer
	// over the frame (BoardWins), which makes its skeleton anew, and its hit goes on from there (SYMBOL_HIT_MIX)
	// instead of jumping to the still
	const idleLeft = new WeakMap<object, { time: number; at: number }>();
	const LEFT_FOR_MS = 500;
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
		oncomplete?: () => void;
	};

	// A symbol's skeleton (Symbol; art-source/letters-spine.py, premiums-spine.py):
	// - land, hit: once, at the spin's speed (turbo and a hurried spin play them faster), then oncomplete. The land ends and the hit starts
	//   and ends on the still symbol.
	// - idle (the premiums', the fly's): over and over from the still, always at its own speed.
	const props: Props = $props();
	const spine = getContextSpine();

	$effect(() => {
		const play = props.play;
		// (its symbol is another already, one without this: a finished round's set put on the board as the board is first drawn.
		// It goes right after this.)
		if (!play) return;
		untrack(() => {
			if (play === 'idle') {
				spine.state.setAnimation(0, 'idle', true);
				spine.update(0);
				return;
			}

			const left = play === 'hit' ? idleLeft.get(props.owner) : undefined;
			const goesOn = !!left && performance.now() - left.at < LEFT_FOR_MS;
			if (left && goesOn) {
				// (posed there now: the first frame drawn)
				spine.state.setAnimation(0, 'idle', true).trackTime = left.time;
				spine.update(0);
			}
			idleLeft.delete(props.owner);

			const entry = spine.state.setAnimation(0, play, props.loop ?? false);
			entry.mixDuration = goesOn ? SYMBOL_HIT_MIX : 0;
			entry.timeScale = spinPace();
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
