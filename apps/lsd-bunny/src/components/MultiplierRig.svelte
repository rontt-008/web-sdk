<script lang="ts">
	import { SpineProvider } from 'pixi-svelte';

	import MultiplierRigMotion from './MultiplierRigMotion.svelte';

	// A multiplier's balloon as a skeleton (art-source/multi-spine.py), `size` wide and its middle on 0, 0: on its reel
	// (MultiplierSymbol), and over the reels as it pops (BoardFx, `burst`). What it plays: MultiplierRigMotion
	type Props = {
		value: number;
		size: number;
		landing?: boolean;
		lands?: number;
		speed?: number;
		popping?: number | null;
		burst?: number;
	};
	const props: Props = $props();
</script>

<SpineProvider key="multi" scale={props.size / 100}>
	<MultiplierRigMotion
		value={props.value}
		landing={props.landing}
		lands={props.lands}
		speed={props.speed}
		popping={props.popping}
		burst={props.burst}
	/>
</SpineProvider>
