<script lang="ts">
	import { onDestroy } from 'svelte';
	import { getContextSpine } from 'pixi-svelte';

	import { BIRD } from '../game/constants';

	type Props = {
		// where its flight in starts, in the skeleton's units from where it hovers before it lands (Bird:
		// off the screen's left edge)
		from: { x: number; y: number };
		// it has landed already: it just stands there
		landed: boolean;
		// its feet touch the snow (BIRD.touchdown into its landing)
		ontouchdown: () => void;
		// its landing is over
		onlanded: () => void;
		// how near the ground it is, 0 (flying) to 1 (its feet on it): its shadow (Bird)
		onnear: (near: number) => void;
	};

	const props: Props = $props();
	const spine = getContextSpine();

	// The bird's skeleton (Bird, art-source/bird-spine.py), its three animations one after the other with
	// no mixing, as made (each starts exactly where the one before ends): `fly`, the flying bird hovering
	// up and to the left of the skeleton's origin; `land` (2.5 s), from the start of the fly loop, it comes
	// down, folds up and becomes the standing bird on the origin; `idle`, standing (6 s loop). Its flight in
	// is the fly loop's last BIRD.flight.seconds (its wingbeats go on into the landing's), the whole
	// skeleton moved meanwhile from `from` to where it hovers: across, slowing to a stop, and down from
	// higher up, levelling out sooner. It's moved by the fly loop's own clock, so it gets there just as the
	// loop comes round and the landing starts. The flight and the landing are played BIRD.flight.speed
	// times as fast as made, the idle as made. Its feet touch the snow BIRD.touchdown into the landing
	// (seconds as made): ontouchdown, once. Standing, it blinks now and then (BIRD.blink; the user,
	// 2026-12-07: "while the idle animation can u make him blink"): its `blink` (its eyelids, painted by
	// art-source/bird-spine.py) on track 1, over the idle. How near the ground it is (onnear, for its
	// shadow): none while it flies, coming in over its landing till its feet touch the snow, then all.
	let blinkTimer: ReturnType<typeof setTimeout> | undefined;
	const blinkLater = () => {
		const { from, to, twice, again } = BIRD.blink;
		blinkTimer = setTimeout(
			() => {
				spine.state.setAnimation(1, 'blink', false);
				if (Math.random() < twice) spine.state.addAnimation(1, 'blink', false, again);
				blinkLater();
			},
			from + Math.random() * (to - from),
		);
	};

	if (props.landed) {
		spine.state.setAnimation(0, 'idle', true);
		blinkLater();
		props.onnear(1);
	} else {
		const { speed } = BIRD.flight;
		const fly = spine.state.setAnimation(0, 'fly', true);
		const loop = fly.animation?.duration ?? 0;
		const seconds = Math.min(BIRD.flight.seconds, loop);
		fly.trackTime = loop - seconds;
		fly.timeScale = speed;
		const land = spine.state.addAnimation(0, 'land', false, 0);
		land.timeScale = speed;
		land.listener = {
			complete: () => {
				props.onlanded();
				blinkLater();
			},
		};
		spine.state.addAnimation(0, 'idle', true, 0);

		let touched = false;
		let near = -1;
		spine.beforeUpdateWorldTransforms = () => {
			const current = spine.state.getCurrent(0);
			const nearNow =
				current === fly
					? 0
					: current === land
						? Math.min(1, land.trackTime / BIRD.touchdown) ** 2
						: 1;
			if (nearNow !== near) props.onnear((near = nearNow));
			const left = current === fly ? Math.max(0, (loop - fly.trackTime) / seconds) : 0;
			spine.skeleton.x = props.from.x * left ** 2;
			spine.skeleton.y = props.from.y * left ** 3;
			if (!touched && current === land && land.trackTime >= BIRD.touchdown) {
				touched = true;
				props.ontouchdown();
			}
		};
	}

	onDestroy(() => {
		clearTimeout(blinkTimer);
		spine.beforeUpdateWorldTransforms = () => {};
		spine.state.clearTracks();
	});
</script>
