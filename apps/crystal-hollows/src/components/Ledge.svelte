<script lang="ts" module>
	// The user's rock ledge (static/assets/ledge.webp, art-source/ledge.py; 2026-11-23: "replace ur artwork
	// with this mine"): a long shelf of the frames' stone with moss and three blue crystal clusters, its
	// underside hanging in points. Its height over its width, and where along its height its beam's top
	// surface and its underside (between the points) are, as ledge.py prints them: the ropes come out
	// from under the beam, behind it.
	export const LEDGE_ART = {
		src: new URL('../../assets/ledge.webp', import.meta.url).href,
		aspect: 0.1012,
		beamTop: 0.3836,
		underside: 0.8014,
	};
</script>

<script lang="ts">
	type Props = {
		// over one card (the confirm dialog), instead of right along a row of them
		across?: boolean;
	};

	const props: Props = $props();

	// The ledge the bonuses hang from (as RuneFall's branch and Lazy Evening's washing line). Along a row
	// of cards it is one shelf from just past the first card to just past the last, drawn by the row's
	// first card (the menu's data-row-end and --row-*, BonusContentWrap) at the width BonusStone works
	// out (--ledge-width), its height following: thinner over a row of two cards (on a phone) than of
	// four. Its top is at --ledge-top.
</script>

<img
	class="ledge"
	class:across={props.across}
	src={LEDGE_ART.src}
	alt=""
	aria-hidden="true"
	draggable="false"
/>

<style lang="scss">
	.ledge {
		position: absolute;
		z-index: 3;
		top: var(--ledge-top, 0);
		width: var(--ledge-width);
		height: auto;
		pointer-events: none;
		user-select: none;
		filter: drop-shadow(0 0.3rem 0.3rem rgba(0, 0, 0, 0.45));

		/* along the row: from its left end, a little past it, shown only by its first card */
		&:not(.across) {
			display: none;
			left: calc(var(--row-gap, 1rem) / -2 - var(--ledge-overhang, 0rem));
		}

		&.across {
			left: 50%;
			translate: -50% 0;
		}
	}

	/* (the menu sets data-row-end on each card while it runs, so it is global here) */
	:global(:is([data-row-end='first'], [data-row-end='both'])) .ledge:not(.across) {
		display: block;
	}
</style>
