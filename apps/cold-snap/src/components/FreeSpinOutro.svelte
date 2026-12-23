<script lang="ts" module>
	import type { WinLevelData } from '../game/winLevelMap';

	export type EmitterEventFreeSpinOutro =
		| { type: 'freeSpinOutroShow' }
		| { type: 'freeSpinOutroHide' }
		| { type: 'freeSpinOutroCountUp'; amount: number; winLevelData: WinLevelData };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut, cubicOut, linear } from 'svelte/easing';
	import { Container } from 'pixi-svelte';
	import { FadeContainer } from 'components-pixi';
	import { MainContainer } from 'components-layout';
	import { stateBetDerived } from 'state-shared';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';
	import { waitForResolve, waitForTimeout } from 'utils-shared/wait';

	import { getContext } from '../game/context';
	import { startWinTicks } from '../game/winSounds';
	import { BOARD_SIZES, SYMBOL_SIZE } from '../game/constants';
	import IceCelebration from './IceCelebration.svelte';
	import IceText from './IceText.svelte';
	import PressToContinue from './PressToContinue.svelte';

	// The free spins' total (2026-12-10, after Engine's "The win messages lack clarity and visual polish";
	// it was TOTAL WIN and the amount counting up over a dimmed game): the game's cold backdrop
	// (IceCelebration, stronger the bigger the total) with TOTAL WIN slamming in in gold, the amount
	// counting up under it, ticking a step higher as it goes (startWinTicks), then kicking with a last burst
	// of ice (sfx_winlevel_end). A press finishes the count, then goes on (the snowy gale takes it away). In
	// board units over the board's middle; times in ms, at the game's speed.
	const TITLE = { y: -SYMBOL_SIZE * 0.95, size: SYMBOL_SIZE * 0.6 };
	const AMOUNT = { y: SYMBOL_SIZE * 0.25, size: SYMBOL_SIZE * 0.95 };
	const SLAM = { ms: 420, from: 1.8 };
	const KICK = { ms: 500, to: 1.16 };
	// how long it counts: longer the bigger the total's level (the math's endFeature levels, 1-10)
	const countMs = (level: number) => Math.min(8000, 1500 + 750 * (level - 1));

	const context = getContext();
	const timeScale = () => stateBetDerived.timeScale();

	let show = $state(false);
	let amount = $state(0);
	let level = $state(1);
	let counting = $state(false);
	let done = $state(false);
	let bursts = $state(0);
	let oncomplete = $state(() => {});
	let stopTicks = () => {};

	const count = new Tween(0, { easing: linear });
	const titleScale = new Tween(1);
	const titleAlpha = new Tween(0);
	const amountScale = new Tween(1);
	const board = $derived(context.stateGameDerived.boardLayout());
	const countAmount = $derived(done ? amount : amount * cubicOut(count.current));
	const power = $derived(Math.min(1, 0.4 + 0.07 * (level - 1)) * (done ? 1 : 0.85));

	const finish = async () => {
		if (done || !counting) return;
		done = true;
		stopTicks();
		count.set(1, { duration: 0 });
		bursts++;
		context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_winlevel_end' });
		amountScale.set(KICK.to, { duration: (KICK.ms * 0.3) / timeScale(), easing: cubicOut });
		await waitForTimeout((KICK.ms * 0.3) / timeScale());
		amountScale.set(1, { duration: (KICK.ms * 0.7) / timeScale(), easing: cubicOut });
	};

	context.eventEmitter.subscribeOnMount({
		freeSpinOutroShow: () => {
			show = true;
			done = false;
			counting = false;
			count.set(0, { duration: 0 });
			titleAlpha.set(0, { duration: 0 });
		},
		freeSpinOutroHide: async () => {
			show = false;
			stopTicks();
		},
		freeSpinOutroCountUp: async (emitterEvent) => {
			amount = emitterEvent.amount;
			level = emitterEvent.winLevelData.level;
			counting = true;
			titleScale.set(SLAM.from, { duration: 0 });
			titleScale.set(1, { duration: SLAM.ms / timeScale(), easing: backOut });
			titleAlpha.set(1, { duration: (SLAM.ms * 0.4) / timeScale() });
			waitForTimeout((SLAM.ms * 0.35) / timeScale()).then(() => bursts++);
			stopTicks = startWinTicks(() => 1 + Math.floor(count.current * 4.99));
			count.set(1, { duration: countMs(level) / timeScale() }).then(() => finish());
			await waitForResolve((resolve) => (oncomplete = resolve));
		},
	});
</script>

<!-- (in a container of its own, so it stays under the snowy gale that takes it away) -->
<Container>
	<FadeContainer {show}>
		<IceCelebration
			{power}
			{bursts}
			dim={0.75}
			accent={0xffcf5a}
			centre={{ x: board.x, y: board.y }}
		>
			<MainContainer>
				<Container x={board.x} y={board.y} scale={board.scale}>
					<Container y={TITLE.y} scale={titleScale.current} alpha={titleAlpha.current}>
						<IceText text="TOTAL WIN" size={TITLE.size} color="gold" />
					</Container>
					{#if counting}
						<Container y={AMOUNT.y} scale={amountScale.current}>
							<IceText
								maxWidth={BOARD_SIZES.width * 1.15}
								text={bookEventAmountToCurrencyString(countAmount, { counting: !done })}
								size={AMOUNT.size}
							/>
						</Container>
					{/if}
				</Container>
			</MainContainer>
		</IceCelebration>

		<PressToContinue onpress={() => (done ? oncomplete() : finish())} />
	</FadeContainer>
</Container>
