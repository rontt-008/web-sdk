<script lang="ts">
	import _ from 'lodash';
	import type { Snippet } from 'svelte';
	import type * as PIXI from 'pixi.js';
	import { BlurFilter } from 'pixi.js';
	import { Container, Graphics } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import { getContext } from '../game/context';

	type Props = {
		// 0 to 1: how much whirls round the middle and how fast, how strong the glow and the frost star,
		// how thick the snow, how big the bursts
		power: number;
		// a count: each time it goes up, shards of ice and snow crystals burst out of the middle with a
		// ring of frost light
		bursts: number;
		// the middle, in the main layout (its middle if not given)
		centre?: { x: number; y: number };
		// how dark the screen behind it is (0: not darkened)
		dim?: number;
		// the bursts' ring and some of their shards in this colour (the big win's level's)
		accent?: number;
		// whether ice whirls round the middle and the glow, the star and the snow show; without, only the
		// bursts (a win's banner)
		whirl?: boolean;
		// what it celebrates: drawn over all of it, so its words are never covered
		children?: Snippet;
	};

	const props: Props = $props();
	const context = getContext();

	// The game's own backdrop for its big moments (2026-12-10: Engine rejected the game, "The win messages
	// lack clarity and visual polish", "missing animations and it's kinda flat experience"; a big win was
	// its amount counting up over a dimmed screen), RuneFall's Celebration made of the cold: the screen
	// darkens, a cold blue glow rises behind the middle with a great frost star slowly turning in it, snow
	// falls over everything, and shards of ice, snow crystals and flakes whirl round the middle on a tilted
	// ring, those going round the back smaller and fainter; a burst throws shards and crystals out of the
	// middle with a ring of frost light. All under what is shown (children). In game time (quicker in
	// turbo). Times in seconds; sizes in the screen's height on a wide screen, no more than 1.2 widths on a
	// tall one (unit), as the snowy gale's (SnowTransition).
	const ICE = { fill: 0xd8f2ff, mid: 0x9fdcff, edge: 0x3d7fc4, light: 0xffffff };
	const GLOW = {
		colour: 0x5fb8ff,
		radius: { min: 0.22, max: 0.42 },
		alpha: { min: 0.07, max: 0.15 },
		breathe: 0.07,
		period: 2.6,
		rings: 6,
		blur: 0.07,
	};
	// six long arms and six short ones between them, tapering out from the middle
	const STAR = {
		colour: 0xbfe8ff,
		length: { min: 0.3, max: 0.5 },
		short: 0.55,
		width: 0.045,
		alpha: { min: 0.08, max: 0.17 },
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
	// what whirls and bursts: shards of ice (the most), six-armed snow crystals and round flakes
	const KINDS = {
		shard: { share: 0.45, size: { min: 0.035, max: 0.06 } },
		crystal: { share: 0.35, size: { min: 0.03, max: 0.05 } },
		flake: { share: 0.2, size: { min: 0.006, max: 0.013 } },
	};
	const SNOW = {
		count: { min: 20, max: 70 },
		fall: { min: 0.05, max: 0.14 },
		sway: { min: 0.008, max: 0.03 },
		swayRate: { min: 0.2, max: 0.6 },
		size: { min: 0.0025, max: 0.0065 },
		alpha: 0.75,
		fade: 1.5,
	};
	const BURST = {
		count: { min: 22, max: 48 },
		speed: { min: 0.6, max: 1.5 },
		drag: 2.2,
		fall: 0.4,
		spin: { min: 4, max: 12 },
		flipRate: { min: 1.5, max: 3.5 },
		life: { min: 1.1, max: 1.7 },
		// this share of its shards in the accent colour
		accent: 0.3,
		ring: { alpha: 0.7, width: 0.012, reach: { min: 0.4, max: 0.78 }, life: 0.7 },
	};
	const BLUR_RESOLUTION = 0.5;

	type Kind = keyof typeof KINDS;
	type Piece = {
		kind: Kind;
		size: number;
		// a shard's outline (unit square, round its middle)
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
	type Flake = {
		x: number;
		y: number;
		fall: number;
		sway: number;
		swayRate: number;
		phase: number;
		size: number;
		alpha: number;
	};
	type Ring = { born: number; reach: number; colour: number };

	const TAU = Math.PI * 2;
	const between = ({ min, max }: { min: number; max: number }) => _.random(min, max, true);
	const lerp = ({ min, max }: { min: number; max: number }, t: number) => min + (max - min) * t;

	const screen = $derived(context.stateLayoutDerived.canvasSizes());
	const unit = $derived(Math.min(screen.height, screen.width * 1.2));
	const power = $derived(Math.max(0, Math.min(1, props.power)));
	const whirl = $derived(props.whirl ?? true);
	const accent = $derived(props.accent ?? ICE.mid);
	// the middle on the screen
	const middle = $derived.by(() => {
		const main = context.stateLayoutDerived.mainLayout();
		const centre = props.centre ?? { x: main.width / 2, y: main.height / 2 };
		return {
			x: main.x + (centre.x - main.width / 2) * main.scale,
			y: main.y + (centre.y - main.height / 2) * main.scale,
		};
	});

	// a shard: a sliver of ice with four or five corners, each its own
	const shardShape = () => {
		const corners = _.random(4, 5);
		const points: number[] = [];
		for (let i = 0; i < corners; i++) {
			const angle = (i / corners) * TAU + _.random(-0.35, 0.35, true);
			// long one way, thin the other
			const reach = _.random(0.6, 1, true);
			points.push(Math.cos(angle) * reach * 0.5, Math.sin(angle) * reach * 0.3);
		}
		return points;
	};
	const kindOf = (): Kind => {
		const r = Math.random();
		if (r < KINDS.shard.share) return 'shard';
		return r < KINDS.shard.share + KINDS.crystal.share ? 'crystal' : 'flake';
	};
	const newPiece = (kind: Kind, fill = ICE.fill): Piece => ({
		kind,
		size: between(KINDS[kind].size),
		shape: kind === 'shard' ? shardShape() : [],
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
	let flakes: Flake[] = [];
	let fliers: Flier[] = [];
	let rings: Ring[] = [];

	const newFlake = (top: boolean): Flake => ({
		x: Math.random(),
		y: top ? -0.02 : Math.random(),
		fall: between(SNOW.fall),
		sway: between(SNOW.sway),
		swayRate: between(SNOW.swayRate),
		phase: Math.random() * TAU,
		size: between(SNOW.size),
		alpha: top ? 1 : 0,
	});
	flakes = _.times(SNOW.count.max, () => newFlake(false));

	const burst = () => {
		const count = Math.round(lerp(BURST.count, power));
		fliers.push(
			..._.times(count, () => {
				const angle = Math.random() * TAU;
				const speed = between(BURST.speed) * unit * (0.7 + 0.5 * power);
				const kind: Kind = Math.random() < 0.6 ? 'shard' : _.sample(['crystal', 'flake'] as Kind[])!;
				const fill = kind === 'shard' && Math.random() < BURST.accent ? accent : ICE.fill;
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
		rings.push({ born: clock, reach: lerp(BURST.ring.reach, power), colour: accent });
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
		// the snow: those past the bottom start again at the top; as many falling as the power asks
		const falling = whirl ? Math.round(lerp(SNOW.count, power)) : 0;
		flakes.forEach((flake, index) => {
			flake.y += (flake.fall * unit * seconds) / screen.height;
			if (flake.y > 1.02) Object.assign(flake, newFlake(true));
			const target = index < falling ? 1 : 0;
			flake.alpha += (target - flake.alpha) * Math.min(1, seconds * SNOW.fade);
		});
		const drag = Math.exp(-BURST.drag * seconds);
		for (const piece of fliers) {
			piece.vx *= drag;
			piece.vy = piece.vy * drag + BURST.fall * unit * seconds;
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

	// the glow and the star softened, at BLUR_RESOLUTION of the screen's resolution, their strength to match
	const resolution = $derived(
		(context.stateApp.pixiApplication?.renderer.resolution ?? 1) * BLUR_RESOLUTION,
	);
	const glowBlur = new BlurFilter({ quality: 4, resolution: BLUR_RESOLUTION });
	const starBlur = new BlurFilter({ quality: 3, resolution: BLUR_RESOLUTION });
	$effect(() => {
		glowBlur.resolution = resolution;
		glowBlur.strength = GLOW.blur * unit * BLUR_RESOLUTION;
		starBlur.resolution = resolution;
		starBlur.strength = STAR.blur * unit * BLUR_RESOLUTION;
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

	const drawStar = (graphics: PIXI.Graphics) => {
		frame;
		if (!whirl) return;
		const length = lerp(STAR.length, power) * unit;
		const alpha = lerp(STAR.alpha, power) * (1 + 0.15 * Math.sin((clock / GLOW.period) * TAU));
		for (let arm = 0; arm < 12; arm++) {
			const long = arm % 2 === 0;
			const angle = clock * STAR.spin + (arm * TAU) / 12;
			const reach = long ? length : length * STAR.short;
			const half = (STAR.width * unit * (long ? 1 : 0.7)) / 2;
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
				.fill({ color: STAR.colour, alpha });
		}
	};

	// a piece of ice where it is, turned and tumbling (flip: how much of its width shows)
	const drawPiece = (graphics: PIXI.Graphics, piece: Piece, size: number, alpha: number) => {
		if (alpha <= 0.01) return;
		const s = size * unit;
		const cos = Math.cos(piece.rotation);
		const sin = Math.sin(piece.rotation);
		const squash = Math.max(0.3, Math.abs(piece.flip));
		const at = (x: number, y: number) => [
			piece.x + (x * squash * cos - y * sin) * s,
			piece.y + (x * squash * sin + y * cos) * s,
		];
		if (piece.kind === 'shard') {
			const points: number[] = [];
			for (let i = 0; i < piece.shape.length; i += 2) points.push(...at(piece.shape[i], piece.shape[i + 1]));
			graphics
				.poly(points)
				.fill({ color: piece.fill, alpha: 0.88 * alpha })
				.stroke({ color: ICE.edge, alpha: 0.8 * alpha, width: Math.max(1, s * 0.06) });
			// a glint along it
			const [x0, y0] = at(piece.shape[0] * 0.7, piece.shape[1] * 0.7);
			const [x1, y1] = at(piece.shape[4] * 0.7, piece.shape[5] * 0.7);
			graphics
				.moveTo(x0, y0)
				.lineTo(x1, y1)
				.stroke({ color: ICE.light, alpha: 0.75 * alpha, width: Math.max(1, s * 0.05) });
		} else if (piece.kind === 'crystal') {
			// six arms, two little branches near each tip
			for (let arm = 0; arm < 6; arm++) {
				const angle = (arm * TAU) / 6;
				const [tx, ty] = at(Math.cos(angle) * 0.5, Math.sin(angle) * 0.5);
				graphics.moveTo(piece.x, piece.y).lineTo(tx, ty);
				const [bx, by] = at(Math.cos(angle) * 0.3, Math.sin(angle) * 0.3);
				for (const side of [-1, 1]) {
					const turn = angle + side * 0.75;
					const [ex, ey] = at(
						Math.cos(angle) * 0.3 + Math.cos(turn) * 0.17,
						Math.sin(angle) * 0.3 + Math.sin(turn) * 0.17,
					);
					graphics.moveTo(bx, by).lineTo(ex, ey);
				}
			}
			graphics.stroke({
				color: ICE.light,
				alpha: 0.9 * alpha,
				width: Math.max(1, s * 0.085),
				cap: 'round',
			});
			graphics.circle(piece.x, piece.y, s * 0.07).fill({ color: ICE.mid, alpha });
		} else {
			graphics.circle(piece.x, piece.y, s * 2.2).fill({ color: ICE.light, alpha: 0.12 * alpha });
			graphics.circle(piece.x, piece.y, s).fill({ color: ICE.light, alpha: 0.9 * alpha });
		}
	};

	const drawWhirl = (graphics: PIXI.Graphics, front: boolean) => {
		frame;
		for (const piece of whirlers) {
			if (piece.depth >= 0 !== front) continue;
			const size = piece.size * (front ? 1 + 0.2 * piece.depth : WHIRL.back.size);
			drawPiece(graphics, piece, size, piece.alpha * (front ? 1 : WHIRL.back.alpha));
		}
	};

	const drawSnow = (graphics: PIXI.Graphics) => {
		frame;
		for (const flake of flakes) {
			if (flake.alpha <= 0.01) continue;
			const x = (flake.x + flake.sway * Math.sin(clock * flake.swayRate * TAU + flake.phase)) * screen.width;
			graphics
				.circle(x, flake.y * screen.height, flake.size * unit)
				.fill({ color: ICE.light, alpha: SNOW.alpha * flake.alpha });
		}
	};

	const drawBursts = (graphics: PIXI.Graphics) => {
		frame;
		for (const piece of fliers) drawPiece(graphics, piece, piece.size, piece.alpha);
		const { ring } = BURST;
		for (const { born, reach, colour } of rings) {
			const t = (clock - born) / ring.life;
			const eased = 1 - (1 - t) ** 3;
			const radius = Math.max(1, eased * reach * unit);
			graphics.circle(middle.x, middle.y, radius).stroke({
				color: colour,
				alpha: ring.alpha * (1 - t),
				width: ring.width * unit * (1 - t * 0.6),
			});
			graphics.circle(middle.x, middle.y, radius * 0.92).stroke({
				color: ICE.light,
				alpha: ring.alpha * 0.6 * (1 - t),
				width: ring.width * unit * 0.35 * (1 - t * 0.6),
			});
		}
	};
</script>

{#if props.dim}
	<Graphics
		draw={(graphics) =>
			graphics
				.rect(0, 0, screen.width, screen.height)
				.fill({ color: 0x000814, alpha: props.dim ?? 0 })}
	/>
{/if}

<Container filters={[glowBlur]}>
	<Graphics draw={drawGlow} />
</Container>
<Container filters={[starBlur]}>
	<Graphics draw={drawStar} />
</Container>

<Graphics draw={(graphics) => drawWhirl(graphics, false)} />
<Graphics draw={drawSnow} />
<Graphics draw={(graphics) => drawWhirl(graphics, true)} />
<Graphics draw={drawBursts} />

{@render props.children?.()}
