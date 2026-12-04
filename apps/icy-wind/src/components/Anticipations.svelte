<script lang="ts">
	import { getContext } from '../game/context';
	import { stateAnticipation } from '../game/anticipation.svelte';
	import BoardContainer from './BoardContainer.svelte';
	import Anticipation from './Anticipation.svelte';

	const context = getContext();
	const hasAnticipation = $derived(
		context.stateGame.board.some((reel) => reel.reelState.anticipating),
	);

	// the anticipation's clock, from when the first reel began anticipating till the last is done: the
	// columns throb on its beat. No sound (the user, 2026-12-04: "remove humming during reel anticipation";
	// its sfx_anticipation was a drone)
	$effect(() => {
		const ticker = context.stateApp.pixiApplication?.ticker;
		if (!hasAnticipation || !ticker) return;
		stateAnticipation.time = 0;
		stateAnticipation.active = true;
		const step = () => (stateAnticipation.time += ticker.deltaMS / 1000);
		ticker.add(step);
		return () => {
			ticker.remove(step);
			stateAnticipation.active = false;
		};
	});
</script>

<BoardContainer>
	{#each context.stateGame.board as reel}
		{#if reel.reelState.anticipating}
			<Anticipation {reel} oncomplete={() => (reel.reelState.anticipating = false)} />
		{/if}
	{/each}
</BoardContainer>
