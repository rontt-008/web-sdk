<script lang="ts" module>
	export type EmitterEventFreeSpinsAdded = { type: 'freeSpinsAdded'; spins: number };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';

	import { stateBetDerived } from 'state-shared';
	import { Container } from 'pixi-svelte';
	import { CanvasSizeRectangle, MainContainer, OnPressFullScreen } from 'components-layout';
	import { FadeContainer } from 'components-pixi';
	import { OnHotkey } from 'components-shared';
	import { waitForResolve, waitForTimeout } from 'utils-shared/wait';

	import { getContext } from '../game/context';
	import { BOARD_SIZES, FREE_SPINS_ADDED, TEXT_SIZE } from '../game/constants';
	import GameText from './GameText.svelte';

	// More chests landed in the free spins: how many spins they add pops up over the board (the user, 2026-12-24: "make the screen
	// say the number of spins u get when retrigger/ 3fs symbols in bonus"), as the intro says how many there are to start with
	// (FreeSpinIntro). It goes by itself, sooner if it is pressed; the round goes on then.
	const context = getContext();
	const board = $derived(context.stateGameDerived.boardLayout());
	const { popMs, staysMs, fadeMs } = FREE_SPINS_ADDED;

	let show = $state(false);
	let spins = $state(0);
	const pop = new Tween(0);
	let goOn = () => {};
	// (a press meant for the reels, just before, doesn't take it away unread)
	const onpress = () => {
		if (pop.current >= 1) goOn();
	};

	context.eventEmitter.subscribeOnMount({
		freeSpinsAdded: async (emitterEvent) => {
			const pace = stateBetDerived.timeScale();
			spins = emitterEvent.spins;
			show = true;
			pop.set(0, { duration: 0 });
			pop.set(1, { duration: popMs / pace, easing: backOut });
			await Promise.race([
				waitForTimeout(staysMs / pace),
				waitForResolve((resolve) => (goOn = resolve)),
			]);
			show = false;
		},
	});
</script>

<FadeContainer {show} duration={fadeMs}>
	<CanvasSizeRectangle backgroundColor={0x000000} backgroundAlpha={0.6} />

	<MainContainer>
		<Container x={board.x} y={board.y} scale={board.scale * pop.current}>
			<GameText y={-TEXT_SIZE * 0.32} text={`+${spins}`} size={TEXT_SIZE * 1.2} />
			<GameText
				anchor={{ x: 0.5, y: 0 }}
				y={TEXT_SIZE * 0.42}
				text="FREE SPINS"
				size={TEXT_SIZE * 0.5}
				maxWidth={BOARD_SIZES.width}
			/>
		</Container>
	</MainContainer>

	{#if show}
		<OnHotkey hotkey="Space" {onpress} />
		<OnPressFullScreen {onpress} />
	{/if}
</FadeContainer>
