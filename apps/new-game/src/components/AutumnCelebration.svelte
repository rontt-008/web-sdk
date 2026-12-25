<script lang="ts">
	import _ from 'lodash';
	import type { Snippet } from 'svelte';
	import type * as PIXI from 'pixi.js';
	import { BlurFilter } from 'pixi.js';
	import { Container, Graphics } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import { getContext } from '../game/context';

	type Props = {
		// 0 to 1: how many leaves whirl round the middle and how fast, how strong the glow and the sun's
		// rays, how many spores drift up, how big the bursts
		power: number;
		// a count: each time it goes up, leaves and spores burst out of the middle with a ring of warm light
		bursts: number;
		// the middle, in the main layout (its middle if not given)
		centre?: { x: number; y: number };
		// how dark the screen behind it is (0: not darkened)
		dim?: number;
		// the bursts' ring and some of their leaves in this colour (the big win's level's)
		accent?: number;
		// whether leaves whirl round the middle and the glow, the rays and the spores show; without, only
		// the bursts (a win's banner)
		whirl?: boolean;
		// how big its bursts are: their leaves and spores, how far they fly and their ring (1: a big win's; the
		// multiplier's doubling, GlobalMultiplier, is smaller)
		scale?: number;
		// what it celebrates: drawn over all of it, so its words are never covered
		children?: Snippet;
	};

	const props: Props = $props();
	const context = getContext();

	// The game's backdrop for its big moments: Snow Blind's IceCelebration (2026-12-18, the user: "take
	// the win screens from snowblind and put here but tweak them so they are not snow themed") made of the
	// autumn forest: the screen darkens, a warm amber glow rises behind the middle with the sun's rays
	// slowly turning in it, glowing mushroom spores drift up over everything, and autumn leaves (long ones
	// and maple leaves, orange, red, gold and brown) tumble round the middle on a tilted ring, those going
	// round the back smaller and fainter, like a gust; a burst throws leaves and spores out of the middle
	// with a ring of warm light. All under what is shown (children). In game time (quicker in turbo). Times
	// in seconds; sizes in the screen's height on a wide screen, no more than 1.2 widths on a tall one
	// (unit).
	const LEAF_COLOURS = [0xe8741e, 0xd2481f, 0xf0b52e, 0xb8611e, 0xe39a2a];
	const SPORE = { colour: 0xfff1b8, halo: 0xffd27a };
	const LIGHT = 0xfff4dc;
	const GLOW = {
		colour: 0xff9a3c,
		radius: { min: 0.22, max: 0.42 },
		alpha: { min: 0.07, max: 0.15 },
		breathe: 0.07,
		period: 2.6,
		rings: 6,
		blur: 0.07,
	};
	// the sun's rays: six long ones and six short ones between them, tapering out from the middle
	const RAYS = {
		colour: 0xffd98a,
		length: { min: 0.3, max: 0.5 },
		short: 0.55,
		width: 0.05,
		alpha: { min: 0.07, max: 0.15 },
		spin: 0.07,
		blur: 0.012,
	};
	const WHIRL = {
		count: { min: 16, max: 52 },
		// the ring's half width (in the screen's half width, no more than this in units), how flat it is,
		// how far in or out each goes
		span: { screen: 0.96, unit: 0.95 },
		flat: 0.34,
		reach: { min: 0.5, max: 1 },
		// how fast round (radians a second), faster with power
		speed: { min: 0.3, max: 0.65 },
		boost: 1.2,
		bob: 0.03,
		spin: { min: 0.8, max: 3 },
		flipRate: { min: 0.3, max: 1 },
		// round the back: smaller and fainter
		back: { size: 0.7, alpha: 0.45 },
		fade: 2.5,
	};
	// what whirls and bursts: long leaves (the most), maple leaves and glowing spores
	const KINDS = {
		leaf: { share: 0.45, size: { min: 0.05, max: 0.08 } },
		maple: { share: 0.35, size: { min: 0.048, max: 0.072 } },
		spore: { share: 0.2, size: { min: 0.005, max: 0.011 } },
	};
	// the spores drifting up over everything, twinkling
	const SPORES = {
		count: { min: 20, max: 70 },
		rise: { min: 0.03, max: 0.08 },
		sway: { min: 0.008, max: 0.03 },
		swayRate: { min: 0.15, max: 0.45 },
		twinkle: { min: 0.3, max: 0.9 },
		size: { min: 0.0025, max: 0.006 },
		alpha: 0.8,
		fade: 1.5,
	};
	const BURST = {
		count: { min: 22, max: 48 },
		speed: { min: 0.6, max: 1.5 },
		drag: 2.4,
		fall: 0.3,
		spin: { min: 3, max: 9 },
		flipRate: { min: 1.2, max: 3 },
		life: { min: 1.2, max: 1.8 },
		// this share of its leaves in the accent colour
		accent: 0.3,
		ring: { alpha: 0.7, width: 0.012, reach: { min: 0.4, max: 0.78 }, life: 0.7 },
	};
	const BLUR_RESOLUTION = 0.5;

	type Kind = keyof typeof KINDS;
	type Piece = {
		kind: Kind;
		size: number;
		// a leaf's outline (unit square, round its middle; its tip up the x axis) and where its stem is
		shape: number[];
		rotation: number;
		spin: number;
		flip: number;
		flipRate: number;
		phase: number;
		x: number;
		y: number;
		alpha: number;
		fill: number;
	};
	type Whirler = Piece & {
		angle: number;
		reach: number;
		speed: number;
		bobRate: number;
		depth: number;
	};
	type Flier = Piece & { born: number; life: number; vx: number; vy: number };
	type Spore = {
		x: number;
		y: number;
		rise: number;
		sway: number;
		swayRate: number;
		twinkle: number;
		phase: number;
		size: number;
		alpha: number;
	};
	type Ring = { born: number; reach: number; colour: number };

	const TAU = Math.PI * 2;
	const between = ({ min, max }: { min: number; max: number }) => _.random(min, max, true);
	const lerp = ({ min, max }: { min: number; max: number }, t: number) => min + (max - min) * t;
	// a colour darker (k < 1), for a leaf's edge and vein
	const shade = (colour: number, k: number) =>
		(Math.round(((colour >> 16) & 255) * k) << 16) |
		(Math.round(((colour >> 8) & 255) * k) << 8) |
		Math.round((colour & 255) * k);

	const screen = $derived(context.stateLayoutDerived.canvasSizes());
	const unit = $derived(Math.min(screen.height, screen.width * 1.2));
	const power = $derived(Math.max(0, Math.min(1, props.power)));
	const whirl = $derived(props.whirl ?? true);
	const accent = $derived(props.accent ?? GLOW.colour);
	const burstScale = $derived(props.scale ?? 1);
	// the middle on the screen
	const middle = $derived.by(() => {
		const main = context.stateLayoutDerived.mainLayout();
		const centre = props.centre ?? { x: main.width / 2, y: main.height / 2 };
		return {
			x: main.x + (centre.x - main.width / 2) * main.scale,
			y: main.y + (centre.y - main.height / 2) * main.scale,
		};
	});

	// a long leaf: pointed at both ends, widest a little before its middle, each a little its own width
	const leafShape = () => {
		const width = _.random(0.2, 0.27, true);
		const top: number[] = [];
		const bottom: number[] = [];
		for (let i = 0; i <= 8; i++) {
			const t = i / 8;
			const x = -0.5 + t;
			const half = width * Math.sin(Math.PI * t ** 0.85) ** 0.9;
			top.push(x, -half);
			bottom.unshift(x, half);
		}
		return [...top, ...bottom];
	};
	// a maple leaf: five pointed lobes round its middle (the top one longest), its stem down from there
	const mapleShape = () => {
		const points: number[] = [];
		const lobes = [
			{ angle: -90, reach: 0.5 },
			{ angle: -25, reach: 0.44 },
			{ angle: 30, reach: 0.34 },
			{ angle: 150, reach: 0.34 },
			{ angle: 205, reach: 0.44 },
		];
		lobes.forEach(({ angle, reach }, k) => {
			const a = (angle * Math.PI) / 180;
			const next = lobes[(k + 1) % lobes.length].angle;
			// the notch between this lobe and the next, halfway round (past the stem's gap at the bottom)
			const gap = k === 2 ? 90 : (angle + (next < angle ? next + 360 : next)) / 2;
			const g = (gap * Math.PI) / 180;
			const at = (r: number, b: number) => points.push(Math.cos(b) * r, Math.sin(b) * r);
			at(reach * 0.72, a - 0.2);
			at(reach, a);
			at(reach * 0.72, a + 0.2);
			at(k === 2 ? 0.12 : 0.16, g);
		});
		return points;
	};
	const kindOf = (): Kind => {
		const r = Math.random();
		if (r < KINDS.leaf.share) return 'leaf';
		return r < KINDS.leaf.share + KINDS.maple.share ? 'maple' : 'spore';
	};
	const newPiece = (kind: Kind, fill = _.sample(LEAF_COLOURS)!): Piece => ({
		kind,
		size: between(KINDS[kind].size),
		shape: kind === 'leaf' ? leafShape() : kind === 'maple' ? mapleShape() : [],
		rotation: Math.random() * TAU,
		spin: 0,
		flip: 1,
		flipRate: 0,
		phase: Math.random() * TAU,
		x: 0,
		y: 0,
		alpha: 0,
		fill,
	});

	let clock = 0;
	// counts up each frame, so everything redraws
	let frame = $state(0);
	const whirlers: Whirler[] = _.times(WHIRL.count.max, () => ({
		...newPiece(kindOf()),
		spin: between(WHIRL.spin) * _.sample([-1, 1])!,
		flipRate: between(WHIRL.flipRate),
		angle: Math.random() * TAU,
		reach: between(WHIRL.reach),
		speed: between(WHIRL.speed),
		bobRate: _.random(0.5, 1.2, true),
		depth: 0,
	}));
	let spores: Spore[] = [];
	let fliers: Flier[] = [];
	let rings: Ring[] = [];

	const newSpore = (bottom: boolean): Spore => ({
		x: Math.random(),
		y: bottom ? 1.02 : Math.random(),
		rise: between(SPORES.rise),
		sway: between(SPORES.sway),
		swayRate: between(SPORES.swayRate),
		twinkle: between(SPORES.twinkle),
		phase: Math.random() * TAU,
		size: between(SPORES.size),
		alpha: bottom ? 1 : 0,
	});
	spores = _.times(SPORES.count.max, () => newSpore(false));

	const burst = () => {
		const count = Math.round(lerp(BURST.count, power));
		fliers.push(
			..._.times(count, () => {
				const angle = Math.random() * TAU;
				const speed = between(BURST.speed) * unit * (0.7 + 0.5 * power) * burstScale;
				const kind: Kind =
					Math.random() < 0.85 ? (Math.random() < 0.55 ? 'leaf' : 'maple') : 'spore';
				const fill =
					kind !== 'spore' && Math.random() < BURST.accent ? accent : _.sample(LEAF_COLOURS)!;
				return {
					...newPiece(kind, fill),
					spin: between(BURST.spin) * _.sample([-1, 1])!,
					flipRate: between(BURST.flipRate),
					born: clock,
					life: between(BURST.life),
					vx: Math.cos(angle) * speed,
					vy: Math.sin(angle) * speed * 0.8,
					x: middle.x,
					y: middle.y,
					alpha: 1,
				};
			}),
		);
		rings.push({ born: clock, reach: lerp(BURST.ring.reach, power) * burstScale, colour: accent });
	};

	// a burst each time the count goes up (once, if it went up by more at once)
	let burstsSeen = 0;
	$effect(() => {
		const bursts = props.bursts;
		if (bursts > burstsSeen) burst();
		burstsSeen = bursts;
	});

	const step = (seconds: number) => {
		clock += seconds;
		const active = whirl ? Math.round(lerp(WHIRL.count, power)) : 0;
		const halfWidth = Math.min(screen.width * 0.5 * WHIRL.span.screen, unit * WHIRL.span.unit);
		const speedUp = 1 + WHIRL.boost * power;
		whirlers.forEach((piece, index) => {
			const target = index < active ? 1 : 0;
			piece.alpha += (target - piece.alpha) * Math.min(1, seconds * WHIRL.fade);
			piece.angle += piece.speed * speedUp * seconds;
			const rx = piece.reach * halfWidth;
			piece.depth = Math.sin(piece.angle);
			piece.x = middle.x + rx * Math.cos(piece.angle);
			piece.y =
				middle.y +
				rx * WHIRL.flat * piece.depth +
				WHIRL.bob * unit * Math.sin(clock * piece.bobRate * TAU + piece.phase);
			piece.rotation += piece.spin * seconds;
			piece.flip = Math.cos(clock * piece.flipRate * TAU + piece.phase);
		});
		// the spores: those past the top start again at the bottom; as many drifting as the power asks
		const drifting = whirl ? Math.round(lerp(SPORES.count, power)) : 0;
		spores.forEach((spore, index) => {
			spore.y -= (spore.rise * unit * seconds) / screen.height;
			if (spore.y < -0.02) Object.assign(spore, newSpore(true));
			const target = index < drifting ? 1 : 0;
			spore.alpha += (target - spore.alpha) * Math.min(1, seconds * SPORES.fade);
		});
		const drag = Math.exp(-BURST.drag * seconds);
		for (const piece of fliers) {
			piece.vx *= drag;
			piece.vy = piece.vy * drag + BURST.fall * unit * burstScale * seconds;
			piece.x += piece.vx * seconds;
			piece.y += piece.vy * seconds;
			piece.rotation += piece.spin * seconds;
			piece.flip = Math.cos((clock - piece.born) * piece.flipRate * TAU);
			const age = (clock - piece.born) / piece.life;
			piece.alpha = age < 0.55 ? 1 : Math.max(0, 1 - (age - 0.55) / 0.45);
		}
		fliers = fliers.filter((piece) => clock - piece.born < piece.life);
		rings = rings.filter((ring) => clock - ring.born < BURST.ring.life);
		frame++;
	};

	$effect(() => {
		const ticker = context.stateApp.pixiApplication?.ticker;
		if (!ticker) return;
		const tick = () => step((ticker.deltaMS / 1000) * stateBetDerived.timeScale());
		ticker.add(tick);
		return () => ticker.remove(tick);
	});

	// the glow and the rays softened, at BLUR_RESOLUTION of the screen's resolution, their strength to match
	const resolution = $derived(
		(context.stateApp.pixiApplication?.renderer.resolution ?? 1) * BLUR_RESOLUTION,
	);
	const glowBlur = new BlurFilter({ quality: 4, resolution: BLUR_RESOLUTION });
	const raysBlur = new BlurFilter({ quality: 3, resolution: BLUR_RESOLUTION });
	$effect(() => {
		glowBlur.resolution = resolution;
		glowBlur.strength = GLOW.blur * unit * BLUR_RESOLUTION;
		raysBlur.resolution = resolution;
		raysBlur.strength = RAYS.blur * unit * BLUR_RESOLUTION;
	});

	const drawGlow = (graphics: PIXI.Graphics) => {
		frame;
		if (!whirl) return;
		const breathe = 1 + GLOW.breathe * Math.sin((clock / GLOW.period) * TAU);
		const radius = lerp(GLOW.radius, power) * unit * breathe;
		const alpha = lerp(GLOW.alpha, power);
		// rings stacked from the outside in, so it is brightest in the middle
		for (let i = 0; i < GLOW.rings; i++) {
			graphics
				.circle(middle.x, middle.y, radius * (1 - i / GLOW.rings))
				.fill({ color: GLOW.colour, alpha });
		}
	};

	const drawRays = (graphics: PIXI.Graphics) => {
		frame;
		if (!whirl) return;
		const length = lerp(RAYS.length, power) * unit;
		const alpha = lerp(RAYS.alpha, power) * (1 + 0.15 * Math.sin((clock / GLOW.period) * TAU));
		for (let ray = 0; ray < 12; ray++) {
			const long = ray % 2 === 0;
			const angle = clock * RAYS.spin + (ray * TAU) / 12;
			const reach = long ? length : length * RAYS.short;
			const half = (RAYS.width * unit * (long ? 1 : 0.7)) / 2;
			const dx = Math.cos(angle);
			const dy = Math.sin(angle);
			graphics
				.poly([
					middle.x - dy * half,
					middle.y + dx * half,
					middle.x + dx * reach,
					middle.y + dy * reach,
					middle.x + dy * half,
					middle.y - dx * half,
				])
				.fill({ color: RAYS.colour, alpha });
		}
	};

	// a leaf or a spore where it is, turned and tumbling (flip: how much of its width shows)
	const drawPiece = (graphics: PIXI.Graphics, piece: Piece, size: number, alpha: number) => {
		if (alpha <= 0.01) return;
		const s = size * unit;
		if (piece.kind === 'spore') {
			graphics.circle(piece.x, piece.y, s * 2.4).fill({ color: SPORE.halo, alpha: 0.16 * alpha });
			graphics.circle(piece.x, piece.y, s).fill({ color: SPORE.colour, alpha: 0.95 * alpha });
			return;
		}
		const cos = Math.cos(piece.rotation);
		const sin = Math.sin(piece.rotation);
		const squash = Math.max(0.25, Math.abs(piece.flip));
		const at = (x: number, y: number) => [
			piece.x + (x * cos - y * squash * sin) * s,
			piece.y + (x * sin + y * squash * cos) * s,
		];
		const points: number[] = [];
		for (let i = 0; i < piece.shape.length; i += 2)
			points.push(...at(piece.shape[i], piece.shape[i + 1]));
		// its underside a little darker, as it turns over
		const fill = piece.flip < 0 ? shade(piece.fill, 0.82) : piece.fill;
		const edge = shade(piece.fill, 0.5);
		graphics
			.poly(points)
			.fill({ color: fill, alpha: 0.95 * alpha })
			.stroke({ color: edge, alpha: 0.85 * alpha, width: Math.max(1, s * 0.045) });
		// its middle vein and stem
		const vein =
			piece.kind === 'leaf'
				? { from: [-0.62, 0], to: [0.4, 0] }
				: { from: [0, 0.4], to: [0, -0.36] };
		const [x0, y0] = at(vein.from[0], vein.from[1]);
		const [x1, y1] = at(vein.to[0], vein.to[1]);
		graphics
			.moveTo(x0, y0)
			.lineTo(x1, y1)
			.stroke({ color: edge, alpha: 0.75 * alpha, width: Math.max(1, s * 0.04), cap: 'round' });
	};

	const drawWhirl = (graphics: PIXI.Graphics, front: boolean) => {
		frame;
		for (const piece of whirlers) {
			if (piece.depth >= 0 !== front) continue;
			const size = piece.size * (front ? 1 + 0.2 * piece.depth : WHIRL.back.size);
			drawPiece(graphics, piece, size, piece.alpha * (front ? 1 : WHIRL.back.alpha));
		}
	};

	const drawSpores = (graphics: PIXI.Graphics) => {
		frame;
		for (const spore of spores) {
			if (spore.alpha <= 0.01) continue;
			const x =
				(spore.x + spore.sway * Math.sin(clock * spore.swayRate * TAU + spore.phase)) *
				screen.width;
			const y = spore.y * screen.height;
			const twinkle = 0.65 + 0.35 * Math.sin(clock * spore.twinkle * TAU + spore.phase);
			const alpha = SPORES.alpha * spore.alpha * twinkle;
			const r = spore.size * unit;
			graphics.circle(x, y, r * 2.6).fill({ color: SPORE.halo, alpha: 0.14 * alpha });
			graphics.circle(x, y, r).fill({ color: SPORE.colour, alpha });
		}
	};

	const drawBursts = (graphics: PIXI.Graphics) => {
		frame;
		for (const piece of fliers) drawPiece(graphics, piece, piece.size * burstScale, piece.alpha);
		const { ring } = BURST;
		for (const { born, reach, colour } of rings) {
			const t = (clock - born) / ring.life;
			const eased = 1 - (1 - t) ** 3;
			const radius = Math.max(1, eased * reach * unit);
			graphics.circle(middle.x, middle.y, radius).stroke({
				color: colour,
				alpha: ring.alpha * (1 - t),
				width: ring.width * unit * burstScale * (1 - t * 0.6),
			});
			graphics.circle(middle.x, middle.y, radius * 0.92).stroke({
				color: LIGHT,
				alpha: ring.alpha * 0.6 * (1 - t),
				width: ring.width * unit * burstScale * 0.35 * (1 - t * 0.6),
			});
		}
	};
</script>

{#if props.dim}
	<Graphics
		draw={(graphics) =>
			graphics
				.rect(0, 0, screen.width, screen.height)
				.fill({ color: 0x0d0603, alpha: props.dim ?? 0 })}
	/>
{/if}

<Container filters={[glowBlur]}>
	<Graphics draw={drawGlow} />
</Container>
<Container filters={[raysBlur]}>
	<Graphics draw={drawRays} />
</Container>

<Graphics draw={(graphics) => drawWhirl(graphics, false)} />
<Graphics draw={drawSpores} />
<Graphics draw={(graphics) => drawWhirl(graphics, true)} />
<Graphics draw={drawBursts} />

{@render props.children?.()}
