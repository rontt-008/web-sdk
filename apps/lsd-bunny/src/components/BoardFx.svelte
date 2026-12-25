<script lang="ts">
	import { onMount } from 'svelte';

	import { Container } from 'pixi-svelte';

	import { burstPoses } from '../game/boardPlay.svelte';
	import { effects } from '../game/effects.svelte';
	import { startFxClock } from '../game/fxClock.svelte';
	import BoardContainer from './BoardContainer.svelte';
	import MultiplierRig from './MultiplierRig.svelte';
	import SymbolPoof from './SymbolPoof.svelte';

	// What goes up on the board now, over the reels and the frame, in board units: the puffs of smoke (game/effects,
	// SymbolPoof) and the multipliers' balloons bursting (MultiplierRig, on fxClock, which this starts).
	onMount(startFxClock);
</script>

<BoardContainer>
	{#each effects.now as { id, kind, x, y, size, tint, seed } (id)}
		{#if kind === 'poof'}
			<SymbolPoof {x} {y} {size} {tint} {seed} />
		{/if}
	{/each}
	{#each burstPoses() as { id, value, x, y, size, time } (id)}
		<Container {x} {y}>
			<MultiplierRig {value} {size} burst={time} />
		</Container>
	{/each}
</BoardContainer>
