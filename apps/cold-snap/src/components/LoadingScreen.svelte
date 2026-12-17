<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut, cubicInOut } from 'svelte/easing';
	import { Container, SpineProvider, SpineTrack } from 'pixi-svelte';
	import { FadeContainer, LoadingBar } from 'components-pixi';
	import { MainContainer } from 'components-layout';
	import { stateUrlDerived } from 'state-shared';

	import { getContext } from '../game/context';
	import config from '../game/config';
	import { LOGO_ART } from '../game/constants';
	import { BONUS_SPINS, ICE } from '../game/betModes';
	import { loadingBarTheme } from '../game/uiTheme';
	import InfoCard, { INFO_CARD_ART } from './InfoCard.svelte';
	import InfoCardFeature, { type InfoCardPicture } from './InfoCardFeature.svelte';
	import PressToContinue from './PressToContinue.svelte';

	type Props = {
		onloaded: () => void;
	};

	const props: Props = $props();
	const context = getContext();

	// The start screen (as Crystal Hollows'; the user, 2026-12-05: "in this screen make the logo move up
	// and then 3 of these cards pop up in the middle floating, in the first advertise the 25k max win,
	// second one have the shatter symbol and tell what it does, 3rd one talk about the hidden 5 scatter"):
	// while the game loads, the user's SNOW BLIND logo (LOGO_ART, its letters floating; preloaded so it is
	// here almost from the start) big a little above the middle with the shared loading bar under it;
	// once loaded, the logo glides up to the top, smaller, and three info cards (InfoCard, the user's ice
	// card) pop up in the middle one after another, side by side, floating, between the logo and "press
	// anywhere to continue" at the bottom. A press fades it all out and the game comes in.
	// the logo: while loading, `fill` of the screen's width, at most `tall` of its height, its middle `y`
	// down it; at the top, `topFill` of its width (`portraitFill` on a screen taller than wide), at most
	// `topTall` of its height, `top` from the top
	const TITLE = {
		fill: 0.84,
		tall: 0.56,
		y: 0.42,
		topFill: 0.4,
		portraitFill: 0.7,
		topTall: 0.25,
		top: 10,
	};
	const BAR = { gap: 40, width: 420, height: 18 };
	// the room "press anywhere to continue" takes at the bottom (PressToContinue: its 28-unit capitals
	// standing on 0.94 of the height)
	const pressRoom = (height: number) => height * 0.06 + 28;
	// the cards, as big as fits: the gap between them in a card's width, the room kept under the logo,
	// over the press text and at the sides. Side by side; on a screen taller than wide, `portraitColumns`
	// a row (two, then the last in the middle under them), so they aren't tiny.
	const CARDS = { gap: 0.16, below: 6, above: 14, sides: 0.94, portraitColumns: 2 };
	// from loading to the start screen, in ms: the logo moves over the first `title` of it, each card
	// pops up over `card` of it (from `from` of its size, a little past its size and back: backOut),
	// starting at `first` and `next` after the one before
	const INTRO = { duration: 1800, title: 0.45, first: 0.32, next: 0.12, card: 0.3, from: 0.3 };
	// the cards float: each bobs smoothly up and down this far (into the room kept round them) and
	// sways a little (radians), once every `periods` seconds, each at its own pace and from its own point
	const FLOAT = { height: 6, sway: 0.012, periods: [6, 7.4, 6.7], phases: [0, 2.1, 4.2] };

	// what the cards show (InfoCardFeature): the max win (config's max_win, so it follows the math); the
	// shatter symbol and its ice multipliers (betModes' ICE); five FS symbols, the MYTHIC BONUS
	const MAX_WIN = `${config.betModes.base.max_win.toLocaleString('en-US')}X`;
	const HIDDEN_SCATTERS = 5;
	const FEATURES: { picture: InfoCardPicture; title: string; caption: string[] }[] = [
		{
			// the number under the best symbols, like a podium: the pine tree big in the middle, the
			// pine cone and berries either side and a little lower
			picture: {
				word: MAX_WIN,
				over: [
					{ key: 'symbolPinecone', x: -0.27, y: 0.225, size: 0.4 },
					{ key: 'symbolBerries', x: 0.27, y: 0.225, size: 0.4 },
					{ key: 'symbolTree', x: 0, y: 0.17, size: 0.5 },
				],
			},
			title: 'MAX WIN',
			// (YOUR PLAY AMOUNT in social mode: no "bet" there, Stake Engine's restricted words)
			caption: [
				`WIN UP TO ${MAX_WIN}`,
				stateUrlDerived.socialWords() ? 'YOUR PLAY AMOUNT' : 'YOUR BET',
			],
		},
		{
			picture: { sprite: 'symbolFrozenSnowman' },
			title: 'SHATTER SYMBOL',
			caption: ['ON A WIN IT DROPS ICE', 'BLOCKS WITH MULTIPLIERS', `UP TO X${ICE.blue[1]} EACH`],
		},
		{
			picture: { sprite: 'symbolFreeSpins', count: HIDDEN_SCATTERS },
			title: 'MYTHIC BONUS',
			caption: [
				`LAND ${HIDDEN_SCATTERS} FS SYMBOLS FOR`,
				`${BONUS_SPINS.hidden} FREE SPINS WITH A`,
				'SHATTER ON EVERY SPIN',
			],
		},
	];

	let leaving = $state(false);
	// seconds since the start screen came up, for the float
	let time = $state(0);
	$effect(() => {
		const ticker = context.stateApp.pixiApplication?.ticker;
		if (!ticker) return;
		const tick = () => (time += ticker.deltaMS / 1000);
		ticker.add(tick);
		return () => ticker.remove(tick);
	});
	const intro = new Tween(0, { duration: INTRO.duration });
	$effect(() => {
		if (context.stateApp.loaded) intro.set(1);
	});
	// how far into its part of the intro something is, 0 to 1
	const part = (start: number, length: number) =>
		Math.min(1, Math.max(0, (intro.current - start) / length));

	const main = $derived(context.stateLayoutDerived.mainLayout());
	const portrait = $derived(main.height > main.width);
	const ART_HEIGHT = LOGO_ART.above + LOGO_ART.below;
	// the logo's scale and the middle of what shows of it, while loading and at the top
	const titleLoading = $derived.by(() => {
		const scale = Math.min(
			(main.width * TITLE.fill) / LOGO_ART.width,
			(main.height * TITLE.tall) / ART_HEIGHT,
		);
		return { scale, x: main.width / 2, y: main.height * TITLE.y };
	});
	const titleTop = $derived.by(() => {
		const scale = Math.min(
			(main.width * (portrait ? TITLE.portraitFill : TITLE.topFill)) / LOGO_ART.width,
			(main.height * TITLE.topTall) / ART_HEIGHT,
		);
		return { scale, x: main.width / 2, y: TITLE.top + (ART_HEIGHT * scale) / 2 };
	});
	const title = $derived.by(() => {
		const t = cubicInOut(part(0, INTRO.title));
		const between = (from: number, to: number) => from + (to - from) * t;
		const scale = between(titleLoading.scale, titleTop.scale);
		const middle = {
			x: between(titleLoading.x, titleTop.x),
			y: between(titleLoading.y, titleTop.y),
		};
		return {
			// the skeleton's origin, so that what shows of it is centred on the middle
			x: middle.x - LOGO_ART.shiftX * scale,
			y: middle.y - ((LOGO_ART.below - LOGO_ART.above) / 2) * scale,
			scale,
			bottom: middle.y + (ART_HEIGHT / 2) * scale,
		};
	});

	// the cards in rows between the logo (at the top) and the press text, as big as fits
	const cards = $derived.by(() => {
		const top = titleTop.y + (ART_HEIGHT / 2) * titleTop.scale + CARDS.below;
		const bottom = main.height - pressRoom(main.height) - CARDS.above;
		const count = FEATURES.length;
		const columns = portrait ? Math.min(count, CARDS.portraitColumns) : count;
		const rows = Math.ceil(count / columns);
		const rowWidth = columns + (columns - 1) * CARDS.gap;
		// (rows are a gap apart too, a gap of a card's width; room for the bob above and below)
		const width = Math.min(
			(bottom - top - 2 * FLOAT.height) /
				(rows * INFO_CARD_ART.aspect + (rows - 1) * CARDS.gap),
			(main.width * CARDS.sides) / rowWidth,
		);
		const height = width * INFO_CARD_ART.aspect;
		const pitch = height + width * CARDS.gap;
		const middle = (top + bottom) / 2;
		return FEATURES.map((_, i) => {
			const row = Math.floor(i / columns);
			const inRow = Math.min(columns, count - row * columns);
			const column = i - row * columns;
			const t = part(INTRO.first + i * INTRO.next, INTRO.card);
			const period = FLOAT.periods[i % FLOAT.periods.length];
			const phase = FLOAT.phases[i % FLOAT.phases.length];
			const angle = (2 * Math.PI * time) / period + phase;
			return {
				x: main.width / 2 + (column - (inRow - 1) / 2) * width * (1 + CARDS.gap),
				y: middle + (row - (rows - 1) / 2) * pitch + FLOAT.height * Math.sin(angle),
				width,
				alpha: Math.min(1, t * 3),
				scale: INTRO.from + (1 - INTRO.from) * backOut(t),
				rotation: FLOAT.sway * Math.sin(angle * 0.8 + 1),
			};
		});
	});
</script>

<!-- the logo and the loading bar, then the info cards -->
<FadeContainer show={!leaving} oncomplete={() => leaving && props.onloaded()}>
	<MainContainer>
		{#if context.stateApp.loadedAssets?.logo}
			<Container x={title.x} y={title.y} scale={title.scale}>
				<SpineProvider key="logo">
					<SpineTrack trackIndex={0} animationName="idle" loop />
				</SpineProvider>
			</Container>
		{/if}
		{#if intro.current > 0}
			{#each cards as card, i}
				{#if card.alpha > 0}
					<InfoCard {...card}>
						{#snippet children(panel)}
							<InfoCardFeature {...panel} {...FEATURES[i]} />
						{/snippet}
					</InfoCard>
				{/if}
			{/each}
		{/if}
		<!-- (the bar is drawn round its middle) -->
		<FadeContainer show={!context.stateApp.loaded} x={main.width / 2} y={title.bottom + BAR.gap}>
			<LoadingBar width={BAR.width} height={BAR.height} theme={loadingBarTheme} />
		</FadeContainer>
	</MainContainer>
</FadeContainer>

<!-- press to continue -->
<FadeContainer show={!leaving && context.stateApp.loaded}>
	<PressToContinue onpress={() => (leaving = true)} />
</FadeContainer>
