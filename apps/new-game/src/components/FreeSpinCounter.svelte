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
	import StoneText, { stoneTextWidth } from './StoneText.svelte';

	// The free spins count on the user's mossy wooden sign (2026-12-19: "add this as the spin count sign";
	// FS_SIGN, art-source/fs-sign.py; it was the text alone under the logo before), FREE SPINS over the
	// count (TEXT.count times as big) on its plank, in the stone lettering in cream (StoneText color 'cream';
	// the user, 2026-12-19: "change the spin counters font color its hard to see": it was the autumn
	// colours, orange on the brown wood). Sized for the widest count (total OF total), so it doesn't change size as
	// the spins go by. Where: fsSignLayout (desktop under the logo, which at the top right makes room for it
	// as it shows: fsSignShow; phones under the logo in the room the board leaves, sign.shown); on the almost
	// square screens' bar the bar shows the count, from stateUi.
	const TEXT = { label: 0.34, count: 1.3, lineGap: 0.25 };
	const LABEL = 'FREE SPINS';

	const context = getContext();

	let show = $state(false);
	let current = $state(0);
	let total = $state(0);

	const sign = $derived(context.stateGameDerived.fsSignLayout());

	const lines = $derived.by(() => {
		const { slot } = sign;
		const label = Math.min(slot.height * TEXT.label, slot.width / stoneTextWidth(LABEL, 1));
		const count = Math.min(
			label * TEXT.count,
			slot.width / stoneTextWidth(`${total} OF ${total}`, 1),
		);
		const top = slot.y - (label * (1 + TEXT.lineGap) + count) / 2;
		return [
			{ text: LABEL, size: label, y: top + label / 2 },
			{ text: `${current} OF ${total}`, size: count, y: top + label * (1 + TEXT.lineGap) + count / 2 },
		];
	});

	context.eventEmitter.subscribeOnMount({
		freeSpinCounterShow: () => {
			show = true;
			context.stateGameDerived.fsSignShow(true);
		},
		freeSpinCounterHide: () => {
			show = false;
			context.stateGameDerived.fsSignShow(false);
		},
		freeSpinCounterUpdate: (emitterEvent) => {
			if (emitterEvent.current !== undefined) current = emitterEvent.current;
			if (emitterEvent.total !== undefined) total = emitterEvent.total;
		},
	});
</script>

<MainContainer>
	<FadeContainer show={show && sign.shown} x={sign.x} y={sign.y}>
		<Sprite key="fsSign" anchor={0.5} scale={sign.scale} />
		{#each lines as line, index (index)}
			<StoneText
				text={line.text}
				x={sign.slot.x}
				y={line.y}
				size={line.size}
				maxWidth={sign.slot.width}
				color="cream"
			/>
		{/each}
	</FadeContainer>
</MainContainer>
