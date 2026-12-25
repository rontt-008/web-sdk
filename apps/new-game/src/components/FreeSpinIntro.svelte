<script lang="ts" module>
	import type { BonusKind } from '../game/typesBookEvent';

	export type EmitterEventFreeSpinIntro =
		| { type: 'freeSpinIntroShow' }
		| { type: 'freeSpinIntroHide' }
		| {
				type: 'freeSpinIntroUpdate';
				totalFreeSpins: number;
				// which free spins (3, 4 or 5 FS) and the multiplier they start at (the trigger spin's)
				bonus: BonusKind;
				multiplier: number;
		  };
</script>

<script lang="ts">
	import { Container } from 'pixi-svelte';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { FadeContainer } from 'components-pixi';
	import { waitForResolve } from 'utils-shared/wait';

	import { getContext } from '../game/context';
	import { SYMBOL_SIZE } from '../game/constants';
	import { BONUS_TITLES } from '../game/betModes';
	import PressToContinue from './PressToContinue.svelte';
	import StoneText from './StoneText.svelte';

	// A placeholder free spins intro: YOU WON / the number / which free spins they are (FREE SPINS, SUPER
	// FREE SPINS or the HIDDEN BONUS) in the stone lettering (StoneText) on a dimmed screen, and, if the
	// spin that started them had raised the multiplier, the one they start at (it is kept all through
	// them), until it is pressed.

	const context = getContext();

	let show = $state(false);
	let freeSpinsFromEvent = $state(0);
	let bonus = $state<BonusKind>('normal');
	let multiplier = $state(1);
	let oncomplete = $state(() => {});

	context.eventEmitter.subscribeOnMount({
		freeSpinIntroShow: () => (show = true),
		freeSpinIntroHide: () => (show = false),
		freeSpinIntroUpdate: async (emitterEvent) => {
			freeSpinsFromEvent = emitterEvent.totalFreeSpins;
			bonus = emitterEvent.bonus;
			multiplier = emitterEvent.multiplier;
			await waitForResolve((resolve) => (oncomplete = resolve));
		},
	});
</script>

<FadeContainer {show}>
	<CanvasSizeRectangle backgroundColor={0x000000} backgroundAlpha={0.6} />

	<MainContainer>
		<Container
			x={context.stateGameDerived.boardLayout().x}
			y={context.stateGameDerived.boardLayout().y}
		>
			<StoneText
				anchor={{ x: 0.5, y: 1 }}
				y={-SYMBOL_SIZE * 0.75}
				text="YOU WON"
				size={SYMBOL_SIZE * 0.42}
			/>
			<StoneText text={`${freeSpinsFromEvent}`} size={SYMBOL_SIZE * 1.05} />
			<StoneText
				anchor={{ x: 0.5, y: 0 }}
				y={SYMBOL_SIZE * 0.75}
				text={bonus === 'hidden' ? `${BONUS_TITLES.hidden} SPINS` : BONUS_TITLES[bonus]}
				size={SYMBOL_SIZE * 0.42}
				maxWidth={SYMBOL_SIZE * 4.6}
				color={bonus === 'normal' ? 'yellow' : 'autumn'}
			/>
			{#if multiplier > 1}
				<StoneText
					anchor={{ x: 0.5, y: 0 }}
					y={SYMBOL_SIZE * 1.3}
					text={`STARTING AT ${multiplier}×`}
					size={SYMBOL_SIZE * 0.32}
					maxWidth={SYMBOL_SIZE * 4.6}
					color="yellow"
				/>
			{/if}
		</Container>
	</MainContainer>

	{#if show}
		<PressToContinue onpress={() => oncomplete()} />
	{/if}
</FadeContainer>
