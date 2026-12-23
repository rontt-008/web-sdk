<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { Graphics } from 'pixi-svelte';

	type Props = {
		// the lettering's box it lies under, in its parent's units; drawn round its middle at (x, y)
		width: number;
		height: number;
		x?: number;
		y?: number;
		// how far it fades out beyond the box (of its height)
		spread?: number;
		// how dark it is under the box
		strength?: number;
	};

	const props: Props = $props();

	// A soft dark shadow under a win's lettering, so the ice font reads over the symbols with no frame
	// round it (the user, 2026-12-10, of the dark ice plates that were here: "these frames are not it"):
	// RINGS rounded boxes, each a little smaller than the last and a little see-through, so it is darkest
	// under the lettering and fades away round it. Faint ("make the shadow less noticable but keep it",
	// 2026-12-10: it was 0.6 dark): just enough to lift the lettering off the symbols.
	const RINGS = 12;
	const SHADOW = { colour: 0x000814, spread: 0.5, strength: 0.32 };

	const draw = (graphics: PIXI.Graphics) => {
		const { width: w, height: h } = props;
		const spread = h * (props.spread ?? SHADOW.spread);
		// each ring's see-through-ness, so all of them over each other make `strength`
		const alpha = 1 - Math.pow(1 - (props.strength ?? SHADOW.strength), 1 / RINGS);
		for (let ring = 0; ring < RINGS; ring++) {
			const grow = spread * (1 - ring / RINGS);
			graphics
				.roundRect(-w / 2 - grow, -h / 2 - grow, w + 2 * grow, h + 2 * grow, h / 2 + grow)
				.fill({ color: SHADOW.colour, alpha });
		}
	};
</script>

<Graphics x={props.x ?? 0} y={props.y ?? 0} {draw} />
