<script lang="ts">
	import { onMount } from 'svelte';

	import { boardPlay } from '../game/boardPlay.svelte';
	import { fxClock, startFxClock } from '../game/fxClock.svelte';
	import BoardContainer from './BoardContainer.svelte';
	import BoardFxLayer from './BoardFxLayer.svelte';

	// What bursts on the board now (boardPlay.effects: the multipliers' balloons; BoardFxLayer), over the
	// reels and the frame, in board units, on fxClock, which this starts.
	onMount(startFxClock);
</script>

<BoardContainer>
	<BoardFxLayer effects={boardPlay.effects} now={fxClock.now} />
</BoardContainer>
