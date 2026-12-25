<script lang="ts">
	import LayoutDesktopKeys from './LayoutDesktopKeys.svelte';
	import LayoutPortraitKeys from './LayoutPortraitKeys.svelte';
	import type { LayoutUiProps } from '../types';
	import { getContext } from '../context';
	import { usePortraitKeys } from '../phoneKeys.svelte';

	// The Bet Panel design's keys on almost square screens (layoutType tablet, 4 : 5 to 13 : 10): the
	// phone's keys (LayoutPortraitKeys) where the screen is taller than wide (a phone with a short screen:
	// its browser bars, the game in a frame; the user's 425 x 525 had the wide screens' bar, its keys and
	// words tiny on it), the wide screens' bar (LayoutDesktopKeys) otherwise. Games fit their board by the
	// same rule (usePortraitKeys).
	const props: LayoutUiProps = $props();
	const context = getContext();
	const portrait = $derived(
		usePortraitKeys(context.stateLayoutDerived.layoutType(), context.stateLayoutDerived.canvasSizes()),
	);
</script>

{#if portrait}
	<LayoutPortraitKeys {...props} />
{:else}
	<LayoutDesktopKeys {...props} />
{/if}
