<script lang="ts" module>
	import _ from 'lodash';
	import * as PIXI from 'pixi.js';

	// The colours it can have (accent): some of its petals are drawn in each (LOOKS)
	export const ACCENTS = {
		green: 0x8fe05a,
		blue: 0x58beff,
		purple: 0xb27aff,
		red: 0xff5a4a,
		gold: 0xffd84a,
		amber: 0xffcf3a,
	};
	export type Accent = keyof typeof ACCENTS;

	// What its pieces are made of: the pads' greens, the petals' pinks, the reeds' and the water's
	const COLOURS = {
		pad: [0x6fae35, 0x4f8f2c, 0x8cbf3f, 0x3f7d33],
		petal: [0xff86ad, 0xf4648f, 0xffa9c4],
		reed: [0x7d9a2e, 0xa8b53a, 0x5e8a30],
		drop: [0x7fe3ea, 0x4cc3d4],
	};
	const FIREFLY = { colour: 0xfffbc0, halo: 0xd8f04a };

	// what whirls (share) and bursts (burst)
	const KINDS = {
		petal: { share: 0.42, burst: 0.45, size: { min: 0.042, max: 0.068 } },
		pad: { share: 0.33, burst: 0.2, size: { min: 0.05, max: 0.08 } },
		reed: { share: 0.25, burst: 0.1, size: { min: 0.06, max: 0.095 } },
		drop: { share: 0, burst: 0.25, size: { min: 0.014, max: 0.028 } },
	};
	// the fireflies wandering up over everything, lit part of the time
	const FIREFLIES = {
		count: { min: 18, max: 60 },
		rise: { min: 0.012, max: 0.05 },
		sway: { min: 0.015, max: 0.05 },
		swayRate: { min: 0.08, max: 0.26 },
		blink: { min: 0.22, max: 0.6 },
		size: { min: 0.003, max: 0.0065 },
		fade: 1.5,
	};

	// The pieces' sheet: each one's box in its size, and as big as it is ever shown, on a screen of up to `most` px
	const SHEET = {
		width: 2048,
		gap: 2,
		most: 1400,
		box: {
			petal: [1.14, 0.68],
			pad: [1.14, 1.14],
			reed: [1.14, 0.32],
			drop: [1.3, 1.3],
			firefly: [8.8, 8.8],
		},
	};

	type Kind = keyof typeof KINDS;
	const TAU = Math.PI * 2;
	// a colour towards black (k < 1) or white (k > 1: k - 1 of the way)
	const shade = (colour: number, k: number) =>
		[16, 8, 0].reduce((sum, shift) => {
			const value = (colour >> shift) & 255;
			return sum | (Math.round(k < 1 ? value * k : value + (255 - value) * (k - 1)) << shift);
		}, 0);

	// The pieces' outlines, in a unit square round their middle, drawn as the game's art is: a dark edge round flat
	// colours, a lighter part inside.
	const along = (steps: number, half: (t: number) => number) => {
		const top: number[] = [];
		const bottom: number[] = [];
		for (let i = 0; i <= steps; i++) {
			const t = i / steps;
			top.push(t - 0.5, -half(t));
			bottom.unshift(t - 0.5, half(t));
		}
		return [...top, ...bottom];
	};
	// a lotus petal: from its narrow foot (left) to its pointed tip
	const PETAL = along(10, (t) => 0.27 * Math.sin(Math.PI * t ** 1.25) ** 0.8);
	const PETAL_LIGHT = along(8, (t) => 0.13 * Math.sin(Math.PI * t) ** 0.8).map((value, i) =>
		i % 2 ? value : value * 0.62 - 0.1,
	);
	// a reed's leaf: long and slim
	const REED = along(8, (t) => 0.085 * Math.sin(Math.PI * t ** 0.8) ** 0.7);
	// a lily pad: round, cut in to near its middle
	const pad = (radius: number, inner: number) => {
		const points = [inner, 0];
		const cut = 0.32;
		for (let i = 0; i <= 18; i++) {
			const angle = cut + ((TAU - 2 * cut) * i) / 18;
			points.push(Math.cos(angle) * radius, Math.sin(angle) * radius);
		}
		return points;
	};
	const PAD = pad(0.5, 0.06);
	const PAD_LIGHT = pad(0.36, 0.1);
	const PAD_VEINS = [0.9, 1.8, 2.7, 3.6, 4.5, 5.4];

	// Everything on the sheet: each piece in each of its colours, and after it its underside, a little darker
	type Look = { kind: Kind | 'firefly'; fill: number; under: boolean };
	const both = (kind: Kind, fills: number[]): Look[] =>
		fills.flatMap((fill) => [false, true].map((under) => ({ kind, fill, under })));
	const LOOKS: Look[] = [
		...both('petal', [...COLOURS.petal, ...Object.values(ACCENTS)]),
		...both('pad', COLOURS.pad),
		...both('reed', COLOURS.reed),
		...COLOURS.drop.map((fill) => ({ kind: 'drop' as const, fill, under: false })),
		{ kind: 'firefly', fill: FIREFLY.colour, under: false },
	];
	const lookOf = (kind: Look['kind'], fill: number) =>
		LOOKS.findIndex((look) => look.kind === kind && look.fill === fill);
	const FIREFLY_LOOK = lookOf('firefly', FIREFLY.colour);

	// One of them with its middle at (x, y), `s` px big, its lines at least `thinnest` of its size
	const drawLook = (
		graphics: PIXI.Graphics,
		{ kind, fill: colour, under }: Look,
		x: number,
		y: number,
		s: number,
		thinnest: number,
	) => {
		const line = (share: number) => Math.max(share, thinnest) * s;
		if (kind === 'firefly') {
			graphics.circle(x, y, s * 4.2).fill({ color: FIREFLY.halo, alpha: 0.1 });
			graphics.circle(x, y, s * 2.3).fill({ color: FIREFLY.halo, alpha: 0.22 });
			graphics.circle(x, y, s).fill(colour);
			return;
		}
		if (kind === 'drop') {
			graphics
				.circle(x, y, s * 0.5)
				.fill({ color: colour, alpha: 0.85 })
				.stroke({ color: shade(colour, 0.35), width: line(0.12) });
			graphics.circle(x - s * 0.15, y - s * 0.16, s * 0.13).fill({ color: 0xffffff, alpha: 0.9 });
			return;
		}
		const placed = (shape: number[]) =>
			shape.map((value, index) => (index % 2 ? y : x) + value * s);
		const fill = under ? shade(colour, 0.8) : colour;
		graphics
			.poly(placed({ petal: PETAL, reed: REED, pad: PAD }[kind]))
			.fill(fill)
			.stroke({ color: shade(colour, 0.28), width: line(0.05), join: 'round' });
		if (kind === 'petal') {
			graphics.poly(placed(PETAL_LIGHT)).fill({ color: shade(fill, 1.45), alpha: 0.75 });
			return;
		}
		if (kind === 'reed') {
			graphics
				.moveTo(x - 0.42 * s, y)
				.lineTo(x + 0.34 * s, y)
				.stroke({ color: shade(fill, 1.35), alpha: 0.8, width: line(0.025) });
			return;
		}
		if (!under) graphics.poly(placed(PAD_LIGHT)).fill({ color: shade(fill, 1.18), alpha: 0.7 });
		for (const angle of PAD_VEINS)
			graphics.moveTo(x, y).lineTo(x + Math.cos(angle) * 0.4 * s, y + Math.sin(angle) * 0.4 * s);
		graphics.stroke({
			color: shade(colour, 0.55),
			alpha: 0.7,
			width: line(0.025),
			cap: 'round',
		});
	};

	// The sheet with all of them, in rows, the tallest first, and what each one's `size` is on it. It is drawn once and kept for
	// as long as the game runs (drawn for each celebration it held up its first frame), anew only for a screen it is too
	// small or much too big for; `left`: what is still to be drawn of it.
	type Sheet = {
		px: number;
		target: PIXI.RenderTexture;
		pictures: { texture: PIXI.Texture; size: number }[];
		left: (() => void)[];
	};
	const newSheet = (renderer: PIXI.Renderer, unit: number, px: number): Sheet => {
		let [x, y, row, width] = [0, 0, 0, 0];
		const cells = LOOKS.map((look, index) => {
			const { min, max } = look.kind === 'firefly' ? FIREFLIES.size : KINDS[look.kind].size;
			const size = max * (look.kind === 'firefly' ? 1 : 1.2) * px;
			const [w, h] = SHEET.box[look.kind].map((side) => Math.ceil(side * size));
			// (a page px at the size it mostly is)
			return { look, index, size, w, h, thinnest: 2 / ((min + max) * unit) };
		}).sort((a, b) => b.h - a.h);
		const places = cells.map(({ w, h }) => {
			if (x + w > SHEET.width) [x, y, row] = [0, y + row + SHEET.gap, 0];
			const place = new PIXI.Rectangle(x, y, w, h);
			x += w + SHEET.gap;
			row = Math.max(row, h);
			width = Math.max(width, x);
			return place;
		});
		const target = PIXI.RenderTexture.create({
			width,
			height: y + row,
			resolution: 1,
			antialias: true,
			autoGenerateMipmaps: true,
		});
		const pictures: Sheet['pictures'] = [];
		const left = cells.map(({ look, index, size, thinnest }, i) => {
			const { x: across, y: down, width: w, height: h } = places[i];
			pictures[index] = {
				texture: new PIXI.Texture({ source: target.source, frame: places[i] }),
				size,
			};
			return () => {
				const graphics = new PIXI.Graphics();
				drawLook(graphics, look, across + w / 2, down + h / 2, size, thinnest);
				renderer.render({
					container: graphics,
					target,
					clear: i === 0,
					clearColor: [0, 0, 0, 0],
				});
				graphics.destroy();
			};
		});
		left.push(() => target.source.updateMipmaps());
		return { px, target, pictures, left };
	};

	const sheets = new WeakMap<PIXI.Renderer, Sheet>();
	const sheetFor = (renderer: PIXI.Renderer, unit: number) => {
		const px = Math.min(unit * renderer.resolution, SHEET.most);
		const had = sheets.get(renderer);
		if (had && had.px >= px * 0.95 && had.px <= px * 1.7) return had;
		if (had) {
			had.left.length = 0;
			had.target.destroy(true);
		} else {
			// (what is drawn on the graphics card goes with it when the browser takes it away)
			renderer.canvas.addEventListener('webglcontextrestored', () => sheets.delete(renderer));
		}
		const sheet = newSheet(renderer, unit, px);
		sheets.set(renderer, sheet);
		return sheet;
	};
	const unitFor = (screen: { width: number; height: number }) =>
		Math.min(screen.height, screen.width * 1.2);

	// A picture of some blurred shapes round (0, 0), `reach` page px to each side
	const soften = (
		renderer: PIXI.Renderer,
		graphics: PIXI.Graphics,
		reach: number,
		filter: PIXI.BlurFilter,
	) => {
		const holder = new PIXI.Container({
			children: [new PIXI.Container({ children: [graphics], filters: [filter] })],
		});
		const side = Math.ceil(reach);
		const texture = renderer.generateTexture({
			target: holder,
			frame: new PIXI.Rectangle(-side, -side, side * 2, side * 2),
			resolution: filter.resolution as number,
			antialias: true,
		});
		holder.destroy({ children: true });
		return texture;
	};

	// Draws the sheet, a piece each frame, and has the graphics card ready the blur, so the first big win isn't held up by
	// them (LoadingScreen, while the game loads); returns what stops it
	export const prepareCelebration = (
		{ renderer, ticker }: PIXI.Application,
		screen: { width: number; height: number },
	) => {
		const { left } = sheetFor(renderer, unitFor(screen));
		const dot = new PIXI.Graphics().circle(0, 0, 4).fill(0xffffff);
		soften(renderer, dot, 8, new PIXI.BlurFilter({ strength: 2, resolution: 1 })).destroy(true);
		const tick = () => {
			const next = left.shift();
			if (next) next();
			else ticker.remove(tick);
		};
		ticker.add(tick);
		return () => ticker.remove(tick);
	};
</script>

<script lang="ts">
	import { untrack, type Snippet } from 'svelte';
	import { getContextParent } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import { getContext } from '../game/context';

	type Props = {
		// 0 to 1: how much whirls round the middle and how fast, how strong the glow and the rays, how many fireflies,
		// how big the bursts
		power: number;
		// a count: each time it goes up, petals, pads and water burst out of the middle and ripples spread from it
		bursts: number;
		// the middle, in the main layout
		centre: { x: number; y: number };
		// how dark the screen behind it is
		dim: number;
		// the ripples and some of the burst's petals in this colour (the big win's level's)
		accent: Accent;
		// what it celebrates: drawn over all of it, so its words are never covered
		children?: Snippet;
	};

	const props: Props = $props();
	const context = getContext();

	// The backdrop of the win screens (BigWin, FreeSpinOutro): Mushroom Maniacs' AutumnCelebration made of the swamp (the
	// user, 2026-12-23: "take the win screens from mushroom maniacs but make them swamp themed"). The screen darkens to the
	// board's deep teal, a yellow green glow rises behind the middle with misty rays slowly turning in it, fireflies wander
	// up over everything, blinking, and lily pads, lotus petals and reeds' leaves tumble round the middle on a tilted ring,
	// those going round the back smaller and fainter; a burst throws petals, pads and drops of water out of the middle, with
	// ripples spreading as on a pond. All under what is shown (children). In game time (quicker in turbo). Times in seconds;
	// sizes in the screen's height on a wide screen, no more than 1.2 widths on a tall one (unit).
	// Its pieces are drawn once, all on one sheet, and shown as sprites of it; so are the glow and the rays, each on a picture
	// of its own. (Drawn anew every frame, as Mushroom Maniacs' are, they held a slow phone at 25 frames a second.)
	const DARK = 0x02100f;
	const LIGHT = 0xe9fff4;
	const GLOW = {
		colour: 0xb4d63c,
		radius: { min: 0.22, max: 0.42 },
		alpha: { min: 0.06, max: 0.13 },
		breathe: 0.07,
		period: 2.6,
		rings: 6,
		blur: 0.07,
	};
	// the light through the mist: six long rays and six short ones between them, tapering out from the middle
	const RAYS = {
		colour: 0xe4f59c,
		length: { min: 0.3, max: 0.5 },
		short: 0.55,
		width: 0.05,
		alpha: { min: 0.06, max: 0.13 },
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
		spin: { min: 0.6, max: 2.4 },
		flipRate: { min: 0.25, max: 0.8 },
		// round the back: smaller and fainter
		back: { size: 0.7, alpha: 0.45 },
		fade: 2.5,
	};
	const BURST = {
		count: { min: 22, max: 48 },
		speed: { min: 0.6, max: 1.5 },
		drag: 2.4,
		fall: 0.45,
		spin: { min: 3, max: 9 },
		flipRate: { min: 1.2, max: 3 },
		life: { min: 1.2, max: 1.8 },
		// this share of its petals in the accent colour
		accent: 0.5,
	};
	// a burst's ripples: `count` of them, `apart` seconds from one to the next, as flat as water seen from the side
	const RIPPLES = {
		count: 3,
		apart: 0.13,
		flat: 0.4,
		alpha: 0.75,
		width: 0.012,
		reach: { min: 0.5, max: 0.95 },
		life: 1,
	};
	// the glow's and the rays' pictures: px to a page px (they are blurred, so few do), and how much softer than their `blur`
	const SOFT = { glow: 0.25, rays: 0.5, blur: 0.5 };
	type Piece = {
		// which picture of the sheet it is (LOOKS); the next one is its underside
		look: number;
		size: number;
		rotation: number;
		spin: number;
		flip: number;
		flipRate: number;
		phase: number;
		x: number;
		y: number;
		alpha: number;
	};
	type Whirler = Piece & {
		angle: number;
		reach: number;
		speed: number;
		bobRate: number;
		depth: number;
		// one round the back, under the fireflies, and one round the front, over them
		back: PIXI.Sprite;
		front: PIXI.Sprite;
	};
	type Flier = Piece & { born: number; life: number; vx: number; vy: number; sprite: PIXI.Sprite };
	type Firefly = {
		x: number;
		y: number;
		rise: number;
		sway: number;
		swayRate: number;
		blink: number;
		phase: number;
		size: number;
		alpha: number;
		sprite: PIXI.Sprite;
	};
	type Ripple = { born: number; reach: number; colour: number };

	const between = ({ min, max }: { min: number; max: number }) => _.random(min, max, true);
	const lerp = ({ min, max }: { min: number; max: number }, t: number) => min + (max - min) * t;
	// its layers, back to front, under what it celebrates (its children, which come up after this)
	const newSprite = () => new PIXI.Sprite({ texture: PIXI.Texture.EMPTY, anchor: 0.5, scale: 0 });
	const layers = {
		dark: new PIXI.Graphics(),
		glow: newSprite(),
		rays: newSprite(),
		back: new PIXI.Container(),
		fireflies: new PIXI.Container(),
		front: new PIXI.Container(),
		ripples: new PIXI.Graphics(),
		fliers: new PIXI.Container(),
	};
	const stage = new PIXI.Container({ children: Object.values(layers) });
	getContextParent().parent.addChild(stage);
	$effect(() => () => {
		if (!stage.destroyed) stage.destroy({ children: true });
	});

	const screen = $derived(context.stateLayoutDerived.canvasSizes());
	const unit = $derived(unitFor(screen));
	const power = $derived(Math.max(0, Math.min(1, props.power)));
	// the middle on the screen
	const middle = $derived.by(() => {
		const main = context.stateLayoutDerived.mainLayout();
		return {
			x: main.x + (props.centre.x - main.width / 2) * main.scale,
			y: main.y + (props.centre.y - main.height / 2) * main.scale,
		};
	});

	const kindOf = (share: 'share' | 'burst'): Kind => {
		let left = Math.random();
		for (const kind of Object.keys(KINDS) as Kind[]) {
			left -= KINDS[kind][share];
			if (left < 0) return kind;
		}
		return 'petal';
	};
	const newPiece = (kind: Kind, fill = _.sample(COLOURS[kind])!): Piece => ({
		look: lookOf(kind, fill),
		size: between(KINDS[kind].size),
		rotation: Math.random() * TAU,
		spin: 0,
		flip: 1,
		flipRate: 0,
		phase: Math.random() * TAU,
		x: 0,
		y: 0,
		alpha: 0,
	});

	let clock = 0;
	const whirlers: Whirler[] = _.times(WHIRL.count.max, () => ({
		...newPiece(kindOf('share')),
		spin: between(WHIRL.spin) * _.sample([-1, 1])!,
		flipRate: between(WHIRL.flipRate),
		angle: Math.random() * TAU,
		reach: between(WHIRL.reach),
		speed: between(WHIRL.speed),
		bobRate: _.random(0.5, 1.2, true),
		depth: 0,
		back: layers.back.addChild(newSprite()),
		front: layers.front.addChild(newSprite()),
	}));
	let fliers: Flier[] = [];
	let ripples: Ripple[] = [];

	// (sprites of pieces that have gone, for the next burst's)
	const spare: PIXI.Sprite[] = [];

	const newFirefly = (bottom: boolean): Omit<Firefly, 'sprite'> => ({
		x: Math.random(),
		y: bottom ? 1.02 : Math.random(),
		rise: between(FIREFLIES.rise),
		sway: between(FIREFLIES.sway),
		swayRate: between(FIREFLIES.swayRate),
		blink: between(FIREFLIES.blink),
		phase: Math.random() * TAU,
		size: between(FIREFLIES.size),
		alpha: bottom ? 1 : 0,
	});
	const fireflies: Firefly[] = _.times(FIREFLIES.count.max, () => ({
		...newFirefly(false),
		sprite: layers.fireflies.addChild(newSprite()),
	}));

	const burst = () => {
		fliers.push(
			..._.times(Math.round(lerp(BURST.count, power)), () => {
				const angle = Math.random() * TAU;
				const speed = between(BURST.speed) * unit * (0.7 + 0.5 * power);
				const kind = kindOf('burst');
				const accented = kind === 'petal' && Math.random() < BURST.accent;
				return {
					...newPiece(kind, accented ? ACCENTS[props.accent] : undefined),
					spin: between(BURST.spin) * _.sample([-1, 1])!,
					flipRate: between(BURST.flipRate),
					born: clock,
					life: between(BURST.life),
					vx: Math.cos(angle) * speed,
					vy: Math.sin(angle) * speed * 0.8,
					x: middle.x,
					y: middle.y,
					alpha: 1,
					sprite: spare.pop() ?? layers.fliers.addChild(newSprite()),
				};
			}),
		);
		ripples.push(
			..._.times(RIPPLES.count, (index) => ({
				born: clock + index * RIPPLES.apart,
				reach: lerp(RIPPLES.reach, power) * (1 - 0.18 * index),
				colour: ACCENTS[props.accent],
			})),
		);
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
		const active = Math.round(lerp(WHIRL.count, power));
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
		// (a firefly past the top starts again at the bottom; as many out as the power asks)
		const out = Math.round(lerp(FIREFLIES.count, power));
		fireflies.forEach((firefly, index) => {
			firefly.y -= (firefly.rise * unit * seconds) / screen.height;
			if (firefly.y < -0.02) Object.assign(firefly, newFirefly(true));
			const target = index < out ? 1 : 0;
			firefly.alpha += (target - firefly.alpha) * Math.min(1, seconds * FIREFLIES.fade);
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
		fliers = fliers.filter((piece) => {
			if (clock - piece.born < piece.life) return true;
			piece.sprite.scale.set(0);
			spare.push(piece.sprite);
			return false;
		});
		ripples = ripples.filter((ripple) => clock - ripple.born < RIPPLES.life);
	};

	$effect(() => {
		const ticker = context.stateApp.pixiApplication?.ticker;
		if (!ticker) return;
		const tick = () => {
			step((ticker.deltaMS / 1000) * stateBetDerived.timeScale());
			show();
		};
		ticker.add(tick);
		return () => ticker.remove(tick);
	});

	const renderer = context.stateApp.pixiApplication?.renderer;
	let pictures: Sheet['pictures'] = [];
	const pieces = () => [
		...whirlers.flatMap(({ back, front }) => [back, front]),
		...layers.fliers.children,
	];
	$effect(() => {
		if (!renderer) return;
		const sheet = sheetFor(renderer, unit);
		// (what isn't drawn of it yet)
		for (const draw of sheet.left.splice(0)) draw();
		pictures = sheet.pictures;
		untrack(show);
		return () => {
			pictures = [];
			if (!stage.destroyed)
				for (const sprite of [...pieces(), ...layers.fireflies.children])
					(sprite as PIXI.Sprite).texture = PIXI.Texture.EMPTY;
		};
	});

	$effect(() => {
		layers.dark
			.clear()
			.rect(0, 0, screen.width, screen.height)
			.fill({ color: DARK, alpha: props.dim });
	});

	// The glow and the rays, blurred, as the power has them (they breathe and turn as sprites), `reach` page px to each side
	const glowBlur = new PIXI.BlurFilter({ quality: 4, resolution: SOFT.glow });
	const raysBlur = new PIXI.BlurFilter({ quality: 3, resolution: SOFT.rays });
	// (how strong the rays are at most, as they swell: the sprite's alpha takes them down from there)
	const SWELL = 0.15;
	$effect(() => {
		if (!renderer) return;
		glowBlur.strength = GLOW.blur * unit * SOFT.blur;
		raysBlur.strength = RAYS.blur * unit * SOFT.blur;

		// (rings stacked from the outside in, so it is brightest in the middle)
		const glow = new PIXI.Graphics();
		const radius = lerp(GLOW.radius, power) * unit;
		for (let i = 0; i < GLOW.rings; i++) {
			glow
				.circle(0, 0, radius * (1 - i / GLOW.rings))
				.fill({ color: GLOW.colour, alpha: lerp(GLOW.alpha, power) });
		}

		const rays = new PIXI.Graphics();
		const length = lerp(RAYS.length, power) * unit;
		const alpha = lerp(RAYS.alpha, power) * (1 + SWELL);
		for (let ray = 0; ray < 12; ray++) {
			const long = ray % 2 === 0;
			const angle = (ray * TAU) / 12;
			const reach = long ? length : length * RAYS.short;
			const half = (RAYS.width * unit * (long ? 1 : 0.7)) / 2;
			const dx = Math.cos(angle);
			const dy = Math.sin(angle);
			rays
				.poly([-dy * half, dx * half, dx * reach, dy * reach, dy * half, -dx * half])
				.fill({ color: RAYS.colour, alpha });
		}

		const textures = [
			soften(renderer, glow, radius + 2 * glowBlur.strength + 4, glowBlur),
			soften(renderer, rays, length + 2 * raysBlur.strength + 4, raysBlur),
		];
		[layers.glow.texture, layers.rays.texture] = textures;
		return () => {
			if (!stage.destroyed) layers.glow.texture = layers.rays.texture = PIXI.Texture.EMPTY;
			for (const texture of textures) texture.destroy(true);
		};
	});

	// a piece where it is, turned and tumbling (flip: how much of its width shows, its underside when it is below 0)
	const place = (sprite: PIXI.Sprite, piece: Piece, size: number, alpha: number) => {
		if (alpha <= 0.01) {
			sprite.scale.set(0);
			return;
		}
		const drop = LOOKS[piece.look].kind === 'drop';
		const picture = pictures[piece.look + (!drop && piece.flip < 0 ? 1 : 0)];
		const scale = (size * unit) / picture.size;
		sprite.texture = picture.texture;
		sprite.alpha = alpha;
		sprite.rotation = drop ? 0 : piece.rotation;
		sprite.position.set(piece.x, piece.y);
		sprite.scale.set(scale, scale * (drop ? 1 : Math.max(0.25, Math.abs(piece.flip))));
	};

	const showFirefly = (firefly: Firefly) => {
		const turn = clock * TAU + firefly.phase * 5;
		const lit = Math.max(0, Math.sin(turn * firefly.blink)) ** 0.6;
		const alpha = firefly.alpha * (0.12 + 0.88 * lit);
		const { sprite } = firefly;
		if (alpha <= 0.02) {
			sprite.scale.set(0);
			return;
		}
		const { texture, size } = pictures[FIREFLY_LOOK];
		sprite.texture = texture;
		sprite.alpha = alpha;
		sprite.scale.set((firefly.size * unit) / size);
		sprite.position.set(
			(firefly.x +
				firefly.sway *
					(Math.sin(turn * firefly.swayRate) + 0.4 * Math.sin(turn * firefly.swayRate * 2.3))) *
				screen.width,
			firefly.y * screen.height +
				0.4 * firefly.sway * unit * Math.cos(turn * firefly.swayRate * 1.7),
		);
	};

	let rippled = false;
	const drawRipples = () => {
		if (!ripples.length && !rippled) return;
		rippled = ripples.length > 0;
		const graphics = layers.ripples.clear();
		for (const { born, reach, colour } of ripples) {
			const t = (clock - born) / RIPPLES.life;
			if (t < 0) continue;
			const radius = Math.max(1, (1 - (1 - t) ** 3) * reach * unit);
			const width = RIPPLES.width * unit * (1 - t * 0.6);
			const alpha = RIPPLES.alpha * (1 - t);
			graphics
				.ellipse(middle.x, middle.y, radius, radius * RIPPLES.flat)
				.stroke({ color: colour, alpha, width });
			graphics
				.ellipse(middle.x, middle.y, radius * 0.95, radius * 0.95 * RIPPLES.flat)
				.stroke({ color: LIGHT, alpha: alpha * 0.6, width: width * 0.35 });
		}
	};

	// all of it as it is now
	const show = () => {
		const swell = Math.sin((clock / GLOW.period) * TAU);
		layers.glow.position.copyFrom(middle);
		layers.glow.scale.set(1 + GLOW.breathe * swell);
		layers.rays.position.copyFrom(middle);
		layers.rays.scale.set(1);
		layers.rays.rotation = clock * RAYS.spin;
		layers.rays.alpha = (1 + SWELL * swell) / (1 + SWELL);
		if (!pictures.length) return;
		for (const piece of whirlers) {
			const front = piece.depth >= 0;
			const size = piece.size * (front ? 1 + 0.2 * piece.depth : WHIRL.back.size);
			const alpha = piece.alpha * (front ? 1 : WHIRL.back.alpha);
			place(front ? piece.front : piece.back, piece, size, alpha);
			(front ? piece.back : piece.front).scale.set(0);
		}
		fireflies.forEach(showFirefly);
		for (const piece of fliers) place(piece.sprite, piece, piece.size, piece.alpha);
		drawRipples();
	};
</script>

{@render props.children?.()}
