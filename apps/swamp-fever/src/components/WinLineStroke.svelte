<script lang="ts" module>
	export type Point = { x: number; y: number };
	/** A way through points, its corners rounded: its points, and how far along it each is */
	export type Path = { points: Point[]; lengths: number[]; total: number };

	const mix = (a: Point, b: Point, share: number): Point => ({
		x: a.x + (b.x - a.x) * share,
		y: a.y + (b.y - a.y) * share,
	});
	const apart = (a: Point, b: Point) => Math.hypot(b.x - a.x, b.y - a.y);
	const BENDS = 10;

	/** Through these, `overhang` past the first and the last, each corner rounded from `corner` before it on */
	export const pathThrough = (middles: Point[], overhang: number, corner: number): Path => {
		const last = middles.length - 1;
		const past = (end: Point, next: Point) => mix(end, next, -overhang / apart(end, next));
		const points = [past(middles[0], middles[1])];
		for (let i = 1; i < last; i++) {
			const [before, at, after] = [middles[i - 1], middles[i], middles[i + 1]];
			const from = mix(at, before, corner / apart(at, before));
			const to = mix(at, after, corner / apart(at, after));
			for (let bend = 0; bend <= BENDS; bend++) {
				const share = bend / BENDS;
				points.push(mix(mix(from, at, share), mix(at, to, share), share));
			}
		}
		points.push(past(middles[last], middles[last - 1]));

		const lengths = [0];
		points.slice(1).forEach((point, i) => lengths.push(lengths[i] + apart(points[i], point)));
		return { points, lengths, total: lengths[lengths.length - 1] };
	};
</script>

<script lang="ts">
	import * as PIXI from 'pixi.js';
	import { getContextParent as contextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { WIN_LINE } from '../game/constants';

	// The user's line (2026-12-23: "use this as the line for the game"; art-source/win-line.py) along a path, from its start
	// to `drawn` of it (0 to 1): a ribbon of its picture, whose two ends stay as they are and whose middle stretches
	const props: { path: Path; drawn: number } = $props();

	const context = getContext();
	const { scale, picture } = WIN_LINE;
	const COLUMNS = 160;
	const positions = new Float32Array(COLUMNS * 4);
	const uvs = new Float32Array(COLUMNS * 4);
	const geometry = new PIXI.MeshGeometry({
		positions,
		uvs,
		indices: new Uint32Array(
			Array.from({ length: COLUMNS - 1 }, (_, i) =>
				[0, 1, 2, 1, 3, 2].map((corner) => 2 * i + corner),
			).flat(),
		),
	});
	const mesh = new PIXI.Mesh({
		geometry,
		texture: context.stateApp.loadedAssets.winLine as PIXI.Texture,
	});
	contextParent().addToParent(mesh);

	// the picture's px, in board units; its light starts before the line itself does
	const half = (picture.height / 2) * scale;
	const light = picture.light * scale;

	$effect(() => {
		const { points, lengths, total } = props.path;
		const long = (total + 2 * light) * props.drawn;
		const end = Math.min(picture.end * scale, long / 2);
		let next = 1;
		for (let column = 0; column < COLUMNS; column++) {
			const along = (long * column) / (COLUMNS - 1);
			// (straight on past the path's ends)
			const at = along - light;
			while (next < points.length - 1 && lengths[next] < at) next++;
			const [a, b] = [points[next - 1], points[next]];
			const piece = lengths[next] - lengths[next - 1];
			const { x, y } = mix(a, b, (at - lengths[next - 1]) / piece);
			const across = { x: (-(b.y - a.y) / piece) * half, y: ((b.x - a.x) / piece) * half };
			positions.set([x - across.x, y - across.y, x + across.x, y + across.y], column * 4);

			const fromEnd = Math.min(along, long - along);
			const px = fromEnd < end ? (fromEnd / end) * picture.end : picture.width / 2;
			const u = (along < long / 2 ? px : picture.width - px) / picture.width;
			uvs.set([u, 0, u, 1], column * 4);
		}
		mesh.visible = long > 0;
		geometry.getBuffer('aPosition').update();
		geometry.getBuffer('aUV').update();
	});
</script>
