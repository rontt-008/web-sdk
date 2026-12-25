<script lang="ts" module>
	import type { BonusKind } from '../game/typesBookEvent';

	export type EmitterEventFreeSpinIntro =
		| { type: 'freeSpinIntroShow' }
		| { type: 'freeSpinIntroHide' }
		| { type: 'freeSpinIntroUpdate'; totalFreeSpins: number; bonus: BonusKind };
</script>

<script lang="ts">
	import { Container } from 'pixi-svelte';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { FadeContainer } from 'components-pixi';
	import { waitForResolve } from 'utils-shared/wait';

	import { BONUSES } from '../game/betModes';
	import { getContext } from '../game/context';
	import { BOARD_SIZES, TEXT_SIZE } from '../game/constants';
	import PressToContinue from './PressToContinue.svelte';
	import SwampText, { type SwampColor } from './SwampText.svelte';

	// The free spins' intro, in the game's lettering (SwampText) on a dimmed screen, until it is pressed: YOU WON, or which bonus
	// it is if it is a better one, over the number of FREE SPINS, and what the frog WILD's multiplier starts at.

	const TITLES: Record<BonusKind, { text: string; size: number; color?: SwampColor }> = {
		normal: { text: 'YOU WON', size: 0.44 },
		super: { text: BONUSES.super.title, size: 0.56, color: 'purple' },
		hidden: { text: BONUSES.hidden.title, size: 0.56, color: 'red' },
	};

	const context = getContext();
	const board = $derived(context.stateGameDerived.boardLayout());

	let show = $state(false);
	let freeSpinsFromEvent = $state(0);
	let bonus = $state<BonusKind>('normal');
	let oncomplete = $state(() => {});
	const title = $derived(TITLES[bonus]);

	context.eventEmitter.subscribeOnMount({
		freeSpinIntroShow: () => (show = true),
		freeSpinIntroHide: () => (show = false),
		freeSpinIntroUpdate: async (emitterEvent) => {
			freeSpinsFromEvent = emitterEvent.totalFreeSpins;
			bonus = emitterEvent.bonus;
			await waitForResolve((resolve) => (oncomplete = resolve));
		},
	});
</script>

<FadeContainer {show}>
	<CanvasSizeRectangle backgroundColor={0x000000} backgroundAlpha={0.6} />

	<MainContainer>
		<Container x={board.x} y={board.y} scale={board.scale}>
			<SwampText
				anchor={{ x: 0.5, y: 1 }}
				y={-TEXT_SIZE * 0.6}
				text={title.text}
				size={TEXT_SIZE * title.size}
				maxWidth={BOARD_SIZES.width}
				color={title.color}
			/>
			<SwampText text={`${freeSpinsFromEvent}`} size={TEXT_SIZE} />
			<SwampText
				anchor={{ x: 0.5, y: 0 }}
				y={TEXT_SIZE * 0.6}
				text="FREE SPINS"
				size={TEXT_SIZE * 0.44}
			/>
			<SwampText
				anchor={{ x: 0.5, y: 0 }}
				y={TEXT_SIZE * 1.24}
				text={`FROG WILD STARTS AT x${BONUSES[bonus].multiplier}`}
				size={TEXT_SIZE * 0.24}
				maxWidth={BOARD_SIZES.width}
				color="white"
			/>
		</Container>
	</MainContainer>

	{#if show}
		<PressToContinue onpress={() => oncomplete()} />
	{/if}
</FadeContainer>
