<script lang="ts" module>
	type Point = { x: number; y: number };
	/** From his mouth to `tip`, or put away. `right` and `down`: a px of his picture that way on his head, as it is now */
	export type DrawWildTongue = (tongue?: {
		mouth: Point;
		tip: Point;
		right: Point;
		down: Point;
	}) => void;

	const mix = (from: number, to: number, share: number) => from + (to - from) * share;
	const dot = (a: Point, b: Point) => a.x * b.x + a.y * b.y;
	const ease = (at: number) => {
		const share = Math.min(1, Math.max(0, at));
		return share * share * (3 - 2 * share);
	};
</script>

<script lang="ts">
	import { Mesh, MeshGeometry, type Texture } from 'pixi.js';
	import { getContextParent as contextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { FROG_WILD } from '../game/constants';

	// The frog WILD's tongue: the user's (art-source/frog-tongue.py), growing out of the one drawn in his mouth (the user,
	// 2026-12-24: "can u make the tongue blend in the mouth better"). Each of its sides starts on the drawn one's edge, wherever
	// he shoots, and curves into the even strip; past that it is straight, to its round tip.
	// (The one of the frog by the board is another picture, with a root of its own: FrogTongue.)
	type Props = { ondraw: (draw: DrawWildTongue) => void };
	const props: Props = $props();

	const context = getContext();
	const { width, picture, root, drawn } = FROG_WILD.tongue;

	// Its picture in columns, the root's close together, and rows: its outlines and its light, at its edges, stay as thick as they
	// are, and only the plain pink between them gets wider
	const ROOT_COLUMNS = 16;
	const COLUMNS = ROOT_COLUMNS + 3;
	const ROWS = [0, ...picture.plain, picture.height];
	const EDGES = [picture.middle - picture.thick / 2, picture.middle + picture.thick / 2];
	const pictureWidth = picture.root + picture.between + picture.tip;
	const columnAt = (column: number) =>
		[pictureWidth - picture.tip, pictureWidth][column - ROOT_COLUMNS - 1] ??
		(picture.root * column) / ROOT_COLUMNS;

	const positions = new Float32Array(COLUMNS * ROWS.length * 2);
	const uvs = new Float32Array(positions.length);
	const indices: number[] = [];
	for (let column = 0; column < COLUMNS; column++) {
		ROWS.forEach((row, rowIndex) => {
			const point = column * ROWS.length + rowIndex;
			uvs.set([columnAt(column) / pictureWidth, row / picture.height], point * 2);
			if (column === COLUMNS - 1 || rowIndex === ROWS.length - 1) return;
			const next = point + ROWS.length;
			indices.push(point, point + 1, next, point + 1, next + 1, next);
		});
	}
	const geometry = new MeshGeometry({ positions, uvs, indices: new Uint32Array(indices) });
	const mesh = new Mesh({
		geometry,
		texture: context.stateApp.loadedAssets.frogTongue as Texture,
		visible: false,
	});
	contextParent().addToParent(mesh);

	props.ondraw((tongue) => {
		const x = tongue ? tongue.tip.x - tongue.mouth.x : 0;
		const y = tongue ? tongue.tip.y - tongue.mouth.y : 0;
		const long = Math.hypot(x, y);
		mesh.visible = long > 0;
		if (!tongue || !long) return;
		const { mouth, right, down } = tongue;
		const head = Math.hypot(right.x, right.y);
		const along = { x: x / long, y: y / long };
		// (the light on it stays on its upper side)
		const across = x < 0 ? { x: along.y, y: -along.x } : { x: -along.y, y: along.x };

		// how big a px of its picture is along it and across it: with no room for its tip and the shortest root all of it is
		// shorter, and somewhat thinner
		const full = (head * width) / picture.thick;
		const room = root.least * head + (picture.tip - picture.past) * full;
		const short = Math.min(1, long / room);
		const thin = Math.sqrt(short);
		const [lengthways, crossways] = [full * short, full * thin];
		const end = long + picture.past * lengthways;
		const tipStarts = end - picture.tip * lengthways;
		const rootEnds = Math.min(tipStarts, root.long * head);

		// where its two sides start on the drawn one, which is about an ellipse: as far apart as that is wide seen from where the
		// tongue goes. Down over his lip it is narrower, or it would hang out of the corners of his mouth
		const [acrossRight, acrossDown] = [dot(across, right) / head, dot(across, down) / head];
		const wide = mix(drawn.wideDown, drawn.wide, ease(-dot(along, down) / head / 0.8));
		const far = thin / Math.hypot(wide * acrossRight, drawn.high * acrossDown);
		const [sideRight, sideDown] = [
			wide ** 2 * acrossRight * far,
			drawn.high ** 2 * acrossDown * far,
		];
		const starts = [-1, 1].map((side) => ({
			x: mouth.x + (drawn.x + side * sideRight) * right.x + (drawn.y + side * sideDown) * down.x,
			y: mouth.y + (drawn.x + side * sideRight) * right.y + (drawn.y + side * sideDown) * down.y,
		}));

		for (let column = 0; column < COLUMNS; column++) {
			const at = [tipStarts, end][column - ROOT_COLUMNS - 1] ?? (rootEnds * column) / ROOT_COLUMNS;
			// (how much of its start is left there)
			const start = Math.max(0, 1 - at / rootEnds) ** root.curve;
			ROWS.forEach((row, rowIndex) => {
				const side = rowIndex < ROWS.length / 2 ? 0 : 1;
				const edge = (EDGES[side] - picture.middle) * crossways;
				const past = (row - EDGES[side]) * crossways;
				const point = (column * ROWS.length + rowIndex) * 2;
				for (const [axis, way] of (['x', 'y'] as const).entries()) {
					const strip = mouth[way] + along[way] * at + across[way] * edge;
					positions[point + axis] = mix(strip, starts[side][way], start) + across[way] * past;
				}
			});
		}
		geometry.getBuffer('aPosition').update();
	});
</script>
