<script lang="ts" module>
	import type { Position } from '../game/types';

	// squares and cells: rows counted from the padding row, a square by its top left cell (game/frogWild)
	export type EmitterEventFrogWild =
		| { type: 'frogWildLand'; position: Position; multiplier: number }
		| { type: 'frogWildCatch'; fly: Position; position: Position }
		| { type: 'frogWildGrow'; position: Position; size: number }
		// a win with these cells is next: he is ready for it, if he is on one of them; then his win
		| { type: 'frogWildSettle'; positions: Position[] }
		| { type: 'frogWildWin' }
		| { type: 'frogWildMultiplier'; multiplier: number }
		// there at once (a round resumed), and gone at once
		| { type: 'frogWildShow'; position: Position; multiplier: number; size?: number }
		| { type: 'frogWildHide' }
		// he is about to come, and he goes with the set on the board as it falls out
		| { type: 'frogWildReady' }
		| { type: 'frogWildLeave' };

	// What he does, in the order it is played: `fall` (the game's own: he comes down holding land's first pose) and land;
	// shoot, pulled_start, pulled_loop (once round) and arrive; hit; idle after any of them
	const MOVES = [
		'fall',
		'land',
		'shoot',
		'pulled_start',
		'pulled_loop',
		'arrive',
		'hit',
		'idle',
	] as const;
	type Move = (typeof MOVES)[number];
	const NEXT: Record<Move, Move> = {
		fall: 'land',
		land: 'idle',
		shoot: 'pulled_start',
		pulled_start: 'pulled_loop',
		pulled_loop: 'arrive',
		arrive: 'idle',
		hit: 'idle',
		idle: 'idle',
	};

	type Point = { x: number; y: number };
	const mix = (from: number, to: number, share: number) => from + (to - from) * share;
	const between = (from: Point, to: Point, share: number): Point => ({
		x: mix(from.x, to.x, share),
		y: mix(from.y, to.y, share),
	});
	const ease = (at: number) => {
		const share = Math.min(1, Math.max(0, at));
		return share * share * (3 - 2 * share);
	};
</script>

<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { Tween } from 'svelte/motion';
	import { backOut, cubicInOut, cubicOut } from 'svelte/easing';

	import { Container, SpineProvider, SpineSlot } from 'pixi-svelte';
	import { waitForResolve } from 'utils-shared/wait';

	import { getContext } from '../game/context';
	import {
		BOARD_SIZES,
		FLIES,
		FLY_GROWN,
		FROG_WILD,
		SYMBOL_PICTURE,
		SYMBOL_SPINES,
	} from '../game/constants';
	import { cellMiddle, frogWild, isInSquare, squareMiddle } from '../game/frogWild.svelte';
	import { FROG_WILD_RIG } from '../game/frogWildRig';
	import { spinPace } from '../game/hurry.svelte';
	import type { SymbolName } from '../game/types';
	import BoardContainer from './BoardContainer.svelte';
	import ContainerHandle, { type Holder } from './ContainerHandle.svelte';
	import FrogWildTongue, { type DrawWildTongue } from './FrogWildTongue.svelte';
	import FrogWildWater from './FrogWildWater.svelte';
	import SpineHandle, { type Spine } from './SpineHandle.svelte';
	import SwampText, { type SwampColor } from './SwampText.svelte';

	// The frog WILD, 2 x 2 cells (the user, 2026-12-22: "a 2x2 wild with a frog in it ... when it drops the frog wild opens his
	// mouth and hits the fly with his tongue and get pulled to that square"; 2026-12-23: "theres every single animation you need
	// for the frog wild except the win animation"): his skeleton (art-source/frog-wild-spine.py), over the symbols, the winning
	// ones too, and the frame's wood. The symbols he sits on aren't drawn (frogWild.covers). He stays all the free spins; in the
	// base game he drops in now and then for one spin ("the frog can drop basegame randomly with a random multi"), as on every
	// FEATURE SPIN.
	// - land: he falls onto the board from over the screen, as fast as the symbols do.
	// - catch: he shoots his tongue at a fly, is pulled off the board after it and comes down where it was, as the user's
	//   frog_wild_all_together.gif has it: the frames below are its script's (blender stuff/frog/folders/frog_wild_pulled/
	//   scripts/together.py), counted from 1. The tongue is the user's own picture (FrogWildTongue).
	// - grow: a golden fly makes him 3 x 3 (the user, 2026-12-23: "add this golden fly to the game that is rare and when hits it
	//   makes the 2x2 a 3x3"), as he has swallowed it, and he stays so.
	// - win: he jumps up laughing (the user, 2026-12-23: "frog_wild_hit ... trigger when the wild connects"), once for every line
	//   he is in, with its symbols: his crouch, jump and thump are on the same beat as theirs.
	// - leave: in the base game he falls out of the board with the set he sits on, as the next spin starts.
	// They play at the spin's speed (turbo: twice as fast; hurried: hurry.svelte.ts), his idle always at its own. He, his
	// tongue, what is written on him and the fly on his tongue, each over the one before it, are placed together each frame, by
	// one clock, so they never come apart.
	const context = getContext();
	const app = context.stateApp.pixiApplication;
	const { impact: IMPACT, arriveFrom: ARRIVE_FROM, foot: FOOT, size: SIZE } = FROG_WILD_RIG;
	type Fly = keyof typeof FLY_GROWN;
	// (cells: his picture's, till he grows)
	const STARTS = 2;

	let frog: Spine | undefined;
	// (on his tongue: a fly and a golden one)
	let flies: Partial<Record<Fly, Spine>> = {};
	let drawTongue: DrawWildTongue | undefined;
	let lettering: Holder | undefined;

	// what he does, and how far into it (s)
	let move: Move | undefined;
	let t = 0;
	// the middles of the square he leaves and of the one he goes to
	let from: Point = { x: 0, y: 0 };
	let to: Point = { x: 0, y: 0 };
	// his fall: from how high over his square, and how long (s)
	let fall = { height: 0, lasts: 1 };
	// how many cells wide he is, and how far into growing to that (s), from where, how big he was, and what happens on the way
	let size = STARTS;
	let growth:
		| { t: number; from: Point; size: number; cues: { at: number; run: () => void }[] }
		| undefined;
	// the fly he is after: its cell's middle, which it is, and whether his tongue has it
	let prey: (Point & { fly: Fly; caught: boolean }) | undefined;
	// the picture of his mouth he starts a win with, if he is laughing already
	let laughing: string | undefined;
	// he is leaving: he falls with the symbol of this cell, his top left one, `fallen` by now
	let leaving: { cell: Position; fallen: number } | undefined;

	// What happens on the way, in order: each once he is `at` seconds into `move`, or past it. The last one tells who waits
	// for him (`done`; he may go before he gets there: hide)
	type Cue = { move: Move; at: number; run: () => void };
	let cues: Cue[] = [];
	let done = () => {};
	const runCues = () => {
		const reached = (cue: Cue) => {
			const ahead = MOVES.indexOf(move!) - MOVES.indexOf(cue.move);
			return ahead > 0 || (ahead === 0 && t >= cue.at);
		};
		while (cues.length && reached(cues[0])) cues.shift()!.run();
	};
	const waitFor = (move: Move, at: number) =>
		waitForResolve((resolve) => {
			done = resolve;
			cues.push({ move, at, run: resolve });
		});

	const lasts = (which: Move) => {
		if (which === 'idle') return Infinity;
		if (which === 'fall') return fall.lasts - IMPACT;
		return frog!.skeleton.data.findAnimation(which)!.duration;
	};

	// the start of a move, right after the last one (each begins where the one before it ends)
	const start = (next: Move) => {
		move = next;
		frog!.skeleton.setToSetupPose();
		const entry = frog!.state.setAnimation(0, next === 'fall' ? 'land' : next, next === 'idle');
		entry.mixDuration = 0;
		entry.trackTime = t;
		if (next === 'fall') entry.timeScale = 0;
		frog!.update(0);
	};

	// How open his mouth is: its pictures are named by that. And where an animation first has it as open as it is now: when (s),
	// and that picture
	const howOpen = (name?: string | null) => Number(name?.match(/\d+$/)?.[0] ?? 0);
	const openNow = () => howOpen(frog!.skeleton.findSlot('mouth')?.getAttachment()?.name);
	const whereAsOpen = (animation: 'shoot' | 'hit') => {
		const mouths = frog!.skeleton.data
			.findAnimation(animation)!
			.timelines.find(
				(timeline) =>
					'attachmentNames' in timeline &&
					frog!.skeleton.slots[(timeline as unknown as { slotIndex: number }).slotIndex].data
						.name === 'mouth',
			) as unknown as { frames: ArrayLike<number>; attachmentNames: string[] };
		const now = openNow();
		const key = Math.max(
			0,
			mouths.attachmentNames.findIndex((name) => howOpen(name) >= now),
		);
		return { at: mouths.frames[key], picture: mouths.attachmentNames[key] };
	};

	// The shot, from anywhere in his idle: a short mix, and if he is laughing it starts where his mouth is as open as it is
	// already
	const startShot = () => {
		move = 'shoot';
		t = whereAsOpen('shoot').at;
		const entry = frog!.state.setAnimation(0, 'shoot', false);
		entry.mixDuration = FROG_WILD.shotMix;
		entry.trackTime = t;
	};

	// A win, from anywhere in his idle, the last win's end or his gulp: a short mix, and if he is laughing his mouth stays as open
	// as it is till the win has it that open
	const startHit = () => {
		laughing = openNow() ? whereAsOpen('hit').picture : undefined;
		move = 'hit';
		t = 0;
		frog!.state.setAnimation(0, 'hit', false).mixDuration = FROG_WILD.won.mix;
	};
	const keepLaughing = () => {
		if (!laughing) return;
		if (move === 'hit' && openNow() < howOpen(laughing))
			frog!.skeleton.setAttachment('mouth', laughing);
		else laughing = undefined;
	};

	const step = (seconds: number) => {
		t += seconds;
		const before = move;
		while (t >= lasts(move!)) {
			t -= lasts(move!);
			const next = NEXT[move!];
			if (next === 'arrive') t += ARRIVE_FROM;
			start(next);
		}
		if (move === before) frog!.update(seconds);
		keepLaughing();
	};

	// how far his tongue is out, how far it has the fly reeled in, and how far he is on his way to its square (all 0 to 1)
	const catching = () => {
		if (move === 'shoot') {
			const frame = 1 + 30 * t;
			const out = [0, 0.38, 0.8, 1];
			const key = Math.min(2.999, Math.max(0, frame - 26));
			return { out: mix(out[Math.floor(key)], out[Math.floor(key) + 1], key % 1), reel: 0, way: 0 };
		}
		if (move === 'pulled_start' || move === 'pulled_loop') {
			const frame = 1 + 30 * (move === 'pulled_loop' ? t + lasts('pulled_start') : t);
			return { out: 1, reel: ease((frame - 15) / 12), way: ease((frame - 3) / 21) };
		}
		const frame = 1 + 60 * t;
		return {
			out: move === 'arrive' && frame <= 9 ? 1 : 0,
			reel: ease((frame / 2 + 9) / 12),
			way: 1,
		};
	};

	const place = () => {
		const { out, reel, way } = catching();
		const at = between(from, to, way);
		if (move === 'fall' || move === 'land') {
			const fallen = Math.min(1, (move === 'fall' ? t : lasts('fall') + t) / fall.lasts);
			at.y -= fall.height * (1 - fallen * fallen);
		}
		let cells = size;
		if (growth) {
			const { dip, dipFor, swellFor } = FROG_WILD.grow;
			const crouch = 1 - dip * Math.sin((Math.PI / 2) * Math.min(1, growth.t / dipFor));
			const swollen = backOut(Math.min(1, Math.max(0, growth.t - dipFor) / swellFor));
			cells = mix(growth.size * crouch, size, swollen);
			Object.assign(at, between(growth.from, to, swollen));
		}
		at.y += leaving?.fallen ?? 0;
		const scale = (FROG_WILD.picture * cells) / STARTS;
		frog!.position.set(at.x, at.y);
		frog!.scale.set(scale);
		// (it squashes and leans with all of him, over the point he stands on)
		const stand = frog!.skeleton.findBone('symbol')!;
		lettering!.position.set(at.x + stand.worldX * scale, at.y + stand.worldY * scale);
		lettering!.scale.set(scale * stand.getWorldScaleX(), scale * stand.getWorldScaleY());
		lettering!.rotation = (stand.getWorldRotationX() * Math.PI) / 180;

		drawTongue!();
		if (prey && move === 'idle') prey = undefined;
		for (const [name, spine] of Object.entries(flies))
			spine.visible = !!prey?.caught && prey.fly === name && out > 0;
		if (!prey || !out) return;
		const root = frog!.skeleton.findBone('tongue')!;
		const mouth = { x: at.x + root.worldX * scale, y: at.y + root.worldY * scale };
		const caught = between(prey, mouth, reel);
		// (its end is in his mouth with the last of the fly)
		if (reel < 0.93) {
			const tip = between(mouth, caught, out);
			// (the bone's own y goes up)
			drawTongue!({
				mouth,
				tip,
				right: { x: root.a * scale, y: root.c * scale },
				down: { x: -root.b * scale, y: -root.d * scale },
			});
		}
		const fly = flies[prey.fly]!;
		fly.position.set(caught.x, caught.y);
		// (as big as on the board, and small enough for his mouth as it gets there)
		fly.scale.set(SYMBOL_PICTURE * FLY_GROWN[prey.fly] * mix(1, FROG_WILD.swallowed, reel * reel));
	};

	const tick = ({ deltaMS }: PIXI.Ticker) => {
		if (!move || !frog || !drawTongue || !lettering) return;
		const seconds = deltaMS / 1000;
		const paced = seconds * spinPace();
		step(move === 'idle' ? seconds : paced);
		runCues();
		if (growth) {
			growth.t += paced;
			while (growth.cues.length && growth.t >= growth.cues[0].at) growth.cues.shift()!.run();
			if (!growth.cues.length) growth = undefined;
		}
		if (prey?.caught) flies[prey.fly]!.update(seconds);
		if (leaving) {
			const { motion, symbols } = context.stateGame.board[leaving.cell.reel].reelState;
			// (that set is out)
			if (motion === 'hanging' || motion === 'fallingIn') {
				hide();
				return;
			}
			leaving.fallen = symbols[leaving.cell.row].symbolY.current - cellMiddle(leaving.cell).y;
		}
		place();
	};

	$effect(() => {
		const ticker = app?.ticker;
		if (!ticker) return;
		ticker.add(tick);
		return () => ticker.remove(tick);
	});

	const sound = (
		name:
			| 'sfx_wild_spawn'
			| 'sfx_reel_stop_1'
			| 'sfx_multiplier_up'
			| `sfx_frog_${'grab' | 'bite' | 'gulp'}`,
	) => context.eventEmitter.broadcast({ type: 'soundOnce', name, forcePlay: true });

	// these cells are empty till the next set
	const empty = (isEmpty: (cell: Position, name: SymbolName) => boolean) =>
		context.stateGame.board.forEach((reel, reelIndex) =>
			reel.reelState.symbols.forEach((symbol, row) => {
				if (!isEmpty({ reel: reelIndex, row }, symbol.rawSymbol.name)) return;
				symbol.rawSymbol = { ...symbol.rawSymbol, eaten: true };
			}),
		);
	// a fly eaten, or squashed
	const eat = (isEaten: (cell: Position) => boolean) =>
		empty((cell, name) => FLIES.has(name) && isEaten(cell));

	const hitsBoard = () => {
		sound('sfx_reel_stop_1');
		frogWild.covers = frogWild.square;
		eat((cell) => isInSquare(frogWild.square, cell));
	};

	// (the screen's top edge, in board units from the cells')
	const screenTop = () => {
		const main = context.stateLayoutDerived.mainLayout();
		const canvas = context.stateLayoutDerived.canvasSizes();
		const board = context.stateGameDerived.boardLayout();
		const top = main.height / 2 - canvas.height / 2 / main.scale;
		return (top - board.y) / board.scale + BOARD_SIZES.height / 2;
	};

	const show = (shown: boolean) => {
		frog!.visible = lettering!.visible = shown;
	};

	const hide = () => {
		if (!frog || !move) return;
		move = undefined;
		prey = undefined;
		growth = undefined;
		leaving = undefined;
		show(false);
		for (const spine of Object.values(flies)) spine.visible = false;
		drawTongue!();
		frogWild.square = undefined;
		frogWild.covers = undefined;
		// (whoever waits for him goes on)
		cues = [];
		done();
	};

	const pop = new Tween(1);

	// His multiplier's colour by how big it is (the user, 2026-12-23: "change the multis font color depending on how big it
	// is"), up to each value: the font's own gold at x2, then another with every doubling, from any of those he starts at (x2,
	// x5, x25), up to white
	const MULTIPLIER_COLORS: [number, SwampColor | undefined][] = [
		[2, undefined],
		[5, 'green'],
		[10, 'blue'],
		[25, 'purple'],
		[50, 'pink'],
		[100, 'red'],
		[Infinity, 'white'],
	];
	const multiplierColor = $derived(
		MULTIPLIER_COLORS.find(([upTo]) => frogWild.multiplier <= upTo)?.[1],
	);

	context.eventEmitter.subscribeOnMount({
		// (his pictures go to the graphics card while nothing moves yet: a phone would stutter as he falls)
		frogWildReady: () => {
			const region = frog?.skeleton.data.defaultSkin?.getAttachment(
				frog.skeleton.findSlot('frame')!.data.index,
				'frame',
			) as { region?: { texture: { texture: PIXI.Texture } } } | null | undefined;
			if (region?.region) app?.renderer.texture.initSource(region.region.texture.texture.source);
		},
		frogWildLand: async ({ position, multiplier }) => {
			if (!frog || !lettering) return;
			size = STARTS;
			growth = undefined;
			leaving = undefined;
			frogWild.square = { ...position, size };
			frogWild.covers = undefined;
			frogWild.multiplier = multiplier;
			from = to = squareMiddle(frogWild.square);
			const height = to.y - screenTop() + SIZE * 0.6;
			fall = { height, lasts: Math.max(2 * IMPACT, height / FROG_WILD.fallSpeed) };
			prey = undefined;
			t = 0;
			start('fall');
			place();
			show(true);
			sound('sfx_wild_spawn');
			cues = [{ move: 'land', at: IMPACT, run: hitsBoard }];
			await waitFor('land', FROG_WILD.landed.goOn);
		},
		frogWildCatch: async ({ fly: cell, position }) => {
			if (!frog || !move) return;
			// (he finishes what he does first: his landing, the last fly, a win)
			const { landed, caught, won } = FROG_WILD;
			if (move === 'fall' || move === 'land') await waitFor('land', landed.ready);
			if (move === 'arrive') await waitFor('arrive', caught.ready);
			if (move === 'hit') await waitFor('hit', won.ready);
			if (!frogWild.square) return;

			from = squareMiddle(frogWild.square);
			const square = { ...position, size };
			to = squareMiddle(square);
			const { name } = context.stateGame.board[cell.reel].reelState.symbols[cell.row].rawSymbol;
			prey = { ...cellMiddle(cell), fly: name === 'G' ? 'G' : 'F', caught: false };
			startShot();
			cues = [
				{
					// (the tongue is all out)
					move: 'shoot',
					at: 28 / 30,
					run: () => {
						sound('sfx_frog_grab');
						eat(({ reel, row }) => reel === cell.reel && row === cell.row);
						if (!prey) return;
						prey.caught = true;
						const fly = flies[prey.fly]!;
						fly.state.setAnimation(0, 'idle', true);
						fly.update(0);
					},
				},
				{
					// (he comes off the board)
					move: 'pulled_start',
					at: 2 / 30,
					run: () => {
						frogWild.covers = undefined;
						frogWild.square = square;
					},
				},
				{
					// (his mouth shuts on the fly as he comes down)
					move: 'arrive',
					at: IMPACT,
					run: () => {
						hitsBoard();
						sound('sfx_frog_bite');
					},
				},
			];
			const isDown = waitFor('arrive', caught.goOn);
			cues.push({ move: 'arrive', at: caught.gulp, run: () => sound('sfx_frog_gulp') });
			await isDown;
		},
		frogWildGrow: async ({ position, size: cells }) => {
			if (!frog || !move) return;
			// (the fly is on its way down into his belly)
			const { at, dipFor, downAfter, goOn } = FROG_WILD.grow;
			if (move !== 'idle') await waitFor('arrive', at);
			if (!frogWild.square) return;
			const square = { ...position, size: cells };
			await waitForResolve((resolve) => {
				done = resolve;
				const onTheWay = [
					{ at: dipFor, run: () => sound('sfx_wild_spawn') },
					{
						// (he is down on all of his new square)
						at: dipFor + downAfter,
						run: () => {
							frogWild.square = square;
							hitsBoard();
						},
					},
					{ at: goOn, run: resolve },
				];
				growth = { t: 0, from: to, size, cues: onTheWay };
				size = cells;
				from = to = squareMiddle(square);
			});
		},
		// (the last fly goes down first: he is in the crouch for that as his win starts with one)
		frogWildSettle: async ({ positions }) => {
			if (move !== 'arrive' || !positions.some((cell) => isInSquare(frogWild.square, cell))) return;
			await waitFor('arrive', FROG_WILD.caught.win);
		},
		frogWildWin: async () => {
			if (!frog || !move) return;
			startHit();
			await waitFor('hit', FROG_WILD.won.goOn);
		},
		frogWildMultiplier: async ({ multiplier }) => {
			const pace = spinPace();
			// (his first one: it comes up from nothing)
			if (frogWild.multiplier === 1) pop.set(0, { duration: 0 });
			frogWild.multiplier = multiplier;
			sound('sfx_multiplier_up');
			await pop.set(FROG_WILD.pop.grows, { duration: 140 / pace, easing: cubicOut });
			await pop.set(1, { duration: 260 / pace, easing: cubicInOut });
		},
		frogWildShow: ({ position, multiplier, size: cells = STARTS }) => {
			if (!frog || !lettering) return;
			size = cells;
			growth = undefined;
			leaving = undefined;
			frogWild.square = { ...position, size };
			frogWild.covers = frogWild.square;
			frogWild.multiplier = multiplier;
			from = to = squareMiddle(frogWild.square);
			t = 0;
			start('idle');
			place();
			show(true);
		},
		frogWildHide: () => {
			hide();
			// (the board stays till the next spin)
			context.stateGameDerived.refillBoard();
		},
		frogWildLeave: () => {
			if (!move || leaving || !frogWild.square) return;
			leaving = { cell: frogWild.square, fallen: 0 };
			// (there is nothing under him as he falls)
			empty((cell) => isInSquare(frogWild.covers, cell));
			frogWild.covers = undefined;
		},
	});

	const { label } = FROG_WILD;
</script>

<BoardContainer>
	<SpineProvider key="frogWild" autoUpdate={false}>
		<SpineHandle
			onspine={(spine) => {
				frog = spine;
				spine.visible = false;
				// (the water goes in one of his slots, as a child of his: without this Pixi warns about it)
				spine.allowChildren = true;
			}}
		/>
		<SpineSlot slotName="water">
			<FrogWildWater />
		</SpineSlot>
	</SpineProvider>
	<FrogWildTongue ondraw={(draw) => (drawTongue = draw)} />
	<!-- WILD and, in front of it, his multiplier (the user, 2026-12-22: "the text on coming wilds") -->
	<Container>
		<ContainerHandle
			oncontainer={(container) => {
				lettering = container;
				container.visible = false;
			}}
		/>
		<Container y={-FOOT}>
			<SwampText {...label.wild} text="WILD" />
			<Container
				x={label.multiplier.x}
				y={label.multiplier.y}
				scale={pop.current}
				visible={frogWild.multiplier > 1}
			>
				<SwampText
					text={`x${frogWild.multiplier.toLocaleString('en-US')}`}
					size={label.multiplier.size}
					maxWidth={label.multiplier.maxWidth}
					color={multiplierColor}
				/>
			</Container>
		</Container>
	</Container>
	{#each ['F', 'G'] as const as name (name)}
		<SpineProvider key={SYMBOL_SPINES[name]} autoUpdate={false}>
			<SpineHandle
				onspine={(spine) => {
					flies[name] = spine;
					spine.visible = false;
				}}
			/>
		</SpineProvider>
	{/each}
</BoardContainer>
