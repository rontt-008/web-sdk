<script lang="ts">
	import * as PIXI from 'pixi.js';
	import { onDestroy } from 'svelte';
	import { createContextParent, getContextSpine } from 'pixi-svelte';

	import { WILD_REEL } from '../game/constants';
	import GameText from './GameText.svelte';

	// How many ways a whole reel of wilds counts for (constants WILD_REEL ways), on its skeleton's slot for it
	// (art-source/wildreel-spine.py): it pops up, breathes and swells as the skeleton's `ways` does. In the picture's px.
	type Props = { ways: number };
	const props: Props = $props();

	const spine = getContextSpine();
	const holder = new PIXI.Container();
	spine.addSlotObject('ways', holder, { followAttachmentTimeline: true });
	onDestroy(() => {
		spine.removeSlotObject(holder);
		holder.destroy({ children: true });
	});

	createContextParent(holder);
</script>

<GameText text={`${props.ways}`} {...WILD_REEL.ways.number} shadow />
<GameText text="WAYS" {...WILD_REEL.ways.word} shadow />
