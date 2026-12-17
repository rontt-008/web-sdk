<script lang="ts">
	import { untrack } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { cubicIn, cubicInOut, cubicOut } from 'svelte/easing';

	import { Container, Rectangle, SpineProvider, SpineTrack, Sprite } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import {
		SYMBOL_ART,
		SYMBOL_LOOK,
		SYMBOL_SIZE,
		SYMBOL_TILE_SIZE,
		SYMBOL_WIN_PULSE,
		SYMBOL_VANISH,
		ICE_BLOCK,
	} from '../game/constants';
	import type { SymbolState, RawSymbol } from '../game/types';
	import LetterGlow from './LetterGlow.svelte';
	import SymbolSheet from './SymbolSheet.svelte';
	import IceText from './IceText.svelte';

	// A symbol: the user's art where there is some (SYMBOL_ART: the letters, premiums and scatter), else
	// a placeholder, a flat tile in the symbol's colour with its name on it. Every state looks the same,
	// except:
	// - a win ('win', the scatters starting free spins) plays the scatter's win frames (SymbolSheet), or
	//   pulses any other symbol a couple of times, then oncomplete;
	// - a win that goes ('explosion', pays anywhere: the tumble fills its cell) plays a letter's or
	//   premium's hit (ending gone, its last frame empty), or pulses any other symbol and shrinks it away
	//   (SYMBOL_VANISH), then oncomplete; it stays gone while it's in that state;
	// - an ice block falling on it ('vanish', IceBlocks) shrinks it away as the block falls, then
	//   oncomplete; it stays gone while it's in that state (till the next spin);
	// - a letter, premium, the scatter or M landing plays its land (ending on its still), then oncomplete.
	// A letter (or the scatter) at rest given an idleId (letterIdle: all of one symbol at a time) plays
	// its idle, a light through its ice, from idleStartedAt (so all of them glow together), and calls
	// onidleend(idleId) when it's over or it leaves its rest.
	// A premium at rest loops its idle (SYMBOL_ART idleLoop) all the time, from the still (where its land
	// ends) at the game's normal speed, turbo or not.

	type Props = {
		x?: number;
		y?: number;
		state: SymbolState;
		rawSymbol: RawSymbol;
		oncomplete?: () => void;
		loop?: boolean;
		idleId?: number;
		idleStartedAt?: number;
		onidleend?: (id: number) => void;
	};

	const props: Props = $props();
	const look = $derived(SYMBOL_LOOK[props.rawSymbol.name]);
	const art = $derived(SYMBOL_ART[props.rawSymbol.name]);
	// a letter or premium landing plays its skeleton's `land` (the scatter its land's frames), at the
	// game's speed
	const dropping = $derived(props.state === 'land' && !!(art?.land || art?.landSheet));
	// the scatter winning plays its win's frames
	const winSheet = $derived(props.state === 'win' ? art?.winSheet : undefined);
	// a letter or premium winning and going plays its skeleton's `hit`
	const hitting = $derived(props.state === 'explosion' && !!art?.hit);
	// a premium at rest: its idle loops
	const idleLoop = $derived(
		props.state === 'static' || props.state === 'postWinStatic' ? art?.idleLoop : undefined,
	);
	// a letter at rest picked for its idle
	const idle = $derived(
		art?.idle && props.idleId && (props.state === 'static' || props.state === 'postWinStatic')
			? { ...art, idle: art.idle }
			: undefined,
	);
	const scale = new Tween(1);
	const alpha = new Tween(1);
	// shrunk away (a winner with no hit, or under an ice block), till it leaves the 'explosion' or
	// 'vanish' state
	let gone = $state(false);
	// the current state's oncomplete, called once (the hit's end calls it, as does leaving the state)
	let finishState = () => {};

	const pulse = async (isCancelled: () => boolean, loop = props.loop) => {
		const { times, grow, up, down } = SYMBOL_WIN_PULSE;
		do {
			for (let i = 0; i < times && !isCancelled(); i++) {
				const speed = stateBetDerived.timeScale();
				await scale.set(grow, { duration: up / speed, easing: cubicOut });
				await scale.set(1, { duration: down / speed, easing: cubicInOut });
			}
		} while (loop && !isCancelled());
	};

	const vanish = async (isCancelled: () => boolean, ms = SYMBOL_VANISH.ms, withPulse = true) => {
		if (withPulse) await pulse(isCancelled, false);
		if (isCancelled()) return;
		const duration = ms / stateBetDerived.timeScale();
		await Promise.all([
			scale.set(0, { duration, easing: cubicIn }),
			alpha.set(0, { duration, easing: cubicIn }),
		]);
		gone = true;
	};

	// runs again only when the state changes
	$effect(() => {
		const state = props.state;

		return untrack(() => {
			let cancelled = false;
			let finished = false;
			const finish = () => {
				if (finished) return;
				finished = true;
				props.oncomplete?.();
			};
			finishState = finish;

			if (state === 'win') {
				// (frames finish when they end: SymbolSheet's oncomplete)
				if (!winSheet) pulse(() => cancelled).then(finish);
			} else if (state === 'explosion' && !hitting) {
				vanish(() => cancelled).then(finish);
			} else if (state === 'vanish') {
				vanish(() => cancelled, ICE_BLOCK.drop.vanish, false).then(finish);
			} else {
				scale.set(1, { duration: 0 });
				alpha.set(1, { duration: 0 });
				gone = false;
				// (a land or hit finishes when it ends: its SpineTrack's complete)
				if (!dropping && !hitting) finish();
			}

			// taken off the board (or changed state) before the win ends: the win is done anyway
			return () => {
				cancelled = true;
				if (state === 'win' || state === 'explosion' || state === 'vanish') finish();
			};
		});
	});
</script>

<Container x={props.x} y={props.y} scale={scale.current} alpha={alpha.current}>
	{#if gone && (props.state === 'explosion' || props.state === 'vanish')}
		<!-- won (or under an ice block) and gone: its cell is empty till the tumble (or spin) fills it -->
	{:else if art && hitting && art.hit}
		<SpineProvider key={art.hit} height={SYMBOL_SIZE * art.size}>
			<SpineTrack
				trackIndex={0}
				animationName="hit"
				timeScale={stateBetDerived.timeScale()}
				listener={{ complete: () => finishState() }}
			/>
		</SpineProvider>
	{:else if art && winSheet}
		<SymbolSheet
			sheet={winSheet}
			size={SYMBOL_SIZE * art.size}
			oncomplete={() => finishState()}
		/>
	{:else if art && dropping && art.landSheet}
		<SymbolSheet
			sheet={art.landSheet}
			size={SYMBOL_SIZE * art.size}
			oncomplete={() => props.oncomplete?.()}
		/>
	{:else if art && dropping && art.land}
		<!-- the skeleton's root is the still's middle and its bounds the still's square -->
		<SpineProvider key={art.land} height={SYMBOL_SIZE * art.size}>
			<SpineTrack
				trackIndex={0}
				animationName="land"
				timeScale={stateBetDerived.timeScale()}
				listener={{ complete: () => props.oncomplete?.() }}
			/>
		</SpineProvider>
	{:else if art && idleLoop}
		<!-- its own skeleton, on the same picture, root and square as the still and the land's -->
		<SpineProvider key={idleLoop} height={SYMBOL_SIZE * art.size}>
			<SpineTrack trackIndex={0} animationName="idle" loop />
		</SpineProvider>
	{:else if idle && props.idleId}
		{#key props.idleId}
			<LetterGlow
				art={idle}
				size={SYMBOL_SIZE * idle.size}
				id={props.idleId}
				startedAt={props.idleStartedAt ?? performance.now()}
				onend={(id) => props.onidleend?.(id)}
			/>
		{/key}
	{:else if art}
		<Sprite
			key={art.key}
			anchor={0.5}
			width={SYMBOL_SIZE * art.size}
			height={SYMBOL_SIZE * art.size}
		/>
	{:else}
		<Rectangle
			anchor={0.5}
			width={SYMBOL_TILE_SIZE}
			height={SYMBOL_TILE_SIZE}
			borderRadius={SYMBOL_TILE_SIZE * 0.14}
			backgroundColor={look.color}
			borderColor={0x000000}
			borderWidth={3}
			borderAlpha={0.3}
		/>
		<IceText
			y={props.rawSymbol.multiplier ? -SYMBOL_TILE_SIZE * 0.1 : 0}
			maxWidth={SYMBOL_TILE_SIZE * 0.84}
			text={look.label}
			size={SYMBOL_TILE_SIZE * 0.28}
		/>
	{/if}
	{#if props.rawSymbol.multiplier}
		<IceText
			y={SYMBOL_TILE_SIZE * 0.24}
			text={`${props.rawSymbol.multiplier}X`}
			size={SYMBOL_TILE_SIZE * 0.22}
		/>
	{/if}
</Container>
