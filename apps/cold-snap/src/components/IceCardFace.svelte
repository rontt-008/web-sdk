<script lang="ts" module>
	// The user's square ice card (static/assets/bonus-card.webp, art-source/ice-cards.py): an ice frame
	// round a blue panel, 520 x 546, the panel's edges this far in from each side (px, as ice-cards.py
	// prints them).
	const ART = {
		src: new URL('../../assets/bonus-card.webp', import.meta.url).href,
		width: 520,
		height: 546,
		slice: { top: 49, right: 45, bottom: 48, left: 42 },
	};
</script>

<script lang="ts">
	import type { IceColor } from '../game/iceColors';
	import BonusEmblem from './BonusEmblem.svelte';
	import IceTextHtml from './IceTextHtml.svelte';

	type Props = {
		// the bonus's bet mode (its emblem)
		mode: string;
		title: string;
		// what it does, under its emblem: one short line, big (the menu), or the dialog's fuller words,
		// smaller (`long`: the confirm card)
		description: string;
		long?: boolean;
		// instead of the words, a line each, the name in its colour and the value white (the mystery
		// bonus's chances); with iceColor the name is in the ice font in that colour
		lines?: { name: string; value: string; color: string; iceColor?: IceColor }[];
		price: string;
		// a small line under the price (PER SPIN on the confirm card of a mode switched on)
		priceNote?: string;
		button: string;
		// switched on (gold) rather than bought (light blue)
		activate: boolean;
		onpress: () => void;
		disabled?: boolean;
		// faded: the balance doesn't cover it
		unavailable?: boolean;
		// how big, 1 being the buy menu's card (its sizes in rem times this)
		size?: number;
		'data-test'?: string;
	};

	const props: Props = $props();

	// A bonus on the user's square ice card, as the buy bonus menu (IceBonusCard) and its confirm dialog
	// (IceConfirmCard) show it: its name in the ice font (gold for the ones switched on, as their buttons;
	// ice for the ones bought), what it brings in the game's symbols (BonusEmblem), what it does, its
	// price in snow white and its button. The frame is a border image, its edges as thick as the art's at
	// HEIGHT, the card WIDTH wide (a little wider than the art, its top and bottom edges stretched, so the
	// words have room and can be bigger: the user, 2026-12-05, "i need these to be bigger u can read the
	// text"); the panel grows if what is on it needs more room. Lengths in em: 1 em is `size` rem.
	const WIDTH = 18;
	const HEIGHT = 16.3;
	const EM_PER_PX = HEIGHT / ART.height;
	const { top, right, bottom, left } = ART.slice;
	const PANEL = WIDTH - (left + right) * EM_PER_PX;
	const em = (px: number) => `${(px * EM_PER_PX).toFixed(4)}em`;
	const s = $derived(props.size ?? 1);
</script>

<div
	class="ice-card"
	class:activate={props.activate}
	class:unavailable={props.unavailable}
	class:long={props.long}
	style:font-size="{s}rem"
	style:width="{WIDTH}em"
	style:min-height="{HEIGHT}em"
	style:border-image-source="url({ART.src})"
	style:border-image-slice="{top} {right} {bottom} {left} fill"
	style:border-width={[top, right, bottom, left].map(em).join(' ')}
>
	<div class="title">
		<IceTextHtml
			text={props.title}
			size={1.8 * s}
			maxWidth={(PANEL - 0.6) * s}
			color={props.activate ? 'gold' : undefined}
		/>
	</div>

	<div class="emblem">
		<BonusEmblem mode={props.mode} size={4 * s} />
	</div>

	{#if props.lines}
		<dl class="lines">
			{#each props.lines as line}
				<div>
					{#if line.iceColor}
						<dt class="ice-name" aria-label={line.name}>
							<IceTextHtml
								text={line.name}
								size={0.95 * s}
								maxWidth={(PANEL * 0.9 - 3.2) * s}
								color={line.iceColor}
							/>
						</dt>
					{:else}
						<dt style:color={line.color}>{line.name}</dt>
					{/if}
					<dd>{line.value}</dd>
				</div>
			{/each}
		</dl>
	{:else}
		<p class="description">{props.description}</p>
	{/if}

	<span class="fill"></span>
	<div class="price">
		<IceTextHtml text={props.price} size={2 * s} maxWidth={(PANEL - 1) * s} color="snow" />
	</div>
	{#if props.priceNote}
		<span class="price-note">{props.priceNote}</span>
	{/if}
	<button
		class="press"
		data-test={props['data-test']}
		onclick={props.onpress}
		disabled={props.disabled}>{props.button}</button
	>
</div>

<style lang="scss">
	.ice-card {
		box-sizing: border-box;
		display: flex;
		flex-direction: column;
		align-items: center;
		border-style: solid;
		border-image-repeat: stretch;
		padding: 0.3em 0.3em 0.35em;
		text-align: center;
		filter: drop-shadow(0 0.45em 0.55em rgba(0, 0, 0, 0.55));
	}

	.unavailable {
		opacity: 0.6;
	}

	.title {
		display: flex;
		justify-content: center;
		margin-top: 0.1em;
	}

	.emblem {
		margin-top: 0.25em;
	}

	/* one short line, big */
	.description {
		margin: 0.2em 0 0;
		max-width: 96%;
		font-size: 1.25em;
		font-weight: 700;
		line-height: 1.22;
		text-wrap: balance;
		white-space: pre-line;
		color: #eef7ff;
		text-shadow: 0 0.08em 0 rgba(2, 12, 39, 0.85);
	}

	/* names and values, a line each: the name in its colour, the value white, the two apart */
	.lines {
		display: flex;
		flex-direction: column;
		gap: 0.15em;
		width: 90%;
		margin: 0.4em 0 0;
		font-size: 1.05em;
		font-weight: 800;
		text-shadow: 0 0.08em 0 rgba(2, 12, 39, 0.85);

		div {
			display: flex;
			justify-content: space-between;
			align-items: center;
			gap: 0.6em;
		}

		dt {
			text-align: left;
			white-space: nowrap;
		}

		.ice-name {
			display: flex;
			padding: 0.1em 0;
		}

		dd {
			margin: 0;
			color: #ffffff;
		}
	}

	/* the dialog's fuller words: smaller, as many lines as they take */
	.long .description {
		margin-top: 0.35em;
		font-size: 1em;
		font-weight: 600;
		line-height: 1.3;
	}

	.fill {
		flex: 1 0 0.2em;
	}

	.price {
		display: flex;
		justify-content: center;
	}

	.price-note {
		margin-top: 0.15em;
		font-size: 0.85em;
		font-weight: 800;
		letter-spacing: 0.04em;
		color: #eef7ff;
		text-shadow: 0 0.08em 0 rgba(2, 12, 39, 0.85);
	}

	/* buying in the menu's light blue, switching on in its gold (the theme's), as the other menus */
	.press {
		margin-top: 0.25em;
		width: 80%;
		height: 1.9em;
		padding: 0 0.3em;
		border: 0.1em solid #020c27;
		border-radius: 0.43em;
		background: var(--ui-accent-bg, #62d0ff);
		color: #0b1224;
		font-family: var(--ui-font-heading, inherit);
		font-weight: var(--ui-heading-weight, 800);
		font-size: 1.4em;
		text-transform: uppercase;
		white-space: nowrap;
		overflow: hidden;
		text-overflow: ellipsis;
		cursor: pointer;
		transition:
			background 120ms ease,
			transform 120ms ease;

		&:hover:not(:disabled) {
			background: var(--ui-accent-bg-hovered, #8adcff);
		}

		&:active:not(:disabled) {
			transform: scale(0.97);
		}

		&:disabled {
			cursor: default;
		}
	}

	.activate .press {
		background: var(--ui-activate-bg, #ffcf4a);

		&:hover:not(:disabled) {
			background: var(--ui-activate-bg-hovered, #ffd96e);
		}
	}
</style>
