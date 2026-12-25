<script lang="ts">
	import { SpineProvider } from 'pixi-svelte';

	import { SYMBOL_ART, SYMBOL_RIG } from '../game/constants';
	import type { PictureSymbol } from '../game/types';
	import SymbolRigMotion from './SymbolRigMotion.svelte';

	// A symbol's skeleton (constants SYMBOL_RIG, art-source/symbols-spine.py, fs-spine.py), centred on 0, 0 and as big as
	// its picture is drawn (its longer side `size`, board units); what it plays: SymbolRigMotion
	type Props = {
		name: PictureSymbol;
		size: number;
		landing?: boolean;
		lands?: number;
		hits?: number;
		teasing?: boolean;
		speed?: number;
		at?: { animation: 'idle' | 'land' | 'hit'; time: number };
	};
	const props: Props = $props();

	const art = $derived(SYMBOL_ART[props.name]);
</script>

<SpineProvider key={SYMBOL_RIG[props.name]} scale={props.size / Math.max(art.width, art.height)}>
	<SymbolRigMotion
		landing={props.landing}
		lands={props.lands}
		hits={props.hits}
		teasing={props.teasing}
		speed={props.speed}
		at={props.at}
	/>
</SpineProvider>
