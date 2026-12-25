<script lang="ts">
	import { untrack } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { cubicIn, cubicInOut } from 'svelte/easing';

	import { Container, Rectangle, SpineProvider, Sprite, Text } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import {
		SYMBOL_LOOK,
		SYMBOL_SIZE,
		SYMBOL_TILE,
		SYMBOL_EXPLODE,
		SYMBOL_WIN_HOLD,
		SYMBOL_PICTURE_FIT,
		PREMIUM_ART,
		PREMIUM_SIZE,
		SCATTER_ART,
		COLORS,
		textStyle,
	} from '../game/constants';
	import type { SymbolState, RawSymbol } from '../game/types';
	import { SYMBOL_PICTURES, type PictureSymbol } from '../game/symbolPictures';
	import PremiumSpine from './PremiumSpine.svelte';

	// A premium (PREMIUM_ART: the user's framed mushrooms, H1-H3; the unframed H4, H5 and the WILD, W, and since
	// 2026-12-19 the lows' stone letters, L1-L5, their own size) is its skeleton, PREMIUM_SIZE cells across,
	// always (never handed over to a still): landing it plays its land (the land's oncomplete is its end), then
	// loops its idle from frame 1 (where the land ends), and is back on frame 1 (its setup pose) while its set
	// falls out and a new one drops in (state 'spin': ReelSymbol). The hit's new WILD (state 'spawn', TumbleBoard)
	// plays its `spawn` (its end is the oncomplete; it ends on the idle's frame 1). A premium that goes (explosion, a hit's: the tumble fills its cell) plays its hit, which ends with
	// nothing showing (its end is the oncomplete). The FS symbol (S, SCATTER_ART) is its skeleton too, as big as
	// SCATTER_ART.size cells: its land as a premium's, its hit when it wins (it starts or adds free spins: its end
	// is the oncomplete, back at rest), and its setup pose (the still symbol) otherwise. A symbol with a picture
	// of the user's but no skeleton (SYMBOL_PICTURES: none since the letters got theirs) is that picture, as big as
	// SYMBOL_PICTURE_FIT; the
	// others are still placeholders: a flat rounded tile in the symbol's colour with its name on it. A win shown
	// on its own holds still for SYMBOL_WIN_HOLD ms (no bob since 2026-12-19); a winner that goes plays its hit
	// (a placeholder pulses, then shrinks away and stays gone); every other state is the still symbol, done at
	// once.

	type Props = {
		x?: number;
		y?: number;
		state: SymbolState;
		rawSymbol: RawSymbol;
		oncomplete?: () => void;
		loop?: boolean;
	};

	const props: Props = $props();
	const look = $derived(SYMBOL_LOOK[props.rawSymbol.name]);
	const label = $derived(look.label ?? props.rawSymbol.name);
	const size = SYMBOL_SIZE * SYMBOL_TILE;
	const premium = $derived(PREMIUM_ART[props.rawSymbol.name]);
	const scatter = $derived(props.rawSymbol.name === 'S');
	// (a premium's hit is its way out, a scatter's its win)
	const play = $derived(
		props.state === 'spin'
			? 'rest'
			: props.state === 'land' || props.state === 'spawn'
				? props.state
				: scatter
					? props.state === 'win'
						? 'hit'
						: 'idle'
					: props.state === 'explosion' || props.state === 'vanish'
						? 'hit'
						: 'idle',
	);
	const picture = $derived(SYMBOL_PICTURES[props.rawSymbol.name as PictureSymbol]);
	const pictureScale = $derived(
		picture
			? Math.min(
					(SYMBOL_SIZE * SYMBOL_PICTURE_FIT[picture.fit].height) / picture.height,
					(SYMBOL_SIZE * SYMBOL_PICTURE_FIT[picture.fit].width) / picture.width,
				)
			: 1,
	);
	// (a placeholder's pulses before it shrinks away)
	const PULSE = { scale: 1.12, duration: 200 };
	const scale = new Tween(1);

	$effect(() => {
		const state = props.state;
		let cancelled = false;
		let cancelHold = () => {};

		untrack(() => {
			if (state === 'explosion' || state === 'vanish') {
				// (a premium's hit ends gone: PremiumSpine)
				if (PREMIUM_ART[props.rawSymbol.name]) {
					scale.set(1, { duration: 0 });
					return;
				}
				// (vanish: its win was just shown on its own: it only shrinks away)
				const pulses = state === 'vanish' ? 0 : SYMBOL_EXPLODE.pulses;
				(async () => {
					for (let i = 0; i < pulses; i++) {
						const duration = PULSE.duration / stateBetDerived.timeScale();
						await scale.set(PULSE.scale, { duration, easing: cubicInOut });
						await scale.set(1, { duration, easing: cubicInOut });
						if (cancelled) return;
					}
					const duration = SYMBOL_EXPLODE.vanish / stateBetDerived.timeScale();
					await scale.set(0, { duration, easing: cubicIn });
					if (!cancelled) props.oncomplete?.();
				})();
				return;
			}

			const skeleton = PREMIUM_ART[props.rawSymbol.name] || props.rawSymbol.name === 'S';
			if (state !== 'win') {
				scale.set(1, { duration: 0 });
				// (a premium's or the scatter's land, and the WILD's spawn, complete when they end: PremiumSpine)
				if (!((state === 'land' || state === 'spawn') && skeleton)) props.oncomplete?.();
				return;
			}
			if (props.rawSymbol.name === 'S') {
				// (its hit, PremiumSpine: completes when it ends)
				scale.set(1, { duration: 0 });
				return;
			}

			// a win shown on its own (one of a hit's several): it stays still, lit while the rest are darker
			// (ReelSymbol), for SYMBOL_WIN_HOLD ms (the user, 2026-12-19: "remove the symbol bobbin i didnt give
			// u when a many symbols hit": it pulsed twice, a scale bob of its own, not one of the user's animations)
			scale.set(1, { duration: 0 });
			const timer = setTimeout(
				() => props.oncomplete?.(),
				SYMBOL_WIN_HOLD / stateBetDerived.timeScale(),
			);
			cancelHold = () => clearTimeout(timer);
		});

		return () => {
			cancelled = true;
			cancelHold();
		};
	});
</script>

<Container x={props.x} y={props.y} scale={scale.current} visible={scale.current > 0.001}>
	{#if premium}
		<SpineProvider key={premium.skeleton} height={SYMBOL_SIZE * (premium.size ?? PREMIUM_SIZE)}>
			<PremiumSpine {play} owner={props.rawSymbol} oncomplete={() => props.oncomplete?.()} />
		</SpineProvider>
	{:else if scatter}
		<SpineProvider key={SCATTER_ART.skeleton} height={SYMBOL_SIZE * SCATTER_ART.size}>
			<PremiumSpine
				{play}
				owner={props.rawSymbol}
				hitSpeed={SCATTER_ART.hitSpeed}
				oncomplete={() => props.oncomplete?.()}
			/>
		</SpineProvider>
	{:else if picture}
		<Sprite
			key={picture.key}
			anchor={0.5}
			width={picture.width * pictureScale}
			height={picture.height * pictureScale}
		/>
	{:else}
		<Rectangle
			anchor={0.5}
			width={size}
			height={size}
			borderRadius={size * 0.14}
			backgroundColor={look.fill}
			borderColor={COLORS.outline}
			borderWidth={3}
		/>
		<Text
			anchor={0.5}
			text={label}
			style={{
				...textStyle(size * (label.length > 3 ? 0.17 : 0.34), look.text),
				stroke: undefined,
			}}
		/>
	{/if}
	{#if props.rawSymbol.multiplier}
		<Text
			anchor={{ x: 0.5, y: 1 }}
			y={size * 0.46}
			text={`x${props.rawSymbol.multiplier}`}
			style={textStyle(size * 0.22, COLORS.gold)}
		/>
	{/if}
</Container>
