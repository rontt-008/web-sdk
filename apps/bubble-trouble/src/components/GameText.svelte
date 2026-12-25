<script lang="ts" module>
	import { CanvasSource, Texture, type ICanvas } from 'pixi.js';
	import { UI_FONT_FAMILY } from 'constants-shared/fonts';

	import { GAME_FONT, type FontGlyph } from '../game/gameFont';

	export type Props = {
		text: string;
		// a capital's height, its outline included (layout units); smaller if maxWidth asks
		size: number;
		x?: number;
		y?: number;
		// the point of the line at (x, y): x across its width, y down a capital's height (0 its top, 1 the line they
		// stand on; 0.5 the middle of the capitals, the default)
		anchor?: number | { x: number; y: number };
		// no wider than this (drawn smaller to fit)
		maxWidth?: number;
		alpha?: number;
		// another colour than its own blue (TEXT_COLORS)
		color?: TextColor;
		// drawn from pictures twice as sharp: for one far bigger than most
		sharp?: boolean;
		// moves each character on its own, by where it is in the line (-1 its start to 1 its end): down by `y` capitals, turned
		// by `rotation`
		move?: (place: number) => { y: number; rotation: number };
	};

	// its colours, from the back: outline, side, face, the face's two lighter bands, shine. Blue is the font's own finish, the
	// others the same in another colour
	const OUTLINE = GAME_FONT.colors[0];
	const TEXT_COLORS = {
		blue: GAME_FONT.colors,
		yellow: [OUTLINE, '#c25500', '#ff9f1a', '#ffc93c', '#ffec94', '#ffffff'],
		green: [OUTLINE, '#0b7a3c', '#2cc152', '#6fe04e', '#c4f98e', '#ffffff'],
		purple: [OUTLINE, '#4d22b5', '#8a50f3', '#b17eff', '#dec6ff', '#ffffff'],
		pink: [OUTLINE, '#a5157a', '#ef46aa', '#ff7cc8', '#ffc4e8', '#ffffff'],
		red: [OUTLINE, '#970f2e', '#ee2f45', '#ff6257', '#ffb09a', '#ffffff'],
		white: [OUTLINE, '#7d9cc6', '#c9def4', '#eaf5ff', '#ffffff', '#ffffff'],
	};
	export type TextColor = keyof typeof TEXT_COLORS;
	const OWN_COLOR: TextColor = 'blue';

	const { capital, side, bands, space, glyphs } = GAME_FONT;
	// a capital's height in the font's units, and in the px it is drawn at
	const CAPITAL = capital.bottom - capital.top;
	const DRAWN_PX = 160;

	// What the font doesn't have (other currencies' signs, accents) is the UI's Lilita One in the same finish: its capitals as
	// tall as the font's, in the font's outline and with its room at the sides
	const OTHER = { font: `'Lilita One', ${UI_FONT_FAMILY}`, capital: 766, outline: 44, side: 50 };

	// a character in the font's units: how wide it is set, its box, its outline included, and how its parts are drawn
	type Shape = {
		advance: number;
		box: number[];
		draw: (context: CanvasRenderingContext2D, part: 'outline' | 'face' | 'shine') => void;
	};

	const fontShape = ({ advance, box, ...paths }: FontGlyph): Shape => ({
		advance,
		box,
		draw: (context, part) => context.fill(new Path2D(paths[part])),
	});

	const measure = document.createElement('canvas').getContext('2d')!;
	const otherShape = (char: string): Shape => {
		measure.font = `400 1000px ${OTHER.font}`;
		const px = (1000 * OTHER.capital) / measure.measureText('H').actualBoundingBoxAscent;
		const font = `400 ${px}px ${OTHER.font}`;
		measure.font = font;
		const own = measure.measureText(char);
		const x = OTHER.side + own.actualBoundingBoxLeft;
		const right = x + own.actualBoundingBoxRight;
		return {
			advance: right + OTHER.side,
			box: [
				OTHER.side - OTHER.outline,
				-own.actualBoundingBoxAscent - OTHER.outline,
				right + OTHER.outline,
				own.actualBoundingBoxDescent + side + OTHER.outline,
			],
			draw: (context, part) => {
				context.font = font;
				if (part === 'face') context.fillText(char, x, 0);
				if (part !== 'outline') return;
				context.lineJoin = 'round';
				context.lineWidth = 2 * OTHER.outline;
				context.strokeStyle = context.fillStyle;
				for (const y of [0, side]) {
					context.strokeText(char, x, y);
					context.fillText(char, x, y);
				}
			},
		};
	};

	const shapes = new Map<string, Shape>();
	const getShape = (char: string): Shape => {
		// (the font has a straight apostrophe only)
		const own = glyphs[char === '\u2019' ? "'" : char];
		if (!shapes.has(char)) shapes.set(char, own ? fontShape(own) : otherShape(char));
		return shapes.get(char)!;
	};

	// a character's picture, and its box on it in the font's units
	type Glyph = { texture: Texture; x: number; y: number; width: number; height: number };

	const drawGlyph = (char: string, color: TextColor, px: number): Glyph => {
		const { box, draw } = getShape(char);
		const scale = px / CAPITAL;
		// (an empty px round it, so its edges stay soft)
		const canvas = document.createElement('canvas');
		canvas.width = Math.ceil((box[2] - box[0]) * scale) + 2;
		canvas.height = Math.ceil((box[3] - box[1]) * scale) + 2;
		const context = canvas.getContext('2d')!;
		context.setTransform(scale, 0, 0, scale, 1 - box[0] * scale, 1 - box[1] * scale);
		const [outline, under, face, ...lighter] = TEXT_COLORS[color];
		const shine = lighter.pop()!;

		context.fillStyle = outline;
		draw(context, 'outline');
		context.save();
		context.translate(0, side);
		context.fillStyle = under;
		draw(context, 'face');
		context.restore();
		context.fillStyle = face;
		draw(context, 'face');
		lighter.forEach((band, index) => {
			context.save();
			context.beginPath();
			context.rect(box[0], box[1], box[2] - box[0], bands[index] - box[1]);
			context.clip();
			context.fillStyle = band;
			draw(context, 'face');
			context.restore();
		});
		context.fillStyle = shine;
		draw(context, 'shine');

		return {
			texture: new Texture({
				source: new CanvasSource({
					// (Pixi's own type leaves out what an HTML canvas has more)
					resource: canvas as unknown as ICanvas,
					autoGenerateMipmaps: true,
				}),
			}),
			x: box[0] - 1 / scale,
			y: box[1] - 1 / scale,
			width: canvas.width / scale,
			height: canvas.height / scale,
		};
	};

	const drawn = new Map<string, Glyph>();
	const getGlyph = (char: string, color: TextColor, px: number): Glyph => {
		const key = `${color} ${px} ${char}`;
		if (!drawn.has(key)) drawn.set(key, drawGlyph(char, color, px));
		return drawn.get(key)!;
	};

	// a line in the font's units: each character's place (x from the line's start) and the line's width
	const setLine = (text: string) => {
		const characters: { char: string; x: number }[] = [];
		let x = 0;
		for (const char of text.toUpperCase()) {
			// (a no-break space too: amounts have them)
			if (/\s/.test(char)) {
				x += space;
				continue;
			}
			characters.push({ char, x });
			x += getShape(char).advance;
		}
		return { characters, width: x };
	};

	// how wide `text` is drawn at `size`, before any maxWidth
	export const gameTextWidth = (text: string, size: number) =>
		(setLine(text).width / CAPITAL) * size;
</script>

<script lang="ts">
	import { BaseSprite, Container } from 'pixi-svelte';

	// The game's lettering (not the UI's): the user's own font, Bubble Trouble Reef (gameFont, art-source/game-font.py), in its
	// blue finish or the same in another colour; it has capitals only, so small letters are drawn as those. A picture a
	// character, drawn once from its shapes (an amount counting up only moves them round).

	const props: Props = $props();

	const line = $derived(setLine(props.text));
	const pieces = $derived(
		line.characters.map(({ char, x }) => ({
			x,
			glyph: getGlyph(char, props.color ?? OWN_COLOR, props.sharp ? 2 * DRAWN_PX : DRAWN_PX),
		})),
	);

	// layout units in one of the font's
	const unit = $derived(
		Math.min(props.size / CAPITAL, (props.maxWidth ?? Infinity) / Math.max(1, line.width)),
	);
	// each picture's middle, size and turn, in layout units
	const moved = $derived(
		pieces.map(({ glyph, x }) => {
			const middle = x + glyph.x + glyph.width / 2;
			const { y, rotation } = props.move?.((2 * middle) / line.width - 1) ?? { y: 0, rotation: 0 };
			return {
				texture: glyph.texture,
				x: middle * unit,
				y: (glyph.y + glyph.height / 2 + y * CAPITAL) * unit,
				width: glyph.width * unit,
				height: glyph.height * unit,
				rotation,
			};
		}),
	);
	const anchor = $derived(
		typeof props.anchor === 'object'
			? props.anchor
			: { x: props.anchor ?? 0.5, y: props.anchor ?? 0.5 },
	);
</script>

<Container
	x={(props.x ?? 0) - anchor.x * line.width * unit}
	y={(props.y ?? 0) - (capital.top + anchor.y * CAPITAL) * unit}
	alpha={props.alpha ?? 1}
>
	{#each moved as piece, index (index)}
		<BaseSprite {...piece} anchor={0.5} />
	{/each}
</Container>
