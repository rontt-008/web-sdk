<script lang="ts">
	import * as PIXI from 'pixi.js';
	import { onDestroy } from 'svelte';
	import { Container, createContextParent, getContextSpine } from 'pixi-svelte';

	import type { SymbolName } from '../game/types';
	import Symbol from './Symbol.svelte';

	// A symbol in the bunny's skeleton, on one of its slots for what it throws (art-source/bunny-spine.py:
	// `held` in its fist, `thrown` flying off after it lets go): it goes where the slot's bone goes, in the
	// slot's place in the drawing order (`held` behind the arm), and only while the slot has its point
	// attachment (the throw sets it). It is kept upright, and unmirrored when the bunny is (flip), so it
	// looks as it does on the board. size: in the skeleton's units.
	// (`at`, not `slot`: Svelte takes a `slot` attribute as the old named slots and never renders it)
	type Props = { at: 'held' | 'thrown'; symbol: SymbolName | null; size: number; flip?: boolean };
	const props: Props = $props();

	const spine = getContextSpine();
	// placed on the slot's bone by the skeleton, and turned back so what is in it stays upright
	const holder = new PIXI.Container();
	const upright = new PIXI.Container();
	holder.addChild(upright);
	upright.onRender = () => {
		upright.rotation = -holder.rotation;
	};
	spine.addSlotObject(props.at, holder, { followAttachmentTimeline: true });
	onDestroy(() => {
		spine.removeSlotObject(holder);
		holder.destroy({ children: true });
	});

	createContextParent(upright);
</script>

{#if props.symbol}
	<Container scale={{ x: props.flip ? -1 : 1, y: 1 }}>
		<Symbol name={props.symbol} size={props.size} />
	</Container>
{/if}
