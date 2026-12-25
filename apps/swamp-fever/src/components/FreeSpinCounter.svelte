<script lang="ts" module>
	export type EmitterEventFreeSpinCounter =
		| { type: 'freeSpinCounterShow' }
		| { type: 'freeSpinCounterHide' }
		| { type: 'freeSpinCounterUpdate'; current?: number; total?: number };
</script>

<script lang="ts">
	import { Container, Rectangle, Sprite } from 'pixi-svelte';
	import { MainContainer } from 'components-layout';
	import { FadeContainer } from 'components-pixi';

	import { boardNudgeY } from '../game/boardNudge.svelte';
	import { getContext } from '../game/context';
	import { COLORS, COUNTER_TAB, FS_SIGN } from '../game/constants';
	import SwampText, { swampTextWidth } from './SwampText.svelte';

	// The free spins count, in the game's lettering (SwampText): on the user's wooden sign left of the board, under the logo
	// (2026-12-23: "add this spin counter during a bonus on the left"), FREE SPINS over n / m, sized for the widest count
	// (m / m) so it doesn't change size as the spins go by. Where there is no room for it (fsSignLayout in stateGame), on one
	// line on a flat dark tab on the frame's top beam (counterLayout), dipping with it as a spin starts (boardNudge). On
	// upright phones the UI's keys show the count themselves (stateUi), so neither is drawn.
	const LABEL = 'FREE SPINS';
	// shares of the plank's height
	const LINES = { label: 0.31, gap: 0.1, count: 0.59 };

	const context = getContext();
	const sign = $derived(context.stateGameDerived.fsSignLayout());
	const tab = $derived(context.stateGameDerived.counterLayout());

	let show = $state(false);
	let current = $state(0);
	let total = $state(0);

	const lines = $derived.by(() => {
		const { x, y, width, height } = FS_SIGN.plank;
		const fitted = (share: number, widest: string) =>
			Math.min(height * share, width / swampTextWidth(widest, 1));
		const label = fitted(LINES.label, LABEL);
		const count = fitted(LINES.count, `${total} / ${total}`);
		const top = y - (label + LINES.gap * height + count) / 2;
		return [
			{ text: LABEL, x, y: top + label / 2, size: label },
			{
				text: `${current} / ${total}`,
				x,
				y: top + label + LINES.gap * height + count / 2,
				size: count,
			},
		];
	});

	context.eventEmitter.subscribeOnMount({
		freeSpinCounterShow: () => (show = true),
		freeSpinCounterHide: () => (show = false),
		freeSpinCounterUpdate: (emitterEvent) => {
			if (emitterEvent.current !== undefined) current = emitterEvent.current;
			if (emitterEvent.total !== undefined) total = emitterEvent.total;
		},
	});
</script>

<!-- (in a Container that is always there: it would come up over everything otherwise) -->
<Container>
	<FadeContainer show={show && sign.shown} x={sign.x} y={sign.y} scale={sign.scale}>
		<Sprite key="fsSign" anchor={0.5} />
		{#each lines as line, index (index)}
			<SwampText {...line} />
		{/each}
	</FadeContainer>
</Container>

<MainContainer>
	<FadeContainer
		show={show && tab.shown}
		x={tab.x}
		y={tab.y + boardNudgeY() * tab.scale}
		scale={tab.scale}
	>
		<Rectangle
			anchor={0.5}
			width={COUNTER_TAB.width}
			height={COUNTER_TAB.height}
			borderRadius={COUNTER_TAB.height * 0.28}
			backgroundColor={COLORS.board}
			borderColor={COLORS.outline}
			borderWidth={COUNTER_TAB.height * 0.08}
		/>
		<SwampText
			text={`${LABEL} ${current} / ${total}`}
			size={COUNTER_TAB.textSize}
			maxWidth={COUNTER_TAB.width * 0.92}
		/>
	</FadeContainer>
</MainContainer>
