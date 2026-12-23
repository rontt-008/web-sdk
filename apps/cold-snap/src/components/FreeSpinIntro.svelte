<script lang="ts" module>
	export type EmitterEventFreeSpinIntro =
		| { type: 'freeSpinIntroShow' }
		| { type: 'freeSpinIntroHide' }
		| { type: 'freeSpinIntroUpdate'; totalFreeSpins: number; bonus?: BonusKind };

	import type { BonusKind } from '../game/typesBookEvent';

	// By the free spins kind (3, 4 or 5 S): the bonus's name (as the bonus menu names the buys: BONUS,
	// SUPER BONUS), and what it is, in two lines (the math's, game_config.py BONUS_KINDS)
	export const BONUS_SCREEN: Record<BonusKind, { title: string; about: [string, string] }> = {
		normal: { title: 'BONUS', about: ['SHATTER SYMBOLS CAN LAND', 'AND MULTIPLY YOUR WINS'] },
		super: { title: 'SUPER BONUS', about: ['A SHATTER SYMBOL', 'ON MOST SPINS'] },
		hidden: {
			title: 'MYTHIC BONUS',
			about: ['A SHATTER SYMBOL ON EVERY SPIN', 'WITH BIGGER MULTIPLIERS'],
		},
	};
</script>

<script lang="ts">
	import { Container } from 'pixi-svelte';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { FadeContainer } from 'components-pixi';
	import { waitForResolve } from 'utils-shared/wait';

	import { getContext } from '../game/context';
	import { BOARD_SIZES, SYMBOL_SIZE } from '../game/constants';
	import IceText from './IceText.svelte';
	import PressToContinue from './PressToContinue.svelte';

	// The free spins intro, in the ice font (IceText) over a dimmed game (darker since 2026-12-04, the
	// user: "make the background darker so the text is easier to read"; it was 0.6): the bonus's name,
	// how many free spins, and what the bonus is (BONUS_SCREEN; the user, 2026-12-05: "make its SUPER
	// BONUS and below 10 free spins and then below it tells you whats the bonus"; it was YOU WON / the
	// number / FREE SPINS)

	const context = getContext();
	// no line wider than the board
	const WIDTH = BOARD_SIZES.width * 0.96;

	let show = $state(false);
	let freeSpinsFromEvent = $state(0);
	let bonus = $state<BonusKind>('normal');
	let oncomplete = $state(() => {});

	context.eventEmitter.subscribeOnMount({
		freeSpinIntroShow: () => (show = true),
		freeSpinIntroHide: () => (show = false),
		freeSpinIntroUpdate: async (emitterEvent) => {
			freeSpinsFromEvent = emitterEvent.totalFreeSpins;
			bonus = emitterEvent.bonus ?? 'normal';
			await waitForResolve((resolve) => (oncomplete = resolve));
		},
	});
</script>

<FadeContainer {show}>
	<CanvasSizeRectangle backgroundColor={0x000610} backgroundAlpha={0.82} />

	<MainContainer>
		<Container
			x={context.stateGameDerived.boardLayout().x}
			y={context.stateGameDerived.boardLayout().y}
		>
			<IceText
				y={-SYMBOL_SIZE * 1.15}
				text={BONUS_SCREEN[bonus].title}
				size={SYMBOL_SIZE * 0.5}
				maxWidth={WIDTH}
			/>
			<IceText
				y={-SYMBOL_SIZE * 0.15}
				text={`${freeSpinsFromEvent} FREE SPINS`}
				size={SYMBOL_SIZE * 0.72}
				maxWidth={WIDTH}
			/>
			{#each BONUS_SCREEN[bonus].about as line, index}
				<IceText
					y={SYMBOL_SIZE * (0.85 + index * 0.42)}
					text={line}
					size={SYMBOL_SIZE * 0.28}
					maxWidth={WIDTH}
				/>
			{/each}
		</Container>
	</MainContainer>

	<PressToContinue onpress={() => oncomplete()} />
</FadeContainer>
