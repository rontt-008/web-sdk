<script lang="ts">
	import { OnPressFullScreen } from 'components-layout';
	import { OnHotkey } from 'components-shared';

	import { bonusSmoke, startBonus } from '../game/bonusSmoke.svelte';

	// While the smoke lies over the board with the bonus's name on it, a press anywhere (or Space) starts
	// the free spins. Over everything, the UI's bar too.
</script>

{#if bonusSmoke.waiting}
	<OnHotkey hotkey="Space" onpress={startBonus} />
	<OnPressFullScreen onpress={startBonus} />
{/if}
