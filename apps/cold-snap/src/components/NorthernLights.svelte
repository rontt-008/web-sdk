<script lang="ts">
	// The northern lights moving in the background's sky, as in northern_lights_idle.blend (see
	// ../game/northernLights.ts): the shader draws the sky at the picture's own px into a texture, at the
	// render's 30 frames a second, and that is shown over the still picture (in the picture's px, see
	// Background), so it costs the same on any screen. Its textures aren't preloaded (they come in as the
	// start screen loads): till then the still picture shows, and the lights fade in over FADE s once
	// they are in. WebGL 2 only (the game asks for WebGL): anything else gets the still picture.
	import { untrack } from 'svelte';
	import * as PIXI from 'pixi.js';
	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { AREA, FPS, FRAGMENT, FRAMES, VERTEX } from '../game/northernLights';

	const FADE = 1.5;

	const context = getContext();
	const parent = getContextParent();
	const app = context.stateApp.pixiApplication;

	const renderer = app?.renderer;
	const webgl2 =
		renderer?.type === PIXI.RendererType.WEBGL &&
		(renderer as PIXI.WebGLRenderer).context.webGLVersion === 2;

	const KEYS = ['background', 'auroraSky', 'auroraLight', 'auroraMotion', 'auroraRays'] as const;
	const ready = $derived(webgl2 && KEYS.every((key) => !!context.stateApp.loadedAssets?.[key]));

	$effect(() => {
		if (!ready || !app) return;
		const [picture, sky, light, motion, rays] = untrack(() =>
			KEYS.map((key) => context.stateApp.loadedAssets[key] as PIXI.Texture),
		);
		const shader = PIXI.Shader.from({
			gl: { vertex: VERTEX, fragment: FRAGMENT },
			resources: {
				uPicture: picture.source,
				uSky: sky.source,
				uLight: light.source,
				uMotion: motion.source,
				uRays: rays.source,
				auroraUniforms: { uFrame: { value: 0, type: 'f32' } },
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
		const sprite = new PIXI.Sprite({ texture: target, x: AREA.x, y: AREA.y, alpha: 0 });
		parent.parent.addChild(sprite);
		parent.parent.sortChildren();

		let seconds = 0;
		let drawn = -1;
		const tick = () => {
			seconds += app.ticker.deltaMS / 1000;
			const frame = Math.floor(seconds * FPS) % FRAMES;
			if (frame !== drawn) {
				drawn = frame;
				shader.resources.auroraUniforms.uniforms.uFrame = frame;
				app.renderer.render({ container: mesh, target, clear: true, clearColor: [0, 0, 0, 0] });
			}
			if (sprite.alpha < 1) {
				const t = Math.min(1, seconds / FADE);
				sprite.alpha = t * t * (3 - 2 * t);
			}
		};
		tick();
		app.ticker.add(tick);

		return () => {
			app.ticker.remove(tick);
			if (!sprite.destroyed) sprite.destroy();
			target.destroy(true);
			mesh.destroy();
			shader.destroy();
		};
	});
</script>
