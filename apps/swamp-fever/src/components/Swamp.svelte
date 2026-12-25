<script lang="ts">
	// The swamp moving as in swamp_idle.blend (see ../game/swamp.ts): drawn at the picture's own px into a texture, at
	// the render's 30 frames a second, and that is shown (in the picture's px, see Background), so it costs the same on
	// any screen. Its pictures are preloaded, and the loop starts at its first frame as it appears. The sky and the
	// water move with WebGL 2 only (the game asks for WebGL): anything else gets their still picture, the plants moving
	// over it.
	import { untrack } from 'svelte';
	import * as PIXI from 'pixi.js';
	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { FPS, FRAGMENT, FRAMES, PICTURE, VERTEX, createPieces, movePieces } from '../game/swamp';

	const context = getContext();
	const parent = getContextParent();
	const app = context.stateApp.pixiApplication;

	const renderer = app?.renderer;
	const webgl2 =
		renderer?.type === PIXI.RendererType.WEBGL &&
		(renderer as PIXI.WebGLRenderer).context.webGLVersion === 2;

	const KEYS = ['background', 'swampPieces', 'swampClouds'] as const;
	const ready = $derived(KEYS.every((key) => !!context.stateApp.loadedAssets?.[key]));

	$effect(() => {
		if (!ready || !app) return;
		const [picture, sheet, clouds] = untrack(() =>
			KEYS.map((key) => context.stateApp.loadedAssets[key] as PIXI.Texture),
		);
		const { width, height } = PICTURE;
		const scene = new PIXI.Container();

		// the sky and the water
		const turn = new PIXI.UniformGroup({ uTurn: { value: 0, type: 'f32' } });
		const shader = webgl2
			? PIXI.Shader.from({
					gl: { vertex: VERTEX, fragment: FRAGMENT },
					resources: { uPicture: picture.source, uClouds: clouds.source, turn },
				})
			: undefined;
		const behind = new PIXI.MeshGeometry({
			positions: new Float32Array([0, 0, width, 0, width, height, 0, height]),
			uvs: new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]),
			indices: new Uint32Array([0, 1, 2, 0, 2, 3]),
		});
		scene.addChild(
			shader ? new PIXI.Mesh({ geometry: behind, shader }) : new PIXI.Sprite({ texture: picture }),
		);

		// the plants over them
		const pieces = createPieces();
		const positions = pieces.rest.slice();
		const plants = new PIXI.MeshGeometry({ positions, uvs: pieces.uvs, indices: pieces.indices });
		plants.batchMode = 'no-batch';
		scene.addChild(new PIXI.Mesh({ geometry: plants, texture: sheet }));

		const target = PIXI.RenderTexture.create({ width, height, resolution: 1 });
		const sprite = new PIXI.Sprite({ texture: target });
		parent.parent.addChild(sprite);

		let seconds = 0;
		let drawn = -1;
		const tick = () => {
			const frame = Math.floor(seconds * FPS) % FRAMES;
			seconds += app.ticker.deltaMS / 1000;
			if (frame === drawn) return;
			drawn = frame;
			turn.uniforms.uTurn = frame / FRAMES;
			movePieces(pieces, frame, positions);
			plants.getBuffer('aPosition').update();
			app.renderer.render({ container: scene, target, clear: true, clearColor: [0, 0, 0, 1] });
		};
		tick();
		app.ticker.add(tick);

		return () => {
			app.ticker.remove(tick);
			if (!sprite.destroyed) sprite.destroy();
			target.destroy(true);
			scene.destroy({ children: true });
			behind.destroy(true);
			plants.destroy(true);
			shader?.destroy();
		};
	});
</script>
