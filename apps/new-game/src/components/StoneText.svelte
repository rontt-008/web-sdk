<script lang="ts" module>
	import {
		CanvasTextMetrics,
		ColorMatrixFilter,
		defaultFilterVert,
		Filter,
		GlProgram,
		TextStyle,
		type ColorMatrix,
	} from 'pixi.js';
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
	// - orange, red (the big win's names, BigWin, as autumn leaves): a light orange top to a deep orange,
	//   a coral top to a deep red; their outlines a dark red brown
	// - autumn, cream, green, purple, gold (STONE_RAMPS: more than one colour in each letter)
	export type StoneColor = 'yellow' | 'orange' | 'red' | StoneRampColor;
	type StoneMatrixColor = Exclude<StoneColor, StoneRampColor>;
	const STONE_COLOR_ROWS: Record<StoneMatrixColor, [number, number][]> = {
		yellow: [
			[1.6, 0.16],
			[1.4, 0.06],
			[0.2, 0],
		],
		orange: [
			[1.5, 0.2],
			[0.95, 0.02],
			[0.15, 0],
		],
		red: [
			[1.4, 0.12],
			[0.45, 0],
			[0.3, 0],
		],
	};
	// The stone through a colour ramp: each pixel's brightness L (as above) picks its colour from stops
	// [L, colour] (a gradient map; a matrix can only scale L). The glyphs' light tops, darker bottoms and dark
	// outline so get colours of their own.
	// - autumn (the free spins count under the logo, FreeSpinCounter; the user, 2026-12-18: "use more
	//   colors in the font"): the logo's colours, a light yellow top through orange to a red-orange bottom,
	//   the outline a dark red brown
	// - cream (the free spins count on its wooden sign since 2026-12-19, the user: "change the spin counters
	//   font color its hard to see": autumn's oranges on the brown wood): a warm white top to a light tan
	//   bottom, the outline a dark brown
	// - green, purple, gold (the big win's names, BigWin: a colour for each level, the user, 2026-12-19:
	//   "make sure the win font and numbers are different colors depending how big the win is"): moss green,
	//   violet, and gold going white hot at the top
	// - white (the big win's amount, the user, 2026-12-19: "change the number to white the text can have
	//   many colors"): white down to a light grey at the bottom, the outline near black
	// (the stone's lightness: its outline about 0.03, its insides 0.42 at the bottom to 0.72 at the top)
	type StoneRampColor = 'autumn' | 'cream' | 'white' | 'green' | 'purple' | 'gold';
	const STONE_RAMPS: Record<StoneRampColor, [number, number][]> = {
		autumn: [
			[0, 0x1c0805],
			[0.12, 0x50120a],
			[0.38, 0xcd301c],
			[0.5, 0xf06e26],
			[0.6, 0xfcbe37],
			[0.75, 0xffec78],
			[1, 0xfffcdc],
		],
		cream: [
			[0, 0x120a06],
			[0.12, 0x3a2614],
			[0.4, 0xdcc9a6],
			[0.55, 0xf3e8cf],
			[0.7, 0xfffaec],
			[1, 0xffffff],
		],
		white: [
			[0, 0x0a0a0c],
			[0.12, 0x2a2a30],
			[0.4, 0xe4e4ea],
			[0.55, 0xf5f5f8],
			[0.68, 0xffffff],
			[1, 0xffffff],
		],
		green: [
			[0, 0x061204],
			[0.12, 0x173d0c],
			[0.4, 0x46a828],
			[0.55, 0x7ad646],
			[0.7, 0xc2f488],
			[1, 0xf4ffe0],
		],
		purple: [
			[0, 0x10061a],
			[0.12, 0x3a1360],
			[0.4, 0x8a3ddc],
			[0.55, 0xb27aff],
			[0.7, 0xdcc2ff],
			[1, 0xfaf2ff],
		],
		gold: [
			[0, 0x1a0e02],
			[0.12, 0x5a3606],
			[0.4, 0xd08c12],
			[0.55, 0xffc63a],
			[0.66, 0xfff09a],
			[0.78, 0xffffff],
			[1, 0xffffff],
		],
	};

	// (WebGL only: the game asks Pixi for WebGL, InitialiseApplication)
	const rampFilter = (color: StoneRampColor) => {
		const stops = STONE_RAMPS[color];
		const glsl = (value: number) => value.toFixed(4);
		const rgb = (hex: number) =>
			`vec3(${[16, 8, 0].map((shift) => glsl(((hex >> shift) & 255) / 255)).join(', ')})`;
		const steps = stops
			.slice(1)
			.map(
				([at, hex], index) =>
					`c = mix(c, ${rgb(hex)}, clamp((l - ${glsl(stops[index][0])}) / ${glsl(at - stops[index][0])}, 0.0, 1.0));`,
			)
			.join('\n');
		const fragment = `
in vec2 vTextureCoord;
out vec4 finalColor;
uniform sampler2D uTexture;

void main()
{
    vec4 color = texture(uTexture, vTextureCoord);
    if (color.a <= 0.0) {
        finalColor = color;
        return;
    }
    float l = dot(color.rgb / color.a, vec3(0.3, 0.59, 0.11));
    vec3 c = ${rgb(stops[0][1])};
    ${steps}
    finalColor = vec4(c * color.a, color.a);
}
`;
		return new Filter({
			glProgram: GlProgram.from({
				vertex: defaultFilterVert,
				fragment,
				name: `stone-ramp-${color}`,
			}),
			resources: {},
			resolution: 'inherit',
		});
	};

	// (drawn at the screen's resolution: a filter's own is 1, blurry on phones)
	const STONE_COLORS = {
		...Object.fromEntries(
			(Object.keys(STONE_COLOR_ROWS) as StoneMatrixColor[]).map((color) => {
				const filter = new ColorMatrixFilter({ resolution: 'inherit' });
				filter.matrix = [
					...STONE_COLOR_ROWS[color].flatMap(([k, add]) => [0.3 * k, 0.59 * k, 0.11 * k, 0, add]),
					...[0, 0, 0, 1, 0],
				] as ColorMatrix;
				return [color, filter];
			}),
		),
		...Object.fromEntries(
			(Object.keys(STONE_RAMPS) as StoneRampColor[]).map((color) => [color, rampFilter(color)]),
		),
	} as Record<StoneColor, Filter>;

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
