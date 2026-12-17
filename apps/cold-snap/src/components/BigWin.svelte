<script lang="ts">
	import { onMount } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn, cubicOut, linear } from 'svelte/easing';
	import { Container } from 'pixi-svelte';
	import { MainContainer } from 'components-layout';
	import { stateBetDerived } from 'state-shared';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';
	import { waitForTimeout } from 'utils-shared/wait';

	import IceCelebration from './IceCelebration.svelte';
	import IceText from './IceText.svelte';
	import PressToContinue from './PressToContinue.svelte';
	import { getContext } from '../game/context';
	import { startWinTicks } from '../game/winSounds';
	import { BOARD_SIZES, SYMBOL_SIZE } from '../game/constants';
	import type { IceColor } from '../game/iceColors';
	import type { BigWinTierSoundName } from '../game/sound';

	type Props = {
		// in book units (100 is the bet), as in the book's setWin
		amount: number;
		// its win level (6 BIG to 10 MAX, see winLevelMap)
		level: number;
		// when it has gone (pressed on, or by itself a while after the count)
		oncomplete: () => void;
	};

	const props: Props = $props();
	const context = getContext();

	// A big win (15x the bet or more; 2026-12-10, after Engine rejected the game: "The win messages lack
	// clarity and visual polish", "missing animations and it's kinda flat experience"; it was the amount
	// counting up in silence under BIG WIN over a dimmed screen). RuneFall's BigWin in ice: the game's cold
	// backdrop (IceCelebration: a glow and a frost star, snow, ice whirling round the middle) and the win
	// counting up under its name, ticking (startWinTicks, a step higher each level). The name climbs as the
	// count passes each level, BIG WIN up to the round's own, slamming in each time in its own colour of the
	// ice font with a shake, a burst of ice in that colour and its sting (sfx_bigwin_tier_k); the whirl
	// grows with it (a row of five snow crystals under the amount, lighting one a level, was taken out: the
	// user, 2026-12-10, "i dont like these"). When the count ends the amount kicks, the ice bursts once more
	// (sfx_winlevel_end). A press skips to the end of the count, then closes; it closes by itself a moment
	// after the count (for autoplay). Where each level starts is the math's (its win levels, in book
	// units). In board units over the board's middle; times in ms, at the game's speed.
	type Tier = { level: number; text: string; from: number; color?: IceColor; accent: number };
	const TIERS: Tier[] = [
		{ level: 6, text: 'BIG WIN', from: 15 * 100, accent: 0x7fd0ff },
		{ level: 7, text: 'SUPER WIN', from: 30 * 100, color: 'violet', accent: 0xb68cff },
		{ level: 8, text: 'MEGA WIN', from: 50 * 100, color: 'gold', accent: 0xffcf5a },
		{ level: 9, text: 'EPIC WIN', from: 100 * 100, color: 'red', accent: 0xff8080 },
		{ level: 10, text: 'MAX WIN', from: 25000 * 100, color: 'gold', accent: 0xfff0b8 },
	];

	const STEP_MS = 1800;
	const SLAM = { ms: 420, from: 1.9 };
	const SHAKE = { ms: 380, reach: SYMBOL_SIZE * 0.05, rate: 0.09 };
	const KICK = { ms: 500, to: 1.16 };
	const HOLD_MS = 1800;
	const CLOSE_MS = 260;
	const TITLE = { y: -SYMBOL_SIZE * 0.75, size: SYMBOL_SIZE * 0.8 };
	const AMOUNT = { y: SYMBOL_SIZE * 0.5, size: SYMBOL_SIZE * 0.95 };

	const timeScale = () => stateBetDerived.timeScale();

	// the levels the count climbs through, each with the amounts it counts between
	const steps = $derived.by(() => {
		const climb = TIERS.filter((tier) => tier.level <= props.level);
		const tiers = climb.length ? climb : [TIERS[0]];
		return tiers.map((tier, index) => {
			const start = index === 0 ? 0 : Math.min(tier.from, props.amount);
			const end =
				index === tiers.length - 1 ? props.amount : Math.min(tiers[index + 1].from, props.amount);
			return { ...tier, start, end: Math.max(start, end) };
		});
	});

	// how far the count is, from 0 to steps.length, one for each level
	const count = new Tween(0, { easing: linear });
	let done = $state(false);
	let closed = false;
	const stepIndex = $derived(Math.min(Math.floor(count.current), steps.length - 1));
	const step = $derived(steps[stepIndex]);
	const countAmount = $derived.by(() => {
		if (done) return props.amount;
		// slowing into the end of each level, before the next name slams in
		const within = cubicOut(Math.min(1, count.current - stepIndex));
		return step.start + (step.end - step.start) * within;
	});

	let bursts = $state(0);
	const power = $derived(done ? 1 : 0.45 + (0.55 * stepIndex) / (TIERS.length - 1));

	const titleScale = new Tween(1);
	const titleAlpha = new Tween(1);
	const shake = new Tween(0);
	const amountScale = new Tween(1);
	const alpha = new Tween(0);
	let stopTicks = () => {};

	// the name slams in whenever the level changes
	let shownStep = -1;
	$effect(() => {
		const index = stepIndex;
		if (index === shownStep) return;
		shownStep = index;
		titleScale.set(SLAM.from, { duration: 0 });
		titleAlpha.set(0, { duration: 0 });
		titleScale.set(1, { duration: SLAM.ms / timeScale(), easing: backOut });
		titleAlpha.set(1, { duration: (SLAM.ms * 0.4) / timeScale() });
		// the shake as it lands, and its burst
		waitForTimeout((SLAM.ms * 0.35) / timeScale()).then(() => {
			shake.set(1, { duration: 0 });
			shake.set(0, { duration: SHAKE.ms / timeScale(), easing: cubicOut });
			bursts++;
		});
		context.eventEmitter.broadcast({
			type: 'soundOnce',
			name: `sfx_bigwin_tier_${index + 1}` as BigWinTierSoundName,
		});
	});

	const close = async () => {
		if (closed) return;
		closed = true;
		stopTicks();
		await alpha.set(0, { duration: CLOSE_MS / timeScale(), easing: cubicIn });
		props.oncomplete();
	};

	const finish = async () => {
		if (done) return;
		done = true;
		stopTicks();
		count.set(steps.length, { duration: 0 });
		bursts++;
		context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_winlevel_end' });
		amountScale.set(KICK.to, { duration: (KICK.ms * 0.3) / timeScale(), easing: cubicOut });
		await waitForTimeout((KICK.ms * 0.3) / timeScale());
		amountScale.set(1, { duration: (KICK.ms * 0.7) / timeScale(), easing: cubicOut });
		await waitForTimeout(HOLD_MS / timeScale());
		close();
	};

	onMount(() => {
		alpha.set(1, { duration: 200 / timeScale() });
		stopTicks = startWinTicks(() => stepIndex + 1, 85);
		(async () => {
			await count.set(steps.length, { duration: (STEP_MS * steps.length) / timeScale() });
			finish();
		})();
		return () => stopTicks();
	});

	const board = $derived(context.stateGameDerived.boardLayout());
	// no wider than the screen (in board units), nor much wider than the board
	const maxWidth = $derived.by(() => {
		const main = context.stateLayoutDerived.mainLayout();
		const screen = context.stateLayoutDerived.canvasSizes().width / main.scale / board.scale;
		return Math.min(BOARD_SIZES.width * 1.25, screen * 0.92);
	});
	// the shake: a quick judder, dying away
	const shakeAt = $derived.by(() => {
		const t = performance.now();
		const reach = SHAKE.reach * shake.current;
		return { x: reach * Math.sin(t * SHAKE.rate * 1.3), y: reach * Math.cos(t * SHAKE.rate) };
	});
</script>

<Container alpha={alpha.current}>
	<IceCelebration
		{power}
		{bursts}
		dim={0.78}
		accent={step.accent}
		centre={{ x: board.x, y: board.y }}
	>
		<MainContainer>
			<Container x={board.x + shakeAt.x * board.scale} y={board.y + shakeAt.y * board.scale} scale={board.scale}>
				<Container y={TITLE.y} scale={titleScale.current} alpha={titleAlpha.current}>
					<IceText text={step.text} size={TITLE.size} {maxWidth} color={step.color} />
				</Container>

				<Container y={AMOUNT.y} scale={amountScale.current}>
					<IceText
						text={bookEventAmountToCurrencyString(countAmount, { counting: !done })}
						size={AMOUNT.size}
						{maxWidth}
					/>
				</Container>
			</Container>
		</MainContainer>
	</IceCelebration>
</Container>

<PressToContinue onpress={() => (done ? close() : finish())} />
