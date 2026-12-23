<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { Graphics } from 'pixi-svelte';

	import { BALLOON, MULTI } from '../game/constants';
	import { EFFECT_TIME, type BoardEffect } from '../game/boardPlay.svelte';

	// Effects (BoardFx) as they are at `now` (ms, as their starts), in their units: a multiplier bursting
	// like a balloon (bits of it flying off and falling, rainbow confetti: BALLOON; no flash or ring, the
	// user had the circles taken off). The other symbols, the wild too, win and pop with nothing drawn
	// round them (taken off as well).
	type Props = { effects: BoardEffect[]; now: number };
	const props: Props = $props();

	// a random sequence (0 to 1) from a seed, so an effect's bits stay where they are from frame to frame
	const randoms = (seed: number) => {
		let state = Math.floor(seed * 2 ** 31) || 1;
		return () => {
			state = (state + 0x6d2b79f5) | 0;
			let t = Math.imul(state ^ (state >>> 15), 1 | state);
			t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
			return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
		};
	};
	const easeOut = (t: number) => 1 - (1 - t) ** 3;
	// a colour round the rainbow (hue in degrees), bright
	const rainbow = (hue: number, light = 0.6) => {
		const h = (((hue % 360) + 360) % 360) / 60;
		const c = (1 - Math.abs(2 * light - 1)) * 1;
		const x = c * (1 - Math.abs((h % 2) - 1));
		const [r, g, b] = h < 1 ? [c, x, 0] : h < 2 ? [x, c, 0] : h < 3 ? [0, c, x] : h < 4 ? [0, x, c] : h < 5 ? [x, 0, c] : [c, 0, x];
		const m = light - c / 2;
		const to = (v: number) => Math.round((v + m) * 255);
		return (to(r) << 16) | (to(g) << 8) | to(b);
	};

	const balloon = (g: PIXI.Graphics, e: BoardEffect, t: number) => {
		const C = MULTI.colors;
		const random = randoms(e.seed);
		const r = e.size / 2;
		// the balloon's bits: curled scraps of its skin flying off, falling and turning
		const colours = [C.orb, C.light, C.dark, C.halo];
		for (let i = 0; i < BALLOON.shreds; i++) {
			const angle = (2 * Math.PI * i) / BALLOON.shreds + random() * 0.5;
			const reach = r * BALLOON.spread * (0.7 + 0.6 * random());
			const d = reach * easeOut(t);
			const x = e.x + Math.cos(angle) * d;
			const y = e.y + Math.sin(angle) * d + e.size * 0.8 * t * t;
			const turn = random() * 6 + t * (random() - 0.5) * 14;
			const s = e.size * (0.1 + 0.07 * random()) * (1 - 0.4 * t);
			const points = [
				[-1, -0.4],
				[0.2, -0.7],
				[1, -0.1],
				[0.4, 0.6],
				[-0.6, 0.4],
			].map(([px, py]) => ({
				x: x + s * (px * Math.cos(turn) - py * Math.sin(turn)),
				y: y + s * (px * Math.sin(turn) + py * Math.cos(turn)),
			}));
			g.poly(points).fill({ color: colours[i % colours.length], alpha: 1 - t * t });
		}
		// confetti in the rainbow, further out, drifting down and twinkling
		for (let i = 0; i < BALLOON.confetti; i++) {
			const angle = random() * Math.PI * 2;
			const d = r * BALLOON.spread * (0.9 + 0.9 * random()) * easeOut(t);
			const x = e.x + Math.cos(angle) * d;
			const y = e.y + Math.sin(angle) * d + e.size * 0.45 * t * t;
			const twinkle = 0.6 + 0.4 * Math.sin(t * 30 + i);
			g.circle(x, y, e.size * 0.035 * (1 - 0.5 * t) + 0.5).fill({
				color: rainbow(random() * 360),
				alpha: (1 - t) * twinkle,
			});
		}
	};

	const draw = (g: PIXI.Graphics) => {
		g.clear();
		const now = props.now;
		for (const e of props.effects) {
			const t = (now - e.start) / EFFECT_TIME[e.kind];
			if (t < 0 || t >= 1) continue;
			balloon(g, e, t);
		}
	};
</script>

<Graphics {draw} />
