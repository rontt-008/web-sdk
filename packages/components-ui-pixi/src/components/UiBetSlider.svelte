<script lang="ts">
	import type { FederatedPointerEvent } from 'pixi.js';
	import type * as PIXI from 'pixi.js';
	import { Container, Graphics, Rectangle } from 'pixi-svelte';
	import { stateBet, stateBetDerived, stateConfig } from 'state-shared';

	import { getContext } from '../context';
	import { SLIDER as PHONE_SLIDER, type SliderLook } from '../desktopKeys';

	type Props = {
		// the track's left end and middle, and its length
		x: number;
		y: number;
		width: number;
		// the track, and its fill up to the knob
		track: number;
		fill: number;
		// its sizes (the phones' when not given)
		look?: SliderLook;
	};

	const props: Props = $props();
	const context = getContext();
	const SLIDER = $derived(props.look ?? PHONE_SLIDER);

	// The bet as a slider, the design's (its "Game control bar"): a dark track filling in the accent
	// colour up to a white knob in a dark ring, from the smallest bet to the biggest. Pressed or dragged
	// anywhere along it, the bet jumps to the nearest of the bet amounts; only between spins.
	const options = $derived([...stateConfig.betAmountOptions].sort((a, b) => a - b));
	const disabled = $derived(!context.stateXstateDerived.isIdle());
	const level = $derived(
		options.length < 2 ? 1 : Math.max(0, options.indexOf(stateBet.betAmount)) / (options.length - 1),
	);
	let dragging = false;

	const setFromPointer = (event: FederatedPointerEvent) => {
		if (disabled || options.length < 2) return;
		const { x } = event.getLocalPosition(event.currentTarget);
		const share = Math.min(Math.max(x / props.width, 0), 1);
		const option = options[Math.round(share * (options.length - 1))];
		if (option === stateBet.betAmount) return;
		context.eventEmitter.broadcast({ type: 'soundPressGeneral' });
		stateBetDerived.setBetAmount(option);
	};

	const drawKnob = (graphics: PIXI.Graphics) => {
		const ring = SLIDER.knob * 0.5 + SLIDER.ring;
		graphics
			.circle(0, SLIDER.knobDrop, ring)
			.fill({ color: 0x000000, alpha: 0.6 })
			.circle(0, 0, ring)
			.fill({ color: props.track })
			.circle(0, 0, SLIDER.knob * 0.5)
			.fill({ color: 0xffffff });
	};
</script>

<Container
	x={props.x}
	y={props.y}
	eventMode="static"
	cursor={disabled ? 'not-allowed' : 'pointer'}
	onpointerdown={(event) => {
		dragging = true;
		setFromPointer(event);
	}}
	onglobalpointermove={(event) => {
		if (dragging) setFromPointer(event);
	}}
	onpointerup={() => (dragging = false)}
	onpointerupoutside={() => (dragging = false)}
>
	<!-- what takes the pointer: the track and a little round it -->
	<Rectangle
		y={-SLIDER.hitHeight * 0.5}
		x={-SLIDER.hitHeight * 0.5}
		width={props.width + SLIDER.hitHeight}
		height={SLIDER.hitHeight}
		backgroundColor={0x000000}
		backgroundAlpha={0}
	/>
	<Rectangle
		y={-SLIDER.height * 0.5}
		width={props.width}
		height={SLIDER.height}
		borderRadius={SLIDER.height * 0.5}
		backgroundColor={props.track}
	/>
	<!-- always there, hidden at the smallest bet: added back by an {#if}, pixi-svelte would put it
	     last, over the knob (the user: "make the white ball be ontop of the line") -->
	<Rectangle
		visible={level > 0}
		y={-SLIDER.height * 0.5}
		width={Math.max(SLIDER.height, props.width * level)}
		height={SLIDER.height}
		borderRadius={SLIDER.height * 0.5}
		backgroundColor={props.fill}
	/>
	<Container x={props.width * level}>
		<Graphics draw={drawKnob} />
	</Container>
</Container>
