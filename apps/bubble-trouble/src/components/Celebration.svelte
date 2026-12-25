<script lang="ts" module>
	import * as PIXI from 'pixi.js';
	import type { LoadedAssets } from 'pixi-svelte';

	import { spinePictures, type SkeletonData } from '../game/spinePictures';

	// the light's colours (accent)
	const ACCENTS = {
		green: 0x7dff6a,
		blue: 0x4fc3ff,
		purple: 0xb07cff,
		red: 0xff6a5c,
		gold: 0xffcf4a,
	};
	export type Accent = keyof typeof ACCENTS;
	export type ChestKind = 'chestS' | 'chestSS';

	// Its own pictures, drawn once: the water over the game (lighter at the top), a soft light and the rays, both white
	const drawPicture = (
		width: number,
		height: number,
		draw: (context: CanvasRenderingContext2D) => void,
	) => {
		const canvas = document.createElement('canvas');
		canvas.width = width;
		canvas.height = height;
		draw(canvas.getContext('2d')!);
		return new PIXI.Texture({
			// (Pixi's own type leaves out what an HTML canvas has more)
			source: new PIXI.CanvasSource({ resource: canvas as unknown as PIXI.ICanvas }),
		});
	};
	const WATER = [
		{ at: 0, colour: 'rgba(6, 62, 118, 0.72)' },
		{ at: 0.45, colour: 'rgba(3, 26, 74, 0.84)' },
		{ at: 0.8, colour: 'rgba(2, 12, 44, 0.9)' },
		{ at: 1, colour: 'rgba(1, 6, 26, 0.96)' },
	];
	const RAY = { count: 14, px: 512, wide: 0.5, layers: 7 };
	let drawn: { water: PIXI.Texture; light: PIXI.Texture; rays: PIXI.Texture } | undefined;
	const ownPictures = () => {
		drawn ??= {
			water: drawPicture(4, 256, (context) => {
				const fill = context.createLinearGradient(0, 0, 0, 256);
				for (const { at, colour } of WATER) fill.addColorStop(at, colour);
				context.fillStyle = fill;
				context.fillRect(0, 0, 4, 256);
			}),
			light: drawPicture(256, 256, (context) => {
				const fill = context.createRadialGradient(128, 128, 0, 128, 128, 128);
				for (let i = 0; i <= 8; i++) {
					fill.addColorStop(i / 8, `rgba(255, 255, 255, ${(1 - i / 8) ** 2})`);
				}
				context.fillStyle = fill;
				context.fillRect(0, 0, 256, 256);
			}),
			rays: drawPicture(RAY.px, RAY.px, (context) => {
				const middle = RAY.px / 2;
				const fill = context.createRadialGradient(middle, middle, 0, middle, middle, middle);
				fill.addColorStop(0, 'rgba(255, 255, 255, 0.24)');
				fill.addColorStop(0.35, 'rgba(255, 255, 255, 0.13)');
				fill.addColorStop(1, 'rgba(255, 255, 255, 0)');
				context.fillStyle = fill;
				const step = (2 * Math.PI) / RAY.count;
				for (let i = 0; i < RAY.count; i++) {
					// (soft at its sides: one in the other)
					for (let layer = 1; layer <= RAY.layers; layer++) {
						const half = ((step * RAY.wide) / 2) * (layer / RAY.layers) * (i % 2 ? 0.6 : 1);
						context.beginPath();
						context.moveTo(middle, middle);
						context.arc(middle, middle, middle, i * step - half, i * step + half);
						context.fill();
					}
				}
			}),
		};
		return drawn;
	};

	// the chest's pictures and the bubbles' (chest: the BONUS one's; both chests' are on one sheet)
	const artOf = (loaded: LoadedAssets) => ({
		treasure: spinePictures(loaded.chestS as unknown as SkeletonData),
		glass: spinePictures(loaded.transition as unknown as SkeletonData),
	});

	// Has the graphics card get them, and keep them, before they are needed (Game, as the game has loaded): else the first big win
	// stands still a third of a second as it comes up, and the first chest and the first transition with the same pictures
	export const prepareCelebration = (renderer: PIXI.Renderer, loaded: LoadedAssets) => {
		const { treasure, glass } = artOf(loaded);
		for (const { source } of [treasure['S/box'], glass.small, ...Object.values(ownPictures())]) {
			source.autoGarbageCollect = false;
			renderer.texture.initSource(source);
		}
	};
</script>

<script lang="ts">
	import { onDestroy, untrack, type Snippet } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';
	import { Container, getContextParent, SpineProvider } from 'pixi-svelte';
	import { MainContainer } from 'components-layout';
	import { stateBetDerived } from 'state-shared';

	import { getContext } from '../game/context';
	import { SYMBOL_SIZE } from '../game/constants';
	import TreasureChest from './TreasureChest.svelte';

	// What the big wins and the free spins' total are shown over (BigWin, FreeSpinOutro; the user, 2026-12-26: "the win screens could
	// use some work"), out of the user's own art: the game goes deep under water, light in the win's colour turns behind the words, and
	// under them the free spins symbol's treasure chest (without its lettering) bursts open at every burst: coins and gems shoot out
	// of it, slow down in the water and sink, more of them the bigger the win, and a few keep coming between. The transition's
	// glass bubbles rise past, some with a coin or a gem in them, on the bigger wins fish, the premiums; a burst pushes them
	// away. All of it under what it celebrates (children). In game time, quicker in turbo; times in s.

	type Props = {
		// how much of it there is, 0 to 1
		power: number;
		// one more each time it bursts
		bursts: number;
		accent: Accent;
		// which chest; none for nothing won. Another one takes its place at the next burst.
		chest?: ChestKind;
		// how many of the bubbles have a fish in them
		fish?: number;
		// the words' middle, in main layout units, and how big a cell of the board is there
		centre: { x: number; y: number };
		scale: number;
		children: Snippet;
	};

	const props: Props = $props();
	const context = getContext();

	// (in cells, from the words' middle)
	const CHEST = { y: 1.28, size: 2.1, mouth: 0.95, from: 0.5, inMs: 320 };
	const LIGHT = { y: 0.1, size: 9, rays: 10.5, turn: 0.09 };
	const GOLD = {
		most: 130,
		// a burst: how many, by power; the stream between: how many a second
		burst: [16, 46],
		stream: [5, 22],
		// in cells a second: up out of the chest, and to the sides
		up: [5, 11.5],
		side: 8,
		// what the water does to them: slows them, and lets them sink this fast
		drag: 1.9,
		sink: [1.3, 2.3],
		coin: [0.2, 0.34],
		gem: [0.24, 0.36],
		gems: 0.2,
		flip: [1.2, 3],
		lives: 3.4,
		// from this power on some falls from over the screen too: how many a second at the most
		rain: { from: 0.8, most: 16 },
	};
	// a coin's turning pictures, there and back (the last one, its edge alone, looks like a stick here)
	const FLIP = [0, 1, 2, 3, 2, 1];
	const RING = { from: 0.4, to: 9, lasts: 0.75 };
	const FIZZ = { burst: [8, 22], size: [0.05, 0.16], up: [2, 7], lasts: [0.7, 1.4] };
	const BUBBLES = {
		count: 24,
		// in the screen's shorter side; with something in it at least `loaded`
		size: [0.035, 0.12],
		loaded: [0.1, 0.15],
		fish: [0.17, 0.22],
		// the screen's height in a second
		rise: [0.07, 0.15],
		fishRise: [0.17, 0.21],
		sway: 0.02,
		push: 0.5,
	};

	const between = ([from, to]: number[]) => from + Math.random() * (to - from);
	const byPower = ([from, to]: number[]) => from + (to - from) * props.power;
	const pickOf = <T,>(all: T[]) => all[Math.floor(Math.random() * all.length)];

	const loaded = context.stateApp.loadedAssets;
	const { treasure, glass } = artOf(loaded);
	const own = ownPictures();
	const COINS = [0, 1, 2, 3].map((frame) => treasure[`S/fx_coin_${frame}`]);
	const GEMS = ['R', 'B', 'L'].map((gem) => treasure[`S/gem_${gem}`]);
	const GLASS = ['cyan', 'sky', 'mint'].map((name) => glass[`glass_${name}`]);
	// (each has a bubble of its own, the first of them, which come up from the bottom once there are that many fish)
	const FISH = ['symbolH1', 'symbolH2', 'symbolH3', 'symbolH4'].map(
		(key) => loaded[key] as unknown as PIXI.Texture,
	);

	// its layers, from the back: under the chest, and over it; both, and the chest, under the words (their zIndex)
	const LAYER = { back: -3, chest: -2, gold: -1 };
	const back = new PIXI.Container({ zIndex: LAYER.back });
	const water = new PIXI.Sprite(own.water);
	const rays = new PIXI.Sprite({ texture: own.rays, anchor: 0.5, blendMode: 'add' });
	const light = new PIXI.Sprite({ texture: own.light, anchor: 0.5, blendMode: 'add' });
	const bubbleLayer = new PIXI.Container();
	const ringLayer = new PIXI.Container();
	back.addChild(water, rays, light, bubbleLayer, ringLayer);
	const goldLayer = new PIXI.Container({ zIndex: LAYER.gold });
	getContextParent().parent.addChild(back, goldLayer);

	let time = 0;
	// where the words' middle is and how big a cell is there, in the page's px
	let middle = { x: 0, y: 0 };
	let cell = 1;
	const place = () => {
		const { width, height } = context.stateLayoutDerived.canvasSizes();
		const main = context.stateLayoutDerived.mainLayout();
		middle = {
			x: width / 2 + (props.centre.x - main.width / 2) * main.scale,
			y: height / 2 + (props.centre.y - main.height / 2) * main.scale,
		};
		cell = SYMBOL_SIZE * props.scale * main.scale;
		return { width, height, short: Math.min(width, height) };
	};

	// the chest there is now
	let chest = $state.raw<ChestKind>();
	const chestScale = new Tween(1, { easing: backOut });

	// what flies out of it, in cells from its mouth
	type Piece = {
		sprite: PIXI.Sprite;
		kind: 'coin' | 'gem' | 'fizz';
		x: number;
		y: number;
		vx: number;
		vy: number;
		size: number;
		sink: number;
		turn: number;
		flip: number;
		age: number;
		lives: number;
	};
	let pieces: Piece[] = [];
	const throwOne = (kind: Piece['kind'], speed: number) => {
		if (kind !== 'fizz' && pieces.length >= GOLD.most) return;
		const texture = { coin: COINS[0], gem: pickOf(GEMS), fizz: glass.small }[kind];
		const sprite = new PIXI.Sprite({ texture, anchor: 0.5, rotation: Math.random() * 6 });
		goldLayer.addChild(sprite);
		const side = 2 * Math.random() - 1;
		const fizz = kind === 'fizz';
		pieces.push({
			sprite,
			kind,
			x: side * 0.2,
			y: Math.random() * 0.1,
			vx: side * GOLD.side * speed,
			vy: -between(fizz ? FIZZ.up : GOLD.up) * speed * (1 - 0.35 * side * side),
			size: between(fizz ? FIZZ.size : GOLD[kind]),
			sink: fizz ? -between([0.6, 1.6]) : between(GOLD.sink),
			turn: (Math.random() - 0.5) * (kind === 'coin' ? 2.4 : 4),
			flip: between(GOLD.flip) * FLIP.length,
			age: 0,
			lives: fizz ? between(FIZZ.lasts) : GOLD.lives,
		});
	};
	const pickGold = () => (Math.random() < GOLD.gems ? 'gem' : 'coin');
	const throwGold = (speed: number) => throwOne(pickGold(), speed * between([0.75, 1.05]));
	// (the last one thrown, put over the screen instead, sinking)
	const rainOne = (width: number, mouth: { x: number; y: number }) => {
		const before = pieces.length;
		throwOne(pickGold(), 0);
		if (pieces.length === before) return;
		const piece = pieces[before];
		piece.x = (Math.random() * width - mouth.x) / cell;
		piece.y = -mouth.y / cell - 0.4;
		piece.sink = between([2.2, 3.4]);
		piece.vy = piece.sink;
	};

	// the bubbles, in shares of the screen
	type Bubble = {
		holder: PIXI.Container;
		inside: PIXI.Sprite;
		x: number;
		y: number;
		// (what a burst gave it, dying away)
		push: { x: number; y: number };
		size: number;
		rise: number;
		phase: number;
	};
	const fillBubble = (bubble: Bubble, index: number) => {
		const fish = index < FISH.length;
		const holds = fish || (index % 4 === 3 && !!props.chest);
		bubble.inside.visible = holds;
		bubble.inside.texture = fish ? FISH[index] : pickOf([COINS[0], ...GEMS]);
		// (across the glass, 1)
		const { width, height } = bubble.inside.texture;
		bubble.inside.scale.set((fish ? 0.7 : 0.5) / Math.max(width, height));
		bubble.size = between(fish ? BUBBLES.fish : holds ? BUBBLES.loaded : BUBBLES.size);
		bubble.rise = between(fish ? BUBBLES.fishRise : BUBBLES.rise);
		// (those with fish go by at the sides, clear of the words)
		const side = index % 2 ? [0.07, 0.22] : [0.78, 0.93];
		bubble.x = fish ? between(side) : Math.random();
		bubble.push = { x: 0, y: 0 };
	};
	const bubbles = Array.from({ length: FISH.length + BUBBLES.count }, (_, index): Bubble => {
		const texture = GLASS[index % GLASS.length];
		const ball = new PIXI.Sprite({ texture, anchor: 0.5, scale: 1 / texture.width });
		const inside = new PIXI.Sprite({ texture: COINS[0], anchor: 0.5 });
		const holder = new PIXI.Container({ children: [inside, ball] });
		bubbleLayer.addChild(holder);
		const bubble = {
			holder,
			inside,
			x: 0,
			y: index < FISH.length ? 1.15 + 0.13 * index : 0.35 + Math.random(),
			push: { x: 0, y: 0 },
			size: 0,
			rise: 0,
			phase: Math.random() * 6,
		};
		untrack(() => fillBubble(bubble, index));
		return bubble;
	});

	let rings: { sprite: PIXI.Sprite; age: number }[] = [];
	const owed = { gold: 0, rain: 0 };

	const burst = () => {
		const { width, height, short } = place();
		if (chest !== props.chest) {
			chest = props.chest;
			chestScale.set(CHEST.from, { duration: 0 });
			chestScale.set(1, { duration: CHEST.inMs / stateBetDerived.timeScale() });
		}
		if (chest) {
			for (let i = 0; i < byPower(GOLD.burst); i++) throwGold(1);
			for (let i = 0; i < byPower(FIZZ.burst); i++) throwOne('fizz', 1);
		}
		const sprite = new PIXI.Sprite({
			texture: treasure['S/fx_ring'],
			anchor: 0.5,
			blendMode: 'add',
			tint: ACCENTS[props.accent],
		});
		ringLayer.addChild(sprite);
		rings.push({ sprite, age: 0 });
		for (const bubble of bubbles) {
			const x = bubble.x * width - middle.x;
			const y = bubble.y * height - middle.y;
			const far = Math.hypot(x, y) || 1;
			const push = BUBBLES.push * Math.max(0, 1 - far / (short * 0.9)) * (0.5 + 0.5 * props.power);
			bubble.push.x += ((x / far) * push * short) / width;
			bubble.push.y += ((y / far) * push * short) / height;
		}
	};

	const tick = ({ deltaMS }: PIXI.Ticker) => {
		const seconds = Math.min(0.05, deltaMS / 1000) * stateBetDerived.timeScale();
		time += seconds;
		const { width, height, short } = place();
		const tint = ACCENTS[props.accent];

		water.setSize(width, height);
		const glow = 0.35 + 0.65 * props.power;
		light.position.set(middle.x, middle.y + LIGHT.y * cell);
		light.setSize(LIGHT.size * cell * (0.8 + 0.2 * glow), LIGHT.size * cell * 0.75);
		light.tint = tint;
		light.alpha = (0.42 + 0.05 * Math.sin(time * 2.2)) * glow;
		rays.position.copyFrom(light.position);
		rays.setSize(LIGHT.rays * cell * (0.75 + 0.25 * glow));
		rays.rotation = time * LIGHT.turn;
		rays.tint = tint;
		rays.alpha = 0.85 * glow;

		const mouth = { x: middle.x, y: middle.y + CHEST.mouth * cell };
		if (chest) {
			owed.gold += byPower(GOLD.stream) * seconds;
			for (; owed.gold >= 1; owed.gold--) throwGold(0.7);
			const { from, most } = GOLD.rain;
			owed.rain += Math.max(0, (props.power - from) / (1 - from)) * most * seconds;
			for (; owed.rain >= 1; owed.rain--) rainOne(width, mouth);
		}

		pieces = pieces.filter((piece) => {
			const { sprite, kind } = piece;
			piece.age += seconds;
			const slows = Math.exp(-GOLD.drag * seconds);
			piece.vx *= slows;
			piece.vy = piece.sink + (piece.vy - piece.sink) * slows;
			piece.x += piece.vx * seconds;
			piece.y += piece.vy * seconds;
			const y = mouth.y + piece.y * cell;
			if (piece.age >= piece.lives || y > height + cell * 0.3) {
				sprite.destroy();
				return false;
			}
			if (kind === 'coin') {
				const at = piece.age * piece.flip;
				sprite.texture = COINS[FLIP[Math.floor(at) % FLIP.length]];
			}
			sprite.position.set(mouth.x + piece.x * cell, y);
			// (out of the chest it grows to its size)
			const size = piece.size * cell * Math.min(1, 0.45 + piece.age * 4);
			sprite.scale.set(size / sprite.texture.height);
			sprite.rotation += piece.turn * seconds;
			sprite.alpha = Math.min(1, (piece.lives - piece.age) * 3);
			return true;
		});

		rings = rings.filter((ring) => {
			ring.age += seconds / RING.lasts;
			if (ring.age >= 1) {
				ring.sprite.destroy();
				return false;
			}
			const out = 1 - (1 - ring.age) ** 3;
			ring.sprite.position.copyFrom(mouth);
			ring.sprite.setSize((RING.from + (RING.to - RING.from) * out) * cell);
			ring.sprite.alpha = 1 - ring.age;
			return true;
		});

		bubbles.forEach((bubble, index) => {
			const { holder, push, size, phase } = bubble;
			const shown =
				index < FISH.length
					? index < (props.fish ?? 0)
					: index - FISH.length < BUBBLES.count * (0.4 + 0.6 * props.power);
			holder.visible = shown;
			if (!shown && index < FISH.length) return;
			const slows = Math.exp(-2.2 * seconds);
			bubble.x += push.x * seconds;
			bubble.y += (push.y - bubble.rise) * seconds;
			push.x *= slows;
			push.y *= slows;
			if (bubble.y < -0.15) {
				fillBubble(bubble, index);
				bubble.y = 1.15;
			}
			holder.position.set(
				(bubble.x + BUBBLES.sway * Math.sin(time * 1.1 + phase)) * width,
				bubble.y * height,
			);
			// (it wobbles a little, as soft as it is)
			const wobble = 0.035 * Math.sin(time * 3.1 + phase);
			holder.scale.set(size * short * (1 + wobble), size * short * (1 - wobble));
			holder.rotation = 0.12 * Math.sin(time * 0.9 + phase);
		});
	};

	$effect(() => {
		if (props.bursts) untrack(burst);
	});

	const ticker = context.stateApp.pixiApplication?.ticker;
	ticker?.add(tick);
	onDestroy(() => {
		ticker?.remove(tick);
		back.destroy({ children: true });
		goldLayer.destroy({ children: true });
	});
</script>

{#if chest}
	<Container zIndex={LAYER.chest}>
		<MainContainer>
			<Container
				x={props.centre.x}
				y={props.centre.y + CHEST.y * SYMBOL_SIZE * props.scale}
				scale={props.scale * chestScale.current}
			>
				{#key chest}
					<SpineProvider key={chest} height={CHEST.size * SYMBOL_SIZE}>
						<TreasureChest bursts={props.bursts} />
					</SpineProvider>
				{/key}
			</Container>
		</MainContainer>
	</Container>
{/if}
{@render props.children()}
