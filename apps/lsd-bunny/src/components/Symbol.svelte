<script lang="ts">
	import { Sprite } from 'pixi-svelte';

	import { SYMBOL_ART } from '../game/constants';
	import type { PictureSymbol, SymbolName } from '../game/types';
	import MultiplierSymbol from './MultiplierSymbol.svelte';
	import SymbolRig from './SymbolRig.svelte';

	// A symbol, centred on 0, 0, its longer side `size` (board units): its picture (constants SYMBOL_ART)
	// while `still` (spinning on its reel, thrown, held), else its skeleton (SymbolRig: idling, landing as it
	// mounts if `landing` and as `lands` goes up, hitting as `hits` goes up, an FS shaking while it is
	// `teasing`; `speed`: its idle's pace). A
	// multiplier (M) is its balloon instead, with its `multiplier` in it (MultiplierSymbol; `popping`: ms into its pop).
	type Props = {
		name: SymbolName;
		size: number;
		multiplier?: number;
		still?: boolean;
		landing?: boolean;
		lands?: number;
		hits?: number;
		teasing?: boolean;
		speed?: number;
		popping?: number | null;
	};

	const props: Props = $props();

	const art = $derived(props.name === 'M' ? null : SYMBOL_ART[props.name]);
	const scale = $derived(art ? props.size / Math.max(art.width, art.height) : 1);
</script>

{#if props.name === 'M'}
	<MultiplierSymbol
		size={props.size}
		value={props.multiplier ?? 2}
		still={props.still}
		landing={props.landing}
		lands={props.lands}
		speed={props.speed}
		popping={props.popping}
	/>
{:else if art && (props.still ?? true)}
	<Sprite key={art.key} anchor={0.5} {scale} />
{:else}
	{#key props.name}
		<SymbolRig
			name={props.name as PictureSymbol}
			size={props.size}
			landing={props.landing}
			lands={props.lands}
			hits={props.hits}
			teasing={props.teasing}
			speed={props.speed}
		/>
	{/key}
{/if}
