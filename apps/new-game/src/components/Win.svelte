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

	// A spin's big win once its tumbles are done (setWin; the max win, wincap): its own screen (BigWin).
	// Snow Blind's (2026-12-18, the user: "take the win screens from snowblind and put here but tweak them
	// so they are not snow themed"; it was the amount counting up in the stone lettering over the board, a
	// big win's over a dimmed screen). A smaller win shows nothing here (its banner on the stone panel was
	// taken out the same day: "remove this box that comes when u win"; setWin sends only big ones). Each its
	// own (keyed by `round`), so one never carries over into the next. In a container of its own, so it stays
	// where it is among the screen's layers.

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
			<BigWin {amount} level={winLevelData.level} oncomplete={() => oncomplete()} />
		{/key}
	{/if}
</Container>
