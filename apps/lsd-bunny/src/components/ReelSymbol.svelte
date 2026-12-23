<script lang="ts">
	import { Container } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import {
		BALLOON,
		BOARD_SIZES,
		REEL_WIDTH,
		SYMBOL_FILL,
		SYMBOL_MOTION,
		getSymbolX,
		symbolHeight,
	} from '../game/constants';
	import {
		balloonPose,
		dropFalling,
		dropOffset,
		hitOf,
		turnRotation,
		turnScale,
		turnedName,
		winScale,
	} from '../game/boardPlay.svelte';
	import { fxClock } from '../game/fxClock.svelte';
	import type { ReelSymbol } from '../game/stateGame.svelte';
	import Symbol from './Symbol.svelte';

	// A symbol on a reel, at its own height (constants symbolHeight): its picture while the reel brings it
	// in, its skeleton once the reel stops (Symbol: landing as the reel hits and as it drops into place in a
	// tumble, idling, hitting when it wins: hitOf), dropping in a tumble (dropOffset), popping in a win
	// (winScale) and turning into the symbol the bunny threw (turnScale, turnRotation, turnedName). A
	// multiplier bobs on its own and pops like a balloon as it is collected (balloonPose).
	type Props = {
		reelIndex: number;
		reelSymbol: ReelSymbol;
	};

	const props: Props = $props();
	const context = getContext();

	const reelState = $derived(context.stateGame.board[props.reelIndex].reelState);
	const index = $derived(props.reelSymbol.symbolIndex);
	const height = $derived(symbolHeight(props.reelSymbol.rawSymbol));
	const y = $derived(props.reelSymbol.symbolY() + dropOffset(props.reelIndex, index));
	// only a symbol that is (partly) on the reels' rows is drawn (not the ones waiting just past them, which
	// the window, wider than the rows, would show under the clouds' edge); the mask clips the rest
	const inWindow = $derived(y + height / 2 > 0 && y - height / 2 < BOARD_SIZES.height);
	const size = $derived(Math.min(REEL_WIDTH, height) * SYMBOL_FILL);
	const scale = $derived(winScale(props.reelIndex, index) * turnScale(props.reelIndex, index));
	const rotation = $derived(turnRotation(props.reelIndex, index));
	const name = $derived(turnedName(props.reelIndex, index) ?? props.reelSymbol.rawSymbol.name);
	// one that has been on the board at rest leaves it as it is, its skeleton idling on, as the next spin
	// takes it away; the rest of what a reel scrolls by is only pictures
	let rested = false;
	const still = $derived.by(() => {
		rested ||= !reelState.scrolling;
		return !rested;
	});

	// it lands each time it stops falling in a tumble's drop
	let lands = $state(0);
	let falling = false;
	$effect(() => {
		const now = dropFalling(props.reelIndex, index);
		if (falling && !now) lands += 1;
		falling = now;
	});

	// its idle's pace: its own, from its place (so the board doesn't breathe as one)
	const speed = $derived.by(() => {
		const hash = Math.abs(Math.sin(props.reelIndex * 12.9898 + index * 78.233) * 43758.5453) % 1;
		const [slow, fast] = SYMBOL_MOTION.idleSpeed;
		return slow + (fast - slow) * hash;
	});

	// a multiplier: bobbing (each at its own phase) and popping like a balloon
	const balloon = $derived(name === 'M' ? balloonPose(props.reelIndex, index) : null);
	const bob = $derived.by(() => {
		if (name !== 'M' || still) return { y: 0, rotation: 0 };
		const phase = props.reelIndex * 1.7 + index * 2.3;
		const t = (2 * Math.PI * fxClock.now) / BALLOON.bobTime + phase;
		return {
			y: Math.sin(t) * BALLOON.bob * size,
			rotation: (Math.sin(t * 0.5 + phase) * BALLOON.wobble * Math.PI) / 180,
		};
	});
</script>

{#if inWindow && scale > 0.01 && !balloon?.gone}
	<Container x={getSymbolX(props.reelIndex)} {y} {scale} {rotation}>
		<Container y={bob.y} rotation={bob.rotation} scale={{ x: balloon?.x ?? 1, y: balloon?.y ?? 1 }}>
			<Symbol
				{name}
				{size}
				multiplier={props.reelSymbol.rawSymbol.multiplier}
				{still}
				landing={reelState.motion === 'bouncing'}
				{lands}
				hits={hitOf(props.reelIndex, index)}
				{speed}
			/>
		</Container>
	</Container>
{/if}
