<script lang="ts">
	import { Container } from 'pixi-svelte';

	import { smokePoses } from '../game/bonusSmoke.svelte';
	import BonusName from './BonusName.svelte';
	import SmokeCloud from './SmokeCloud.svelte';

	// The bong's smoke as the free spins come (game/bonusSmoke): pouring over the board, the bonus's name
	// on its middle cloud (BonusName), then going to the bunny; and puffing up round him as he gets on and
	// off his cloud. In MainContainer's units, over the board and the bunny.
</script>

<Container zIndex={2} sortableChildren>
	{#each smokePoses() as { id, ...pose } (id)}
		<SmokeCloud {...pose} />
	{/each}
	<BonusName />
</Container>
