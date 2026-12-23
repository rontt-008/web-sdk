<script lang="ts">
	import type { BetModeData } from 'state-shared';
	import { UI_FONT_FAMILY } from 'constants-shared/fonts';

	import { SYMBOL_LOOK } from '../game/constants';
	import { BONUS_ART } from '../game/betModes';
	import type { SymbolName } from '../game/types';

	type Props = {
		betModeData: BetModeData;
	};

	const props: Props = $props();

	// A bonus's placeholder picture in the buy bonus menu and its confirm dialog (Modals' bonusArt): the
	// game's own placeholder symbols (flat rounded tiles with their names, as on the board), fanned out.
	const tiles = $derived((BONUS_ART[props.betModeData.mode] ?? ['S']) as SymbolName[]);
	const css = (color: number) => `#${color.toString(16).padStart(6, '0')}`;
	// fanned from the middle one, a little lower and turned the further out
	const spread = (index: number) => index - (tiles.length - 1) / 2;
</script>

<!-- the tiles' names in the board's font (the UI's), not the menu's -->
<div class="fan" style:font-family={UI_FONT_FAMILY}>
	{#each tiles as name, index}
		{@const look = SYMBOL_LOOK[name]}
		{@const offset = spread(index)}
		<div
			class="tile"
			style:background={css(look.fill)}
			style:color={css(look.text)}
			style:transform="translate({offset * 50}%, {Math.abs(offset) * 8}%) rotate({offset * 11}deg)"
			style:z-index={10 - Math.abs(Math.round(offset * 2))}
		>
			<span>{look.label ?? name}</span>
		</div>
	{/each}
</div>

<style lang="scss">
	.fan {
		position: relative;
		width: 4.1rem;
		height: 4.1rem;
	}

	.tile {
		position: absolute;
		inset: 0;
		box-sizing: border-box;
		display: flex;
		align-items: center;
		justify-content: center;
		border: 0.2rem solid #0a0a0c;
		border-radius: 0.75rem;
		box-shadow: 0 0.35rem 0.7rem rgba(0, 0, 0, 0.45);
		font-weight: 800;
		font-size: 0.72rem;
		letter-spacing: 0.02em;
		text-shadow:
			0 0 0.12rem #0a0a0c,
			0 0.06rem 0 #0a0a0c;
	}
</style>
