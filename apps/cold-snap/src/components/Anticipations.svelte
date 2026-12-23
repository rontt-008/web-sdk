<script lang="ts">
	import { untrack } from 'svelte';

	import { getContext } from '../game/context';
	import { stateAnticipation, startTeaseGlow } from '../game/anticipation.svelte';
	import BoardContainer from './BoardContainer.svelte';
	import Anticipation from './Anticipation.svelte';

	const context = getContext();
	const hasAnticipation = $derived(
		context.stateGame.board.some((reel) => reel.reelState.anticipating),
	);

	// the anticipation's clock, from when the first reel began anticipating till the last is done: the
	// columns throb on its beat and the FS badges already down tease (ScatterTease) with their glow
	// playing over and over (teaseGlow); each anticipating reel plays its own crackle (Anticipation)
	$effect(() => {
		const ticker = context.stateApp.pixiApplication?.ticker;
		if (!hasAnticipation || !ticker) return;
		stateAnticipation.time = 0;
		stateAnticipation.active = true;
		untrack(startTeaseGlow);
		const step = () => (stateAnticipation.time += ticker.deltaMS / 1000);
		ticker.add(step);
		return () => {
			ticker.remove(step);
			stateAnticipation.active = false;
			// (counted again from the next anticipation on; not reset as it starts: the first reel's
			// Anticipation has counted itself by then)
			stateAnticipation.count = 0;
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
