<script lang="ts">
	import * as PIXI from 'pixi.js';
	import { onDestroy } from 'svelte';
	import { cubicOut } from 'svelte/easing';
	import { getContextSpine } from 'pixi-svelte';

	import { EYE_GLOW } from '../game/constants';

	// The bunny's eyes flashing purple as multipliers land (boardPlay playCollect), each time `glows` goes
	// up: EYE_GLOW.flashes hard flashes over EYE_GLOW.time, their spirals tinted purple and spinning
	// faster, lit up in purple (added on) and ringed by a purple glow on the fur round them, over the
	// skeleton, following its eye bones.
	type Props = { glows?: number };
	const props: Props = $props();

	const spine = getContextSpine();

	// the eyes' pictures are about this wide (bunny.json, eye_L and eye_R), in their bones' units
	const EYE_RADIUS = 90;
	const RINGS = 10;

	const eyes = (['L', 'R'] as const).map((side) => {
		const glow = new PIXI.Container();
		// the glow on the fur: soft rings from the eye's edge out to EYE_GLOW.radius times it, fading out
		const halo = new PIXI.Graphics();
		const width = (EYE_RADIUS * (EYE_GLOW.radius - 1)) / RINGS;
		for (let k = 0; k < RINGS; k++) {
			halo
				.circle(0, 0, EYE_RADIUS + width * (k + 0.5))
				.stroke({ width: width + 1, color: EYE_GLOW.color, alpha: 0.75 * (1 - k / RINGS) ** 1.6 });
		}
		// the eye lit up: purple added on, softening at its edge
		const core = new PIXI.Graphics();
		for (let k = 0; k < 4; k++) {
			core.circle(0, 0, EYE_RADIUS * (1.02 - k * 0.06)).fill({ color: EYE_GLOW.core, alpha: 0.3 });
		}
		core.blendMode = 'add';
		glow.addChild(halo, core);
		glow.alpha = 0;
		return {
			glow,
			bone: spine.skeleton.findBone(`eye_${side}`),
			spin: spine.skeleton.findBone(`eye_${side}_spin`),
			slot: spine.skeleton.findSlot(`eye_${side}`),
		};
	});
	// on the skeleton itself, so it is drawn over it (in its units)
	const layer = new PIXI.Container();
	eyes.forEach((eye) => layer.addChild(eye.glow));
	spine.addChild(layer);

	// when the flash began (ms; null: not flashing), and how far into it it is now (0 to 1)
	let start: number | null = null;
	let seen = props.glows ?? 0;
	$effect(() => {
		const glows = props.glows ?? 0;
		if (glows > seen) start = performance.now();
		seen = glows;
	});
	const progress = () => (start === null ? 1 : Math.min(1, (performance.now() - start) / EYE_GLOW.time));
	// how bright the flash is now: hard humps, flashes of them
	const flash = (t: number) => (t >= 1 ? 0 : Math.min(1, 1.6 * Math.sin(Math.PI * EYE_GLOW.flashes * t) ** 2));

	// after the animation sets the pose: the eyes spin on further and are tinted; once their bones are
	// placed, the glows go on them
	const before = spine.beforeUpdateWorldTransforms;
	const after = spine.afterUpdateWorldTransforms;
	spine.beforeUpdateWorldTransforms = (object) => {
		before(object);
		const t = progress();
		const f = flash(t);
		const [r, g, b] = EYE_GLOW.tint;
		for (const eye of eyes) {
			if (eye.spin && t < 1) eye.spin.rotation += EYE_GLOW.spin * cubicOut(t);
			eye.slot?.color.set(1 + (r - 1) * f, 1 + (g - 1) * f, 1 + (b - 1) * f, 1);
		}
		if (t >= 1) start = null;
	};
	spine.afterUpdateWorldTransforms = (object) => {
		after(object);
		const f = flash(progress());
		for (const { glow, bone } of eyes) {
			glow.visible = f > 0.01 && Boolean(bone);
			if (!glow.visible || !bone) continue;
			glow.position.set(bone.worldX, bone.worldY);
			glow.rotation = (bone.getWorldRotationX() * Math.PI) / 180;
			const grow = 0.85 + 0.3 * f;
			glow.scale.set(bone.getWorldScaleX() * grow, bone.getWorldScaleY() * grow);
			glow.alpha = f;
		}
	};

	onDestroy(() => {
		spine.beforeUpdateWorldTransforms = before;
		spine.afterUpdateWorldTransforms = after;
		layer.destroy({ children: true });
	});
</script>
