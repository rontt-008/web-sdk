<script lang="ts" module>
	import { ICE_COLOR_ROWS, iceColorMatrix, type IceColor } from '../game/iceColors';

	// the ice font's sheet (art-source/ice-font.py; the frames are read from its loaded textures)
	const SHEET = new URL('../../assets/ice-font.webp', import.meta.url).href;

	// the ice's other colours as SVG filters (iceColors, as IceText's), put in the page once
	let filtersAdded = false;
	const addFilters = () => {
		if (filtersAdded || typeof document === 'undefined') return;
		filtersAdded = true;
		const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
		svg.setAttribute('aria-hidden', 'true');
		svg.setAttribute('style', 'position: absolute; width: 0; height: 0; overflow: hidden');
		svg.innerHTML = (Object.keys(ICE_COLOR_ROWS) as IceColor[])
			.map(
				(color) =>
					`<filter id="ice-color-${color}" color-interpolation-filters="sRGB">` +
					`<feColorMatrix type="matrix" values="${iceColorMatrix(color).join(' ')}"/></filter>`,
			)
			.join('');
		document.body.appendChild(svg);
	};
</script>

<script lang="ts">
	import type { Texture } from 'pixi.js';

	import { getContext } from '../game/context';
	import { FONT_FAMILY } from '../game/constants';
	import { ICE_FONT, type IceGlyph } from '../game/iceFont';

	type Props = {
		text: string;
		// a capital's height, its outline included, in rem; smaller if maxWidth asks
		size: number;
		// no wider than this, in rem
		maxWidth?: number;
		// the ice in another colour (iceColors)
		color?: IceColor;
	};

	const props: Props = $props();
	const context = getContext();

	// The game's ice lettering (IceText) in the HTML menus (the buy bonus menu's cards, IceBonusCard): each
	// glyph a box showing its part of the font's sheet, set side by side as IceText sets them (ICE_FONT, in
	// em: the font size here is a capital's height). Where on the sheet each glyph is comes from its loaded
	// texture (assets iceFont, preloaded), so nothing shows before the game has loaded. A character the font
	// hasn't got is the UI font made icy (as IceText's fallback).
	const FALLBACK = { fontSize: 1.2, width: 0.62 };

	addFilters();

	type Piece =
		| {
				glyph: true;
				x: number;
				top: number;
				width: number;
				height: number;
				size: string;
				position: string;
		  }
		| { glyph: false; char: string; x: number };

	const loaded = $derived(!!context.stateApp.loadedAssets?.[ICE_FONT.glyphs.A.key]);

	const line = $derived.by(() => {
		const { pad, gap, space, glyphs } = ICE_FONT;
		const pieces: Piece[] = [];
		let pen = 0;
		if (!loaded) return { pieces, width: 0 };
		for (const char of props.text.toUpperCase()) {
			if (char === ' ') {
				pen += space;
				continue;
			}
			const glyph = glyphs[char as IceGlyph];
			const texture = glyph && (context.stateApp.loadedAssets[glyph.key] as Texture | undefined);
			if (glyph && texture) {
				// its frame on the sheet: the sheet's size and its corner as CSS background percentages
				const { x, y, width, height } = texture.frame;
				const sheet = { width: texture.source.width, height: texture.source.height };
				pieces.push({
					glyph: true,
					x: pen - pad,
					top: glyph.top,
					width: glyph.width,
					height: glyph.height,
					size: `${(sheet.width / width) * 100}% ${(sheet.height / height) * 100}%`,
					position: `${(x / Math.max(1, sheet.width - width)) * 100}% ${(y / Math.max(1, sheet.height - height)) * 100}%`,
				});
				pen += glyph.width - 2 * pad + gap;
			} else {
				pieces.push({ glyph: false, char, x: pen });
				pen += FALLBACK.fontSize * FALLBACK.width + gap;
			}
		}
		return { pieces, width: Math.max(0, pen - (pieces.length ? gap : 0)) };
	});

	// rem per em
	const em = $derived(
		props.maxWidth && line.width * props.size > props.maxWidth
			? props.maxWidth / line.width
			: props.size,
	);
</script>

<!-- a capital's height tall, its baseline at the bottom -->
<span
	class="ice-text"
	role="img"
	aria-label={props.text}
	style:font-size="{em}rem"
	style:width="{line.width}em"
	style:filter={props.color ? `url(#ice-color-${props.color})` : undefined}
>
	{#each line.pieces as piece, index (index)}
		{#if piece.glyph}
			<span
				class="glyph"
				style:left="{piece.x}em"
				style:top="{1 + piece.top}em"
				style:width="{piece.width}em"
				style:height="{piece.height}em"
				style:background-image="url({SHEET})"
				style:background-size={piece.size}
				style:background-position={piece.position}
			></span>
		{:else}
			<span
				class="fallback"
				style:left="{piece.x / FALLBACK.fontSize}em"
				style:font-size="{FALLBACK.fontSize}em"
				style:font-family={FONT_FAMILY}>{piece.char}</span
			>
		{/if}
	{/each}
</span>

<style lang="scss">
	.ice-text {
		position: relative;
		display: inline-block;
		height: 1em;
		vertical-align: bottom;
		line-height: 1;
	}

	.glyph,
	.fallback {
		position: absolute;
	}

	.glyph {
		background-repeat: no-repeat;
	}

	/* its baseline on the line's, in the glyphs' light blue with their navy outline */
	.fallback {
		bottom: -0.04em;
		font-weight: 900;
		line-height: 1;
		color: #9ddbfa;
		-webkit-text-stroke: 0.1em #020c27;
		paint-order: stroke fill;
	}
</style>
