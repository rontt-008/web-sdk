<script lang="ts" module>
	export type EmitterEventFreeSpinCounter =
		| { type: 'freeSpinCounterShow' }
		| { type: 'freeSpinCounterHide' }
		| { type: 'freeSpinCounterUpdate'; current?: number; total?: number };
</script>

<script lang="ts">
	import { Sprite } from 'pixi-svelte';
	import { MainContainer } from 'components-layout';
	import { FadeContainer } from 'components-pixi';

	import { getContext } from '../game/context';
	import StoneText from './StoneText.svelte';

	// The free spins counter on its own stone panel (the user, 2026-12-16: "Its own stone panel", when the
	// frame's sign got the multiplier): the sign made taller (art-source/fs-panel.py), FREE SPINS over
	// n OF m in the stone lettering (StoneText) in its slot. Where: fsPanelLayout (desktop above the
	// mascot, wide phones left of the board); on the other layouts the UI bar shows the count, from stateUi.

	const context = getContext();

	let show = $state(false);
	let current = $state(0);
	let total = $state(0);

	const panel = $derived(context.stateGameDerived.fsPanelLayout());

	context.eventEmitter.subscribeOnMount({
		freeSpinCounterShow: () => (show = true),
		freeSpinCounterHide: () => (show = false),
		freeSpinCounterUpdate: (emitterEvent) => {
			if (emitterEvent.current !== undefined) current = emitterEvent.current;
			if (emitterEvent.total !== undefined) total = emitterEvent.total;
		},
	});
</script>

<MainContainer>
	<FadeContainer {show} x={panel.x} y={panel.y}>
		<Sprite key="fsPanel" anchor={0.5} scale={panel.scale} />
		<StoneText
			text="FREE SPINS"
			x={panel.slot.x}
			y={panel.slot.y - panel.slot.height * 0.21}
			size={panel.slot.height * 0.29}
			maxWidth={panel.slot.width * 0.86}
		/>
		<StoneText
			text={`${current} OF ${total}`}
			x={panel.slot.x}
			y={panel.slot.y + panel.slot.height * 0.2}
			size={panel.slot.height * 0.38}
			maxWidth={panel.slot.width * 0.86}
		/>
	</FadeContainer>
</MainContainer>
