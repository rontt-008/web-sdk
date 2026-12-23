<script lang="ts" module>
	import type { ImpactKind } from '../game/impact';

	export type EmitterEventFrostPulse = { type: 'frostPulse'; kind: ImpactKind; x: number; y: number };
</script>

<script lang="ts">
	import _ from 'lodash';
	import type * as PIXI from 'pixi.js';
	import { cubicOut } from 'svelte/easing';
	import { Graphics } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import BoardContainer from './BoardContainer.svelte';
	import { getContext } from '../game/context';
	import { IMPACTS, SYMBOL_SIZE } from '../game/constants';

	// A pulse of frost light where something landed hard (impact.ts; the user, 2026-12-10: "A small board
	// shake or frost pulse when the frozen snowman lands and when a multiplier lands"): a white flash
	// there, gone almost at once, a ring of frost light spreading out from it and thinning away, a fainter
	// one just behind it, and for the big ones (the frozen snowman, the merge: their IMPACTS `shards`)
	// shards of ice thrown out (up and out off the ground for a landing, all round for the merge),
	// slowing and falling a little as they go. Sizes in symbols (IMPACTS), the rest here: times in s, in
	// game time. In board units, over the board and its frame (Game), jolting with it.
	const COLOURS = { flash: 0xffffff, ring: 0xd8f2ff, echo: 0x9fdcff, shard: 0xe4f6ff, edge: 0x5aa7e6 };
	// the flash lasts this share of the rings' life; the second ring starts `delay` later, `reach` as
	// far, `alpha` as bright
	const FLASH = { alpha: 0.55, share: 0.35 };
	const ECHO = { delay: 0.07, reach: 0.68, alpha: 0.55 };
	const SHARD = {
		size: { min: 0.15, max: 0.28 },
		reach: { min: 0.7, max: 1.6 },
		fall: 0.5,
		spin: { min: 5, max: 12 },
		life: 0.75,
		// a landing's are thrown within this angle either side of straight up
		spread: 1.25,
	};

	type Shard = { angle: number; reach: number; size: number; spin: number; rotation: number; shape: number[] };
	type Pulse = { kind: ImpactKind; x: number; y: number; age: number; shards: Shard[] };

	const TAU = Math.PI * 2;
	const between = ({ min, max }: { min: number; max: number }) => _.random(min, max, true);
	const context = getContext();

	// a shard: a sliver of ice with four or five corners (IceCelebration's), round its middle
	const shardShape = () => {
		const corners = _.random(4, 5);
		return _.range(corners).flatMap((i) => {
			const angle = (i / corners) * TAU + _.random(-0.35, 0.35, true);
			const reach = _.random(0.6, 1, true);
			return [Math.cos(angle) * reach * 0.5, Math.sin(angle) * reach * 0.3];
		});
	};

	let pulses: Pulse[] = [];
	// counts up each frame something is drawn, so it redraws
	let frame = $state(0);

	context.eventEmitter.subscribeOnMount({
		frostPulse: ({ kind, x, y }) => {
			const all = kind === 'merge';
			pulses.push({
				kind,
				x,
				y,
				age: 0,
				shards: _.times(IMPACTS[kind].shards, () => ({
					angle: all ? Math.random() * TAU : -Math.PI / 2 + _.random(-SHARD.spread, SHARD.spread, true),
					reach: between(SHARD.reach),
					size: between(SHARD.size),
					spin: between(SHARD.spin) * _.sample([-1, 1])!,
					rotation: Math.random() * TAU,
					shape: shardShape(),
				})),
			});
			frame++;
		},
	});

	$effect(() => {
		const ticker = context.stateApp.pixiApplication?.ticker;
		if (!ticker) return;
		const tick = () => {
			if (!pulses.length) return;
			const seconds = (ticker.deltaMS / 1000) * stateBetDerived.timeScale();
			pulses.forEach((pulse) => (pulse.age += seconds));
			pulses = pulses.filter((pulse) => pulse.age < Math.max(IMPACTS[pulse.kind].life, SHARD.life));
			frame++;
		};
		ticker.add(tick);
		return () => ticker.remove(tick);
	});

	const draw = (graphics: PIXI.Graphics) => {
		// (redrawn each frame)
		void frame;
		const S = SYMBOL_SIZE;
		for (const pulse of pulses) {
			const spec = IMPACTS[pulse.kind];
			const flash = pulse.age / (spec.life * FLASH.share);
			if (flash < 1) {
				graphics
					.circle(pulse.x, pulse.y, spec.flash * S * (0.55 + 0.45 * cubicOut(flash)))
					.fill({ color: COLOURS.flash, alpha: FLASH.alpha * (1 - flash) ** 2 });
			}
			const rings = [
				{ delay: 0, reach: 1, alpha: 1, color: COLOURS.ring },
				{ delay: ECHO.delay, reach: ECHO.reach, alpha: ECHO.alpha, color: COLOURS.echo },
			];
			for (const ring of rings) {
				const e = (pulse.age - ring.delay) / spec.life;
				if (e < 0 || e >= 1) continue;
				graphics.circle(pulse.x, pulse.y, spec.ring * S * ring.reach * (0.2 + 0.8 * cubicOut(e))).stroke({
					color: ring.color,
					alpha: 0.9 * ring.alpha * (1 - e) ** 1.4,
					width: Math.max(1, spec.width * S * ring.reach * (1 - e)),
				});
			}
			const e = pulse.age / SHARD.life;
			if (e >= 1) continue;
			const out = cubicOut(e);
			const alpha = e < 0.5 ? 1 : 1 - (e - 0.5) / 0.5;
			for (const shard of pulse.shards) {
				const cx = pulse.x + Math.cos(shard.angle) * shard.reach * S * out;
				const cy = pulse.y + Math.sin(shard.angle) * shard.reach * S * out + SHARD.fall * S * e * e;
				const turn = shard.rotation + shard.spin * pulse.age;
				const cos = Math.cos(turn) * shard.size * S;
				const sin = Math.sin(turn) * shard.size * S;
				const points: number[] = [];
				for (let i = 0; i < shard.shape.length; i += 2) {
					const [px, py] = [shard.shape[i], shard.shape[i + 1]];
					points.push(cx + px * cos - py * sin, cy + px * sin + py * cos);
				}
				graphics
					.poly(points)
					.fill({ color: COLOURS.shard, alpha })
					.stroke({ color: COLOURS.edge, alpha: alpha * 0.8, width: Math.max(1, shard.size * S * 0.08) });
			}
		}
	};
</script>

<BoardContainer>
	<Graphics {draw} />
</BoardContainer>
