<script lang="ts">
	import { onDestroy, onMount } from 'svelte';
	import * as PIXI from 'pixi.js';
	import { Container, Graphics } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { PANEL_REACH, type Reel } from '../game/stateGame.svelte';
	import { BOARD_SIZES, REEL_WIDTH } from '../game/constants';
	import {
		ANTICIPATION_BEAT_MS,
		beatOf,
		stateAnticipation,
		throb,
	} from '../game/anticipation.svelte';

	// A reel that could still give the free spins, waiting empty before its symbols drop: Crystal Hollows' anticipation in light
	// blue (the user, 2026-12-03: "use same reel anticipation as crystal hollows but make it dark blue";
	// its Anticipation.svelte; then 2026-12-04: "make it light blue"): its column fills with light blue
	// from below, throbbing with the anticipation sound's beat (anticipation.svelte), its sides palest,
	// like veins of frost; a light band rises up it every other beat, pale sparks drift up it, and on
	// each beat icy specks fall down it. The light blue is drawn over what is under them (normal blend,
	// fading to clear), the sparks' light added to it. It fades in, fades out as the reel's symbols drop
	// in, and goes once they have landed. Drawn in board units
	// (Anticipations' BoardContainer), under the frame's ice.

	type Props = {
		reel: Reel;
		oncomplete: () => void;
	};

	const props: Props = $props();
	const context = getContext();

	const WIDTH = REEL_WIDTH;
	// (the column covers the frame's whole panel, from under its top ice to under its bottom ice, as the
	// symbols show there now: PANEL_REACH)
	const HEIGHT = BOARD_SIZES.height + PANEL_REACH.above + PANEL_REACH.below;
	const LOOK = {
		// the light blue, its palest (strongest), and the sparks' blue and their white cores
		colour: '#3fb4ff',
		deep: '#8fdcff',
		spark: 0x5cc8ff,
		core: 0xffffff,
		// the column's light blue, and its veins (`width` of the column each): alpha at rest, and more at a beat
		glow: { rest: 0.55, beat: 0.35 },
		veins: { width: 0.12, rest: 0.6, beat: 0.4 },
		// the rising band: its height (of the column's), rising once every `beats` beats
		band: { height: 0.45, beats: 2, alpha: 0.55 },
		// sparks drifting up: how many at once, their radius (units) and life (s)
		sparks: { count: 16, size: [2.5, 5.5], life: [0.9, 1.5] },
		// specks falling on each beat: how many, their size (units), gravity (units/s²), colours
		grit: { perBeat: 5, size: [2, 4], gravity: 1300, colours: [0xffffff, 0xc4efff, 0x7fd8ff] },
		// seconds to fade in, and out as it lands
		fadeIn: 0.35,
		fadeOut: 0.25,
	};

	// a colour at an alpha (0-1), for the gradients
	const at = (colour: string, alpha: number) =>
		colour +
		Math.round(alpha * 255)
			.toString(16)
			.padStart(2, '0');
	// a straight gradient from (x0, y0) to (x1, y1) in the column's own units (as Crystal Hollows': a
	// Graphics fill's 'local' space comes out in its last colour)
	const gradient = (
		gx0: number,
		gy0: number,
		gx1: number,
		gy1: number,
		stops: [number, string][],
	) =>
		new PIXI.FillGradient({
			type: 'linear',
			start: { x: gx0, y: gy0 },
			end: { x: gx1, y: gy1 },
			textureSpace: 'global',
			colorStops: stops.map(([offset, color]) => ({ offset, color })),
		});
	const vein = WIDTH * LOOK.veins.width;
	const band = HEIGHT * LOOK.band.height;
	const fills = {
		rising: gradient(0, 0, 0, HEIGHT, [
			[0, at(LOOK.colour, 0)],
			[0.45, at(LOOK.colour, 0.25)],
			[0.8, at(LOOK.colour, 0.7)],
			[1, at(LOOK.deep, 0.9)],
		]),
		veinLeft: gradient(0, 0, vein, 0, [
			[0, at(LOOK.deep, 1)],
			[0.35, at(LOOK.colour, 0.75)],
			[1, at(LOOK.colour, 0)],
		]),
		veinRight: gradient(WIDTH - vein, 0, WIDTH, 0, [
			[0, at(LOOK.colour, 0)],
			[0.65, at(LOOK.colour, 0.75)],
			[1, at(LOOK.deep, 1)],
		]),
		band: gradient(0, 0, 0, band, [
			[0, at(LOOK.colour, 0)],
			[0.5, at(LOOK.deep, 0.8)],
			[1, at(LOOK.colour, 0)],
		]),
	};

	type Spark = {
		x: number;
		y: number;
		age: number;
		life: number;
		size: number;
		wobble: number;
		rate: number;
		core: boolean;
	};
	type Speck = { x: number; y: number; vx: number; vy: number; size: number; colour: number };
	let sparks: Spark[] = [];
	let specks: Speck[] = [];
	let lastBeat = -1;
	let age = 0;
	let fadingSince: number | undefined;

	// what the frame shows (set each frame)
	let frame = $state({ intensity: 0, beat: 0, band: 0, count: 0 });

	const rr = (a: number, b: number) => a + (b - a) * Math.random();
	const newSpark = (fresh: boolean): Spark => ({
		x: rr(0.12, 0.88),
		// (the first ones are anywhere up the column, so it doesn't start empty)
		y: fresh ? rr(0.1, 1) : 1.02,
		age: 0,
		life: rr(LOOK.sparks.life[0], LOOK.sparks.life[1]),
		size: rr(LOOK.sparks.size[0], LOOK.sparks.size[1]),
		wobble: rr(3, 8),
		rate: rr(1.5, 3.5),
		core: Math.random() < 0.4,
	});

	const tick = (dt: number) => {
		age += dt;
		const motion = props.reel.reelState.motion;
		if (fadingSince === undefined && (motion === 'fallingIn' || motion === 'stopped'))
			fadingSince = age;
		const fadeIn = Math.min(1, age / LOOK.fadeIn);
		const fadeOut =
			fadingSince === undefined ? 1 : Math.max(0, 1 - (age - fadingSince) / LOOK.fadeOut);
		const intensity = fadeIn * fadeIn * (3 - 2 * fadeIn) * fadeOut;
		const time = stateAnticipation.time;

		// sparks: rising, a new one for each that has gone
		if (!sparks.length) sparks = Array.from({ length: LOOK.sparks.count }, () => newSpark(true));
		sparks = sparks.map((spark) => {
			const aged = { ...spark, age: spark.age + dt, y: spark.y - (dt / spark.life) * 1.05 };
			return aged.age >= aged.life || aged.y < -0.02 ? newSpark(false) : aged;
		});

		// specks: on each beat a few shaken loose at the top, falling
		const beat = beatOf(time);
		if (beat !== lastBeat && fadingSince === undefined) {
			lastBeat = beat;
			for (let k = 0; k < LOOK.grit.perBeat; k++) {
				specks.push({
					x: rr(0.08, 0.92) * WIDTH,
					y: rr(-4, 4),
					vx: rr(-18, 18),
					vy: rr(0, 70),
					size: rr(LOOK.grit.size[0], LOOK.grit.size[1]),
					colour: LOOK.grit.colours[Math.floor(Math.random() * LOOK.grit.colours.length)],
				});
			}
		}
		specks = specks
			.map((speck) => ({
				...speck,
				x: speck.x + speck.vx * dt,
				y: speck.y + speck.vy * dt,
				vy: speck.vy + LOOK.grit.gravity * dt,
			}))
			.filter((speck) => speck.y < HEIGHT);

		const bandBeats = (time * 1000) / (ANTICIPATION_BEAT_MS * LOOK.band.beats);
		frame = {
			intensity,
			beat: throb(time),
			band: bandBeats - Math.floor(bandBeats),
			count: frame.count + 1,
		};
	};

	$effect(() => {
		const ticker = context.stateApp.pixiApplication?.ticker;
		if (!ticker) return;
		const step = () => tick(Math.min(0.05, ticker.deltaMS / 1000));
		ticker.add(step);
		return () => ticker.remove(step);
	});

	$effect(() => {
		if (props.reel.reelState.motion === 'stopped') props.oncomplete();
	});

	// Its sound (2026-12-06, feedback: "no scatter tease effects or sound?"): frost crackling over the
	// column, thicker and brighter till the reel drops (sfx_anticipation_<n>, scripts/generate-sounds.mjs:
	// only crackles, no tones, thumps or wind, all of which the user had removed), each reel's a step
	// higher than the last's; faded out quickly as its symbols start to fall in (or it is skipped).
	const CRACKLE_FADE_MS = 120;
	const CRACKLES = ['sfx_anticipation_1', 'sfx_anticipation_2', 'sfx_anticipation_3'] as const;
	let crackle: (typeof CRACKLES)[number] | undefined;
	let crackling = true;
	const falling = () => ['fallingIn', 'stopped'].includes(props.reel.reelState.motion);
	onMount(() => {
		stateAnticipation.count += 1;
		if (!crackling || falling()) return;
		crackle = CRACKLES[Math.min(CRACKLES.length, stateAnticipation.count) - 1];
		context.eventEmitter.broadcast({ type: 'soundOnce', name: crackle, forcePlay: true });
	});
	const stopCrackle = () => {
		if (!crackling) return;
		crackling = false;
		if (!crackle) return;
		const name = crackle;
		context.eventEmitter.broadcast({
			type: 'soundFade',
			name,
			from: 1,
			to: 0,
			duration: CRACKLE_FADE_MS,
		});
		setTimeout(
			() => context.eventEmitter.broadcast({ type: 'soundStop', name }),
			CRACKLE_FADE_MS + 20,
		);
	};
	$effect(() => {
		if (falling()) stopCrackle();
	});
	onDestroy(stopCrackle);

	const drawGlow = (graphics: PIXI.Graphics) => {
		graphics.rect(0, 0, WIDTH, HEIGHT).fill(fills.rising);
	};
	const drawVeins = (graphics: PIXI.Graphics) => {
		graphics.rect(0, 0, vein, HEIGHT).fill(fills.veinLeft);
		graphics.rect(WIDTH - vein, 0, vein, HEIGHT).fill(fills.veinRight);
	};
	const drawBand = (graphics: PIXI.Graphics) => {
		graphics.rect(0, 0, WIDTH, band).fill(fills.band);
	};
	const drawMask = (graphics: PIXI.Graphics) => {
		graphics.rect(0, 0, WIDTH, HEIGHT).fill(0xffffff);
	};
	const drawSparks = (graphics: PIXI.Graphics) => {
		if (!frame.count) return;
		for (const spark of sparks) {
			const life = spark.age / spark.life;
			const alpha = Math.sin(Math.PI * Math.min(1, life)) * frame.intensity;
			if (alpha <= 0.01) continue;
			const x = spark.x * WIDTH + spark.wobble * Math.sin(spark.rate * 2 * Math.PI * spark.age);
			graphics
				.circle(x, spark.y * HEIGHT, spark.size)
				.fill({ color: spark.core ? LOOK.core : LOOK.spark, alpha });
		}
	};
	const drawGrit = (graphics: PIXI.Graphics) => {
		if (!frame.count) return;
		for (const speck of specks) {
			graphics
				.circle(speck.x, speck.y, speck.size)
				.fill({ color: speck.colour, alpha: frame.intensity });
		}
	};

	const x0 = $derived(props.reel.reelIndex * REEL_WIDTH);
	// the band's top, from just below the column to just above it
	const bandY = $derived(HEIGHT * (1 - frame.band * (1 + LOOK.band.height)));
</script>

<Container x={x0} y={-PANEL_REACH.above}>
	<Graphics
		draw={drawGlow}
		alpha={frame.intensity * (LOOK.glow.rest + LOOK.glow.beat * frame.beat)}
	/>
	<Container>
		<Graphics draw={drawMask} isMask />
		<Container y={bandY}>
			<Graphics draw={drawBand} alpha={frame.intensity * LOOK.band.alpha} />
		</Container>
	</Container>
	<Graphics
		draw={drawVeins}
		alpha={frame.intensity * (LOOK.veins.rest + LOOK.veins.beat * frame.beat)}
	/>
	<Graphics draw={drawSparks} blendMode="add" />
	<Graphics draw={drawGrit} />
</Container>
