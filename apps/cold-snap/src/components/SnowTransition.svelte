<script lang="ts" module>
	export type EmitterEventSnowTransition = {
		type: 'snowTransition';
		// called once the blizzard covers the whole screen, to change what is under it (waited for
		// before it clears); the transition is done when the screen is clear again
		oncovered?: () => void | Promise<void>;
	};
</script>

<script lang="ts">
	import _ from 'lodash';
	import type * as PIXI from 'pixi.js';
	import { BlurFilter, FillGradient } from 'pixi.js';
	import { Container, Graphics } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import { getContext } from '../game/context';

	const context = getContext();

	// A snowy gale sweeping the screen as the bonus starts and as it ends (freeSpinTrigger,
	// freeSpinEnd), RuneFall's wind transition in snow (the user, 2026-12-04: "create a custom snowy
	// wind transition when u get a bonus. like in runefall"; its WindTransition): a wall of blizzard,
	// a white-out, with a pale haze before it and a cold blue light along its edge, blows in left to
	// right, soft puffs of driven snow racing through it, carrying white streaks of wind and a storm of
	// snowflakes (round flakes and six-armed crystals, some looping on the gusts), until it covers the
	// screen; what is under it changes (oncovered); then its back edge blows on off the right side,
	// uncovering the new screen, the last flakes swirling after it.
	// Times in seconds; places in screen widths (x) and heights (y); sizes in screen heights on a wide
	// screen, no more than 1.2 widths on a tall one (unit), so a phone held upright gets smaller flakes.
	const TIMING = { in: 0.75, hold: 0.25, out: 0.9 };
	const BLIZZARD = {
		// the front starts this far left of the screen and blows this far past its right edge; the
		// back edge waits this far left, then follows it off
		from: -0.45,
		to: 1.45,
		wait: -0.75,
		// the edges ripple, as two waves running down the screen and drifting as it blows
		ripples: [
			{ size: 0.05, waves: 1.2, speed: 2.6 },
			{ size: 0.022, waves: 3.4, speed: -4.4 },
		],
		// a white-out, top to bottom: snow white to a cold grey blue
		body: [0xf2f8fd, 0xd6e7f5, 0xa9c6e2],
		// a pale haze this far ahead of the front and behind the back edge
		haze: { colour: 0xe4f2fc, alpha: 0.5, reach: 0.15 },
		// a cold light blue along the moving edge (the anticipation's): this far into the blizzard and
		// out of it
		glow: { colour: 0x8fdcff, alpha: 0.3, inside: 0.03, outside: 0.07 },
		// soft puffs of driven snow, white and pale blue, racing through it
		puffs: {
			count: 24,
			speed: { min: 1.1, max: 1.8 },
			size: { min: 0.2, max: 0.45 },
			colours: [
				{ colour: 0xffffff, alpha: 0.4 },
				{ colour: 0x9cc4e6, alpha: 0.18 },
			],
		},
		// how soft its edges are, in screen heights
		blur: 0.035,
	};
	// the blur drawn at this much of the screen's resolution (it is soft anyway; RuneFall's)
	const BLUR_RESOLUTION = 0.5;
	// spread over the whole gale, a little ahead of the blizzard and trailing it as it clears
	const OVER = TIMING.in + TIMING.hold + TIMING.out * 0.7;
	const STREAKS = {
		count: 60,
		// their heads running this fast along a wavy line this high and long, each this long and
		// wide (thickest in its middle)
		speed: { min: 1.8, max: 2.8 },
		wave: { min: 0.01, max: 0.03 },
		waveLength: { min: 0.22, max: 0.42 },
		length: { min: 0.2, max: 0.45 },
		width: { min: 0.006, max: 0.014 },
		colour: 0xffffff,
		alpha: 0.85,
		// and a soft cold glowing trail under each, this many times as wide (in the blizzard's blur)
		glow: { width: 3.5, colour: 0x8fdcff, alpha: 0.3 },
	};
	const FLAKES = {
		count: 170,
		speed: { min: 0.95, max: 1.6 },
		// falling a little as they blow (screen heights a second), bobbing this far, this many times
		// a second, and spinning (radians a second)
		fall: { min: 0.03, max: 0.14 },
		bob: { min: 0.015, max: 0.05 },
		bobRate: { min: 1.2, max: 2.6 },
		spin: { min: 1.5, max: 5 },
		// a round flake's radius, a crystal's (to its arms' tips); this share are crystals
		size: { min: 0.006, max: 0.016 },
		crystal: { share: 0.3, size: { min: 0.022, max: 0.042 }, arm: 0.12 },
		// some loop the loop on the gusts, slower, round circles this big this fast (radians a second)
		loops: {
			share: 0.3,
			speed: { min: 0.45, max: 0.7 },
			radius: { min: 0.05, max: 0.1 },
			rate: { min: 8, max: 11 },
		},
		// some further off: smaller and fainter, under the streaks (white: a blue read as dirt on the
		// white-out)
		far: { share: 0.45, size: 0.6, colour: 0xf4f9fd, alpha: 0.65 },
		colour: 0xffffff,
		// round flakes' soft glow: rings this many times their radius, this strong, fading out (one
		// strong ring read as a hard disc)
		halo: [
			{ size: 1.6, alpha: 0.18 },
			{ size: 2.3, alpha: 0.08 },
			{ size: 3.1, alpha: 0.035 },
		],
	};

	type Streak = {
		start: number;
		y: number;
		speed: number;
		wave: number;
		waveLength: number;
		phase: number;
		length: number;
		width: number;
	};
	type Puff = {
		start: number;
		y: number;
		speed: number;
		size: number;
		colour: number;
		alpha: number;
	};
	type Flake = {
		start: number;
		top: number;
		speed: number;
		fall: number;
		bob: number;
		bobRate: number;
		spin: number;
		phase: number;
		size: number;
		crystal: boolean;
		loop?: { radius: number; rate: number };
		far: boolean;
		x: number;
		y: number;
		rotation: number;
	};

	const TAU = Math.PI * 2;
	const between = ({ min, max }: { min: number; max: number }) => _.random(min, max, true);
	const easeInOut = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2);

	// the time, in seconds, from when the game started
	let clock = 0;
	// when the gale started (its in, hold and out timed from then), and what it waits for
	let gale = $state<{ start: number; clearing: number | undefined } | undefined>();
	let streaks: Streak[] = [];
	let puffs: Puff[] = [];
	let flakes: Flake[] = [];
	// counts up each frame something moves, so everything redraws
	let frame = $state(0);

	const screen = $derived(context.stateLayoutDerived.canvasSizes());
	const unit = $derived(Math.min(screen.height, screen.width * 1.2));

	// the front and back edges, in screen widths, before they ripple
	const edges = () => {
		if (!gale) return undefined;
		const age = clock - gale.start;
		const front =
			BLIZZARD.from + (BLIZZARD.to - BLIZZARD.from) * easeInOut(Math.min(1, age / TIMING.in));
		const back =
			gale.clearing === undefined
				? BLIZZARD.wait
				: BLIZZARD.wait +
					(BLIZZARD.to - BLIZZARD.wait) *
						easeInOut(Math.min(1, (clock - gale.clearing) / TIMING.out));
		return { front, back };
	};

	// an edge's x at this height, in px: its place, rippling
	const rippled = (place: number, y: number, offset: number) =>
		screen.width *
		(place +
			BLIZZARD.ripples.reduce(
				(sum, ripple, i) =>
					sum +
					ripple.size *
						Math.sin(
							(y / screen.height) * ripple.waves * TAU + clock * ripple.speed + offset * (i + 1),
						),
				0,
			));

	const EDGE_STEPS = 36;
	const band = (back: number, front: number) => {
		const points: number[] = [];
		const pad = screen.height * 0.1;
		for (let i = 0; i <= EDGE_STEPS; i++) {
			const y = -pad + ((screen.height + 2 * pad) * i) / EDGE_STEPS;
			points.push(rippled(front, y, 0), y);
		}
		for (let i = EDGE_STEPS; i >= 0; i--) {
			const y = -pad + ((screen.height + 2 * pad) * i) / EDGE_STEPS;
			points.push(rippled(back, y, 1.7), y);
		}
		return points;
	};

	const blow = () => {
		streaks = _.times(STREAKS.count, () => ({
			start: clock + Math.random() * OVER,
			y: Math.random(),
			speed: between(STREAKS.speed),
			wave: between(STREAKS.wave),
			waveLength: between(STREAKS.waveLength),
			phase: Math.random() * TAU,
			length: between(STREAKS.length),
			width: between(STREAKS.width),
		}));
		puffs = _.times(BLIZZARD.puffs.count, () => ({
			start: clock + Math.random() * (TIMING.in + TIMING.hold),
			y: Math.random(),
			speed: between(BLIZZARD.puffs.speed),
			size: between(BLIZZARD.puffs.size),
			..._.sample(BLIZZARD.puffs.colours)!,
		}));
		flakes.push(
			..._.times(FLAKES.count, () => {
				const far = Math.random() < FLAKES.far.share;
				const loops = Math.random() < FLAKES.loops.share;
				const crystal = Math.random() < FLAKES.crystal.share;
				return {
					start: clock + Math.random() * OVER,
					top: _.random(-0.1, 1, true),
					speed: loops ? between(FLAKES.loops.speed) : between(FLAKES.speed) * (far ? 0.8 : 1),
					fall: between(FLAKES.fall),
					bob: between(FLAKES.bob),
					bobRate: between(FLAKES.bobRate),
					spin: between(FLAKES.spin) * _.sample([-1, 1])!,
					phase: Math.random() * TAU,
					size: between(crystal ? FLAKES.crystal.size : FLAKES.size) * (far ? FLAKES.far.size : 1),
					crystal,
					loop: loops
						? { radius: between(FLAKES.loops.radius), rate: between(FLAKES.loops.rate) }
						: undefined,
					far,
					x: -screen.width,
					y: 0,
					rotation: Math.random() * TAU,
				};
			}),
		);
	};

	const step = (seconds: number) => {
		clock += seconds;
		const { width, height } = screen;
		for (const flake of flakes) {
			const age = clock - flake.start;
			if (age < 0) continue;
			const size = flake.size * unit;
			flake.x = -size + age * flake.speed * width;
			flake.y =
				(flake.top + age * flake.fall) * height +
				flake.bob * unit * Math.sin(age * flake.bobRate * TAU + flake.phase);
			if (flake.loop) {
				// round and round as it goes, a cycloid: backwards over the top of each loop
				const angle = age * flake.loop.rate + flake.phase;
				flake.x -= flake.loop.radius * unit * Math.sin(angle);
				flake.y -= flake.loop.radius * unit * (1 - Math.cos(angle));
			}
			flake.rotation += flake.spin * seconds;
		}
		streaks = streaks.filter(
			(streak) =>
				clock < streak.start ||
				((clock - streak.start) * streak.speed - streak.length) * width < width,
		);
		puffs = puffs.filter(
			(puff) => clock < puff.start || (clock - puff.start) * puff.speed < 1 + puff.size,
		);
		flakes = flakes.filter((flake) => flake.x < width + flake.size * unit * 2);
		// gone once its back edge is past the screen's right edge
		if (gale?.clearing !== undefined && clock - gale.clearing >= TIMING.out) gale = undefined;
		frame++;
	};

	$effect(() => {
		const ticker = context.stateApp.pixiApplication?.ticker;
		if (!ticker) return;
		const tick = () => {
			if (gale || streaks.length || flakes.length) {
				step((ticker.deltaMS / 1000) * stateBetDerived.timeScale());
			}
		};
		ticker.add(tick);
		return () => ticker.remove(tick);
	});

	// until the gale's clock reaches this far on (in game time, so quicker in turbo)
	const until = (time: number) =>
		new Promise<void>((resolve) => {
			const check = () => (clock >= time || !gale ? resolve() : requestAnimationFrame(check));
			check();
		});

	context.eventEmitter.subscribeOnMount({
		snowTransition: async ({ oncovered }) => {
			gale = { start: clock, clearing: undefined };
			const current = gale;
			blow();
			context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_snow_gale_in' });
			await until(current.start + TIMING.in);
			await oncovered?.();
			await until(current.start + TIMING.in + TIMING.hold);
			current.clearing = clock;
			context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_snow_gale_out' });
			await until(current.clearing + TIMING.out);
		},
	});

	// a streak: a ribbon along its wavy line from its tail to its head, thickest in its middle,
	// `widen` times as wide (its glow)
	const STREAK_POINTS = 16;
	const streakOutline = (streak: Streak, widen = 1) => {
		const { width, height } = screen;
		const head = (clock - streak.start) * streak.speed * width;
		const upper: number[] = [];
		const lower: number[] = [];
		for (let i = 0; i <= STREAK_POINTS; i++) {
			const along = i / STREAK_POINTS;
			const x = head - (1 - along) * streak.length * width;
			const y =
				streak.y * height +
				streak.wave * unit * Math.sin((x / (streak.waveLength * width)) * TAU + streak.phase);
			const half = (widen * streak.width * unit * Math.sin(Math.PI * along)) / 2;
			upper.push(x, y - half);
			lower.unshift(x, y + half);
		}
		return [...upper, ...lower];
	};

	// at BLUR_RESOLUTION of the screen's resolution, its strength to match
	const softBlur = new BlurFilter({ quality: 4, resolution: BLUR_RESOLUTION });
	$effect(() => {
		softBlur.resolution =
			(context.stateApp.pixiApplication?.renderer.resolution ?? 1) * BLUR_RESOLUTION;
		softBlur.strength = BLIZZARD.blur * unit * BLUR_RESOLUTION;
	});
	const bodyFill = $derived(
		new FillGradient({
			type: 'linear',
			start: { x: 0, y: 0 },
			end: { x: 0, y: screen.height },
			colorStops: BLIZZARD.body.map((color, i) => ({
				offset: i / (BLIZZARD.body.length - 1),
				color,
			})),
			textureSpace: 'global',
		}),
	);

	const drawBlizzard = (graphics: PIXI.Graphics) => {
		frame;
		const at = edges();
		if (!at) return;
		const { haze, glow } = BLIZZARD;
		graphics
			.poly(band(at.back - haze.reach, at.front + haze.reach))
			.fill({ color: haze.colour, alpha: haze.alpha });
		graphics.poly(band(at.back, at.front)).fill(bodyFill);
		// the puffs only inside the blizzard
		for (const puff of puffs) {
			const x = (clock - puff.start) * puff.speed;
			if (clock < puff.start || x < at.back || x > at.front) continue;
			graphics
				.ellipse(
					x * screen.width,
					puff.y * screen.height,
					puff.size * screen.width,
					puff.size * screen.height * 0.35,
				)
				.fill({ color: puff.colour, alpha: puff.alpha });
		}
		// the cold light on the edges: the front blowing in, and the back once it blows on
		graphics
			.poly(band(at.front - glow.inside, at.front + glow.outside))
			.fill({ color: glow.colour, alpha: glow.alpha });
		if (gale?.clearing !== undefined) {
			graphics
				.poly(band(at.back - glow.outside, at.back + glow.inside))
				.fill({ color: glow.colour, alpha: glow.alpha });
		}
		// the streaks' glowing trails, softened with the blizzard
		for (const streak of streaks) {
			if (clock < streak.start) continue;
			graphics
				.poly(streakOutline(streak, STREAKS.glow.width))
				.fill({ color: STREAKS.glow.colour, alpha: STREAKS.glow.alpha });
		}
	};

	// a six-armed snow crystal: each arm a line from the middle with two little branches near its tip
	const drawCrystal = (graphics: PIXI.Graphics, flake: Flake, colour: number, alpha: number) => {
		const radius = flake.size * unit;
		const branch = radius * 0.35;
		for (let arm = 0; arm < 6; arm++) {
			const angle = flake.rotation + (arm * TAU) / 6;
			const dx = Math.cos(angle);
			const dy = Math.sin(angle);
			const tipX = flake.x + dx * radius;
			const tipY = flake.y + dy * radius;
			graphics.moveTo(flake.x, flake.y).lineTo(tipX, tipY);
			const baseX = flake.x + dx * radius * 0.6;
			const baseY = flake.y + dy * radius * 0.6;
			for (const side of [-1, 1]) {
				const turn = angle + side * 0.75;
				graphics
					.moveTo(baseX, baseY)
					.lineTo(baseX + Math.cos(turn) * branch, baseY + Math.sin(turn) * branch);
			}
		}
		graphics.stroke({
			width: Math.max(1, radius * FLAKES.crystal.arm),
			color: colour,
			alpha,
			cap: 'round',
		});
		graphics.circle(flake.x, flake.y, radius * 0.16).fill({ color: colour, alpha });
	};

	const drawFlakes = (graphics: PIXI.Graphics, far: boolean) => {
		frame;
		const colour = far ? FLAKES.far.colour : FLAKES.colour;
		const alpha = far ? FLAKES.far.alpha : 1;
		for (const flake of flakes) {
			if (flake.far !== far || clock < flake.start) continue;
			if (flake.crystal) {
				drawCrystal(graphics, flake, colour, alpha);
			} else {
				const radius = flake.size * unit;
				for (const halo of FLAKES.halo) {
					graphics
						.circle(flake.x, flake.y, radius * halo.size)
						.fill({ color: colour, alpha: alpha * halo.alpha });
				}
				graphics.circle(flake.x, flake.y, radius).fill({ color: colour, alpha });
			}
		}
	};
</script>

<!-- over everything, also what shows up under it while it covers the screen (a screen added later
would otherwise be drawn over it) -->
<Container zIndex={100}>
	<!-- the blizzard, its edges and the streaks' trails softened -->
	<Container filters={[softBlur]}>
		<Graphics draw={drawBlizzard} />
	</Container>

	<!-- the far flakes under the streaks, the near ones over them -->
	<Graphics draw={(graphics) => drawFlakes(graphics, true)} />

	<Graphics
		draw={(graphics) => {
			frame;
			for (const streak of streaks) {
				if (clock < streak.start) continue;
				graphics.poly(streakOutline(streak)).fill({ color: STREAKS.colour, alpha: STREAKS.alpha });
			}
		}}
	/>

	<Graphics draw={(graphics) => drawFlakes(graphics, false)} />
</Container>
