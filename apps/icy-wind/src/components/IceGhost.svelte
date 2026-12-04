<script lang="ts">
	import { Tween } from 'svelte/motion';

	import { stateBetDerived } from 'state-shared';

	import IceText from './IceText.svelte';
	import { ICE_CELL_TEXT, ICE_GHOST, REEL_WIDTH } from '../game/constants';

	// An ice multiplier's ghost on its cell (iceGhosts): its number as it was there, faint and see-through,
	// fading in as the multiplier flies off; drawn by the cell (ReelSymbol) in its symbol's place, so it
	// moves (and falls out on the next spin) as the symbol would.
	type Props = { value: number; red: boolean };

	const props: Props = $props();
	const alpha = new Tween(0);
	alpha.set(ICE_GHOST.alpha, { duration: ICE_GHOST.fadeMs / (stateBetDerived.timeScale() || 1) });
</script>

<IceText
	text={`X${props.value}`}
	size={ICE_CELL_TEXT}
	maxWidth={REEL_WIDTH * 0.92}
	red={props.red}
	alpha={alpha.current}
/>
