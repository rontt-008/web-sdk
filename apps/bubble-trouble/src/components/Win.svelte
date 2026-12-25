<script lang="ts" module>
	import type { WinLevelData } from '../game/winLevelMap';

	export type EmitterEventWin =
		| { type: 'winShow' }
		| { type: 'winHide' }
		| { type: 'winUpdate'; amount: number; winLevelData: WinLevelData };
</script>

<script lang="ts">
	import { Container } from 'pixi-svelte';
	import { waitForResolve } from 'utils-shared/wait';

	import BigWin from './BigWin.svelte';
	import { getContext } from '../game/context';

	// A spin's big win (setWin, which sends only the big ones): its own screen (BigWin), as in Mushroom Maniacs. A smaller
	// win has no screen, as there: what each line won pops up on it (WinLine) and the control bar shows the win. Each big
	// win its own (keyed by `round`), so one never carries over into the next. In a container of its own, so it stays
	// where it is among the screen's layers, and a render group, so its coins coming and going don't have Pixi sort the whole
	// board anew every frame.

	const context = getContext();

	let show = $state(false);
	let amount = $state(0);
	let winLevelData = $state<WinLevelData>();
	let round = $state(0);
	let oncomplete = $state(() => {});

	context.eventEmitter.subscribeOnMount({
		winShow: () => (show = true),
		winHide: () => {
			show = false;
			winLevelData = undefined;
		},
		winUpdate: async (emitterEvent) => {
			amount = emitterEvent.amount;
			winLevelData = emitterEvent.winLevelData;
			round++;
			await waitForResolve((resolve) => (oncomplete = resolve));
		},
	});
</script>

<Container isRenderGroup>
	{#if show && winLevelData}
		{#key round}
			<BigWin {amount} level={winLevelData.level} oncomplete={() => oncomplete()} />
		{/key}
	{/if}
</Container>
