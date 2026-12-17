<script lang="ts" module>
	export type EmitterEventFreeSpinIntro =
		| { type: 'freeSpinIntroShow' }
		| { type: 'freeSpinIntroHide' }
		| { type: 'freeSpinIntroUpdate'; totalFreeSpins: number };
</script>

<script lang="ts">
	import { Container } from 'pixi-svelte';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { FadeContainer } from 'components-pixi';
	import { waitForResolve } from 'utils-shared/wait';

	import { getContext } from '../game/context';
	import { SYMBOL_SIZE } from '../game/constants';
	import PressToContinue from './PressToContinue.svelte';
	import StoneText from './StoneText.svelte';

	// A placeholder free spins intro: YOU WON / the number / FREE SPINS in the stone lettering (StoneText)
	// on a dimmed screen,
	// until it is pressed.

	const context = getContext();

	let show = $state(false);
	let freeSpinsFromEvent = $state(0);
	let oncomplete = $state(() => {});

	context.eventEmitter.subscribeOnMount({
		freeSpinIntroShow: () => (show = true),
		freeSpinIntroHide: () => (show = false),
		freeSpinIntroUpdate: async (emitterEvent) => {
			freeSpinsFromEvent = emitterEvent.totalFreeSpins;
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
				text="FREE SPINS"
				size={SYMBOL_SIZE * 0.42}
			/>
		</Container>
	</MainContainer>

	{#if show}
		<PressToContinue onpress={() => oncomplete()} />
	{/if}
</FadeContainer>
