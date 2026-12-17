<script lang="ts" module>
	import * as PIXI from 'pixi.js';

	const VERTEX = `
		in vec2 aPosition;
		in vec2 aUV;
		out vec2 vUV;
		uniform mat3 uProjectionMatrix;
		uniform mat3 uWorldTransformMatrix;
		uniform mat3 uTransformMatrix;
		void main() {
			mat3 mvp = uProjectionMatrix * uWorldTransformMatrix * uTransformMatrix;
			gl_Position = vec4((mvp * vec3(aPosition, 1.0)).xy, 0.0, 1.0);
			vUV = aUV;
		}
	`;

	// The idle .blends' material, in linear colour like Blender's (c: the picture's, unpremultiplied):
	// a light of uRadius picture px at uLight (the still's uv) with uPower lights the whole ice a little,
	// the ice round it more (both by the ice's depth, the masks' blue) and the cracks round it (green)
	// towards white; a shine (the free spins symbol's) brightens the masks' red towards white in a band
	// at uShine along 0.5 u + v, uShineWidth wide; then back to sRGB as the Standard view does, clipped.
	// uSpan: the picture's px across the still. uColor: the mesh's tint and alpha (Pixi's).
	const FRAGMENT = `
		in vec2 vUV;
		out vec4 finalColor;
		uniform sampler2D uPicture;
		uniform sampler2D uMasks;
		uniform vec2 uLight;
		uniform float uPower;
		uniform float uSpan;
		uniform float uRadius;
		uniform float uWhole;
		uniform float uSpot;
		uniform float uCrack;
		uniform float uTint;
		uniform float uWhite;
		uniform float uShine;
		uniform float uShineStrength;
		uniform float uShineWidth;
		uniform vec4 uColor;

		vec3 toLinear(vec3 c) {
			return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
		}
		vec3 toSrgb(vec3 c) {
			c = clamp(c, 0.0, 1.0);
			return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
		}

		void main() {
			vec4 p = texture(uPicture, vUV);
			if (p.a <= 0.0) {
				finalColor = vec4(0.0);
				return;
			}
			vec3 c = toLinear(p.rgb / p.a);
			vec3 m = texture(uMasks, vUV).rgb;
			float spot = (1.0 - smoothstep(0.0, 1.0, length((vUV - uLight) * uSpan) / uRadius)) * uPower;
			vec3 lit = c * (1.0 + (uPower * uWhole + spot * uSpot) * m.b)
				+ (c * uTint + uWhite) * (spot * uCrack * m.g);
			float d = (0.5 * vUV.x + vUV.y - uShine) / uShineWidth;
			lit = mix(lit, vec3(1.0), exp(-d * d) * uShineStrength * m.r);
			finalColor = vec4(toSrgb(lit) * p.a, p.a) * uColor;
		}
	`;
</script>

<script lang="ts">
	import { onDestroy } from 'svelte';
	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import type { SymbolArt } from '../game/constants';

	// An idle (the user's IDLE/ice_<letter>_idle.blends and IDLE/ice_fs_idle.blend): nothing moves, a
	// light travels through the inside of its ice once (its glow's keys, 4 s), drawn with the material's
	// own sums over the still, the same size and place as the still; the free spins symbol's then shines
	// down its letters and two twinkles glint on them (sprites of its `twinkle`). Timed from startedAt
	// (performance.now() ms), shared by every one of the symbol glowing, so they glow together. Calls
	// onend(id) when it is over or taken off the board. (No WebGL: just the still.)
	type Props = {
		art: SymbolArt & { idle: NonNullable<SymbolArt['idle']> };
		size: number;
		id: number;
		startedAt: number;
		onend: (id: number) => void;
	};

	const props: Props = $props();
	const id = props.id;
	const startedAt = props.startedAt;
	const glow = props.art.idle.glow;
	const keys = glow.keys;
	const frames = keys.length;

	const context = getContext();
	const parent = getContextParent();
	const app = context.stateApp.pixiApplication;
	const assets = context.stateApp.loadedAssets;
	const picture = assets?.[props.art.key] as PIXI.Texture | undefined;
	const masks = assets?.[props.art.idle.mask] as PIXI.Texture | undefined;
	const webgl = app?.renderer.type === PIXI.RendererType.WEBGL;

	const half = props.size / 2;
	const shader =
		webgl && picture && masks
			? PIXI.Shader.from({
					gl: { vertex: VERTEX, fragment: FRAGMENT },
					resources: {
						uPicture: picture.source,
						uMasks: masks.source,
						glowUniforms: {
							uLight: { value: new Float32Array([keys[0][0], keys[0][1]]), type: 'vec2<f32>' },
							uPower: { value: 0, type: 'f32' },
							uSpan: { value: glow.span, type: 'f32' },
							uRadius: { value: glow.radius, type: 'f32' },
							uWhole: { value: glow.whole, type: 'f32' },
							uSpot: { value: glow.spot, type: 'f32' },
							uCrack: { value: glow.crack, type: 'f32' },
							uTint: { value: glow.tint, type: 'f32' },
							uWhite: { value: glow.white, type: 'f32' },
							uShine: { value: -10, type: 'f32' },
							uShineStrength: { value: glow.shine?.strength ?? 0, type: 'f32' },
							uShineWidth: { value: glow.shine?.width ?? 1, type: 'f32' },
						},
					},
				})
			: undefined;
	const geometry = shader
		? new PIXI.MeshGeometry({
				positions: new Float32Array([-half, -half, half, -half, half, half, -half, half]),
				uvs: new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]),
				indices: new Uint32Array([0, 1, 2, 0, 2, 3]),
			})
		: undefined;
	const node = new PIXI.Container();
	node.addChild(
		shader && geometry
			? new PIXI.Mesh({ geometry, shader })
			: new PIXI.Sprite({ texture: picture, anchor: 0.5, width: props.size, height: props.size }),
	);
	// the twinkles, over it (only with the glow)
	const twinkleTexture = props.art.idle.twinkle
		? (assets?.[props.art.idle.twinkle] as PIXI.Texture | undefined)
		: undefined;
	const twinkles =
		shader && twinkleTexture
			? (glow.twinkles ?? []).map((twinkle) => {
					const sprite = new PIXI.Sprite({ texture: twinkleTexture, anchor: 0.5, visible: false });
					node.addChild(sprite);
					return { ...twinkle, sprite };
				})
			: [];
	parent.addToParent(node);

	let ended = false;
	const end = () => {
		if (ended) return;
		ended = true;
		props.onend(id);
	};

	// between key i and the next, t of the way
	const between = (from: readonly number[], to: readonly number[], k: number, t: number) =>
		from[k] + (to[k] - from[k]) * t;

	// the light's (and shine's, twinkles') place and power at `frame` (a fraction of the render's frames)
	const setLight = (frame: number) => {
		if (!shader) return;
		const i = Math.min(Math.floor(frame), frames - 1);
		const j = Math.min(i + 1, frames - 1);
		const t = Math.min(frame - i, 1);
		const uniforms = shader.resources.glowUniforms.uniforms;
		uniforms.uLight[0] = between(keys[i], keys[j], 0, t);
		uniforms.uLight[1] = between(keys[i], keys[j], 1, t);
		uniforms.uPower = between(keys[i], keys[j], 2, t);
		if (glow.shine) uniforms.uShine = between(keys[i], keys[j], 3, t);
		for (const twinkle of twinkles) {
			const k = frame - twinkle.from;
			const n = twinkle.keys.length;
			twinkle.sprite.visible = k >= 0 && k < n;
			if (!twinkle.sprite.visible) continue;
			const a = twinkle.keys[Math.floor(k)];
			const b = twinkle.keys[Math.min(Math.floor(k) + 1, n - 1)];
			const s = k - Math.floor(k);
			twinkle.sprite.x = (between(a, b, 0, s) - 0.5) * props.size;
			twinkle.sprite.y = (between(a, b, 1, s) - 0.5) * props.size;
			twinkle.sprite.width = twinkle.sprite.height = between(a, b, 2, s) * props.size;
			twinkle.sprite.rotation = between(a, b, 3, s);
			twinkle.sprite.alpha = between(a, b, 4, s);
		}
	};

	const tick = () => {
		const frame = (Math.max(0, performance.now() - startedAt) / 1000) * glow.fps;
		if (frame >= frames) end();
		else setLight(frame);
	};
	// (one joining late, e.g. one that has just landed, starts where the others are)
	tick();

	$effect(() => {
		const ticker = app?.ticker;
		if (!ticker) return;
		ticker.add(tick);
		return () => ticker.remove(tick);
	});

	onDestroy(() => {
		end();
		// (the mesh or still and the twinkles with it; not the textures)
		node.destroy({ children: true });
		shader?.destroy();
		geometry?.destroy();
	});
</script>
