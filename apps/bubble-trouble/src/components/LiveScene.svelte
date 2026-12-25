<script lang="ts">
	// One of the game's moving backgrounds (../game/liveScene.ts: the sea floor, the sunken ship): drawn at the picture's own px
	// into a texture, at the .blend's 30 frames a second, and that is shown (in the picture's px, see Background), so it costs the
	// same on any screen. It is made, and its first frame drawn, as soon as its pictures are loaded, so that it can come up
	// at once; only while it is `shown` does it move. What its shader moves (the water, the rays, the light) moves with
	// WebGL 2 only (the game asks for WebGL): anything else gets that as a still picture, the pieces and the bubbles moving over it.
	import { untrack } from 'svelte';
	import * as PIXI from 'pixi.js';
	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import type assets from '../game/assets';
	import {
		VERTEX,
		bubbleAt,
		createPieces,
		createWater,
		movePieces,
		type Scene,
	} from '../game/liveScene';

	type Props = { scene: Scene<keyof typeof assets>; shown: boolean };

	const props: Props = $props();
	const context = getContext();
	const parent = getContextParent();
	const app = context.stateApp.pixiApplication;

	const renderer = app?.renderer;
	const webgl2 =
		renderer?.type === PIXI.RendererType.WEBGL &&
		(renderer as PIXI.WebGLRenderer).context.webGLVersion === 2;

	const { rig, fragment, painting, pieces: sheetKey, maps } = props.scene;
	const keys = [painting, sheetKey, ...Object.values(maps)];
	const ready = $derived(keys.every((key) => !!context.stateApp.loadedAssets?.[key]));

	let live = $state.raw<{ sprite: PIXI.Sprite; tick: () => void }>();

	$effect(() => {
		if (!ready || !app) return;
		const loaded = (key: keyof typeof assets) =>
			untrack(() => context.stateApp.loadedAssets[key] as PIXI.Texture);
		const picture = loaded(painting);
		const sheet = loaded(sheetKey);
		// (Pixi takes a picture that isn't drawn for a minute off the graphics card: not these, or the change to the other
		// background would stutter)
		for (const key of keys) loaded(key).source.autoGarbageCollect = false;
		const { width, height } = rig.picture;
		const stage = new PIXI.Container();

		// what lies behind: the water, the light, the rays
		const turn = new PIXI.UniformGroup({ uTurn: { value: 0, type: 'f32' } });
		const water = createWater(rig);
		const behind = new PIXI.Geometry({
			attributes: {
				aPosition: { buffer: water.positions, format: 'float32x2' },
				aRay: { buffer: water.rays, format: 'float32' },
			},
			indexBuffer: water.indices,
		});
		const shader = webgl2
			? PIXI.Shader.from({
					gl: { vertex: VERTEX, fragment },
					resources: {
						uPicture: picture.source,
						...Object.fromEntries(
							Object.entries(maps).map(([name, key]) => [name, loaded(key).source]),
						),
						turn,
					},
				})
			: undefined;
		stage.addChild(
			shader ? new PIXI.Mesh({ geometry: behind, shader }) : new PIXI.Sprite({ texture: picture }),
		);

		// the bubbles over it
		const bubbles = rig.bubbles.map((bubble) => {
			const [x, y, frameWidth, frameHeight] = bubble.at;
			const texture = new PIXI.Texture({
				source: sheet.source,
				frame: new PIXI.Rectangle(x, y, frameWidth, frameHeight),
			});
			const sprite = stage.addChild(new PIXI.Sprite({ texture }));
			sprite.scale.set(bubble.box[2] / frameWidth, bubble.box[3] / frameHeight);
			return { bubble, texture, sprite };
		});

		// and in front the cut pieces
		const pieces = createPieces(rig);
		const positions = pieces.rest.slice();
		const mesh = new PIXI.MeshGeometry({ positions, uvs: pieces.uvs, indices: pieces.indices });
		mesh.batchMode = 'no-batch';
		stage.addChild(new PIXI.Mesh({ geometry: mesh, texture: sheet }));

		const target = PIXI.RenderTexture.create({ width, height, resolution: 1 });
		const sprite = new PIXI.Sprite({ texture: target, visible: false });
		parent.parent.addChild(sprite);

		let seconds = 0;
		let drawn = -1;
		const tick = () => {
			const frame = Math.floor(seconds * rig.fps) % rig.frames;
			seconds += app.ticker.deltaMS / 1000;
			if (frame === drawn) return;
			drawn = frame;
			turn.uniforms.uTurn = frame / rig.frames;
			for (const one of bubbles) {
				const { x, y, alpha } = bubbleAt(rig, one.bubble, frame);
				one.sprite.position.set(x, y);
				one.sprite.alpha = alpha;
			}
			movePieces(rig, pieces, frame, positions);
			mesh.getBuffer('aPosition').update();
			app.renderer.render({
				container: stage,
				target,
				clear: true,
				clearColor: [0, 0, 0, 1],
			});
		};
		tick();
		live = { sprite, tick };

		return () => {
			live = undefined;
			if (!sprite.destroyed) sprite.destroy();
			target.destroy(true);
			stage.destroy({ children: true });
			for (const { texture } of bubbles) texture.destroy();
			behind.destroy(true);
			mesh.destroy(true);
			shader?.destroy();
		};
	});

	$effect(() => {
		if (!live || !app) return;
		const { sprite, tick } = live;
		if (!sprite.destroyed) sprite.visible = props.shown;
		if (!props.shown) return;
		app.ticker.add(tick);
		return () => app.ticker.remove(tick);
	});
</script>
