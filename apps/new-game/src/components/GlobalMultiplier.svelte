<script lang="ts" module>
	export type EmitterEventGlobalMultiplier =
		| {
				type: 'globalMultiplierUpdate';
				multiplier: number;
				// a hit doubled it: the next one slides in (else it just changes: a new spin's x1, a
				// resumed bonus)
				animate: boolean;
		  }
		// a FEATURE SPIN's starting multiplier (x16 to x32,768): counted up to from x1
		| { type: 'globalMultiplierRoll'; multiplier: number };

	import type { StoneColor } from './StoneText.svelte';

	// Each one's colour by how big it is (the user, 2026-12-19: "change these multiplier colors depending how
	// big they are"; all yellow before): yellow up to x4, then the big wins' ladder (BigWin's level colours,
	// so a colour means the same size there and here): green, orange, violet, red, gold. Up to each value
	// (inclusive), its colour; the old one and the see-through next one in their own, so the next one shows
	// the colour it will change to. HitWin's multiplier too.
	const COLOURS: [number, StoneColor][] = [
		[4, 'yellow'],
		[32, 'green'],
		[256, 'orange'],
		[2048, 'purple'],
		[16384, 'red'],
		[Infinity, 'gold'],
	];
	export const multiplierColour = (value: number) => COLOURS.find(([upTo]) => value <= upTo)![1];
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { cubicInOut } from 'svelte/easing';

	import { Container } from 'pixi-svelte';
	import { MainContainer } from 'components-layout';
	import { stateBetDerived } from 'state-shared';
	import { waitForTimeout } from 'utils-shared/wait';

	import { getContext } from '../game/context';
	import { MULTIPLIER_CAP } from '../game/betModes';
	import { boardNudgeY } from '../game/boardNudge.svelte';
	import StoneText from './StoneText.svelte';

	// The multiplier in the sign at the top of the board's frame (the user, 2026-12-16: "the game has a
	// yellow 1x multiplier on the top here that doubles every hit on the game"; "every spin it goes back to
	// 1, but for the bonuses its permanent"): stateGame.globalMultiplier and a ×, in the stone lettering
	// made yellow (StoneText color).
	// Kept simple (the user, 2026-12-19: "the multi is doing too much make it more simple and make the multi
	// show the next one as see through, when the multiplier doubles it switches to it and shows a new one,
	// the old one goes behind the current multi"; it charged, trembled, slammed in with a burst of leaves and
	// jolted the board): the current one in the middle, the next one (double it) small and see-through to its
	// right, and the one before it the same to its left. A hit slides them all one place left (SIGN.shift):
	// the next one grows into the middle as the current one shrinks to the left, the old one fading out past
	// it and a new next one fading in on the right; one sound. At the cap there is no next one.
	// A new spin's x1 (and a resumed bonus's) shows at once, with no old one.
	// A FEATURE SPIN starts it at x16 to x32,768 (the user, 2026-12-18: "a featurespin that gives a
	// guarantees a hit and a multiplier on the range 16 - 32768"): before its symbols drop, the sign counts
	// up from x1, sliding along a doubling at a time with a tick each (ROLL: `step` ms apart, the last
	// `slowLast` slowing to `slowest` ms), the last one at the hit's pace.

	const SIGN = {
		// the current one: its capitals' height (slot heights) and the most it may take across (slot widths)
		size: 0.85,
		room: 0.38,
		// the old one (left) and the next one (right): how far out (slot widths), how big, how see-through
		// (the user, 2026-12-19: "a bit more visible and bigger": was 0.5 and 0.35). Long ones (8192×) all
		// at their widest still leave a twentieth of the slot between them
		side: { x: 0.36, scale: 0.62, alpha: 0.55 },
		// how much further out one fading in or out goes (slot widths)
		beyond: 0.12,
		// a hit's slide (ms before turbo)
		shift: 420,
	};
	const ROLL = { step: 90, slowLast: 4, slowest: 260 };

	const context = getContext();
	const slot = $derived(context.stateGameDerived.frameSlotLayout());

	// what the sign shows, each at its place: -1 the old one, 0 the current one, 1 the next one, 2 one
	// coming in; while they slide they are `shift` (0 to 1) of a place further left
	type Shown = { id: number; value: number; place: number };
	let shown = $state<Shown[]>([]);
	let ids = 0;
	const shift = new Tween(0);
	// (a slide that a new x1 interrupts doesn't tidy up after itself)
	let generation = 0;

	const make = (value: number, place: number): Shown => ({ id: ids++, value, place });
	const nextOf = (value: number, place: number) =>
		value * 2 <= MULTIPLIER_CAP ? [make(value * 2, place)] : [];

	// at once, with no old one
	const show = (multiplier: number) => {
		generation++;
		shift.set(0, { duration: 0 });
		shown = [make(multiplier, 0), ...nextOf(multiplier, 1)];
		context.stateGame.globalMultiplier = multiplier;
	};

	// the next one slides into the middle (it is `multiplier`: the one shown is made it if it isn't, as
	// with a jump of more than a doubling)
	const slide = async (multiplier: number, ms: number) => {
		const ours = ++generation;
		const next = shown.find((item) => item.place === 1);
		shown = [
			...shown.filter((item) => item.place !== 1),
			next ? { ...next, value: multiplier } : make(multiplier, 1),
			...nextOf(multiplier, 2),
		];
		context.stateGame.globalMultiplier = multiplier;
		const duration = ms / stateBetDerived.timeScale();
		shift.set(1, { duration, easing: cubicInOut });
		await waitForTimeout(duration);
		if (ours !== generation) return;
		shown = shown
			.filter((item) => item.place > -1)
			.map((item) => ({ ...item, place: item.place - 1 }));
		shift.set(0, { duration: 0 });
	};

	show(context.stateGame.globalMultiplier);

	context.eventEmitter.subscribeOnMount({
		globalMultiplierUpdate: async ({ multiplier, animate }) => {
			if (multiplier === context.stateGame.globalMultiplier) return;
			if (!animate) {
				show(multiplier);
				return;
			}
			context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_multiplier_up' });
			await slide(multiplier, SIGN.shift);
		},
		globalMultiplierRoll: async ({ multiplier }) => {
			const timeScale = stateBetDerived.timeScale();
			show(1);
			const steps: number[] = [];
			for (let value = 2; value < multiplier; value *= 2) steps.push(value);
			for (const [i, value] of steps.entries()) {
				// (the last few ticks slow down towards the one it stops on)
				const fromEnd = steps.length - i;
				const slowing = Math.max(0, ROLL.slowLast - fromEnd + 1) / ROLL.slowLast;
				const wait = ROLL.step + (ROLL.slowest - ROLL.step) * slowing;
				context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_multiplier_update' });
				await slide(value, wait);
			}
			await waitForTimeout(ROLL.slowest / timeScale);
			context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_multiplier_up' });
			await slide(multiplier, SIGN.shift);
		},
	});

	// where one is drawn `at` places from the middle (with the slide): across, how big, how see-through
	const look = (at: number) => {
		const away = Math.abs(at);
		const side = Math.sign(at);
		if (away <= 1)
			return {
				x: at * SIGN.side.x * slot.width,
				scale: 1 + (SIGN.side.scale - 1) * away,
				alpha: 1 + (SIGN.side.alpha - 1) * away,
			};
		return {
			x: side * (SIGN.side.x + SIGN.beyond * (away - 1)) * slot.width,
			scale: SIGN.side.scale,
			alpha: Math.max(0, SIGN.side.alpha * (2 - away)),
		};
	};

	const y = $derived(slot.y + boardNudgeY() * context.stateGameDerived.boardLayout().scale);
</script>

<MainContainer>
	<!-- the one nearest the middle drawn over the others -->
	<Container x={slot.x} {y} sortableChildren>
		{#each shown as item (item.id)}
			{@const at = item.place - shift.current}
			{@const where = look(at)}
			{#if where.alpha > 0.005}
				<Container
					x={where.x}
					scale={where.scale}
					alpha={where.alpha}
					zIndex={Math.round(100 - Math.abs(at) * 10)}
				>
					<StoneText
						text={`${item.value}×`}
						size={slot.height * SIGN.size}
						maxWidth={slot.width * SIGN.room}
						color={multiplierColour(item.value)}
					/>
				</Container>
			{/if}
		{/each}
	</Container>
</MainContainer>
