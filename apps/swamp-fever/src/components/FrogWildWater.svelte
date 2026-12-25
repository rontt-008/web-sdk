<script lang="ts" module>
	import * as PIXI from 'pixi.js';

	const VERTEX = `
		in vec2 aPosition;
		in vec2 aUV;
		out vec2 vAt;
		uniform mat3 uProjectionMatrix;
		uniform mat3 uWorldTransformMatrix;
		uniform mat3 uTransformMatrix;
		void main() {
			mat3 mvp = uProjectionMatrix * uWorldTransformMatrix * uTransformMatrix;
			gl_Position = vec4((mvp * vec3(aPosition, 1.0)).xy, 0.0, 1.0);
			vAt = aUV;
		}
	`;

	// The .blends' own water (frog/folders/frog_wild_idle/scripts/build_scene.py), in px of the 512, y down. The picture is
	// moved by five waves, less the lower down, and by its slosh; a wider, slower one makes it shimmer against its blue.
	// Each wave is its difference from the still's, so the still's water is the picture as it is.
	// uClock: how far round the water is (1: all the way); uSlosh: px across, up.
	const FRAGMENT = `
		precision highp float;
		in vec2 vAt;
		out vec4 finalColor;
		uniform sampler2D uWater;
		uniform float uClock;
		uniform vec2 uSlosh;
		uniform vec4 uColor;

		float angled(vec2 k, float phase, float times) {
			return sin(6.2831853 * fract(dot(vAt, k) + phase + uClock * times));
		}
		float wave(float px, vec2 k, float times, float phase) {
			return px * (angled(k, phase, times) - angled(k, phase, 0.0));
		}

		void main() {
			float calm = mix(1.0, 0.42, smoothstep(330.0, 430.0, vAt.y));
			vec2 moved = calm * vec2(
				wave(7.5, vec2(0.0006, 1.0 / 230.0), 1.0, 0.10)
					+ wave(4.6, vec2(0.0010, -1.0 / 128.0), 2.0, 0.42)
					+ wave(2.0, vec2(-0.0030, 1.0 / 74.0), 3.0, 0.75),
				wave(1.7, vec2(1.0 / 120.0, 0.0030), 2.0, 0.30)
					+ wave(1.0, vec2(-1.0 / 67.0, 0.0050), 3.0, 0.05)
			);
			moved.x += uSlosh.x * angled(vec2(0.0, 1.0 / 165.0), 0.2, 0.0);
			moved.y += uSlosh.y * angled(vec2(1.0 / 300.0, 0.0), 0.05, 0.0);
			vec3 water = texture(uWater, clamp((vAt - moved) / 512.0, 0.0, 1.0)).rgb;
			float shimmer = 1.0 + wave(0.13, vec2(1.0 / 210.0, 1.0 / 90.0), 2.0, 0.0);
			vec3 blue = vec3(0.0, 0.2627, 0.5765);
			finalColor = vec4(clamp(blue + (water - blue) * shimmer, 0.0, 1.0), 1.0) * uColor;
		}
	`;

	// once round in the .blends' 6 s
	const ROUND_MS = 6000;
</script>

<script lang="ts">
	import { onDestroy } from 'svelte';
	import { getContextParent, getContextSpine } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { FROG_WILD_RIG } from '../game/frogWildRig';

	// The water behind the frog WILD, in his skeleton's slot `water` (FrogWild): the .blends' shader over its picture,
	// inside its outline (frogWildRig). It goes round on its own clock; what his animations do to it besides (it sloshes as
	// he lands and is pulled) is on the bones `water` and `water_up` (art-source/frog-wild-spine.py). Without WebGL: its
	// picture, still.
	const context = getContext();
	const parent = getContextParent();
	const spine = getContextSpine();
	const app = context.stateApp.pixiApplication;
	const picture = context.stateApp.loadedAssets.frogWildWater as PIXI.Texture;

	const { size, foot, water: outline } = FROG_WILD_RIG;
	const uvs = new Float32Array(outline.map((at) => at + size / 2));
	const points = outline.length / 2;
	// (a fan from its first point)
	const indices = new Uint32Array(
		Array.from({ length: points - 2 }, (_, i) => [0, i + 1, i + 2]).flat(),
	);
	const shader =
		app?.renderer.type === PIXI.RendererType.WEBGL
			? PIXI.Shader.from({
					gl: { vertex: VERTEX, fragment: FRAGMENT },
					resources: {
						uWater: picture.source,
						waterUniforms: {
							uClock: { value: 0, type: 'f32' },
							uSlosh: { value: new Float32Array(2), type: 'vec2<f32>' },
						},
					},
				})
			: undefined;
	const positions = new Float32Array(outline);
	const geometry = new PIXI.MeshGeometry({
		positions,
		uvs: shader ? uvs : uvs.map((at) => at / size),
		indices,
	});
	const mesh = shader
		? new PIXI.Mesh({ geometry, shader })
		: new PIXI.Mesh({ geometry, texture: picture });
	// (the slot is at his foot)
	mesh.y = -foot;
	parent.addToParent(mesh);

	const across = spine.skeleton.findBone('water')!;
	const up = spine.skeleton.findBone('water_up')!;
	const tick = () => {
		if (!shader || !spine.visible) return;
		const { uniforms } = shader.resources.waterUniforms;
		uniforms.uClock = ((performance.now() % ROUND_MS) / ROUND_MS + across.x / 1000 + 10) % 1;
		uniforms.uSlosh[0] = across.y / 10;
		uniforms.uSlosh[1] = up.x / 10;
	};

	$effect(() => {
		const ticker = app?.ticker;
		if (!ticker) return;
		ticker.add(tick);
		return () => ticker.remove(tick);
	});

	// (the mesh goes with its parent; the picture is the game's)
	onDestroy(() => {
		shader?.destroy();
		geometry.destroy();
	});
</script>
