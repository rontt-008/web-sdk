<script lang="ts" module>
	// the slider that is open now: the next one to open closes it (the design's are wider than their keys, so side by
	// side they would overlap), unless it is being dragged
	let openSlider: { close: () => void; isDragged: () => boolean } | undefined;
</script>

<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { FederatedPointerEvent, Graphics as PixiGraphics } from 'pixi.js';
	import { Container, Graphics, Rectangle } from 'pixi-svelte';

	import UiKeyIcon from './UiKeyIcon.svelte';
	import { drawSlab, drawWell, getKeyColors, SLAB_LOOK } from '../keys';
	import { getPanelCornerRadius, getUiTheme } from '../theme';

	type Props = {
		x?: number;
		y?: number;
		// the volume, 0 to 100
		value: number;
		// the square around the button (centred on it) that keeps the slider open
		buttonSize: number;
		// between that square and the slider above it
		gap: number;
		// the slider's size (1 when not given): bigger on phones, for a finger
		scale?: number;
		// which volume it is: the icon under the design's slider (UiTheme.keys.volume)
		sound?: 'music' | 'effects';
		// the button, centred on this component's x and y
		children: Snippet;
	};

	let { x, y, value = $bindable(), buttonSize, gap, scale = 1, sound, children }: Props = $props();
	const theme = getUiTheme();

	// A volume slider that opens above a button while the pointer is over the button (or the slider):
	// a panel with a track filled up to the volume and a knob at its top. Pressing or dragging anywhere
	// on the panel sets the volume. A finger has no "over": there a tap on the button opens it (and mutes or
	// unmutes, as the button does) and it stays open TOUCH_CLOSE_DELAY after the last touch on the button or
	// the slider, so it can be dragged (it closed 250 ms after the finger left the button before: the user,
	// 2026-12-21, of phones: "it doesnt let you slide the slider").
	//
	// The design's (UiTheme.keys.volume; the user's Bet Panel design's "Volume sliders", 2026-12-23), in its px: a
	// slab with a well in it, holding the track and under it the sound's icon. There only the track (and a knob's
	// half past its ends) sets the volume, not the icon.
	const DESIGN = {
		width: 82,
		height: 240,
		radius: 18,
		// from the slab's edge to the well
		inset: 13,
		wellRadius: 12,
		// up from the slab's bottom: the track's lower end, and the icon's middle
		padding: 61,
		icon: { y: 37, size: 24 },
		track: { width: 14, length: 150 },
		knob: { radius: 12, ring: 3, drop: 4, shade: 0.6 },
	};
	const volume = theme?.keys?.volume;
	const WIDTH = volume ? DESIGN.width : 64;
	const HEIGHT = volume ? DESIGN.height : 230;
	// from the ends of the panel to the ends of the track (the design's: from its bottom)
	const PADDING = volume ? DESIGN.padding : 32;
	const TRACK_WIDTH = 6;
	const TRACK_ALPHA = 0.25;
	const KNOB_SIZE = 26;
	// how long the pointer can be off the button and slider before the slider closes
	const CLOSE_DELAY = 250;
	const TOUCH_CLOSE_DELAY = 2500;
	const TRACK_LENGTH = volume ? DESIGN.track.length : HEIGHT - PADDING * 2;

	const iconColor = theme?.button.icon ?? 0xffffff;
	// from the button's middle to the bottom of the slider (the design's has a drop under it)
	const bottom = $derived(buttonSize * 0.5 + gap + (volume ? SLAB_LOOK.drop * scale : 0));
	const filled = $derived((value / 100) * TRACK_LENGTH);
	// while open, the button, the slider and the gap between them all keep it open
	const halfWidth = $derived(Math.max(WIDTH * scale, buttonSize) * 0.5);
	const openArea = $derived({
		contains: (px: number, py: number) =>
			// (the design's is wider than the button: beside the button is the next one)
			Math.abs(px) <= (volume && py > -buttonSize * 0.5 ? buttonSize * 0.5 : halfWidth) &&
			py >= -(bottom + HEIGHT * scale) &&
			py <= buttonSize * 0.5,
	});
	// where the design's takes a press, from the middle of its bottom
	const trackArea = {
		contains: (px: number, py: number) =>
			Math.abs(px) <= WIDTH * 0.5 &&
			py <= -PADDING + DESIGN.knob.radius &&
			py >= -PADDING - TRACK_LENGTH - DESIGN.knob.radius,
	};

	let open = $state(false);
	let hovered = false;
	let dragging = false;
	// opened by a finger: it stays open a while after each touch
	let touch = false;
	let closeTimeout: ReturnType<typeof setTimeout> | undefined;

	const slider = {
		close: () => {
			clearTimeout(closeTimeout);
			open = false;
		},
		isDragged: () => dragging,
	};
	const show = () => {
		if (volume && openSlider && openSlider !== slider) {
			if (openSlider.isDragged()) return;
			openSlider.close();
		}
		openSlider = slider;
		clearTimeout(closeTimeout);
		open = true;
	};

	const close = () => {
		clearTimeout(closeTimeout);
		closeTimeout = setTimeout(() => (open = false), touch ? TOUCH_CLOSE_DELAY : CLOSE_DELAY);
	};

	const endDrag = () => {
		dragging = false;
		if (!hovered || touch) close();
	};

	// a finger down on the button or the slider opens it and keeps it open; lifted, it closes after a while
	const onTouchDown = (event: FederatedPointerEvent) => {
		touch = event.pointerType === 'touch';
		if (touch) show();
	};
	const onTouchUp = () => {
		if (touch && !dragging) close();
	};
	// a touch the browser took over or lost, which Pixi doesn't tell
	const onTouchCancel = () => {
		if (dragging) endDrag();
		else onTouchUp();
	};

	// the slider's origin is the middle of its bottom; the track runs up from PADDING above it
	const setFromPointer = (event: FederatedPointerEvent) => {
		const { y: localY } = event.getLocalPosition(event.currentTarget);
		const share = Math.min(Math.max((-localY - PADDING) / TRACK_LENGTH, 0), 1);
		value = Math.round(share * 100);
	};

	$effect(() => () => {
		clearTimeout(closeTimeout);
		if (openSlider === slider) openSlider = undefined;
	});

	const soundIcon = $derived(
		(sound === 'music' ? (['musicOff', 'musicOn'] as const) : (['soundOff', 'soundOn'] as const))[
			value === 0 ? 0 : 1
		],
	);

	// the design's, round the middle of its bottom
	const colors = getKeyColors(theme?.keys);
	const drawPanel = (graphics: PixiGraphics) => {
		const { width, height, radius, inset, wellRadius, track } = DESIGN;
		drawSlab(graphics, { width, height, radius, y: -height * 0.5, colors });
		drawWell(graphics, {
			width: width - inset * 2,
			height: height - inset * 2,
			radius: wellRadius,
			y: -height * 0.5,
			color: colors.well,
		});
		graphics
			.roundRect(
				-track.width * 0.5,
				-PADDING - track.length,
				track.width,
				track.length,
				track.width * 0.5,
			)
			.fill({ color: colors.slot });
	};
	const drawVolume = (graphics: PixiGraphics) => {
		if (!volume) return;
		const { track, knob } = DESIGN;
		const y = -PADDING - filled;
		if (filled > 0)
			graphics
				.roundRect(-track.width * 0.5, y, track.width, filled, track.width * 0.5)
				.fill({ color: volume.fill });
		graphics.circle(0, y + knob.drop, knob.radius).fill({ color: 0x000000, alpha: knob.shade });
		graphics.circle(0, y, knob.radius + knob.ring).fill({ color: colors.slot });
		graphics.circle(0, y, knob.radius).fill({ color: volume.knob });
	};
</script>

<svelte:window onpointercancel={onTouchCancel} />

<Container
	{x}
	{y}
	eventMode="static"
	hitArea={open ? openArea : null}
	onpointerenter={(event) => {
		hovered = true;
		touch = event.pointerType === 'touch';
		show();
	}}
	onpointerleave={() => {
		hovered = false;
		if (!dragging) close();
	}}
	onpointerdown={onTouchDown}
	onpointerup={onTouchUp}
	onpointerupoutside={onTouchUp}
>
	{@render children()}

	{#if open}
		<Container
			y={-bottom}
			{scale}
			eventMode="static"
			cursor="pointer"
			hitArea={volume ? trackArea : null}
			onpointerdown={(event) => {
				dragging = true;
				clearTimeout(closeTimeout);
				setFromPointer(event);
			}}
			onglobalpointermove={(event) => {
				if (dragging) setFromPointer(event);
			}}
			onpointerup={endDrag}
			onpointerupoutside={endDrag}
		>
			{#if volume}
				<Graphics draw={drawPanel} />
				<Graphics draw={drawVolume} />
				{#if sound}
					<Container y={-DESIGN.icon.y}>
						<UiKeyIcon
							icon={soundIcon}
							size={DESIGN.icon.size}
							color={value === 0 ? volume.iconOff : volume.icon}
							background={colors.well}
						/>
					</Container>
				{/if}
			{:else}
				<Rectangle
					anchor={{ x: 0.5, y: 1 }}
					width={WIDTH}
					height={HEIGHT}
					borderRadius={getPanelCornerRadius(theme, WIDTH)}
					backgroundColor={theme?.label.panel ?? 0x000000}
					backgroundAlpha={theme?.label.panelAlpha ?? 0.8}
					borderColor={theme?.outline}
					borderWidth={theme?.outlineWidth}
					borderAlpha={theme?.outlineAlpha}
				/>

				<Rectangle
					anchor={{ x: 0.5, y: 1 }}
					y={-PADDING}
					width={TRACK_WIDTH}
					height={TRACK_LENGTH}
					borderRadius={TRACK_WIDTH * 0.5}
					backgroundColor={iconColor}
					backgroundAlpha={TRACK_ALPHA}
				/>

				{#if filled > 0}
					<Rectangle
						anchor={{ x: 0.5, y: 1 }}
						y={-PADDING}
						width={TRACK_WIDTH}
						height={filled}
						borderRadius={TRACK_WIDTH * 0.5}
						backgroundColor={iconColor}
					/>
				{/if}

				<Rectangle
					anchor={0.5}
					y={-PADDING - filled}
					width={KNOB_SIZE}
					height={KNOB_SIZE}
					borderRadius={KNOB_SIZE * 0.5}
					backgroundColor={iconColor}
				/>
			{/if}
		</Container>
	{/if}
</Container>
