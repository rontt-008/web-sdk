<script lang="ts" module>
	export type RockTextColour = 'gold' | 'blue' | 'pink' | 'logo' | 'stone';
</script>

<script lang="ts">
	import {
		LOGO_OUTLINE,
		LOGO_TEXT_COLORS,
		LOGO_TEXT_LOOKS,
		LOGO_TEXT_SKEW,
		fitLogoFontSize,
		logoTextStopOffset,
		type LogoTextLook,
	} from '../game/textStyles';
	import { setRockCssTiles } from '../game/rockTexture';
	import { cssColour } from '../game/bonusLook';

	type Props = {
		text: string;
		colour?: RockTextColour;
		// the font size in rem, or smaller to fit in maxWidth (rem)
		size: number;
		maxWidth?: number;
		look?: LogoTextLook;
		// how much of the rock is over it (1, all; less for small text, where its cracks break it up)
		rock?: number;
	};

	const props: Props = $props();

	// The game's rock lettering (LogoText: textStyles logoTextLayers) for the HTML menus: Germania One,
	// leaning, the same layers of the same text, back to front: a dark outline round the face and the
	// underside (round, a ring of shadows), the darker underside lower, the rim colour along the face's
	// top edges, the face's top-to-bottom fade, and the rock's tiles over it (rockTexture: its facets,
	// seams and cracks multiplied over it, the cracks' lit lips screened over it). One line.
	setRockCssTiles();

	const look = $derived(LOGO_TEXT_LOOKS[props.look ?? 'logo']);
	const colours = $derived(LOGO_TEXT_COLORS[props.colour ?? 'stone']);
	const fontSize = $derived(
		props.maxWidth === undefined
			? props.size
			: fitLogoFontSize(props.text, props.size, props.maxWidth, props.look ?? 'logo'),
	);
	const face = $derived(
		`linear-gradient(180deg, ${colours.stops
			.map(
				({ offset, color }) =>
					`${cssColour(color)} ${(logoTextStopOffset(offset) * 100).toFixed(1)}%`,
			)
			.join(', ')})`,
	);
	// the outline: copies of the text all round, half the outline's width out
	const RING = 16;
	const ring = $derived(
		Array.from({ length: RING }, (_, index) => {
			const angle = (index / RING) * Math.PI * 2;
			const reach = look.outline / 2;
			return `${(Math.cos(angle) * reach).toFixed(3)}em ${(Math.sin(angle) * reach).toFixed(3)}em 0 ${cssColour(LOGO_OUTLINE)}`;
		}).join(', '),
	);
</script>

<span
	class="rock-text"
	style:font-size="{fontSize}rem"
	style:--skew="{LOGO_TEXT_SKEW}rad"
	style:--outline={cssColour(LOGO_OUTLINE)}
	style:--ring={ring}
	style:--depth="{look.depth}em"
	style:--rim="{look.rim}em"
	style:--rim-colour={cssColour(colours.rim)}
	style:--underside={cssColour(colours.underside)}
	style:--face={face}
	style:--rock={props.rock ?? 1}
>
	<span class="outline under" aria-hidden="true">{props.text}</span>
	<span class="outline" aria-hidden="true">{props.text}</span>
	<span class="underside" aria-hidden="true">{props.text}</span>
	<span class="rim" aria-hidden="true">{props.text}</span>
	<span class="face">{props.text}</span>
	<span class="shade" aria-hidden="true">{props.text}</span>
	<span class="light" aria-hidden="true">{props.text}</span>
</span>

<style lang="scss">
	.rock-text {
		display: inline-grid;
		font-family: 'Germania One', serif;
		font-weight: bold;
		/* the line Pixi measures, so the colours' stops fall on the letters where they do on the canvas */
		line-height: 1.161;
		white-space: nowrap;
		text-align: center;
		transform: skewX(var(--skew));
		isolation: isolate;

		> * {
			grid-area: 1 / 1;
		}
	}

	.outline {
		color: var(--outline);
		text-shadow: var(--ring);
	}

	.under,
	.underside {
		transform: translateY(var(--depth));
	}

	.underside {
		color: var(--underside);
	}

	.rim {
		color: var(--rim-colour);
	}

	.face,
	.shade,
	.light {
		transform: translateY(var(--rim));
		-webkit-background-clip: text;
		background-clip: text;
		color: transparent;
	}

	.face {
		background-image: var(--face);
	}

	.shade,
	.light {
		background-size: var(--rock-tile) var(--rock-tile);
		opacity: var(--rock);
	}

	.shade {
		background-image: var(--rock-shade);
		mix-blend-mode: multiply;
	}

	.light {
		background-image: var(--rock-light);
		mix-blend-mode: screen;
	}
</style>
