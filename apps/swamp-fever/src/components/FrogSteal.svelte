<script lang="ts" module>
	import type { Position } from '../game/types';

	// (the symbol's cell, its row counted from the padding row)
	export type EmitterEventFrogSteal =
		// (as the spin it comes after starts)
		{ type: 'frogStealReady' } | { type: 'frogSteal'; position: Position };

	type Point = { x: number; y: number };
	const mix = (from: number, to: number, share: number) => from + (to - from) * share;
	const share = (from: number, to: number, t: number) =>
		Math.min(1, Math.max(0, (t - from) / (to - from)));
</script>

<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { tick as mounted } from 'svelte';
	import { cubicIn, cubicOut, sineIn, sineOut } from 'svelte/easing';

	import { Container, SpineProvider } from 'pixi-svelte';
	import { waitForResolve } from 'utils-shared/wait';

	import { getContext } from '../game/context';
	import {
		FROG_STEAL,
		FROG_WIN,
		LAND_IMPACT_MS,
		SCATTER_LAND_SOUND_MAP,
		SYMBOL_SIZE,
	} from '../game/constants';
	import { frogSteal, onPad } from '../game/frogSteal.svelte';
	import { cellMiddle } from '../game/frogWild.svelte';
	import { spinPace } from '../game/hurry.svelte';
	import { isBoardRow, landStarts } from '../game/stateGame.svelte';
	import type { RawSymbol } from '../game/types';
	import ContainerHandle, { type Holder } from './ContainerHandle.svelte';
	import FrogTongue, { type DrawTongue } from './FrogTongue.svelte';
	import SpineHandle, { type Spine } from './SpineHandle.svelte';
	import Symbol from './Symbol.svelte';

	// The frog by the board takes a symbol off it with his tongue, and behind it is one more FS symbol: the free spins start (the
	// user, 2026-12-23: "add this suck animation for the mascot adn trigger itafter the spin sometimes when u get 2 fs symbols, it
	// hits a random symbol with the tongue u will add and behind it is a fs symbol which results a bonus"), or better ones than
	// the FS on the board would have ("a bonus or a bonus upgrade"). The round says when (frogSteal).
	// - He is the user's frog_tongue.blend (Frog's skeleton: `tongue`), taking over from the one on the lily pad where that
	//   one is in his idle, sighing or asleep, and handing back to it as the idle starts; his tongue is the frog WILD's, the user's picture. On
	//   screens without the lily pad he comes in from the side for it (frogPeekLayout), and is gone after his bite.
	// - The free spins he has won start while he chews: he goes over to his laugh then (`win`, as FrogSpine), not to gulping.
	// - He, his tongue and the symbol on it, each over the one before it, are placed together each frame, in screen px, by one
	//   clock, which goes at the spin's speed (turbo, hurried).
	const context = getContext();
	const app = context.stateApp.pixiApplication;
	const { boardToScreen, frogLayout, frogPeekLayout } = context.stateGameDerived;
	const { at: AT, slap, loose, peek: PEEK } = FROG_STEAL;

	let frog: Spine | undefined;
	let drawTongue: DrawTongue | undefined;
	let onTongue: Holder | undefined;
	// the symbol he takes (it is still in its cell till his tongue has it)
	let taken = $state.raw<RawSymbol>();
	// the one on the pad's skeleton, or, where he isn't there, the one with just this move (assets.ts)
	let key = $state<'frog' | 'frogPeek'>('frog');

	// how far into it he is (s), the cell he is after, whether he comes in from the side for it, what happens on the way, in
	// order, and what does at its end
	let steal:
		| {
				t: number;
				cell: Position;
				peeks: boolean;
				cues: { at: number; run: () => void }[];
				done: () => void;
		  }
		| undefined;

	type ScatterCount = keyof typeof SCATTER_LAND_SOUND_MAP;
	const sound = (
		name: `sfx_frog_${'grab' | 'bite' | 'gulp'}` | (typeof SCATTER_LAND_SOUND_MAP)[ScatterCount],
	) => context.eventEmitter.broadcast({ type: 'soundOnce', name, forcePlay: true });
	const countScatters = () =>
		context.stateGameDerived
			.boardRaw()
			.flatMap((reel) => reel.filter(({ name }, row) => name === 'S' && isBoardRow(row))).length;

	const place = () => {
		if (!steal || !frog || !drawTongue || !onTongue) return;
		const { t, cell, peeks } = steal;

		// (each frame, as the rest: the phone may be turned in the middle of it)
		const peek = peeks ? frogPeekLayout(cell) : undefined;
		const at = peek ?? frogLayout();
		const off = peek
			? 1 - cubicOut(share(0, PEEK.in, t)) + cubicIn(share(PEEK.out, PEEK.out + PEEK.outFor, t))
			: 0;
		frog.position.set(at.x + (peek?.away ?? 0) * off, at.y);
		frog.scale.set(peek?.mirrored ? -at.scale : at.scale, at.scale);

		const out = t >= AT.out && t < AT.in;
		drawTongue();
		if (!out) return;
		const root = frog.skeleton.findBone('tongue')!;
		frog.updateLocalTransform();
		const mouth: Point = frog.localTransform.apply({ x: root.worldX, y: root.worldY });
		const target = boardToScreen(cellMiddle(cell));
		const long = Math.hypot(mouth.x - target.x, mouth.y - target.y) || 1;
		const reel = sineIn(share(AT.pull, AT.in, t));
		// (how far from its cell the symbol is: coming loose as he pulls, then in his mouth in no time)
		const pull = share(AT.hit, AT.pull, t);
		const cellPx = SYMBOL_SIZE * target.scale;
		const tremble = Math.sin(pull * loose.times * Math.PI) * loose.trembles * (1 - reel);
		const gone = mix((loose.by * pull * pull + tremble) * cellPx, long, reel) / long;
		const symbol = {
			x: mix(target.x, mouth.x, gone),
			y: mix(target.y, mouth.y, gone),
		};
		const reach = sineOut(share(AT.out, AT.hit, t));
		if (reel < 0.93) {
			drawTongue({
				mouth,
				tip: { x: mix(mouth.x, symbol.x, reach), y: mix(mouth.y, symbol.y, reach) },
				// (thinner as it starts out and as it gets back in: his mouth isn't wide open then)
				scale: at.scale * root.getWorldScaleX() * mix(0.7, 1, reach * (1 - reel)),
			});
		}
		const given = Math.sin(Math.PI * share(AT.hit, AT.hit + slap.lasts, t)) * slap.gives;
		onTongue.position.set(symbol.x, symbol.y);
		onTongue.scale.set(target.scale * (1 - given) * mix(1, FROG_STEAL.swallowed, reel * reel));
	};

	const tick = ({ deltaMS }: PIXI.Ticker) => {
		if (!steal || !frog) return;
		const { cues } = steal;
		const seconds = (deltaMS / 1000) * spinPace();
		const t = (steal.t += seconds);
		frog.update(seconds);
		while (cues.length && t >= cues[0].at) cues.shift()!.run();
		place();
	};

	$effect(() => {
		const ticker = app?.ticker;
		if (!ticker) return;
		ticker.add(tick);
		return () => ticker.remove(tick);
	});

	context.eventEmitter.subscribeOnMount({
		// (once the symbol is in his mouth; what is left of the tongue shot's cues is his gulp and its end)
		frogWin: () => {
			if (!steal || steal.peeks || !frog) return;
			const { t, done } = steal;
			const laugh = () => {
				const win = frog!.state.setAnimation(0, 'win', false);
				win.mixDuration = FROG_WIN.mix;
				steal!.cues = [{ at: steal!.t + win.animationEnd, run: done }];
			};
			if (t > AT.bite) laugh();
			else
				steal.cues = [...steal.cues.filter(({ at }) => at <= AT.bite), { at: AT.bite, run: laugh }];
		},
		// (where he only comes in for it his pictures go to the graphics card while nothing moves yet, or a slow phone stops for a
		// moment as he does: Pixi takes what hasn't been drawn for a minute off it)
		frogStealReady: () => {
			const peek = context.stateApp.loadedAssets?.frogPeek as Spine['skeleton']['data'] | undefined;
			if (onPad.spine || !peek) return;
			const pages = peek.skins
				.flatMap((skin) => skin.getAttachments())
				.map(({ attachment }) => attachment as { region?: { texture: { texture: PIXI.Texture } } })
				.flatMap(({ region }) => region?.texture.texture.source ?? []);
			new Set(pages).forEach((page) => app?.renderer.texture.initSource(page));
		},
		frogSteal: async ({ position: cell }) => {
			const symbol = context.stateGame.board[cell.reel].reelState.symbols[cell.row];
			// (landing from where it hits the board: it was there all the time. The round goes on once it has)
			const fsBehind = (landed: () => void) => {
				landStarts[cell.reel][cell.row] = performance.now() - LAND_IMPACT_MS / spinPace();
				symbol.rawSymbol = { name: 'S', scatter: true };
				symbol.oncomplete = landed;
				symbol.symbolState = 'land';
				sound(SCATTER_LAND_SOUND_MAP[Math.min(5, countScatters()) as ScatterCount]);
			};
			const doing = onPad.spine?.state.getCurrent(0);
			const peeks = !doing;
			const loaded = context.stateApp.loadedAssets;
			// (the screen may have been a wide one before)
			key = peeks && loaded?.frogPeek ? 'frogPeek' : 'frog';
			// (his pictures aren't loaded: it comes without him)
			if (!loaded?.[key] || !drawTongue || !onTongue) {
				await waitForResolve(fsBehind);
				return;
			}

			taken = { ...symbol.rawSymbol };
			frogSteal.on = true;
			await mounted();
			if (doing?.animation) {
				const { animation, loop, reverse } = doing;
				const same = frog!.state.setAnimation(0, animation.name, loop);
				same.trackTime = doing.getAnimationTime();
				same.reverse = reverse;
				frog!.update(0);
			}
			const move = frog!.state.setAnimation(0, 'tongue', false);
			move.mixDuration = doing ? FROG_STEAL.mix : 0;
			// (in its first pose from the first frame it is drawn; not when it goes on from the other's: see SymbolSpine)
			if (!doing) frog!.update(0);

			await waitForResolve((resolve) => {
				const done = () => {
					// (the one on the pad goes on as this one ends: on the first frame of his idle)
					if (onPad.spine) onPad.spine.state.setAnimation(0, 'idle', true).mixDuration = 0;
					onPad.spine?.update(0);
					frogSteal.on = false;
					taken = steal = frog = undefined;
				};
				const cues = [
					{
						at: AT.hit,
						run: () => {
							sound('sfx_frog_grab');
							onTongue!.visible = true;
							symbol.rawSymbol = { ...symbol.rawSymbol, eaten: true };
						},
					},
					{ at: AT.pull, run: () => fsBehind(resolve) },
					{ at: AT.in, run: () => (onTongue!.visible = false) },
					{ at: AT.bite, run: () => sound('sfx_frog_bite') },
					...(peeks ? [] : [{ at: AT.gulp, run: () => sound('sfx_frog_gulp') }]),
					{ at: peeks ? PEEK.out + PEEK.outFor : move.animationEnd, run: done },
				];
				steal = { t: 0, cell, peeks, cues, done };
				place();
			});
		},
	});
</script>

<!-- (in Containers that are always there, or they would come up over what is drawn after them) -->
<Container>
	{#if frogSteal.on}
		<SpineProvider {key} autoUpdate={false}>
			<SpineHandle onspine={(spine) => (frog = spine)} />
		</SpineProvider>
	{/if}
</Container>
<Container>
	<ContainerHandle
		oncontainer={(container) => {
			onTongue = container;
			container.visible = false;
		}}
	/>
	{#if taken}
		<Symbol rawSymbol={taken} state="static" still />
	{/if}
</Container>
<FrogTongue ondraw={(draw) => (drawTongue = draw)} />
