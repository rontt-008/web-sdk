<script lang="ts">
	import { OnPressFullScreen } from 'components-layout';
	import { OnHotkey } from 'components-shared';

	import { pressTotal, totalWin } from '../game/totalWin.svelte';

	// While what the free spins won lies over the board (TotalWin), a press anywhere (or Space) shows all of it
	// at once, and the next one goes on. Over everything, the UI's bar too.
</script>

{#if totalWin.waiting}
	<OnHotkey hotkey="Space" onpress={pressTotal} />
	<OnPressFullScreen onpress={pressTotal} />
{/if}
