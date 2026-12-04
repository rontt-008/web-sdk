<script lang="ts" module>
	export type EmitterEventFreeSpinIntro =
		| { type: 'freeSpinIntroShow' }
		| { type: 'freeSpinIntroHide' }
		| { type: 'freeSpinIntroUpdate'; totalFreeSpins: number; bonus?: BonusKind };

	import type { BonusKind } from '../game/typesBookEvent';

	// the sign's last line, by the free spins kind (3, 4 or 5 S)
	export const BONUS_TITLE: Record<BonusKind, string> = {
		normal: 'FREE SPINS',
		super: 'SUPER FREE SPINS',
		hidden: 'HIDDEN BONUS',
	};
</script>

<script lang="ts">
	import { Container } from 'pixi-svelte';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { FadeContainer } from 'components-pixi';
	import { waitForResolve } from 'utils-shared/wait';

	import { getContext } from '../game/context';
	import { SYMBOL_SIZE } from '../game/constants';
	import IceText from './IceText.svelte';
	import PressToContinue from './PressToContinue.svelte';

	// placeholder free spins intro: YOU WON / the number / FREE SPINS (SUPER FREE SPINS, HIDDEN BONUS: the
	// trigger's kind of free spins) in the ice font (IceText) over a dimmed game (darker since 2026-12-04, the user: "make the background darker so the text is easier
	// to read"; it was 0.6)

	const context = getContext();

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
			<IceText y={-SYMBOL_SIZE * 1.05} text="YOU WON" size={SYMBOL_SIZE * 0.42} />
			<IceText text={`${freeSpinsFromEvent}`} size={SYMBOL_SIZE * 1.15} />
			<IceText y={SYMBOL_SIZE * 1.05} text={BONUS_TITLE[bonus]} size={SYMBOL_SIZE * 0.42} />
		</Container>
	</MainContainer>

	<PressToContinue onpress={() => oncomplete()} />
</FadeContainer>
