<script lang="ts">
	// The autumn forest's branches swaying and its light rays shifting, as in autumn_forest_idle.blend (see
	// ../game/autumnForest.ts): the shader draws the top of the picture, where anything moves (AREA), at the
	// picture's own px into a texture, at the render's 30 frames a second, and that is shown over the still
	// picture (in the picture's px, see Background), so it costs the same on any screen. Its textures are
	// preloaded, and the loop starts at its first frame as it appears. WebGL 2 only (the game asks for WebGL):
	// anything else gets the still picture, without its branches.
	import { untrack } from 'svelte';
	import * as PIXI from 'pixi.js';
	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { AREA, FPS, FRAGMENT, FRAMES, MOTION_SIZE, VERTEX, motionRow } from '../game/autumnForest';

	const context = getContext();
	const parent = getContextParent();
	const app = context.stateApp.pixiApplication;

	const renderer = app?.renderer;
	const webgl2 =
		renderer?.type === PIXI.RendererType.WEBGL &&
		(renderer as PIXI.WebGLRenderer).context.webGLVersion === 2;

	const KEYS = ['background', 'forestBranches', 'forestHide'] as const;
	const ready = $derived(webgl2 && KEYS.every((key) => !!context.stateApp.loadedAssets?.[key]));

	$effect(() => {
		if (!ready || !app) return;
		const [picture, branches, hide] = untrack(() =>
			KEYS.map((key) => context.stateApp.loadedAssets[key] as PIXI.Texture),
		);
		// the wind and the rays this frame (motionRow), as floats. Their alpha is a number like the rest, so not
		// multiplied in on upload (Pixi's default does, also to floats: the bends rippled with the leaves' drift
		// and the rays went out; the user, 2026-12-15: "the branches are like waves")
		const motion = new Float32Array(MOTION_SIZE.width * MOTION_SIZE.height * 4);
		const motionSource = new PIXI.BufferImageSource({
			resource: motion,
			width: MOTION_SIZE.width,
			height: MOTION_SIZE.height,
			format: 'rgba32float',
			scaleMode: 'nearest',
			alphaMode: 'no-premultiply-alpha',
		});
		const shader = PIXI.Shader.from({
			gl: { vertex: VERTEX, fragment: FRAGMENT },
			resources: {
				uPicture: picture.source,
				uBranches: branches.source,
				uHide: hide.source,
				uMotion: motionSource,
			},
		});
		const { width, height } = AREA;
		const geometry = new PIXI.MeshGeometry({
			positions: new Float32Array([0, 0, width, 0, width, height, 0, height]),
			uvs: new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]),
			indices: new Uint32Array([0, 1, 2, 0, 2, 3]),
		});
		const mesh = new PIXI.Mesh({ geometry, shader });
		const target = PIXI.RenderTexture.create({ width, height, resolution: 1 });
		const sprite = new PIXI.Sprite({ texture: target, x: AREA.x, y: AREA.y });
		parent.parent.addChild(sprite);
		parent.parent.sortChildren();

		let seconds = 0;
		let drawn = -1;
		const tick = () => {
			const frame = Math.floor(seconds * FPS) % FRAMES;
			seconds += app.ticker.deltaMS / 1000;
			if (frame === drawn) return;
			drawn = frame;
			motionRow(frame, motion);
			motionSource.update();
			app.renderer.render({ container: mesh, target, clear: true, clearColor: [0, 0, 0, 0] });
		};
		tick();
		app.ticker.add(tick);

		return () => {
			app.ticker.remove(tick);
			if (!sprite.destroyed) sprite.destroy();
			target.destroy(true);
			mesh.destroy();
			shader.destroy();
			motionSource.destroy();
		};
	});
</script>
