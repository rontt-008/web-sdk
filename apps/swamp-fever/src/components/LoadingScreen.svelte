<script lang="ts">
	import { untrack } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut, cubicInOut } from 'svelte/easing';
	import { Container, SpineProvider, SpineTrack } from 'pixi-svelte';
	import { FadeContainer, LoadingBar } from 'components-pixi';
	import { MainContainer } from 'components-layout';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../game/context';
	import { LOGO_ART } from '../game/constants';
	import { FROG_MULTIPLIERS } from '../game/betModes';
	import { loadingBarTheme } from '../game/uiTheme';
	import InfoCard, { INFO_CARD_ART } from './InfoCard.svelte';
	import InfoCardFeature, { type InfoCardInfo } from './InfoCardFeature.svelte';
	import PressToContinue from './PressToContinue.svelte';
	import { prepareCelebration } from './SwampCelebration.svelte';
	import { prepareSwampText } from './SwampText.svelte';

	// The start screen, as Snow Blind's (apps/cold-snap; the user, 2026-12-23: "at the start have these cards advertise the
	// slot features"): while the assets load, the user's logo (Logo; preloaded, so it shows first) big over the UI's loading
	// bar; once they are in, it glides up to the top, smaller, and three of the user's cards (InfoCard) pop up one after
	// another between it and the press text, side by side, floating. A press fades it all out and the game comes in.

	type Props = {
		onloaded: () => void;
	};

	const props: Props = $props();
	const context = getContext();

	// The logo while loading: at most `fill` of the screen's width and `tall` of its height, the middle of what shows of
	// it at `middle` of the height; the bar's middle `gap` under it. At the top, over the cards: at most `fill` of the
	// width (`portraitFill` on a screen taller than wide) and `tall` of the height, `top` under the edge.
	const LOADING = { fill: 0.86, tall: 0.46, middle: 0.36 };
	const BAR = { gap: 45, width: 420, height: 26 };
	const TOP = { fill: 0.4, portraitFill: 0.7, tall: 0.25, top: 10 };
	// the cards, as big as fits: the gap between them in a card's width, the room kept under the logo, at the bottom (the
	// press text: PressToContinue) and at the sides. Side by side; on a screen taller than wide `portraitColumns` a row
	// (two, then the last in the middle under them), so they aren't tiny.
	const CARDS = { gap: 0.1, below: 6, above: 94, sides: 0.94, portraitColumns: 2 };
	// from loading to the start screen, in ms: the logo moves over the first `title` of it, each card pops up over `card` of
	// it (from `from` of its size, a little past its size and back), starting at `first` and `next` after the one before
	const INTRO = { duration: 1800, title: 0.45, first: 0.32, next: 0.12, card: 0.3, from: 0.3 };
	// the cards float: each bobs this far up and down and sways a little (radians), once every `periods` seconds, from its
	// own point (`phases`)
	const FLOAT = { height: 6, sway: 0.012, periods: [6, 7.4, 6.7], phases: [0, 2.1, 4.2] };

	const FEATURES: InfoCardInfo[] = [
		{
			pictures: [
				{ key: 'symbolS', y: -0.16, size: 0.4 },
				{ key: 'symbolS', x: -0.2, y: 0.15, size: 0.4 },
				{ key: 'symbolS', x: 0.2, y: 0.15, size: 0.4 },
			],
			title: 'FREE SPINS',
			caption: ['EVERY FLY DOUBLES', 'THE MULTIPLIER'],
		},
		{
			pictures: [{ key: 'frogWildStill', size: 0.76 }],
			title: 'FROG WILD',
			caption: ['DROPS IN WITH', `UP TO X${Math.max(...FROG_MULTIPLIERS).toLocaleString('en-US')}`],
		},
		{
			pictures: [{ key: 'symbolG', size: 0.7 }],
			title: 'GOLDEN FLY',
			caption: ['GROWS THE FROG', 'FROM 2X2 TO 3X3'],
		},
	];

	let leaving = $state(false);
	const intro = new Tween(0, { duration: INTRO.duration });
	$effect(() => {
		if (!context.stateApp.loaded) return;
		intro.set(1);
		// while the start screen waits for its press, the signs and marks of the player's amounts, the free spins count's /
		// and the + of the ones added (FreeSpinsAdded) are drawn, so the first win isn't held up by them
		prepareSwampText(`${bookEventAmountToCurrencyString(123456789)}/+`);
	});
	// and what the win screens are made of is drawn while the assets load
	$effect(() => {
		const app = context.stateApp.pixiApplication;
		if (app)
			return untrack(() => prepareCelebration(app, context.stateLayoutDerived.canvasSizes()));
	});
	// how far into its part of the intro something is, 0 to 1
	const part = (start: number, length: number) =>
		Math.min(1, Math.max(0, (intro.current - start) / length));

	// seconds, for the float
	let time = $state(0);
	$effect(() => {
		const ticker = context.stateApp.pixiApplication?.ticker;
		if (!ticker) return;
		const tick = () => (time += ticker.deltaMS / 1000);
		ticker.add(tick);
		return () => ticker.remove(tick);
	});

	const main = $derived(context.stateLayoutDerived.mainLayout());
	const portrait = $derived(main.height > main.width);
	const ART_HEIGHT = LOGO_ART.above + LOGO_ART.below;
	const fit = (fill: number, tall: number) =>
		Math.min((main.width * fill) / LOGO_ART.width, (main.height * tall) / ART_HEIGHT);
	// the logo's scale and the middle of what shows of it, while loading and at the top
	const titleLoading = $derived({
		scale: fit(LOADING.fill, LOADING.tall),
		y: main.height * LOADING.middle,
	});
	const titleTop = $derived.by(() => {
		const scale = fit(portrait ? TOP.portraitFill : TOP.fill, TOP.tall);
		return { scale, y: TOP.top + (ART_HEIGHT * scale) / 2 };
	});
	const title = $derived.by(() => {
		const t = cubicInOut(part(0, INTRO.title));
		const scale = titleLoading.scale + (titleTop.scale - titleLoading.scale) * t;
		const y = titleLoading.y + (titleTop.y - titleLoading.y) * t;
		return {
			x: main.width / 2 - LOGO_ART.shiftX * scale,
			y: y + (LOGO_ART.above - ART_HEIGHT / 2) * scale,
			scale,
			bottom: y + (ART_HEIGHT / 2) * scale,
		};
	});

	// the cards in rows between the logo (at the top) and the press text
	const cards = $derived.by(() => {
		const top = titleTop.y + (ART_HEIGHT / 2) * titleTop.scale + CARDS.below;
		const bottom = main.height - CARDS.above;
		const count = FEATURES.length;
		const columns = portrait ? CARDS.portraitColumns : count;
		const rows = Math.ceil(count / columns);
		const width = Math.min(
			(bottom - top - 2 * FLOAT.height) / (rows * INFO_CARD_ART.aspect + (rows - 1) * CARDS.gap),
			(main.width * CARDS.sides) / (columns + (columns - 1) * CARDS.gap),
		);
		const pitch = { x: width * (1 + CARDS.gap), y: width * (INFO_CARD_ART.aspect + CARDS.gap) };
		return FEATURES.map((_, i) => {
			const row = Math.floor(i / columns);
			const inRow = Math.min(columns, count - row * columns);
			const t = part(INTRO.first + i * INTRO.next, INTRO.card);
			const angle = (2 * Math.PI * time) / FLOAT.periods[i] + FLOAT.phases[i];
			return {
				x: main.width / 2 + (i - row * columns - (inRow - 1) / 2) * pitch.x,
				y: (top + bottom) / 2 + (row - (rows - 1) / 2) * pitch.y + FLOAT.height * Math.sin(angle),
				width,
				alpha: Math.min(1, t * 3),
				scale: INTRO.from + (1 - INTRO.from) * backOut(t),
				rotation: FLOAT.sway * Math.sin(angle * 0.8 + 1),
			};
		});
	});
</script>

<FadeContainer show={!leaving} oncomplete={() => leaving && props.onloaded()}>
	<MainContainer>
		{#if context.stateApp.loadedAssets?.logo}
			<Container x={title.x} y={title.y} scale={title.scale}>
				<SpineProvider key="logo">
					<SpineTrack trackIndex={0} animationName="idle" loop />
				</SpineProvider>
			</Container>
		{/if}
		{#if context.stateApp.loaded}
			{#each cards as card, i}
				<InfoCard {...card}>
					{#snippet children(panel)}
						<InfoCardFeature {...panel} {...FEATURES[i]} />
					{/snippet}
				</InfoCard>
			{/each}
		{/if}
		<!-- (the bar is drawn round its middle) -->
		<FadeContainer show={!context.stateApp.loaded} x={main.width / 2} y={title.bottom + BAR.gap}>
			<LoadingBar width={BAR.width} height={BAR.height} theme={loadingBarTheme} />
		</FadeContainer>
	</MainContainer>
</FadeContainer>

<FadeContainer show={!leaving && context.stateApp.loaded}>
	<PressToContinue onpress={() => (leaving = true)} />
</FadeContainer>
