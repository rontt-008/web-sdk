<script lang="ts" module>
	import { CanvasTextMetrics, ColorMatrixFilter, TextStyle, type ColorMatrix } from 'pixi.js';

	import { FONT_FAMILY } from '../game/constants';
	import { ICE_FONT, type IceGlyph } from '../game/iceFont';

	import { ICE_COLOR_ROWS, iceColorMatrix, type IceColor } from '../game/iceColors';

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
		// red ice (the red ice multipliers'), the same as color 'red'
		red?: boolean;
		// the ice in another colour (iceColors), so lines of different kinds tell apart (the start
		// screen's cards)
		color?: IceColor;
	};

	// a filter for each of the ice's other colours (iceColors: each pixel's brightness made the colour)
	const ICE_COLORS = Object.fromEntries(
		(Object.keys(ICE_COLOR_ROWS) as IceColor[]).map((color) => {
			const filter = new ColorMatrixFilter();
			filter.matrix = iceColorMatrix(color) as ColorMatrix;
			return [color, filter];
		}),
	) as Record<IceColor, ColorMatrixFilter>;

	const FALLBACK = {
		// font size and outline (em): its capitals about as tall as the glyphs' insides
		fontSize: 1.2,
		stroke: 0.12,
		outline: 0x020c27,
		// down the capitals (0 their top, 1 the baseline)
		colors: [
			{ offset: 0.05, color: 0xc5d9e4 },
			{ offset: 0.2, color: 0x9ddbfa },
			{ offset: 0.35, color: 0x59bcf8 },
			{ offset: 0.65, color: 0x7faff7 },
			{ offset: 0.8, color: 0xb197f8 },
			{ offset: 0.95, color: 0x8c4ed6 },
		],
		// a capital's height, of the font size (the UI font's, about)
		caps: 0.72,
	};

	const fallbackStyle = (em: number) =>
		new TextStyle({
			fontFamily: FONT_FAMILY,
			fontWeight: '900',
			fontSize: FALLBACK.fontSize * em,
			stroke: { color: FALLBACK.outline, width: FALLBACK.stroke * em, join: 'round' },
		});

	type Piece =
		| { glyph: true; key: string; x: number; top: number; width: number; height: number }
		| { glyph: false; char: string; x: number; width: number };

	// a line in em: each piece's place (x from the line's start, the glyphs' tops from the baseline) and
	// its width
	const iceLine = (text: string) => {
		const { pad, gap, space, glyphs } = ICE_FONT;
		const pieces: Piece[] = [];
		let pen = 0;
		for (const char of text.toUpperCase()) {
			if (char === ' ') {
				pen += space;
				continue;
			}
			const glyph = glyphs[char as IceGlyph];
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

	// how wide `text` is drawn at `size` (a capital's height, layout units), before any maxWidth: so a
	// shadow can be fitted under it (WinAmounts, IceMultipliers)
	export const iceTextWidth = (text: string, size: number) => iceLine(text).width * size;
</script>

<script lang="ts">
	import { FillGradient, type Texture } from 'pixi.js';
	import { Container, Sprite, Text } from 'pixi-svelte';

	import { getContext } from '../game/context';

	// The game's lettering (not the UI's): the user's ice font (2026-12-03: "here is the font for the gmae
	// can u cut these in to their own and use them, but not the ui only for the game itself"), each glyph
	// one picture of the sheet art-source/ice-font.py cut it into, set side by side as the sheet had them
	// (ICE_FONT: sizes and places in em, a capital's height). It has A-Z, 0-9, ! ? . , - + and the
	// currency signs the user sent (2026-12-03, "heres some currency font": $ € £ ¥ ₽ ₩ ₹ ₺). Small
	// letters are drawn as capitals; a character the font hasn't got (another currency's sign, say) is plain
	// lettering made to look like it (FALLBACK: the glyphs' colours top to bottom, sampled from the sheet,
	// and their dark outline).
	// Nothing is drawn till the sheet has loaded (assets iceFont, preloaded).

	const props: Props = $props();
	const context = getContext();

	const first = ICE_FONT.glyphs.A.key;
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

	const line = $derived(iceLine(props.text));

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
		filters={props.red ? [ICE_COLORS.red] : props.color ? [ICE_COLORS[props.color]] : []}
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
