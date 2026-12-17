<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import type { Snippet } from 'svelte';
	import { Container, Graphics } from 'pixi-svelte';

	import {
		KEY_DISABLED_ALPHA,
		KEY_HOVER_BRIGHTNESS,
		brighten,
		mixColor,
		pathKeyShape,
		type KeyEdges,
		type KeyLook,
	} from '../keys';

	type Props = {
		x?: number;
		y?: number;
		// its shape (KEY_LOOKS), drawn this big: the slot's width and height
		look: KeyLook;
		size: number;
		face: number;
		edges: KeyEdges;
		// the dark slot round the face, and the hard drop under it
		slotColor: number;
		dropColor: number;
		hovered?: boolean;
		pressed?: boolean;
		disabled?: boolean;
		// a soft white shine over the top half of the face (the design's buy bonus key)
		gloss?: boolean;
		// drawn over the middle of the face, sinking with it when pressed
		children?: Snippet<[{ faceSize: number }]>;
	};

	const props: Props = $props();

	// the design's buy bonus key's shine: 7 px in from the face's sides, 5 down from its top, 46% of
	// its height, white at 26%, its corners 16 round at the top and 40 x 26 at the bottom
	const GLOSS = { side: 7, top: 5, height: 0.46, alpha: 0.26, topRadius: 16, bottomRadius: [40, 26] };
	// a quarter ellipse as a cubic curve
	const KAPPA = 0.5523;

	const unit = $derived(props.size / props.look.size);
	const faceSize = $derived(props.size - props.look.pad * 2 * unit);
	const face = $derived(props.hovered && !props.disabled ? brighten(props.face, KEY_HOVER_BRIGHTNESS) : props.face);
	// pressed, it sinks onto its drop (not while disabled)
	const sunk = $derived(!!props.pressed && !props.disabled);

	const drawGloss = (graphics: PIXI.Graphics) => {
		const left = -faceSize * 0.5 + GLOSS.side * unit;
		const right = faceSize * 0.5 - GLOSS.side * unit;
		const top = -faceSize * 0.5 + GLOSS.top * unit;
		const bottom = top + faceSize * GLOSS.height;
		const r = GLOSS.topRadius * unit;
		const [rx, ry] = GLOSS.bottomRadius.map((value) => value * unit);
		graphics
			.moveTo(left + r, top)
			.lineTo(right - r, top)
			.arc(right - r, top + r, r, -Math.PI * 0.5, 0)
			.lineTo(right, bottom - ry)
			.bezierCurveTo(right, bottom - ry + ry * KAPPA, right - rx + rx * KAPPA, bottom, right - rx, bottom)
			.lineTo(left + rx, bottom)
			.bezierCurveTo(left + rx - rx * KAPPA, bottom, left, bottom - ry + ry * KAPPA, left, bottom - ry)
			.lineTo(left, top + r)
			.arc(left + r, top + r, r, Math.PI, Math.PI * 1.5)
			.closePath()
			.fill({ color: 0xffffff, alpha: GLOSS.alpha });
	};

	const draw = (graphics: PIXI.Graphics) => {
		const slot = { width: props.size, height: props.size, radius: props.look.radius * unit };
		const faceBox = { width: faceSize, height: faceSize, radius: props.look.faceRadius * unit };
		const { top, bottom } = props.edges;

		if (!sunk) {
			pathKeyShape(graphics, { ...slot, y: props.look.drop * unit }).fill({ color: props.dropColor });
		}
		pathKeyShape(graphics, slot).fill({ color: props.slotColor });

		pathKeyShape(graphics, faceBox).fill({ color: mixColor(face, 0xffffff, top.alpha) });
		pathKeyShape(graphics, { ...faceBox, down: top.depth * unit }).fill({
			color: mixColor(face, 0x000000, bottom.alpha),
		});
		pathKeyShape(graphics, {
			...faceBox,
			down: top.depth * unit,
			up: bottom.depth * unit,
		}).fill({ color: face });

		if (props.gloss) drawGloss(graphics);
	};
</script>

<Container
	x={props.x ?? 0}
	y={(props.y ?? 0) + (sunk ? props.look.drop * unit : 0)}
	alpha={props.disabled ? KEY_DISABLED_ALPHA : 1}
>
	<Graphics {draw} />
	{@render props.children?.({ faceSize })}
</Container>
