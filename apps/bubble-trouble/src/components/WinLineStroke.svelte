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
	import { Graphics } from 'pixi-svelte';

	import { BOARD_SIZES, SYMBOL_SIZE, WIN_LINE } from '../game/constants';

	// The user's cyan line in gentle waves (2026-12-26: "add this as the win line make it little thicker"; art-source/win-line.py) along a
	// path, drawn here in its picture's colours: sharp on every screen, and round at both ends as it rushes in too. `drawn` (0 to 1) is
	// how far along the path it is.
	const props: { path: Path; drawn: number } = $props();

	const { stroke, overhang } = WIN_LINE;
	// board units a point, and a px of the picture
	const STEP = 8;
	const SCALE = (BOARD_SIZES.width - SYMBOL_SIZE + 2 * overhang) / stroke.length;

	// how far under the path the picture's line is, so far across (from one crest or hollow to the next as a cosine)
	const waveAt = (across: number) => {
		const x = Math.min(stroke.length - 1, across / SCALE);
		const next = Math.max(
			1,
			stroke.wave.findIndex((turn) => turn[0] >= x),
		);
		const [[x0, y0], [x1, y1]] = [stroke.wave[next - 1], stroke.wave[next]];
		return (y0 + ((y1 - y0) * (1 - Math.cos((Math.PI * (x - x0)) / (x1 - x0)))) / 2) * SCALE;
	};

	// the path's points, close together and in the picture's waves
	const line = $derived.by(() => {
		const { points, lengths, total } = props.path;
		const count = Math.ceil(total / STEP);
		let part = 1;
		return Array.from({ length: count + 1 }, (_, i) => {
			const along = (total * i) / count;
			while (part < lengths.length - 1 && lengths[part] < along) part++;
			const share = (along - lengths[part - 1]) / (lengths[part] - lengths[part - 1]);
			const { x, y } = mix(points[part - 1], points[part], share);
			return { x, y: y + waveAt(x - points[0].x) };
		});
	});
</script>

<!-- (always there, so that what the line won stays over it) -->
<Graphics
	draw={(graphics) => {
		graphics.clear();
		if (props.drawn <= 0) return;
		const front = (line.length - 1) * Math.min(1, props.drawn);
		const whole = Math.min(line.length - 2, Math.floor(front));
		const points = [...line.slice(0, whole + 1), mix(line[whole], line[whole + 1], front - whole)];
		for (const [width, color] of [
			[stroke.thick, stroke.navy],
			[stroke.thick * stroke.cyan.share, stroke.cyan.color],
		])
			graphics.poly(points, false).stroke({ width, color, cap: 'round', join: 'round' });
	}}
/>
