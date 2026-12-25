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
	import PressToContinue from './PressToContinue.svelte';
	import Celebration from './Celebration.svelte';
	import GameText from './GameText.svelte';
	import WinTitle from './WinTitle.svelte';

	// The free spins' total: over the treasure chest under water (Celebration, as a big win of its level: BigWin; no chest for a total
	// of nothing) TOTAL WIN slams in in gold, the amount counting up under it in white, ticking a step higher as it goes
	// (startWinTicks), then kicking with a last burst (sfx_winlevel_end). A press finishes the count, then goes on. In board
	// units over the board's middle; times in ms, at the game's speed.
	const TITLE = { y: -SYMBOL_SIZE * 1.3, size: SYMBOL_SIZE * 0.75 };
	const AMOUNT = { y: -SYMBOL_SIZE * 0.15, size: SYMBOL_SIZE * 0.95 };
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
	const power = $derived(Math.min(1, 0.2 + 0.08 * level));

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

<!-- (in a container of its own, so it stays where it is among the screen's layers; a render group: see Win) -->
<Container isRenderGroup>
	<FadeContainer {show}>
		<Celebration
			{power}
			{bursts}
			accent="gold"
			chest={amount === 0 ? undefined : level >= 8 ? 'chestSS' : 'chestS'}
			fish={Math.max(0, level - 6)}
			centre={{ x: board.x, y: board.y }}
			scale={board.scale}
		>
			<MainContainer>
				<Container x={board.x} y={board.y} scale={board.scale}>
					<Container y={TITLE.y} scale={titleScale.current} alpha={titleAlpha.current}>
						<WinTitle
							text="TOTAL WIN"
							size={TITLE.size}
							maxWidth={BOARD_SIZES.width * 1.15}
							color="yellow"
						/>
					</Container>
					{#if counting}
						<Container y={AMOUNT.y} scale={amountScale.current}>
							<GameText
								maxWidth={BOARD_SIZES.width * 1.15}
								text={bookEventAmountToCurrencyString(countAmount, { counting: !done })}
								size={AMOUNT.size}
								color="white"
							/>
						</Container>
					{/if}
				</Container>
			</MainContainer>
		</Celebration>

		<PressToContinue onpress={() => (done ? oncomplete() : finish())} />
	</FadeContainer>
</Container>
