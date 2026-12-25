<script lang="ts">
	import { onDestroy } from 'svelte';
	import { getContextSpine } from 'pixi-svelte';

	import type { Cheer } from '../game/cheer.svelte';
	import { CHEER } from '../game/constants';
	import { playOnTop } from '../game/playOnTop';

	// The bunny celebrating a win (game/cheer: `cheers`; constants CHEER) on top of his idle: he dances (`groove`), wilder
	// once it is a good one (`rave`) and faster the better it gets. Both dances go on together, to the same beat, each as
	// much as it is in, so he goes from the one to the other in step. As `ends` goes up the dance goes out under what he does
	// then (`end`, faster if it would take longer than `time`). With no win any more (`on`) he plays the rest of that out
	// fast. pace: how long things take (payout pace). onhop: each frame, how high he is off the floor (his skeleton's
	// units), for his shadow.
	type Props = { cheers: Cheer; pace?: number; onhop?: (high: number) => void };
	const props: Props = $props();

	const TRACK = { groove: 5, rave: 6, arms: 7, end: 8 };
	const ADD = 3; // Spine's MixBlend.add
	// what he turns round in his somersault, from between his feet (art-source/bunny-motion.py `flip`)
	const MIDDLE = { x: -40, y: 650 };
	const UP_BY = 0.1;
	const spine = getContextSpine();
	const root = spine.skeleton.getRootBone();

	// how much of the dance is in, how much of that is the wild one (0 to 1 each), and what plays now
	let danced = 0;
	let wild = 0;
	let dances: ReturnType<typeof loop>[] = [];
	let arms = '';
	let end: ReturnType<typeof playOnTop> | null = null;
	let last = performance.now();

	const loop = (track: number, name: string) => {
		const entry = spine.state.setAnimation(track, name, true);
		entry.mixBlend = ADD;
		return entry;
	};
	const stop = () => {
		[TRACK.groove, TRACK.rave, TRACK.arms].forEach((track) => spine.state.clearTrack(track));
		dances = [];
		arms = '';
		wild = 0;
	};
	// the arms he holds up are other pictures, which can't come in bit by bit (the bunny on the cloud has none of them)
	const raise = (name: string) => {
		if (name === arms || !spine.skeleton.data.findAnimation(name || 'armUp')) return;
		spine.state.clearTrack(TRACK.arms);
		if (name) loop(TRACK.arms, name);
		arms = name;
	};
	const leftOf = (entry: ReturnType<typeof playOnTop>) => entry.animationEnd - entry.trackTime; // (s)
	const towards = (value: number, goal: number, by: number) =>
		value < goal ? Math.min(goal, value + by) : Math.max(goal, value - by);
	const soft = (u: number) => u * u * (3 - 2 * u);

	const step = () => {
		const pace = props.pace ?? 1;
		const now = performance.now();
		const time = Math.min(50, now - last) / pace;
		last = now;

		const { on: won, dancing, heat } = props.cheers;
		if (spine.state.getCurrent(TRACK.end) !== end) end = null;
		if (end && !won) end.timeScale = Math.max(end.timeScale, (1000 * leftOf(end)) / CHEER.rest);
		const on = dancing && !end;
		danced = towards(danced, on ? 1 : 0, time / (on ? CHEER.in : CHEER.out));
		if (danced) {
			if (!dances.length) dances = [loop(TRACK.groove, 'groove'), loop(TRACK.rave, 'rave')];
			if (on) wild = towards(wild, heat >= CHEER.wild ? 1 : 0, time / CHEER.wilder);
			const [groove, rave] = dances;
			groove.alpha = soft(danced) * (1 - soft(wild));
			rave.alpha = soft(danced) * soft(wild);
			const tempo = 1 + CHEER.tempo * Math.max(0, heat - CHEER.wild + 1);
			groove.timeScale = rave.timeScale = tempo / Math.sqrt(pace);
			// (what is at its end has them up itself, if at all, from UP_BY s on)
			if (!end || end.trackTime > UP_BY) raise(danced < 0.5 ? '' : wild < 0.5 ? 'armUp' : 'armsUp');
		} else if (dances.length) stop();

		const turned = (root?.rotation ?? 0) * (Math.PI / 180);
		const high = (root?.y ?? 0) - MIDDLE.y * (1 - Math.cos(turned)) + MIDDLE.x * Math.sin(turned);
		props.onhop?.(Math.max(0, high));
	};
	const before = spine.beforeUpdateWorldTransforms;
	spine.beforeUpdateWorldTransforms = (object) => {
		before(object);
		step();
	};
	onDestroy(() => {
		spine.beforeUpdateWorldTransforms = before;
		stop();
		spine.state.setEmptyAnimation(TRACK.end, 0);
	});

	let seen = props.cheers.ends;
	$effect.pre(() => {
		const { ends, end: name, time } = props.cheers;
		if (ends > seen && name) {
			// (one still on its way out goes out under it)
			const going = !!spine.state.getCurrent(TRACK.end)?.animation?.duration;
			end = playOnTop(spine, TRACK.end, name);
			end.timeScale = Math.max(1 / (props.pace ?? 1), (1000 * leftOf(end)) / time);
			if (going) end.mixDuration = 0.15;
		}
		seen = ends;
	});
</script>
