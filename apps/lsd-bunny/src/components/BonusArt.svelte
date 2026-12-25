<script lang="ts">
	import type { BetModeData } from 'state-shared';

	import assets from '../game/assets';
	import { BONUS_BADGES, BONUS_FS, FEATURE_MODE, FEATURE_REELS } from '../game/betModes';

	// A bet mode's picture in the buy bonus menu and its confirm dialog (Modals' bonusArt), made of the FS
	// scatter as it is on the board: as many as the bonus has or starts with, one for a boost (betModes
	// BONUS_FS), and a badge in the card's colour for what they don't say (BONUS_BADGES). The feature spin's: its wild
	// reels, leaning apart, and the biggest multiplier in front of them.
	type Props = { betModeData: BetModeData };

	const props: Props = $props();
	const count = $derived(BONUS_FS[props.betModeData.mode] ?? 1);
	const badge = $derived(BONUS_BADGES[props.betModeData.mode]);
</script>

{#if props.betModeData.mode === FEATURE_MODE}
	<div class="feature">
		{#each { length: FEATURE_REELS } as _, i (i)}
			<img src={assets.wildReelCard.src} alt="" draggable="false" />
		{/each}
		<img class="orb" src={assets.multi1000.src} alt="" draggable="false" />
	</div>
{:else}
	<div class="fs" class:pair={count === 2} class:more={count > 2}>
		{#each { length: count } as _, i (i)}
			<img src={assets.symbolFs.src} alt="" draggable="false" />
		{/each}
		{#if badge}
			<span class="badge">{badge}</span>
		{/if}
	</div>
{/if}

<style>
	.fs {
		position: relative;
		display: flex;
		flex-wrap: wrap;
		justify-content: center;
	}

	/* (as tall as fits over a title of two lines) */
	img {
		display: block;
		height: 6.375rem;
		filter: drop-shadow(0 0.25rem 0 rgba(0, 0, 0, 0.45));
	}

	/* a small raised key of the menus' design, over the picture's corner */
	.badge {
		position: absolute;
		right: -1rem;
		bottom: 0;
		min-width: 2.5rem;
		box-sizing: border-box;
		padding: 0.25rem 0.5rem 0.375rem;
		border: 0.1875rem solid #0a0c0f;
		border-radius: 0.75rem;
		background: var(--card-color, #2d9cff);
		box-shadow:
			0 0.1875rem 0 #000,
			inset 0 0.125rem 0 rgba(255, 255, 255, 0.45),
			inset 0 -0.1875rem 0 rgba(0, 0, 0, 0.25);
		font-family: var(--ui-font-heading, inherit);
		font-size: 1.5rem;
		line-height: 1;
		text-align: center;
		color: #0a0c0f;
	}

	/* two side by side, leaning apart */
	.pair {
		flex-wrap: nowrap;

		img {
			height: 4.75rem;
			margin: 0 -0.125rem 0.75rem;
		}

		.badge {
			right: 50%;
			bottom: -0.25rem;
			transform: translateX(50%);
		}
	}

	/* two side by side and the others in front of them, each one's letters showing */
	.more {
		width: 8rem;

		img {
			height: 3.75rem;
			margin: 0 0.125rem;
		}

		img:nth-child(n + 3) {
			margin-top: -1rem;
		}
	}

	/* the wild reels side by side, leaning apart, and over their feet the multiplier */
	.feature {
		position: relative;
		display: flex;
		justify-content: center;

		img {
			height: 6.375rem;
			margin: 0 0.0625rem;

			&:first-child {
				transform: rotate(-6deg);
			}

			&:nth-child(2) {
				transform: rotate(6deg);
			}
		}

		.orb {
			position: absolute;
			left: 50%;
			bottom: -0.25rem;
			height: 3.5rem;
			margin: 0;
			transform: translateX(-50%);
		}
	}

	.pair,
	.more {
		img:first-child {
			transform: rotate(-8deg);
		}

		img:nth-child(2) {
			transform: rotate(8deg);
		}
	}
</style>
