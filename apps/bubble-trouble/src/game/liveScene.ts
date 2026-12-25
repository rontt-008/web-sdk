// The game's moving backgrounds, both the user's own Blender scenes, drawn live instead of playing their 360 rendered frames,
// as Swamp Fever's swamp is: the sea floor (underwater.ts) and, in every bonus, the inside of the sunken ship
// (sunkenShip.ts). They work as their .blends do (build_scene.py), on the same layers and settings (art-source/background.py):
// - a shader draws what lies behind, the painting without its moving parts, with the water, the light and the sun's rays
//   moving on it (each scene's own: `fragment`);
// - the bubbles rise in their columns (bubbleAt);
// - the cut pieces (corals, seaweed, ropes, moss, rocks) lie over them as one mesh, bent by the current: each piece's
//   points move by a few shapes, each swinging with its own waves (movePieces).
// This is what the two share. All in the picture's px, y down. Drawn by LiveScene.svelte.
//
// No imports, so Node can load it to check it outside the game.

// what art-source/background.py writes for both (underwaterRig.ts, shipRig.ts)
export type SceneRig = {
	picture: { width: number; height: number };
	fps: number;
	// it loops every frames / fps s
	frames: number;
	harmonics: number;
	sheet: number[];
	points: number;
	rayGrid: { cell: number[]; at: number[] };
	bubbles: {
		// where it starts from
		box: number[];
		rise: number;
		times: number;
		start: number;
		sway: number;
		wobble: number;
		// its place and size in the packed picture
		at: number[];
	}[];
	pieces: {
		cell: number;
		box: number[];
		grid: number[];
		cells: string;
		waves: number[][];
		shapes: string;
		at: number[];
	}[];
};

// a scene: its rig and its shader, and which of the game's pictures (assets.ts) it is made of: the painting, the packed
// pieces and bubbles, and what else its shader reads
export type Scene<Key extends string = string> = {
	rig: SceneRig;
	fragment: string;
	painting: Key;
	pieces: Key;
	maps: Record<string, Key>;
};

// ---------------------------------------------------------------- the pieces

const bytes = (base64: string) => Uint8Array.from(atob(base64), (char) => char.charCodeAt(0));

type MovingPiece = { start: number; points: number; waves: number[][]; shapes: Int8Array };

// The mesh of all the pieces, back to front: a square grid over each (cells: which of its squares there are, a row at a
// time), its points on the grid's lines, the last ones on the piece's edge
export const createPieces = ({ sheet, points, pieces }: SceneRig) => {
	const rest = new Float32Array(points * 2);
	const uvs = new Float32Array(points * 2);
	const indices: number[] = [];
	const moving: MovingPiece[] = [];
	let point = 0;

	for (const { cell, box, grid, cells, waves, shapes, at } of pieces) {
		const [left, top, width, height] = box;
		const [columns, rows] = grid;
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
				const x = Math.min(column * cell, width);
				const y = Math.min(row * cell, height);
				rest.set([left + x, top + y], point * 2);
				uvs.set([(at[0] + x) / sheet[0], (at[1] + y) / sheet[1]], point * 2);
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

// The pieces' points at a frame (0 .. frames - 1), into `positions`
export const movePieces = (
	{ frames, harmonics }: SceneRig,
	{ rest, moving }: Pick<ReturnType<typeof createPieces>, 'rest' | 'moving'>,
	frame: number,
	positions: Float32Array,
) => {
	const turn = (2 * Math.PI * frame) / frames;
	// each of the current's harmonics at this frame: a cosine and a sine
	const current = Array.from({ length: harmonics }, (_, k) => [
		Math.cos((k + 1) * turn),
		Math.sin((k + 1) * turn),
	]);
	positions.set(rest);
	for (const { start, points, waves, shapes } of moving) {
		waves.forEach((wave, shape) => {
			// its steady part, then its share of each harmonic
			let much = wave[0];
			for (let k = 0; k < current.length; k++) {
				much += wave[2 * k + 1] * current[k][0] + wave[2 * k + 2] * current[k][1];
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

// ---------------------------------------------------------------- the bubbles

// A bubble at a frame: its box's corner, and how much of it there is (it comes in at the bottom of its column and is gone
// at its top)
export const bubbleAt = (
	{ frames }: SceneRig,
	{ box, rise, times, start, sway, wobble }: SceneRig['bubbles'][number],
	frame: number,
) => {
	const turn = frame / frames;
	const up = (turn * times + start) % 1;
	const swing = (at: number) => Math.sin(2 * Math.PI * at);
	return {
		x: box[0] + (times ? wobble * (swing(3 * turn + sway) - swing(sway)) : 0),
		y: box[1] - rise * up,
		alpha: times ? Math.min(1, 14 * up, 11 * (1 - up)) : 1,
	};
};

// ---------------------------------------------------------------- what lies behind: the shaders' common parts

// The picture as a grid, each corner with the sun's ray it lies on (its x at the surface, px)
export const createWater = ({ picture, rayGrid }: SceneRig) => {
	const { width, height } = picture;
	const [across, down] = rayGrid.cell;
	const [columns, rows] = [Math.ceil(width / across), Math.ceil(height / down)];
	const positions: number[] = [];
	const indices: number[] = [];
	for (let row = 0; row <= rows; row++) {
		for (let column = 0; column <= columns; column++) {
			positions.push(Math.min(column * across, width), Math.min(row * down, height));
			if (row === rows || column === columns) continue;
			const a = row * (columns + 1) + column;
			const d = a + columns + 1;
			indices.push(a, a + 1, d + 1, a, d + 1, d);
		}
	}
	return {
		positions: new Float32Array(positions),
		rays: new Float32Array(rayGrid.at),
		indices: new Uint32Array(indices),
	};
};

export const float = (value: number) => (Number.isInteger(value) ? `${value}.0` : `${value}`);
export const vec = (values: readonly number[]) =>
	`vec${values.length}(${values.map(float).join(', ')})`;
const list = (type: string, values: readonly string[]) =>
	`${type}[${values.length}](${values.join(', ')})`;

// a sum of sines of `at` turns: (px between them or 0, times a loop, share, phase)
export const sines = (terms: readonly string[]) => terms.join('\n\t\t+ ');

// the slow current everything follows, 'later' (a share of the loop) behind
export const gust = (waves: readonly number[][]) => `
float gust(float later) {
	float t = (uTurn - later) * TAU;
	return ${sines(waves.map(([times, share, phase]) => `sin(t * ${float(times)} + ${float(phase)}) * ${float(share)}`))};
}`;

// ripples running over a surface seen in perspective: `size` is 1 where it is nearest, less further off; the shift they
// give the picture, across and down, and where they are light (+) and dark (-). Each set: the way it goes and the px
// between its crests, how many pass a loop; its pull across and down, its light and its phase
export const ripples = (name: string, near: number, slant: number, sets: readonly number[][]) => `
const vec4 ${name}_WAY[${sets.length}] = ${list(
	'vec4',
	sets.map(([degrees, gap, times]) => {
		const angle = (degrees * Math.PI) / 180;
		return vec([Math.sin(angle), Math.cos(angle), gap, times]);
	}),
)};
const vec4 ${name}_PULL[${sets.length}] = ${list(
	'vec4',
	sets.map(([, , , across, updown, light, phase]) => vec([across, updown, light, phase])),
)};
vec3 ${name}_ripples(float x, float size) {
	float gx = (x - SIZE.x / 2.0) / size;
	float gz = -log(size) * ${float(near / slant)};
	vec3 pull = vec3(0.0);
	for (int i = 0; i < ${sets.length}; i++) {
		vec4 way = ${name}_WAY[i];
		float gap = way.z;
		float theta = ((gx * way.x + gz * way.y) / gap + uTurn * way.w) * TAU + ${name}_PULL[i].w;
		// no even march: each set swells and sinks along its crests; and far off, where they would come closer than a
		// few px, it fades out
		float swell = sin(gx * TAU / (2.7 * gap + 160.0) + gz * 1.3 / gap + 1.9 * float(i)) * 0.4 + 0.75;
		swell *= smoothstep(4.5, 13.0, size * gap * ${float(slant)});
		pull += vec3(sin(theta), cos(theta), cos(theta)) * swell * ${name}_PULL[i].xyz;
	}
	return pull;
}`;

// the same on a flat pane, in px of the picture
export const waves = (name: string, sets: readonly number[][]) => `
vec3 ${name}_ripples(vec2 at) {
	float theta;
	vec3 pull = vec3(0.0);
${sets
	.map(([degrees, gap, times, across, updown, light, phase]) => {
		const angle = (degrees * Math.PI) / 180;
		const way = vec([Math.sin(angle) / gap, Math.cos(angle) / gap]);
		return `	theta = (dot(at, ${way}) + uTurn * ${float(times)}) * TAU + ${float(phase)};
	pull += vec3(sin(theta), cos(theta), cos(theta)) * ${vec([across, updown, light])};`;
	})
	.join('\n')}
	return pull;
}`;

export const VERTEX = `#version 300 es
in vec2 aPosition;
in float aRay;
out vec2 vAt;
out float vRay;
uniform mat3 uProjectionMatrix;
uniform mat3 uWorldTransformMatrix;
uniform mat3 uTransformMatrix;
void main() {
	mat3 mvp = uProjectionMatrix * uWorldTransformMatrix * uTransformMatrix;
	gl_Position = vec4((mvp * vec3(aPosition, 1.0)).xy, 0.0, 1.0);
	vAt = aPosition;
	vRay = aRay;
}`;
