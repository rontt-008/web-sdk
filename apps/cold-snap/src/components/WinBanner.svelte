<script lang="ts">
	import { onMount } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn, cubicOut, linear } from 'svelte/easing';
	import { Container, Sprite } from 'pixi-svelte';
	import { MainContainer } from 'components-layout';
	import { stateBetDerived } from 'state-shared';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';
	import { waitForTimeout } from 'utils-shared/wait';

	import IceCelebration from './IceCelebration.svelte';
	import IceText from './IceText.svelte';
	import PressToContinue from './PressToContinue.svelte';
	import { getContext } from '../game/context';
	import { startWinTicks } from '../game/winSounds';
	import { FREE_SPIN_COUNTER_PICTURE as PICTURE, SYMBOL_SIZE } from '../game/constants';
	import type { WinLevelData } from '../game/winLevelMap';

	type Props = {
		// in book units (100 is the bet), as in the book's setWin
		amount: number;
		winLevelData: WinLevelData;
		// when it has gone (by itself after the count, or pressed on)
		oncomplete: () => void;
	};

	const props: Props = $props();
	const context = getContext();

	// A spin's win under a big win (under 15x), once its tumbles are done (2026-12-10: Engine, "The win
	// messages lack clarity and visual polish"; it was the amount alone counting up over the symbols): the
	// user's ice panel (the free spins counter's, art-source/fs-counter.py; the user, 2026-12-10, of a plate
	// of dark ice that was here: "these frames are not it") pops up in the middle of the board, WIN
	// (NICE WIN from 2x, GREAT WIN from 5x) on its blue inside over the amount, which counts up ticking
	// (startWinTicks) and kicks as it ends; from 2x a few shards of ice burst out behind it. It goes by
	// itself after a moment; a press finishes the count, then closes it. All in board units, over the
	// board's middle. Times in ms, at the game's speed.
	const LABELS: Record<string, string> = { nice: 'NICE WIN', substantial: 'GREAT WIN' };
	// the panel, round the board's middle (3 symbols wide, at the picture's own shape), and its inside
	const PANEL = { width: SYMBOL_SIZE * 3, height: (SYMBOL_SIZE * 3) / PICTURE.aspect, open: 300, from: 0.4 };
	const INSIDE = {
		x: PANEL.width * ((PICTURE.inside.left + PICTURE.inside.right) / 2 - 0.5),
		y: PANEL.height * (PICTURE.inside.top - 0.5),
		width: PANEL.width * (PICTURE.inside.right - PICTURE.inside.left),
		height: PANEL.height * (PICTURE.inside.bottom - PICTURE.inside.top),
	};
	// the lines' capitals' heights and their middles (of the inside's height), as on the free spins
	// counter; at most WIDE of the inside's width
	// (filling it: the user, 2026-12-10, "theres alot of free space fill it"; they were 0.3 and 0.56 symbols)
	const LABEL = { y: 0.22, size: SYMBOL_SIZE * 0.38 };
	const AMOUNT = { y: 0.64, size: SYMBOL_SIZE * 0.8 };
	const WIDE = 0.92;
	const POP = { delay: 90, ms: 330, from: 0.5 };
	const KICK = { ms: 360, to: 1.14 };
	const HOLD_MS = 650;
	const CLOSE_MS = 200;

	const timeScale = () => stateBetDerived.timeScale();
	const label = $derived(LABELS[props.winLevelData.alias] ?? 'WIN');
	const burstFrom = $derived(props.winLevelData.level >= 4);

	const open = new Tween(0);
	const alpha = new Tween(0);
	const textScale = new Tween(POP.from);
	const amountScale = new Tween(1);
	const count = new Tween(0, { easing: linear });
	let done = $state(false);
	let closed = false;
	let bursts = $state(0);
	let stopTicks = () => {};

	const countAmount = $derived(done ? props.amount : props.amount * cubicOut(count.current));

	const close = async () => {
		if (closed) return;
		closed = true;
		await alpha.set(0, { duration: CLOSE_MS / timeScale(), easing: cubicIn });
		props.oncomplete();
	};

	const finish = async () => {
		if (done) return;
		done = true;
		stopTicks();
		count.set(1, { duration: 0 });
		amountScale.set(KICK.to, { duration: (KICK.ms * 0.3) / timeScale(), easing: cubicOut });
		await waitForTimeout((KICK.ms * 0.3) / timeScale());
		amountScale.set(1, { duration: (KICK.ms * 0.7) / timeScale(), easing: cubicOut });
		await waitForTimeout(HOLD_MS / timeScale());
		close();
	};

	onMount(() => {
		context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_win_banner' });
		alpha.set(1, { duration: 120 / timeScale() });
		open.set(1, { duration: PANEL.open / timeScale(), easing: backOut });
		(async () => {
			await waitForTimeout(POP.delay / timeScale());
			if (burstFrom) bursts++;
			textScale.set(1, { duration: POP.ms / timeScale(), easing: backOut });
			stopTicks = startWinTicks(() => 1);
			await count.set(1, { duration: props.winLevelData.presentDuration / timeScale() });
			finish();
		})();
		return () => stopTicks();
	});

	const board = $derived(context.stateGameDerived.boardLayout());
</script>

<Container alpha={alpha.current}>
	<IceCelebration power={0.3} {bursts} whirl={false} centre={{ x: board.x, y: board.y }}>
		<MainContainer>
			<Container x={board.x} y={board.y} scale={board.scale}>
				<Container scale={PANEL.from + (1 - PANEL.from) * open.current}>
					<Sprite
						key="freeSpinCounter"
						x={-PANEL.width / 2}
						y={-PANEL.height / 2}
						width={PANEL.width}
						height={PANEL.height}
					/>
					<Container x={INSIDE.x} y={INSIDE.y} scale={textScale.current}>
						<IceText
							y={INSIDE.height * LABEL.y}
							text={label}
							size={LABEL.size}
							maxWidth={INSIDE.width * WIDE}
							color="snow"
						/>
						<Container y={INSIDE.height * AMOUNT.y} scale={amountScale.current}>
							<IceText
								maxWidth={INSIDE.width * WIDE}
								text={bookEventAmountToCurrencyString(countAmount, { counting: !done })}
								size={AMOUNT.size}
							/>
						</Container>
					</Container>
				</Container>
			</Container>
		</MainContainer>
	</IceCelebration>
</Container>

<PressToContinue showText={false} onpress={() => (done ? close() : finish())} />
