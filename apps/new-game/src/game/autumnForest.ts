// The background's autumn forest: the user's autumn_forest_idle.blend ('blender stuff' IDLE/, its scripts and layers
// in folders/autumn_forest_idle; the user, 2026-12-15: "add IDLE\autumn_forest_idle.blend as the game background"),
// redone as a WebGL shader so the game draws it live instead of playing its 360 rendered frames. It works as the
// .blend's material does (build_scene.py), on the same layers and settings (art-source/background.py, RIG):
// - the 14 branches are laid over the picture back to front, each bent about its stump by the wind there (more the
//   further out, the wave reaching its tip a little later), its leaves drifting a little on their own, and kept
//   behind the trunk or rock that hides its cut end;
// - the light rays from the top right: shafts drifting, brightening and fading, brighter patches running down them.
// The wind and the rays are the bake's own waves (bake_motion.py), summed here a row a frame (motionRow) instead of
// read from its .exr files. Where nothing moves, the picture exactly. Loops every FRAMES / FPS s. Drawn over the
// still picture by AutumnForest.svelte, only where anything moves (AREA, the top of the picture).
//
// One import (the generated rig), no others, so Node can load it to check it outside the game.
import { RIG } from './autumnForestRig';

export const PICTURE = RIG.picture;
export const AREA = RIG.area;
export const FPS = RIG.fps;
export const FRAMES = RIG.frames;
const STRIP = RIG.strip;
const TAU = 2 * Math.PI;

// ---------------------------------------------------------------- the motion, a row a frame

type Waves = { readonly norm: number; readonly waves: readonly (readonly number[])[] };

// a sum of waves (kx across the strip, kt round the loop) at every column of the strip, added to out[column * 4 +
// channel] x scale; turned a column at a time (no sines per column)
const addWaves = (out: Float32Array, offset: number, channel: number, { norm, waves }: Waves, frame: number, scale = 1) => {
	for (const [kx, kt, amp, phase] of waves) {
		const start = phase - (TAU * kt * frame) / FRAMES;
		const step = (TAU * kx) / STRIP;
		const stepCos = Math.cos(step);
		const stepSin = Math.sin(step);
		let cos = Math.cos(start);
		let sin = Math.sin(start);
		const a = (amp / norm) * scale;
		for (let column = 0; column < STRIP; column++) {
			out[offset + column * 4 + channel] += a * cos;
			const next = cos * stepCos - sin * stepSin;
			sin = sin * stepCos + cos * stepSin;
			cos = next;
		}
	}
};

// The baked motion's two rows at a frame (0 .. FRAMES - 1), as the shader reads them: STRIP columns x 4 floats each.
// Row 0, the wind (layers/wind.exr): red the gust (-1 .. 1), blue and alpha the leaves' own drift sideways and up
// and down. Row 1, the rays (layers/rays.exr): red the shafts' light (0 .. 1), green the patches along them (about
// 1), blue the shafts' average over the loop.
export const MOTION_SIZE = { width: STRIP, height: 2 };
export const motionRow = (frame: number, out: Float32Array) => {
	out.fill(0);
	const { wind, rays } = RIG;
	addWaves(out, 0, 0, wind.gust, frame);
	addWaves(out, 0, 2, wind.flutterX, frame);
	addWaves(out, 0, 3, wind.flutterY, frame);

	const row = STRIP * 4;
	const [driftAll, driftPhase, driftEach] = rays.drift;
	const drift = driftAll * Math.sin((TAU * frame) / FRAMES + driftPhase);
	const { from, values } = rays.mean;
	for (const [centre, width, k, pa, kd, pd] of rays.shafts.list) {
		let a = 0.5 + 0.5 * Math.cos((TAU * k * frame) / FRAMES + pa);
		a = (a * a * (3 - 2 * a)) / rays.shafts.norm;
		const middle = centre + drift + driftEach * Math.sin((TAU * kd * frame) / FRAMES + pd);
		// (only where the rays' band can be: elsewhere the shader doesn't read them)
		for (let column = from; column < from + values.length; column++) {
			const t = (column - middle) / width;
			out[row + column * 4] += a * Math.exp(-t * t);
		}
	}
	for (let column = 0; column < STRIP; column++) out[row + column * 4 + 1] = 1;
	addWaves(out, row, 1, rays.patches, frame, rays.patches.gain);
	values.forEach((value, index) => (out[row + (from + index) * 4 + 2] = value));
};

// ---------------------------------------------------------------- the shader

// a GLSL float literal
const f = (x: number) => (Number.isInteger(x) ? x.toFixed(1) : String(x));
// rig.py's colours are as they look on screen; the light is added in linear, as in Blender
const linear = (c: number) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);

export const VERTEX = `#version 300 es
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

// one branch: if this px is in the box it can reach, where its bend brings it from, read there, kept behind what
// hides its cut end, and laid over what is drawn so far (build_scene.py, a branch at a time)
const branchCode = (b: (typeof RIG.branches)[number]) => {
	const [ax, ay] = b.at;
	const [bx, by, bw, bh] = b.box;
	const [x0, y0, x1, y1] = b.reachBox;
	// how far out: from its stump, or from the straight edges it is held along
	const held = b.held.length
		? `max(${b.held
				.map(([side, at]) => (side === 'top' ? `y - ${f(at)}` : side === 'left' ? `x - ${f(at)}` : `${f(at)} - x`))
				.reduce((a, c) => `min(${a}, ${c})`)}, 0.0)`
		: `length(vec2(rx, ry))`;
	const hides = b.behind.length
		? `* (1.0 - ${b.behind.map((k) => `hide[${k}]`).reduce((a, c) => `max(${a}, ${c})`)})`
		: '';
	return `
		// ${b.name}
		if (x >= ${f(x0)} && x <= ${f(x1)} && y >= ${f(y0)} && y <= ${f(y1)}) {
			float rx = x - ${f(ax)};
			float ry = y - ${f(ay)};
			float s = min(${held} / ${f(b.reach)}, 1.0);
			float gust = strip(0, s * ${f(-RIG.wind.lag)} + ${f(ax + 0.3 * ay)}).r;
			float turn = gust * s * ${f(b.sway / b.length)};
			float c = cos(turn);
			float sn = sin(turn);
			float s2 = s * s * (abs(gust) * 0.5 + 0.5);
			vec2 back = vec2(c * rx - sn * ry - s2 * flutter.x, sn * rx + c * ry - s2 * flutter.y);
			vec4 leaf = branch(ivec2(${b.place[0]}, ${b.place[1]}), vec2(${f(bw)}, ${f(bh)}), back + vec2(${f(ax - bx)}, ${f(ay - by)}));
			colour += (leaf.rgb - colour) * (leaf.a ${hides});
		}`;
};

const RAYS = RIG.rays;
const RAY_ANGLE = (RAYS.angle * Math.PI) / 180;
const [V0, V1, SOFT] = RAYS.band;

// uPicture: the whole picture; uBranches: the branches packed, their colours on top and their alpha (red) ATLAS rows
// below; uHide (AREA): what hides the cut ends, the first three on top, the next three AREA rows below; uMotion:
// motionRow's two rows. One fragment per px of AREA, drawn at its own size: each px reads at its middle, as the
// render does. GLSL ES 3.00 (WebGL 2) for texelFetch: the #version line tells Pixi so.
export const FRAGMENT = `#version 300 es
	precision highp float;
	precision highp int;
	in vec2 vUV;
	out vec4 finalColor;
	uniform sampler2D uPicture;
	uniform sampler2D uBranches;
	uniform sampler2D uHide;
	uniform sampler2D uMotion;
	uniform vec4 uColor;

	vec3 toLinear(vec3 c) {
		return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), c));
	}
	vec3 toScreen(vec3 c) {
		return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(vec3(0.0031308), c));
	}
	// Blender's Map Range (smoothstep, clamped): c at v = a to d at v = b
	float ramp(float v, float a, float b, float c, float d) {
		float t = clamp((v - a) / (b - a), 0.0, 1.0);
		return c + t * t * (3.0 - 2.0 * t) * (d - c);
	}

	// a motion row at column c (px), read linearly between columns and round the strip, as the render reads the bake
	vec4 strip(int row, float c) {
		float i = floor(c);
		int a = int(mod(i, ${f(STRIP)}));
		int b = (a + 1) % ${STRIP};
		return mix(texelFetch(uMotion, ivec2(a, row), 0), texelFetch(uMotion, ivec2(b, row), 0), c - i);
	}

	// a branch's colour (linear) and alpha at t (px of its box, from its top left), read linearly between its px as
	// the render does: by hand, as its colours are stored as on screen and are read in linear light. Clear outside
	// its box (Blender's Clip: its px all round its edge are clear, so past their middles nothing shows)
	vec3 tap(ivec2 p) {
		return toLinear(texelFetch(uBranches, p, 0).rgb);
	}
	float tapAlpha(ivec2 p) {
		return texelFetch(uBranches, p + ivec2(0, ${RIG.atlas.rows}), 0).r;
	}
	vec4 branch(ivec2 place, vec2 size, vec2 t) {
		if (t.x < 0.5 || t.y < 0.5 || t.x > size.x - 0.5 || t.y > size.y - 0.5) return vec4(0.0);
		vec2 g = t - 0.5;
		vec2 i = floor(g);
		vec2 k = g - i;
		ivec2 p = place + ivec2(i);
		ivec2 dx = ivec2(1, 0);
		ivec2 dy = ivec2(0, 1);
		vec3 c = mix(mix(tap(p), tap(p + dx), k.x), mix(tap(p + dy), tap(p + dx + dy), k.x), k.y);
		float a = mix(mix(tapAlpha(p), tapAlpha(p + dx), k.x), mix(tapAlpha(p + dy), tapAlpha(p + dx + dy), k.x), k.y);
		return vec4(c, a);
	}

	void main() {
		ivec2 ip = ivec2(floor(vUV * vec2(${f(AREA.width)}, ${f(AREA.height)})));
		float x = float(ip.x) + ${f(AREA.x + 0.5)};
		float y = float(ip.y) + ${f(AREA.y + 0.5)};
		vec4 stored = texelFetch(uPicture, ip + ivec2(${AREA.x}, ${AREA.y}), 0);

		// across the rays (v) and along them (u)
		float v = x * ${f(Math.sin(RAY_ANGLE))} + y * ${f(Math.cos(RAY_ANGLE))};
		float u = x * ${f(-Math.cos(RAY_ANGLE))} + y * ${f(Math.sin(RAY_ANGLE))};
		bool rays = v > ${f(V0 - SOFT)} && v < ${f(V1 + SOFT)} && y < ${f(RAYS.fade[1])};
		bool branches = ${RIG.branches
			.map(({ reachBox: [x0, y0, x1, y1] }) => `(x >= ${f(x0)} && x <= ${f(x1)} && y >= ${f(y0)} && y <= ${f(y1)})`)
			.join(' ||\n\t\t\t')};
		// nothing moves here: the picture as it is
		if (!rays && !branches) {
			finalColor = vec4(stored.rgb, 1.0) * uColor;
			return;
		}
		vec3 colour = toLinear(stored.rgb);

		if (branches) {
			vec3 hideTop = texelFetch(uHide, ip, 0).rgb;
			vec3 hideLow = texelFetch(uHide, ip + ivec2(0, ${AREA.height}), 0).rgb;
			float hide[6] = float[6](hideTop.r, hideTop.g, hideTop.b, hideLow.r, hideLow.g, hideLow.b);
			// the leaves' own drift here (px at a branch's tip), read along two slanted lines
			vec2 flutter = vec2(strip(0, y * 0.5 + x * 0.866).b * ${f(RIG.wind.flutter[0])},
				strip(0, y * 0.94 + x * -0.342).a * ${f(RIG.wind.flutter[1])});
			${RIG.branches.map(branchCode).join('\n')}
		}

		if (rays) {
			// shafts across the band x patches along them, less their average: warm light added
			vec4 shafts = strip(1, v);
			float patches = strip(1, u + 1400.0).g;
			float band = ramp(v, ${f(V0 - SOFT)}, ${f(V0)}, 0.0, 1.0) * ramp(v, ${f(V1)}, ${f(V1 + SOFT)}, 1.0, 0.0) *
				ramp(y, ${f(RAYS.fade[0])}, ${f(RAYS.fade[1])}, 1.0, 0.0);
			float light = band * (shafts.r * patches - shafts.b) * ${f(RAYS.gain)};
			colour = max(colour + vec3(${RAYS.colour.map((c) => f(linear(c))).join(', ')}) * light, 0.0);
		}

		finalColor = vec4(toScreen(clamp(colour, 0.0, 1.0)), 1.0) * uColor;
	}
`;
