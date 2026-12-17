<script lang="ts" module>
	export type EmitterEventGlobalMultiplier = {
		type: 'globalMultiplierUpdate';
		multiplier: number;
		// a hit doubled it: it swells, changes and settles (else it just changes: a new spin's x1, a
		// resumed bonus)
		animate: boolean;
	};
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn } from 'svelte/easing';

	import { Container } from 'pixi-svelte';
	import { MainContainer } from 'components-layout';
	import { stateBetDerived } from 'state-shared';

	import { getContext } from '../game/context';
	import StoneText from './StoneText.svelte';

	// The multiplier in the sign at the top of the board's frame (the user, 2026-12-16: "the game has a
	// yellow 1x multiplier on the top here that doubles every hit on the game"; "every spin it goes back to
	// 1, but for the bonuses its permanent"): stateGame.globalMultiplier and a ×, in the stone lettering
	// made yellow (StoneText color). A hit doubles it (updateGlobalMult): it swells, takes the new value at
	// its biggest and settles back with a little overshoot (POP, ms before turbo).

	const POP = { scale: 1.35, grow: 140, settle: 300 };

	const context = getContext();
	const slot = $derived(context.stateGameDerived.frameSlotLayout());
	const scale = new Tween(1);

	context.eventEmitter.subscribeOnMount({
		globalMultiplierUpdate: async ({ multiplier, animate }) => {
			if (!animate || multiplier === context.stateGame.globalMultiplier) {
				context.stateGame.globalMultiplier = multiplier;
				return;
			}
			const timeScale = stateBetDerived.timeScale();
			await scale.set(POP.scale, { duration: POP.grow / timeScale, easing: cubicIn });
			context.stateGame.globalMultiplier = multiplier;
			context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_multiplier_up' });
			await scale.set(1, { duration: POP.settle / timeScale, easing: backOut });
		},
	});
</script>

<MainContainer>
	<Container x={slot.x} y={slot.y} scale={scale.current}>
		<StoneText
			text={`${context.stateGame.globalMultiplier}×`}
			size={slot.height * 0.85}
			maxWidth={slot.width * 0.9}
			color="yellow"
		/>
	</Container>
</MainContainer>
