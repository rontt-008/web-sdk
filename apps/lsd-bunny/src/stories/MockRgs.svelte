<script lang="ts">
	import { onDestroy, type Snippet } from 'svelte';

	import { stateBet } from 'state-shared';

	import { startMockRgs, type MockRounds } from './mockRgs';

	// rounds: which rounds it answers with (MockRounds); mode: the bet mode that is switched on from the start (betModes),
	// none if left out
	type Props = { balance: number; rounds?: MockRounds; mode?: string; children: Snippet };

	const props: Props = $props();

	// started before the children mount, so the game's first request (authenticate) reaches it
	const stop = startMockRgs({ balance: props.balance, rounds: props.rounds });
	onDestroy(stop);

	if (props.mode) {
		stateBet.activeBetModeKey = props.mode;
		onDestroy(() => (stateBet.activeBetModeKey = 'BASE'));
	}
</script>

{@render props.children()}
