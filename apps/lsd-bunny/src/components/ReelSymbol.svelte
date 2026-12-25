<script lang="ts">
	import { Container } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import {
		BOARD_SIZES,
		REEL_HEIGHT,
		REEL_WIDTH,
		SPIN_ROWS,
		SYMBOL_FILL,
		SYMBOL_MOTION,
		getSymbolX,
		symbolHeight,
	} from '../game/constants';
	import {
		balloonPose,
		fallPose,
		hasWon,
		hitOf,
		isDropping,
		turnRotation,
		turnScale,
		turnedName,
		wildReelPose,
		winScale,
	} from '../game/boardPlay.svelte';
	import { bait, baitFalling, baitOffset } from '../game/bait.svelte';
	import type { ReelSymbol } from '../game/stateGame.svelte';
	import Symbol from './Symbol.svelte';
	import WildReel from './WildReel.svelte';

	// A symbol on a reel, at its own height (constants symbolHeight): its picture while the reel brings it
	// in, its skeleton once the reel stops (Symbol: landing as the reel hits and as it drops into place in a
	// tumble, idling, hitting when it wins: hitOf), falling in a tumble (fallPose) or in the bait
	// (baitOffset; an FS that is down shakes while it goes on), over the violet the rest go when it wins (hasWon),
	// popping after that (winScale) and turning into the symbol the bunny threw (turnScale, turnRotation,
	// turnedName). A multiplier swells as it is collected, and is gone once it pops (balloonPose). Of a whole
	// reel of wilds (RawSymbol part) the top one is the reel's picture (WildReel), hanging down from its place over the
	// others', which are nothing: so it goes with the reel as the next spin takes that away.
	type Props = {
		reelIndex: number;
		reelSymbol: ReelSymbol;
	};

	const props: Props = $props();
	const context = getContext();

	const reelState = $derived(context.stateGame.board[props.reelIndex].reelState);
	const index = $derived(props.reelSymbol.symbolIndex);
	const height = $derived(symbolHeight(props.reelSymbol.rawSymbol));
	const fall = $derived(fallPose(props.reelIndex, index));
	const y = $derived(props.reelSymbol.symbolY() + fall.y + baitOffset(props.reelIndex, index));
	// only a symbol that is (partly) on the reels' rows is drawn (not the ones waiting just past them, which
	// the window, wider than the rows, would show under the clouds' edge); the mask clips the rest
	const part = $derived(props.reelSymbol.rawSymbol.part);
	const tall = $derived(part === undefined ? height : REEL_HEIGHT);
	const top = $derived(y - height / 2);
	const inWindow = $derived(top + tall > 0 && top < BOARD_SIZES.height);
	const whole = $derived(part === 0 ? wildReelPose(props.reelIndex) : null);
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

	// it lands each time it stops falling, in a tumble or the bait
	const isFalling = $derived(
		isDropping(props.reelIndex, index) || baitFalling(props.reelIndex, index),
	);
	let lands = $state(0);
	let falling = false;
	$effect(() => {
		const now = isFalling;
		if (falling && !now) lands += 1;
		falling = now;
	});
	const teasing = $derived(name === 'S' && bait.since !== null && !isFalling);

	// its idle's pace: its own, from its place (so the board doesn't breathe as one)
	const speed = $derived.by(() => {
		const hash = Math.abs(Math.sin(props.reelIndex * 12.9898 + index * 78.233) * 43758.5453) % 1;
		const [slow, fast] = SYMBOL_MOTION.idleSpeed;
		return slow + (fast - slow) * hash;
	});

	// a multiplier being collected
	const balloon = $derived(name === 'M' ? balloonPose(props.reelIndex, index) : null);
</script>

{#if part !== undefined}
	{#if whole && inWindow}
		<Container
			x={getSymbolX(props.reelIndex)}
			y={top + tall / 2}
			scale={whole.scale}
			alpha={whole.alpha}
			zIndex={hasWon(props.reelIndex, index) ? 2 : 0}
		>
			<WildReel
				ways={props.reelSymbol.rawSymbol.rows ?? SPIN_ROWS}
				hits={hitOf(props.reelIndex, index)}
			/>
		</Container>
	{/if}
{:else if inWindow && !props.reelSymbol.rawSymbol.blank && scale > 0.01 && !balloon?.gone}
	<Container
		x={getSymbolX(props.reelIndex)}
		{y}
		scale={{ x: scale * (1 - fall.stretch / 2), y: scale * (1 + fall.stretch) }}
		{rotation}
		zIndex={balloon ? 3 : hasWon(props.reelIndex, index) ? 2 : 0}
	>
		<Symbol
			{name}
			{size}
			multiplier={props.reelSymbol.rawSymbol.multiplier}
			{still}
			landing={reelState.motion === 'bouncing'}
			{lands}
			hits={hitOf(props.reelIndex, index)}
			{teasing}
			{speed}
			popping={balloon?.time}
		/>
	</Container>
{/if}
