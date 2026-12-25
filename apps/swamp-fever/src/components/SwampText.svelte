<script lang="ts" module>
	import {
		CanvasSource,
		defaultFilterVert,
		Filter,
		GlProgram,
		Texture,
		type ICanvas,
	} from 'pixi.js';
	import { UI_FONT_FAMILY } from 'constants-shared/fonts';

	import { SWAMP_FONT, type SwampGlyph } from '../game/swampFont';

	export type Props = {
		text: string;
		// a capital's height, its outline and side included (layout units); smaller if maxWidth asks
		size: number;
		x?: number;
		y?: number;
		// the point of the line at (x, y): x across its width, y down a capital's height (0 its top, 1 the line they
		// stand on; 0.5 the middle of the capitals, the default)
		anchor?: number | { x: number; y: number };
		// no wider than this (drawn smaller to fit)
		maxWidth?: number;
		alpha?: number;
		// another colour than the font's own gold (SWAMP_COLORS)
		color?: SwampColor;
	};

	// The lettering in other colours: each pixel by how light it is, along these, in the order of the font's own: its
	// outline, its side, its face's lower edge, the face and its upper edge (LIGHTS: how light those are in it).
	const LIGHTS = [0.09, 0.2, 0.6, 0.79, 0.91];
	const SWAMP_COLORS = {
		green: [0x0b2205, 0x1e5210, 0x3f9e26, 0x7fe046, 0xeaffc8],
		blue: [0x06152e, 0x0f3b7a, 0x1f7ae0, 0x58beff, 0xe0f5ff],
		purple: [0x190632, 0x43147f, 0x8a38e0, 0xc084ff, 0xf3e2ff],
		pink: [0x2e0520, 0x7a1055, 0xe0309a, 0xff7cc8, 0xffe0f2],
		red: [0x2a0404, 0x740c0c, 0xcc1a1a, 0xff5140, 0xffd2ba],
		white: [0x3a1402, 0xa34a06, 0xffb81c, 0xfff6cf, 0xffffff],
	};
	export type SwampColor = keyof typeof SWAMP_COLORS;

	// (WebGL only: the game asks Pixi for WebGL, InitialiseApplication. Drawn at the screen's resolution: a filter's own is
	// 1, blurry on phones.)
	const filters = new Map<SwampColor, Filter>();
	const colorFilter = (color: SwampColor) => {
		if (filters.has(color)) return filters.get(color)!;
		const colors = SWAMP_COLORS[color].map(
			(hex) =>
				`vec3(${[16, 8, 0].map((shift) => (((hex >> shift) & 255) / 255).toFixed(4)).join(', ')})`,
		);
		const steps = LIGHTS.slice(1).map((light, i) => {
			const from = LIGHTS[i];
			return `c = mix(c, ${colors[i + 1]}, clamp((l - ${from.toFixed(4)}) / ${(light - from).toFixed(4)}, 0.0, 1.0));`;
		});
		const filter = new Filter({
			glProgram: GlProgram.from({
				vertex: defaultFilterVert,
				fragment: `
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
    vec3 c = ${colors[0]};
    ${steps.join('\n    ')}
    finalColor = vec4(c * color.a, color.a);
}
`,
				name: `swamp-text-${color}`,
			}),
			resources: {},
			resolution: 'inherit',
		});
		filters.set(color, filter);
		return filter;
	};

	// a character: its picture (a frame of the sheet, or drawn here), and its measures in em (SWAMP_FONT)
	type Glyph = {
		key?: string;
		texture?: Texture;
		pad: number;
		width: number;
		height: number;
		top: number;
		left: readonly number[];
		right: readonly number[];
	};

	// Between two characters, em. They are set by their shapes: as close as their nearest edges, strip by strip
	// (`left` and `right`), come to `gap` (negative: their outlines run into one), but no more than `tuck` closer
	// than their boxes would be.
	const SPACING = { gap: -0.035, tuck: 0.2, space: 0.36 };

	// The characters the user's picture hasn't got (the currencies' signs, . , / and the like), drawn to look like it:
	// the UI's chunky font, leaning, with the letters' cream upper edge, gold face, orange lower edge, brown side (going
	// right and down) and dark outline. Colours and thicknesses (em) as measured in the picture.
	const DRAWN = {
		px: 192,
		font: `'Lilita One', ${UI_FONT_FAMILY}`,
		// its capitals' faces: how tall, and how far over the line they stand
		face: 0.82,
		rise: 0.12,
		lean: 0.1,
		bolder: 0.014,
		outline: 0.032,
		side: { x: 0.06, y: 0.075 },
		upper: 0.03,
		lower: 0.05,
		colors: {
			outline: '#2e1006',
			side: '#5c260d',
			cream: '#fae8b8',
			gold: '#fcc45b',
			orange: '#e8881c',
		},
	};

	const newCanvas = (width: number, height: number) => {
		const canvas = document.createElement('canvas');
		canvas.width = width;
		canvas.height = height;
		return { canvas, context: canvas.getContext('2d', { willReadFrequently: true })! };
	};

	const drawGlyph = (char: string): Glyph => {
		const { px, colors, side } = DRAWN;
		const measure = newCanvas(1, 1).context;
		measure.font = `400 100px ${DRAWN.font}`;
		const caps = measure.measureText('H').actualBoundingBoxAscent / 100;
		const font = `400 ${(DRAWN.face * px) / caps}px ${DRAWN.font}`;
		measure.font = font;
		const own = measure.measureText(char);

		// the canvas just takes it with its lean, outline and side (`room`), its own start at `start` and the line at
		// `line` (a whole px)
		const room = 0.16 * px;
		const line = Math.ceil(own.actualBoundingBoxAscent + room);
		const start = own.actualBoundingBoxLeft + 0.3 * px;
		const width = Math.ceil(start + own.actualBoundingBoxRight + 0.3 * px);
		const height = Math.ceil(line + Math.max(0, own.actualBoundingBoxDescent) + room);

		// the character in one colour, `grow` bigger all round
		const shape = (color: string, grow: number) => {
			const { canvas, context } = newCanvas(width, height);
			context.font = font;
			context.fillStyle = context.strokeStyle = color;
			context.lineJoin = 'round';
			context.lineWidth = 2 * grow * px;
			context.setTransform(1, 0, -DRAWN.lean, 1, start, line - DRAWN.rise * px);
			context.strokeText(char, 0, 0);
			context.fillText(char, 0, 0);
			return canvas;
		};

		const { canvas, context } = newCanvas(width, height);
		// the outline round the face and its side, then the side
		const steps = Math.ceil((side.y * px) / 2);
		for (const layer of [
			shape(colors.outline, DRAWN.bolder + DRAWN.outline),
			shape(colors.side, DRAWN.bolder),
		])
			for (let step = 0; step <= steps; step++)
				context.drawImage(layer, (side.x * px * step) / steps, (side.y * px * step) / steps);

		// the face: cream, orange but for its upper edges, gold but for its lower ones too
		const gold = shape(colors.gold, DRAWN.bolder);
		const middle = newCanvas(width, height);
		middle.context.drawImage(gold, DRAWN.upper * 0.3 * px, DRAWN.upper * px);
		middle.context.globalCompositeOperation = 'source-in';
		middle.context.drawImage(gold, 0, -DRAWN.lower * px);
		const face = newCanvas(width, height);
		face.context.drawImage(shape(colors.cream, DRAWN.bolder), 0, 0);
		face.context.globalCompositeOperation = 'source-atop';
		face.context.drawImage(
			shape(colors.orange, DRAWN.bolder),
			DRAWN.upper * 0.3 * px,
			DRAWN.upper * px,
		);
		face.context.drawImage(middle.canvas, 0, 0);
		context.drawImage(face.canvas, 0, 0);

		// measured as swamp-font.py measures the picture's
		const pixels = context.getImageData(0, 0, width, height).data;
		const solid = (x: number, y: number) => pixels[(y * width + x) * 4 + 3] >= 128;
		const starts: number[] = [];
		const ends: number[] = [];
		for (let y = 0; y < height; y++) {
			let from = width;
			let to = -1;
			for (let x = 0; x < width; x++)
				if (solid(x, y)) {
					from = Math.min(from, x);
					to = x;
				}
			starts.push(from);
			ends.push(to);
		}
		const first = ends.findIndex((end) => end >= 0);
		const strips = SWAMP_FONT.glyphs.A.left.length;
		if (first < 0) {
			const none = Array(strips).fill(0);
			return { pad: 0, width: 0, height: 0, top: -1, left: none, right: none };
		}
		const last = ends.findLastIndex((end) => end >= 0);
		const x0 = Math.min(...starts);
		const x1 = Math.max(...ends);
		const left: number[] = [];
		const right: number[] = [];
		for (let strip = 0; strip < strips; strip++) {
			const at = (share: number) =>
				Math.round(Math.min(last, Math.max(first, line - px + share * px)));
			const from = at(strip / strips);
			const to = Math.max(from + 1, at((strip + 1) / strips));
			left.push((Math.min(...starts.slice(from, to)) - x0) / px);
			right.push((x1 - Math.max(...ends.slice(from, to))) / px);
		}

		const pad = 3;
		const box = { width: x1 - x0 + 1 + 2 * pad, height: last - first + 1 + 2 * pad };
		const cut = newCanvas(box.width, box.height);
		cut.context.drawImage(canvas, pad - x0, pad - first);
		return {
			texture: new Texture({
				source: new CanvasSource({
					// (Pixi's own type leaves out what an HTML canvas has more)
					resource: cut.canvas as unknown as ICanvas,
					autoGenerateMipmaps: true,
				}),
			}),
			pad: pad / px,
			width: box.width / px,
			height: box.height / px,
			top: (first - pad - line) / px,
			left,
			right,
		};
	};

	const drawn = new Map<string, Glyph>();
	const getGlyph = (char: string): Glyph => {
		if (char in SWAMP_FONT.glyphs)
			return { ...SWAMP_FONT.glyphs[char as SwampGlyph], pad: SWAMP_FONT.pad };
		if (!drawn.has(char)) drawn.set(char, drawGlyph(char));
		return drawn.get(char)!;
	};

	// Draws the characters of `text` the picture hasn't got before they are needed, a moment apart: it takes a slow
	// phone a tenth of a second each, which would hold up the first win. (Once the UI's font has loaded: LoadingScreen.)
	export const prepareSwampText = async (text: string) => {
		for (const char of new Set(text.toUpperCase().replace(/\s/g, ''))) {
			if (char in SWAMP_FONT.glyphs || drawn.has(char)) continue;
			await new Promise((resolve) => setTimeout(resolve, 60));
			getGlyph(char);
		}
	};

	// how far `next`'s box starts after `glyph`'s
	const advance = (glyph: Glyph, next: Glyph) => {
		const box = glyph.width - 2 * glyph.pad;
		let nearest = -Infinity;
		glyph.right.forEach((right, strip) => {
			// (the strips beside it too: an edge there is just as near)
			for (const beside of [strip - 1, strip, strip + 1]) {
				if (next.left[beside] !== undefined)
					nearest = Math.max(nearest, box - right - next.left[beside]);
			}
		});
		return Math.max(nearest, box - SPACING.tuck) + SPACING.gap;
	};

	// a line in em: each picture's place (x from the line's start) and the line's width
	const swampLine = (text: string) => {
		const pieces: { glyph: Glyph; x: number }[] = [];
		let x = 0;
		let previous: Glyph | undefined;
		for (const char of text.toUpperCase()) {
			// (a no-break space too: amounts have them)
			if (/\s/.test(char)) {
				if (previous) x += previous.width - 2 * previous.pad;
				x += SPACING.space;
				previous = undefined;
				continue;
			}
			const glyph = getGlyph(char);
			if (previous) x += advance(previous, glyph);
			pieces.push({ glyph, x: x - glyph.pad });
			previous = glyph;
		}
		return { pieces, width: x + (previous ? previous.width - 2 * previous.pad : 0) };
	};

	// how wide `text` is drawn at `size`, before any maxWidth
	export const swampTextWidth = (text: string, size: number) => swampLine(text).width * size;
</script>

<script lang="ts">
	import { BaseSprite, Container, Sprite } from 'pixi-svelte';

	import { getContext } from '../game/context';

	// The game's lettering (not the UI's): the user's wooden font (2026-12-22: "this is the font of the game ... use when
	// needed like showing wins and the text on coming wilds"), each character a picture of the sheet
	// art-source/swamp-font.py cut it into. It has A-Z and 0-9; small letters are drawn as capitals (a wild's x2 is an X
	// and a 2), and what it hasn't got is drawn to look like it (DRAWN). Nothing is drawn till the game's assets have
	// loaded: the sheet (assets swampFont) and the UI's font.

	const props: Props = $props();
	const context = getContext();

	const loaded = $derived(context.stateApp.loaded);

	// the sheet is drawn at many sizes, so it gets mipmaps (before it is first drawn, when Pixi makes them as it
	// uploads it)
	$effect.pre(() => {
		if (!loaded) return;
		const source = (context.stateApp.loadedAssets[SWAMP_FONT.glyphs.A.key] as Texture).source;
		if (!source.autoGenerateMipmaps) {
			source.autoGenerateMipmaps = true;
			source.mipLevelCount = Math.floor(Math.log2(Math.max(source.width, source.height))) + 1;
			source.updateMipmaps();
		}
	});

	const line = $derived(loaded ? swampLine(props.text) : { pieces: [], width: 0 });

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
</script>

{#if line.pieces.length}
	<Container
		x={(props.x ?? 0) - anchor.x * line.width * em}
		y={(props.y ?? 0) + (1 - anchor.y) * em}
		alpha={props.alpha ?? 1}
		filters={props.color ? [colorFilter(props.color)] : []}
	>
		{#each line.pieces as { glyph, x }, index (index)}
			{@const place = {
				x: x * em,
				y: glyph.top * em,
				width: glyph.width * em,
				height: glyph.height * em,
			}}
			{#if glyph.key}
				<Sprite key={glyph.key} {...place} />
			{:else if glyph.texture}
				<BaseSprite texture={glyph.texture} {...place} />
			{/if}
		{/each}
	</Container>
{/if}
