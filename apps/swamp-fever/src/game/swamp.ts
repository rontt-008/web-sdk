// The background's swamp: the user's swamp_idle.blend ('blender stuff' IDLE/, its scripts and layers in
// folders/swamp_idle; the user, 2026-12-22: "add this bg"), drawn live instead of playing its 360 rendered frames. It
// works as the .blend does (build_scene.py), on the same layers and settings (art-source/background.py, RIG):
// - a shader draws what lies behind: the sky with its clouds drifting (each dissolving into the next one coming
//   along behind it), and the water, its painted picture shifted and lit by six sets of ripples, with the soft rings;
// - the cut pieces (far trees, trees, mosses, reeds, grass, pads) lie over it as one mesh, bent by the wind: each
//   part's points move by a few shapes, each swinging with its own waves (movePieces).
// Loops every FRAMES / FPS s. All in the picture's px, y down. Drawn by Swamp.svelte.
//
// One import (the generated rig), no others, so Node can load it to check it outside the game.
import { RIG } from './swampRig';

export const PICTURE = RIG.picture;
export const FPS = RIG.fps;
export const FRAMES = RIG.frames;
// the big lily pad's box, where the mascot is going to sit: kept in sight (stateGame boardLayout, backgroundLayout)
export const PAD = RIG.pad;

// ---------------------------------------------------------------- the pieces

const bytes = (base64: string) => Uint8Array.from(atob(base64), (char) => char.charCodeAt(0));

type MovingPart = { start: number; points: number; waves: number[][]; shapes: Int8Array };

// The mesh of all the pieces, back to front: a square grid over each part (cells: which of its squares there are, a
// row at a time), its points on the grid's lines, the last ones on the picture's edge
export const createPieces = () => {
	const { sheet, points } = RIG.pieces;
	const rest = new Float32Array(points * 2);
	const uvs = new Float32Array(points * 2);
	const indices: number[] = [];
	const moving: MovingPart[] = [];
	let point = 0;

	for (const { cell, grid, end, cells, waves, shapes, at } of RIG.parts) {
		const [left, top, columns, rows] = grid;
		const bits = bytes(cells);
		const has = (column: number, row: number) => {
			if (column < 0 || row < 0 || column >= columns || row >= rows) return false;
			const i = row * columns + column;
			return ((bits[i >> 3] >> (7 - (i & 7))) & 1) === 1;
		};

		const start = point;
		const ids = new Map<number, number>();
		const id = (column: number, row: number) => ids.get(row * (columns + 1) + column) as number;
		for (let row = 0; row <= rows; row++) {
			for (let column = 0; column <= columns; column++) {
				const used =
					has(column, row) ||
					has(column - 1, row) ||
					has(column, row - 1) ||
					has(column - 1, row - 1);
				if (!used) continue;
				const x = Math.min((left + column) * cell, end[0]);
				const y = Math.min((top + row) * cell, end[1]);
				rest.set([x, y], point * 2);
				uvs.set(
					[(at[0] + x - left * cell) / sheet[0], (at[1] + y - top * cell) / sheet[1]],
					point * 2,
				);
				ids.set(row * (columns + 1) + column, point++);
			}
		}
		for (let row = 0; row < rows; row++) {
			for (let column = 0; column < columns; column++) {
				if (!has(column, row)) continue;
				const [a, b] = [id(column, row), id(column + 1, row)];
				const [c, d] = [id(column + 1, row + 1), id(column, row + 1)];
				indices.push(a, b, c, a, c, d);
			}
		}
		if (waves.length) {
			moving.push({
				start,
				points: point - start,
				waves,
				shapes: new Int8Array(bytes(shapes).buffer),
			});
		}
	}

	return { rest, uvs, indices: new Uint32Array(indices), moving };
};

// The pieces' points at a frame (0 .. FRAMES - 1), into `positions`
export const movePieces = (
	{ rest, moving }: Pick<ReturnType<typeof createPieces>, 'rest' | 'moving'>,
	frame: number,
	positions: Float32Array,
) => {
	const turn = (2 * Math.PI * frame) / FRAMES;
	// each of the wind's harmonics at this frame: a cosine and a sine
	const winds = Array.from({ length: RIG.harmonics }, (_, k) => [
		Math.cos((k + 1) * turn),
		Math.sin((k + 1) * turn),
	]);
	positions.set(rest);
	for (const { start, points, waves, shapes } of moving) {
		waves.forEach((wave, shape) => {
			// its steady part, then its share of each harmonic
			let much = wave[0];
			for (let k = 0; k < winds.length; k++) {
				much += wave[2 * k + 1] * winds[k][0] + wave[2 * k + 2] * winds[k][1];
			}
			// (all the points' ways across, then all their ways down)
			const across = shape * points * 2;
			for (let i = 0; i < points; i++) {
				positions[(start + i) * 2] += much * shapes[across + i];
				positions[(start + i) * 2 + 1] += much * shapes[across + points + i];
			}
		});
	}
};

// ---------------------------------------------------------------- the sky and the water

const float = (value: number) => (Number.isInteger(value) ? `${value}.0` : `${value}`);
const vec = (values: readonly number[]) => `vec${values.length}(${values.map(float).join(', ')})`;
const list = (type: string, values: readonly string[]) =>
	`${type}[${values.length}](${values.join(', ')})`;

const { water, rings, clouds } = RIG;
const [calmAt, calmSize, calmAmount] = water.calm as [number[], number[], number];
const ripples = water.ripples as number[][];
const ringList = rings.each as [number[], number[], number[], number][];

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
}`;

export const FRAGMENT = `#version 300 es
precision highp float;
in vec2 vUV;
out vec4 finalColor;
uniform sampler2D uPicture; // the sky without its clouds above the shore, the still water below it
uniform sampler2D uClouds; // what each cloud adds to the sky: (byte - zero) x step
uniform float uTurn; // 0 .. 1 round the loop

const vec2 SIZE = ${vec([PICTURE.width, PICTURE.height])};
const float SHORE = ${float(RIG.shore)};
const float TAU = 6.283185307;

// each cloud's box in the picture, its corner in the clouds' picture, its drift (px a loop) and where it starts
const vec4 CLOUD_BOX[${clouds.each.length}] = ${list(
	'vec4',
	clouds.each.map(({ box }) => vec(box)),
)};
const vec4 CLOUD_WAY[${clouds.each.length}] = ${list(
	'vec4',
	clouds.each.map(({ at, drift, start }) => vec([...at, drift, start])),
)};

// each set of ripples: its direction, the px between its crests, how many pass a loop; its pull across, up and
// down, its light and its phase
const vec4 RIPPLE_WAY[${ripples.length}] = ${list(
	'vec4',
	ripples.map(([degrees, gap, times]) => {
		const angle = (degrees * Math.PI) / 180;
		return vec([Math.sin(angle), Math.cos(angle), gap, times]);
	}),
)};
const vec4 RIPPLE_PULL[${ripples.length}] = ${list(
	'vec4',
	ripples.map(([, , , across, updown, light, phase]) => vec([across, updown, light, phase])),
)};

// each ring's middle and start; its size as it starts and as it ends
const vec3 RING_AT[${ringList.length}] = ${list(
	'vec3',
	ringList.map(([at, , , start]) => vec([...at, start])),
)};
const vec4 RING_SIZE[${ringList.length}] = ${list(
	'vec4',
	ringList.map(([, from, to]) => vec([...from, ...to])),
)};

vec3 sky(vec2 p) {
	vec3 colour = texture(uPicture, vec2(p.x, min(p.y, SHORE - 0.5)) / SIZE).rgb;
	for (int i = 0; i < ${clouds.each.length}; i++) {
		vec4 box = CLOUD_BOX[i];
		vec4 way = CLOUD_WAY[i];
		if (p.y < box.y || p.y > box.y + box.w) continue;
		float age = fract(uTurn + way.w);
		float fresh = smoothstep(0.0, ${float(clouds.fade)}, age);
		for (int gone = 0; gone < 2; gone++) {
			float off = (age + float(gone) - ${float((1 + clouds.fade) / 2)}) * way.z;
			vec2 at = p - vec2(off, 0.0) - box.xy;
			if (at.x < 0.0 || at.x > box.z) continue;
			vec3 adds = textureLod(uClouds, (way.xy + at) / ${vec(clouds.sheet)}, 0.0).rgb * 255.0 - ${float(clouds.zero)};
			colour += adds * ${float(clouds.step)} * (gone == 0 ? fresh : 1.0 - fresh);
		}
	}
	return colour;
}

vec3 water(vec2 p) {
	const float NEAR = ${float(water.near - water.horizon)};
	float size = max(p.y - ${float(water.horizon)}, 1.0) / NEAR; // 1 at the front, less further back
	float gx = (p.x - SIZE.x / 2.0) / size;
	float gz = -log(size) * NEAR / ${float(water.slant)};
	vec3 pull = vec3(0.0); // across, up and down, light
	for (int i = 0; i < ${ripples.length}; i++) {
		vec4 way = RIPPLE_WAY[i];
		float gap = way.z;
		float theta = ((gx * way.x + gz * way.y) / gap + uTurn * way.w) * TAU + RIPPLE_PULL[i].w;
		// no even march: each set swells and sinks along its crests; and far off, where they would come closer
		// than a few px, it fades out
		float swell = sin(gx * TAU / (2.7 * gap + 160.0) + gz * 1.3 / gap + 1.9 * float(i)) * 0.4 + 0.75;
		swell *= smoothstep(4.5, 13.0, size * gap * ${float(water.slant)});
		pull += vec3(sin(theta), cos(theta), cos(theta)) * swell * RIPPLE_PULL[i].xyz;
	}
	float light = pull.z;
	// calm at the shore and round the big pad; less at the picture's sides and bottom, nothing being painted past them
	float amount = pow(size, ${float(water.farPower)}) * smoothstep(SHORE, SHORE + 30.0, p.y);
	amount *= mix(${float(calmAmount)}, 1.0, smoothstep(1.0, 2.0, length((p - ${vec(calmAt)}) / ${vec(calmSize)})));
	pull.x *= mix(0.35, 1.0, smoothstep(0.0, 90.0, p.x)) * mix(1.0, 0.35, smoothstep(SIZE.x - 90.0, SIZE.x, p.x));
	pull.y *= mix(1.0, 0.2, smoothstep(SIZE.y - 45.0, SIZE.y, p.y));
	vec2 from = p + vec2(pull.x, -pull.y) * amount;
	vec3 colour = textureLod(uPicture, vec2(from.x, max(from.y, SHORE + 0.5)) / SIZE, 0.0).rgb;
	// the bright patches breathe the most; and the crests catch a little light
	float bright = smoothstep(0.06, 0.30, colour.r - colour.b);
	colour *= 1.0 + light * smoothstep(0.10, 0.45, size) * (bright * ${float(water.glow)} + ${float(water.shade)});
	colour += ${vec(water.crestColour)} * smoothstep(0.45, 1.35, light) * smoothstep(0.10, 0.40, size) * ${float(water.crest)};
	colour = clamp(colour, 0.0, 1.0);

	for (int i = 0; i < ${ringList.length}; i++) {
		vec2 at = p - RING_AT[i].xy;
		vec4 size = RING_SIZE[i];
		if (abs(at.x) > size.z + 6.0 || abs(at.y) > size.w + 6.0) continue;
		float life = fract(uTurn * ${float(rings.perLoop)} + RING_AT[i].z);
		vec2 now = mix(size.xy, size.zw, 1.0 - pow(1.0 - life, 1.6));
		vec2 out1 = at / now;
		float off = length(at) * abs(1.0 - 1.0 / sqrt(dot(out1, out1) + 1e-6));
		float fade = smoothstep(0.0, 0.18, life) * pow(1.0 - life, 1.3);
		// thinner at the far side, stronger in front
		float front = mix(0.25, 1.0, smoothstep(-1.0, 0.9, out1.y));
		float much = (1.0 - smoothstep(0.0, ${float(rings.width)}, off)) * fade * front * ${float(rings.strength)};
		colour = mix(colour, ${vec(rings.colour)}, much);
	}
	return colour;
}

void main() {
	vec2 p = vUV * SIZE;
	finalColor = vec4(p.y < SHORE ? sky(p) : water(p), 1.0);
}`;
