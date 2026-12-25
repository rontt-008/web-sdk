import * as PIXI from 'pixi.js';
import type { getContextSpine } from 'pixi-svelte';

// The mascot changes colour in his moods (the user's pufferfish_shocked, _sad and _mad.blend): he goes pale from his head down, dull and bluish,
// or red, his cheeks first. In the .blends each of his pictures fades over into a recoloured one, not everywhere at the same time;
// the recoloured ones are sums over the pictures' own colours, so here his drawing does them itself, px by px.
// How far a mood is on (`heat`, 0 to 1.95) is what its animation moves the skeleton's bones `pale`, `dull` and `red` by, times 100, and
// how a part changes is its slot's dark colour (art-source/mascot-spine.py), which isn't used as that: red = all of it, green = a mouth,
// only its lips, blue = an eye's ring, not the white in it. The rest (eyes, teeth, bubbles) stays as it is.
const BONES = ['pale', 'dull', 'red'];
// the middle of his body, the skeleton's origin, in the picture the colours were drawn on (1426 x 1103 px), and the size of the shader's px
const BODY = { x: 640, y: 566 };
const UNIT = 0.001;

// where on that picture a point of him is, whatever he is doing: as if he were still in one piece with it, he only floats
const uniforms = new PIXI.UniformGroup({
	uHeat: { value: new Float32Array(3), type: 'vec3<f32>' },
	uFish: { value: new PIXI.Matrix(), type: 'mat3x3<f32>' },
});

const moodBit = {
	name: 'mascot-mood-bit',
	vertex: {
		header: /* glsl */ `
			in vec4 aDarkColor;
			out vec3 vTurns;
			out vec2 vFish;
			uniform mat3 uFish;
		`,
		main: /* glsl */ `
			vTurns = aDarkColor.rgb / max(aColor.a, 0.004);
			vFish = (uFish * vec3(aPosition, 1.0)).xy;
		`,
	},
	fragment: {
		header: /* glsl */ `
			in vec3 vTurns;
			in vec2 vFish;
			uniform vec3 uHeat;

			float greyOf(vec3 c) { return dot(c, vec3(0.30, 0.59, 0.11)); }
			float blob(vec2 middle, vec2 size) { vec2 off = (vFish - middle) / size; return exp(-dot(off, off)); }
			// how much of the other colour is there by now: later in one place than in another, and not all of it everywhere
			float turned(float heat, float late, float most) {
				return smoothstep(0.0, 0.95, heat - clamp(late, 0.0, 1.0)) * clamp(most, 0.0, 1.0);
			}
		`,
		end: /* glsl */ `
			if (vTurns.r + vTurns.g + vTurns.b > 0.5 && outColor.a > 0.0) {
				vec3 c = outColor.rgb / outColor.a;
				float chroma = max(max(c.r, c.g), c.b) - min(min(c.r, c.g), c.b);
				float isMouth = step(0.5, vTurns.g);
				float part = mix(1.0, clamp((chroma - 0.26) / 0.16, 0.0, 1.0), isMouth);
				part *= 1.0 - step(0.5, vTurns.b) * clamp((0.45 - chroma) / 0.2, 0.0, 1.0);
				float uneven = 0.05 * sin(vFish.x / 0.097 + 1.0) * sin(vFish.y / 0.083);

				if (uHeat.x > 0.0) {
					float k = smoothstep(0.10, 0.55, greyOf(c)) * 0.56;
					vec3 pale = mix(c, vec3(1.0, 0.972, 0.86), k);
					float late = 0.05 + 0.95 * smoothstep(0.09, 0.9, vFish.y) + uneven;
					c = mix(c, pale, part * turned(uHeat.x, late, 0.92 - 0.30 * smoothstep(0.8, 1.35, vFish.x)));
				}
				if (uHeat.y > 0.0) {
					vec3 dull = clamp((c * 0.72 + greyOf(c) * 0.28) * vec3(0.985, 0.945, 1.08), 0.0, 1.0);
					c = mix(c, dull, part * turned(uHeat.y, 0.5 + uneven, 0.62));
				}
				if (uHeat.z > 0.0) {
					vec3 skin = vec3(0.94 * c.r, 0.23 * c.g + 0.36 * c.b, 0.14 * c.g + 0.45 * c.b);
					vec3 red = mix(skin, c * vec3(0.86, 0.38, 0.46), isMouth);
					float cheeks = 1.0 - (1.0 - blob(vec2(0.232, 0.560), vec2(0.150, 0.105))) * (1.0 - blob(vec2(0.612, 0.580), vec2(0.185, 0.120)));
					float face = blob(vec2(0.425, 0.430), vec2(0.430, 0.330));
					float most = 0.74 + 0.20 * face + 0.30 * cheeks - 0.30 * smoothstep(0.76, 1.33, vFish.x) - 0.26 * smoothstep(0.64, 1.01, vFish.y);
					c = mix(c, red, part * turned(uHeat.z, clamp(1.0 - 0.55 * face - 0.60 * cheeks, 0.0, 1.0) + uneven, max(most, 0.30)));
				}
				finalColor = vec4(c * outColor.a, outColor.a) * vColor;
			}
		`,
	},
};

let shader: PIXI.Shader | undefined;
const shaderOf = (maxTextures: number) =>
	(shader ??= new PIXI.Shader({
		glProgram: PIXI.compileHighShaderGlProgram({
			name: 'mascot-mood',
			bits: [
				PIXI.colorBitGl,
				moodBit,
				PIXI.generateTextureBatchBitGl(maxTextures),
				PIXI.roundPixelsBitGl,
			],
		}),
		resources: { batchSamplers: PIXI.getBatchSamplersUniformGroup(maxTextures), mood: uniforms },
	}));

// Spine draws a skeleton that has dark colours with this batcher of its own; no other one in the game has any. From here on it does that
// with the shader above.
export const drawMoods = () => {
	if (shader) return;
	const batchers = PIXI.BatcherPipe._availableBatchers;
	const SpineBatcher = batchers.darkTint as new () => PIXI.DefaultBatcher;
	batchers.darkTint = class extends SpineBatcher {
		shader = shaderOf(this.maxTextures);
	};
};

const place = new PIXI.Matrix();
const isWebGL = (renderer: PIXI.Renderer): renderer is PIXI.WebGLRenderer =>
	renderer.type === PIXI.RendererType.WEBGL;

/** Before each drawing: what the shader has to know of him */
export const updateMoods = (renderer: PIXI.Renderer, spine: ReturnType<typeof getContextSpine>) => {
	const { skeleton } = spine;
	const float = skeleton.findBone('float');
	const heat = BONES.map((name) => (skeleton.findBone(name)?.x ?? 0) / 100);
	const now = uniforms.uniforms.uHeat;
	if (!float || !isWebGL(renderer) || heat.every((value, i) => value === 0 && now[i] === 0)) return;

	now.set(heat);
	uniforms.uniforms.uFish
		.copyFrom(spine.groupTransform)
		.append(place.set(float.a, float.c, float.b, float.d, float.worldX, float.worldY))
		.invert()
		.scale(1, -1)
		.translate(BODY.x, BODY.y)
		.scale(UNIT, UNIT);
	// (Pixi hands a batcher's shader its values only the first time it draws with it)
	if (shader) renderer.shader.bind(shader);
};
