<script lang="ts">
	import { onDestroy } from 'svelte';
	import { getContextSpine } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	type Props = {
		// the latest win reaction asked for (Mascot): each new one plays one, if he is in his idle (or sighing
		// at a spin that won nothing)
		win?: number;
		// the latest no-win reaction asked for (Mascot): each new id plays one if he is in his idle, calling
		// started() as it does
		noWin?: { id: number; started: () => void };
		// the latest shocked reaction asked for (Mascot): each new id plays one, and done() is called when it
		// ends
		shocked?: { id: number; done: () => void };
		// the latest return to his idle asked for (Mascot): each new one ends his shocked pose at once
		idle?: number;
	};

	const props: Props = $props();
	const spine = getContextSpine();

	// The mascot's skeleton (Mascot, art-source/mascot-spine.py): his `idle` loop (6 s, the .blend's speed),
	// over and over.
	//
	// A win (the user, 2026-12-20: "add this animation to the mascot when you get a win") plays `big_win`
	// once from his idle (6 s, the user's mushroom_mascot_big_win.blend: a double take at the win, a smirk
	// round his cigarette, puffed up proud, a long drag and a slow nod), at the .blend's speed as the idle
	// is, blended in from wherever the idle is over MIX. It ends exactly on the idle's first frame, so the
	// idle carries on from it with no blend. Only from his idle, or over his no-win sigh (a win matters
	// more): asked for again while it plays (the spin's next hit), or while he is shocked, he carries on
	// with the one he is in.
	//
	// A spin that wins nothing (the user, 2026-12-21: "add this animation to the character and trigger
	// when a dead spin"; Mascot decides how often) plays `no_win` once from his idle (6 s, the user's
	// mushroom_mascot_no_win.blend: a drag, an eye roll, a sigh of smoke puffs out of the corner of his
	// mouth, a flat look at you, back to the reels), like big_win: the .blend's speed, blended in over MIX,
	// ending exactly on the idle's first frame. Not over another reaction (asked for then: not played).
	//
	// The bonus won (the user, 2026-12-20: "and the shocked one when u get a bonus") plays `shocked` once
	// (5 s, the user's mushroom_mascot_shocked.blend: his jaw drops, the cigarette falls out of his mouth
	// onto the ground, he stares at it, pulls himself together and looks round to check nobody saw), at
	// the game's speed (done() as it ends or is cut off), taking over from whatever he is doing. Its flinch
	// starts at once, so it blends in over only SHOCK_MIX. It ends on a pose (the cigarette on the ground,
	// not in his mouth), held till a return to his idle is asked for: under the transition's black
	// (bookEventHandlerMap freeSpinTrigger, which since 2026-12-21 doesn't wait for the shock: it may still
	// be playing then, and is cut off), so his cigarette is back in his mouth unseen. (Every
	// animation keys all his parts at its start, so nothing of the one before lingers.)
	const MIX = 0.3;
	const SHOCK_MIX = 0.1;

	spine.state.setAnimation(0, 'idle', true);

	const playing = () => spine.state.getCurrent(0)?.animation?.name;

	let waiting: (() => void)[] = [];
	const finish = () => {
		const done = waiting;
		waiting = [];
		done.forEach((resolve) => resolve());
	};

	// the win (see the top)
	let won = props.win ?? 0;
	$effect(() => {
		const request = props.win ?? 0;
		if (request === won) return;
		won = request;
		if (playing() !== 'idle' && playing() !== 'no_win') return;
		spine.state.setAnimation(0, 'big_win', false).mixDuration = MIX;
		spine.state.addAnimation(0, 'idle', true, 0).mixDuration = 0;
	});

	// the sigh at a spin that won nothing (see the top)
	let sighed = props.noWin?.id ?? 0;
	$effect(() => {
		const request = props.noWin;
		if (!request || request.id === sighed) return;
		sighed = request.id;
		if (playing() !== 'idle') return;
		spine.state.setAnimation(0, 'no_win', false).mixDuration = MIX;
		spine.state.addAnimation(0, 'idle', true, 0).mixDuration = 0;
		request.started();
	});

	// the shock (see the top): asked for again while it plays it carries on (done as it ends); while its
	// end is held, done at once
	let shook = props.shocked?.id ?? 0;
	let held = false;
	$effect(() => {
		const request = props.shocked;
		if (!request || request.id === shook) return;
		shook = request.id;
		waiting.push(request.done);
		if (playing() === 'shocked') {
			if (held) finish();
			return;
		}
		held = false;
		const entry = spine.state.setAnimation(0, 'shocked', false);
		entry.mixDuration = SHOCK_MIX;
		entry.timeScale = stateBetDerived.timeScale();
		entry.listener = {
			complete: () => {
				held = true;
				finish();
			},
			interrupt: finish,
		};
	});

	let idled = props.idle ?? 0;
	$effect(() => {
		const request = props.idle ?? 0;
		if (request === idled) return;
		idled = request;
		if (playing() !== 'shocked') return;
		held = false;
		spine.state.setAnimation(0, 'idle', true).mixDuration = 0;
	});

	// (taken off the screen while it plays: the game isn't kept waiting)
	onDestroy(() => {
		finish();
		spine.state.clearTracks();
	});
</script>
