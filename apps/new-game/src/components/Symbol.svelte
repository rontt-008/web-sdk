<script lang="ts">
	import { untrack } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { cubicIn, cubicInOut } from 'svelte/easing';

	import { Container, Rectangle, Sprite, Text } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import {
		SYMBOL_LOOK,
		SYMBOL_SIZE,
		SYMBOL_TILE,
		SYMBOL_EXPLODE,
		LOW_SYMBOL_FIT,
		COLORS,
		textStyle,
	} from '../game/constants';
	import type { SymbolState, RawSymbol } from '../game/types';
	import { LOW_SYMBOLS } from '../game/lowSymbols';

	// A low symbol (L1-L5) is the user's stone letter (LOW_SYMBOLS, as big as LOW_SYMBOL_FIT); the others are
	// still placeholders: a flat rounded tile in the symbol's colour with its name on it. A win pulses
	// it twice (faster in turbo); a winner that goes (explosion, a hit's: the tumble fills its cell)
	// pulses as well, then shrinks away and stays gone; every other state is the still tile, done at once.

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
	const low = $derived(LOW_SYMBOLS[props.rawSymbol.name as keyof typeof LOW_SYMBOLS]);
	const lowScale = $derived(
		low
			? Math.min(
					(SYMBOL_SIZE * LOW_SYMBOL_FIT.height) / low.height,
					(SYMBOL_SIZE * LOW_SYMBOL_FIT.width) / low.width,
				)
			: 1,
	);
	const PULSE = { scale: 1.12, duration: 200, times: 2 };
	const scale = new Tween(1);

	$effect(() => {
		const state = props.state;
		let cancelled = false;

		untrack(() => {
			if (state === 'explosion') {
				(async () => {
					for (let i = 0; i < SYMBOL_EXPLODE.pulses; i++) {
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

			if (state !== 'win') {
				scale.set(1, { duration: 0 });
				props.oncomplete?.();
				return;
			}

			(async () => {
				do {
					for (let i = 0; i < PULSE.times; i++) {
						const duration = PULSE.duration / stateBetDerived.timeScale();
						await scale.set(PULSE.scale, { duration, easing: cubicInOut });
						await scale.set(1, { duration, easing: cubicInOut });
						if (cancelled) return;
					}
				} while (props.loop && !cancelled);
				if (!cancelled) props.oncomplete?.();
			})();
		});

		return () => (cancelled = true);
	});
</script>

<Container x={props.x} y={props.y} scale={scale.current} visible={scale.current > 0.001}>
	{#if low}
		<Sprite
			key={low.key}
			anchor={0.5}
			width={low.width * lowScale}
			height={low.height * lowScale}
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
