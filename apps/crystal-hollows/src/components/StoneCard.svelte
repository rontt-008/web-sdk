<script lang="ts" module>
	// The user's info card (static/assets/info-card.webp, art-source/stone-frames.py, as InfoCard draws
	// it on the start screen): a tall frame of blue stones round a dark blue panel, 620 x 894, the panel
	// 67-551 x 105-815 (InfoCard's INFO_CARD_ART). Its picture, for masking what is drawn over a card to it
	// (BonusShatter's cracks).
	export const STONE_CARD_ART = new URL('../../assets/info-card.webp', import.meta.url).href;
</script>

<script lang="ts">
	import type { Snippet } from 'svelte';

	type Props = {
		// the frame's width, a CSS length
		width: string;
		// at least as tall as the art (the cards), or as tall as what is on it
		natural?: boolean;
		children: Snippet;
	};

	const props: Props = $props();

	// Drawn as a border image, so the frame keeps its look whatever is on the panel, which stretches to
	// hold it (as RuneFall's RuneSlate draws its slate).
	const ART = { width: 620, height: 894 };
	const SLICE = { top: 105, right: 69, bottom: 79, left: 67 };
	const share = (px: number) => `calc(var(--card-width) * ${px / ART.width})`;
	const SIDES = [SLICE.top, SLICE.right, SLICE.bottom, SLICE.left];
	const borderSlice = `${SIDES.join(' ')} fill`;
	const borderWidth = SIDES.map(share).join(' ');
</script>

<div
	class="stone-card"
	style:--card-width={props.width}
	style:border-image-source="url({STONE_CARD_ART})"
	style:border-image-slice={borderSlice}
	style:border-width={borderWidth}
	style:min-height={props.natural ? share(ART.height) : undefined}
>
	{@render props.children()}
</div>

<style lang="scss">
	.stone-card {
		box-sizing: border-box;
		width: var(--card-width);
		display: flex;
		flex-direction: column;
		border-style: solid;
		border-image-repeat: stretch;
		filter: drop-shadow(0 0.5rem 0.6rem rgba(0, 0, 0, 0.55));
	}
</style>
