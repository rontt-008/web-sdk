<script lang="ts" module>
	import { CanvasTextMetrics, ColorMatrixFilter, TextStyle, type ColorMatrix } from 'pixi.js';
	import { UI_FONT_FAMILY } from 'constants-shared/fonts';

	import { STONE_FONT, type StoneGlyph } from '../game/stoneFont';

	export type Props = {
		text: string;
		// a capital's height, its outline included (layout units); smaller if maxWidth asks
		size: number;
		x?: number;
		y?: number;
		// the point of the line at (x, y): x across its width, y down a capital's height (0 its top,
		// 1 the baseline; 0.5 the middle of the capitals, the default)
		anchor?: number | { x: number; y: number };
		// no wider than this (drawn smaller to fit)
		maxWidth?: number;
		alpha?: number;
		// the stone in another colour (STONE_COLORS)
		color?: StoneColor;
	};

	// The stone's other colours: each pixel's brightness L = 0.3 R + 0.59 G + 0.11 B made the colour, a row
	// per channel, [k, add]: the channel = k L + add (so the glyphs' light tops, darker bottoms and dark
	// outline keep their lightness; a tint could only darken the stone).
	// - yellow (the multiplier in the frame's sign; the user, 2026-12-16: "a yellow 1x multiplier"): the
	//   stone's light top a bright yellow, its bottom a deep gold, the outline dark brown
	export type StoneColor = 'yellow';
	const STONE_COLOR_ROWS: Record<StoneColor, [number, number][]> = {
		yellow: [
			[1.6, 0.16],
			[1.4, 0.06],
			[0.2, 0],
		],
	};
	const STONE_COLORS = Object.fromEntries(
		(Object.keys(STONE_COLOR_ROWS) as StoneColor[]).map((color) => {
			const filter = new ColorMatrixFilter();
			filter.matrix = [
				...STONE_COLOR_ROWS[color].flatMap(([k, add]) => [0.3 * k, 0.59 * k, 0.11 * k, 0, add]),
				...[0, 0, 0, 1, 0],
			] as ColorMatrix;
			return [color, filter];
		}),
	) as Record<StoneColor, ColorMatrixFilter>;

	const FALLBACK = {
		// font size and outline (em): its capitals about as tall as the glyphs' insides
		fontSize: 1.2,
		stroke: 0.12,
		// the glyphs' dark outline and their stone, light at the top to darker at the bottom (sampled from
		// art-source/stone-font-source.png's first row, down its capitals: 0 their top, 1 the baseline)
		outline: 0x0f0705,
		colors: [
			{ offset: 0.05, color: 0xc2b3b2 },
			{ offset: 0.2, color: 0xb19496 },
			{ offset: 0.35, color: 0xa68b8d },
			{ offset: 0.5, color: 0x947a7d },
			{ offset: 0.65, color: 0x866c70 },
			{ offset: 0.9, color: 0x7d6468 },
		],
		// a capital's height, of the font size (the UI font's, about)
		caps: 0.72,
	};

	const fallbackStyle = (em: number) =>
		new TextStyle({
			fontFamily: UI_FONT_FAMILY,
			fontWeight: '900',
			fontSize: FALLBACK.fontSize * em,
			stroke: { color: FALLBACK.outline, width: FALLBACK.stroke * em, join: 'round' },
		});

	type Piece =
		| { glyph: true; key: string; x: number; top: number; width: number; height: number }
		| { glyph: false; char: string; x: number; width: number };

	// a line in em: each piece's place (x from the line's start, the glyphs' tops from the baseline) and
	// its width
	const stoneLine = (text: string) => {
		const { pad, gap, space, glyphs } = STONE_FONT;
		const pieces: Piece[] = [];
		let pen = 0;
		for (const char of text.toUpperCase()) {
			if (char === ' ') {
				pen += space;
				continue;
			}
			const glyph = glyphs[char as StoneGlyph];
			if (glyph) {
				// (each picture has a clear edge round its glyph)
				pieces.push({
					glyph: true,
					key: glyph.key,
					x: pen - pad,
					top: glyph.top,
					width: glyph.width,
					height: glyph.height,
				});
				pen += glyph.width - 2 * pad + gap;
			} else {
				const width = CanvasTextMetrics.measureText(char, fallbackStyle(100)).width / 100;
				pieces.push({ glyph: false, char, x: pen, width });
				pen += width + gap;
			}
		}
		return { pieces, width: Math.max(0, pen - (pieces.length ? gap : 0)) };
	};

	// how wide `text` is drawn at `size` (a capital's height, layout units), before any maxWidth
	export const stoneTextWidth = (text: string, size: number) => stoneLine(text).width * size;
</script>

<script lang="ts">
	import { FillGradient, type Texture } from 'pixi.js';
	import { Container, Sprite, Text } from 'pixi-svelte';

	import { getContext } from '../game/context';

	// The game's lettering (not the UI's): the user's stone font (2026-12-16: "this is the font of the
	// game"), each glyph one picture of the sheet art-source/stone-font.py cut it into, set side by side as
	// the sheet had them (STONE_FONT: sizes and places in em, a capital's height). It has A-Z, 0-9,
	// ! ? . , % and the multiplication sign; small letters are drawn as capitals. A character it hasn't got
	// (the currency signs, - + : /) is plain lettering made to look like it (FALLBACK: the stone's colours
	// top to bottom and its dark outline). Adapted from Snow Blind's IceText. Nothing is drawn till the
	// sheet has loaded (assets stoneFont, preloaded).

	const props: Props = $props();
	const context = getContext();

	const first = STONE_FONT.glyphs.A.key;
	const loaded = $derived(!!context.stateApp.loadedAssets?.[first]);

	// the sheet is drawn at many sizes, so it gets mipmaps (before it is first drawn, when Pixi makes
	// them as it uploads it)
	$effect(() => {
		if (!loaded) return;
		const source = (context.stateApp.loadedAssets[first] as Texture).source;
		if (!source.autoGenerateMipmaps) {
			source.autoGenerateMipmaps = true;
			source.mipLevelCount = Math.floor(Math.log2(Math.max(source.width, source.height))) + 1;
			source.updateMipmaps();
		}
	});

	const line = $derived(stoneLine(props.text));

	// layout units per em
	const em = $derived(
		props.maxWidth && line.width * props.size > props.maxWidth
			? props.maxWidth / line.width
			: props.size,
	);
	const anchor = $derived(
		typeof props.anchor === 'object'
			? props.anchor
			: { x: props.anchor ?? 0.5, y: props.anchor ?? 0.5 },
	);

	// a fallback character: its baseline on the line, its colours spread down its capitals
	const fallback = (char: string) => {
		const style = fallbackStyle(em);
		const metrics = CanvasTextMetrics.measureText(char, style);
		// (Pixi draws the baseline half the outline's width plus the font's ascent below the text's top)
		const baseline = (FALLBACK.stroke * em) / 2 + metrics.fontProperties.ascent;
		const base = baseline / metrics.height;
		const top = base - (FALLBACK.caps * style.fontSize) / metrics.height;
		style.fill = new FillGradient({
			type: 'linear',
			start: { x: 0, y: 0 },
			end: { x: 0, y: 1 },
			textureSpace: 'local',
			colorStops: FALLBACK.colors.map(({ offset, color }) => ({
				offset: Math.min(1, Math.max(0, top + (base - top) * offset)),
				color,
			})),
		});
		return { style, y: -baseline };
	};
</script>

{#if loaded && line.pieces.length}
	<Container
		x={(props.x ?? 0) - anchor.x * line.width * em}
		y={(props.y ?? 0) + (1 - anchor.y) * em}
		alpha={props.alpha ?? 1}
		filters={props.color ? [STONE_COLORS[props.color]] : []}
	>
		{#each line.pieces as piece, index (index)}
			{#if piece.glyph}
				<Sprite
					key={piece.key}
					x={piece.x * em}
					y={piece.top * em}
					width={piece.width * em}
					height={piece.height * em}
				/>
			{:else}
				{@const { style, y } = fallback(piece.char)}
				<Text x={piece.x * em} {y} text={piece.char} {style} />
			{/if}
		{/each}
	</Container>
{/if}
