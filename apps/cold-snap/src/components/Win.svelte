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
	import WinBanner from './WinBanner.svelte';
	import { getContext } from '../game/context';

	// A spin's win once its tumbles are done (setWin): a big win (15x and more) its own screen (BigWin),
	// a smaller one a banner over the board (WinBanner). Each its own (keyed by `round`), so one never
	// carries over into the next. (2026-12-10, after Engine's "The win messages lack clarity and visual
	// polish"; both were the amount counting up in the ice font over the board, a big win's over a
	// dimmed screen.) In a container of its own, so it stays where it is among the screen's layers.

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

<Container>
	{#if show && winLevelData}
		{#key round}
			{#if winLevelData.type === 'big'}
				<BigWin {amount} level={winLevelData.level} oncomplete={() => oncomplete()} />
			{:else}
				<WinBanner {amount} {winLevelData} oncomplete={() => oncomplete()} />
			{/if}
		{/key}
	{/if}
</Container>
