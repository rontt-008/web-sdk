<script lang="ts">
	import { Container } from 'pixi-svelte';

	import { bonusSmoke, namePose, popIn } from '../game/bonusSmoke.svelte';
	import { SMOKE } from '../game/constants';
	import { gameTextLetters } from '../game/gameFont';
	import BonusTabs from './BonusTabs.svelte';
	import GameText from './GameText.svelte';

	// What bonus it is, on the smoke's middle cloud (constants SMOKE.name), in the game's font: its letters pop
	// in one after another and then bob a little, and under it come the tabs that tell what it has (BonusTabs). Drawn at
	// SIZE px and scaled to the board.
	const SIZE = 100;

	const lettersOf = (lines: string[]) => {
		let count = 0;
		return lines.flatMap((text, row) =>
			gameTextLetters(text, SIZE).map((letter) => ({
				...letter,
				row: row - (lines.length - 1) / 2,
				at: SMOKE.name.at + SMOKE.name.every * count++,
			})),
		);
	};

	const letters = $derived(lettersOf(bonusSmoke.name));
	// (short: no word of more than 6 letters)
	const bigger = $derived(
		bonusSmoke.name.every((line) => line.length <= 6)
			? (SMOKE.name.short[bonusSmoke.name.length - 1] ?? 1)
			: 1,
	);
	const size = $derived(SMOKE.name.size * bigger);
	const pose = $derived(namePose());
</script>

{#if pose}
	<Container x={pose.x} y={pose.y} zIndex={150} scale={pose.unit * pose.left}>
		{#each letters as { letter, x, row, at }, i (i)}
			{@const pop = popIn(pose.time, at)}
			<GameText
				x={(x / SIZE) * size}
				y={SMOKE.name.y + row * SMOKE.name.line * bigger - pop.up}
				scale={(pop.scale * size) / SIZE}
				text={letter}
				size={SIZE}
			/>
		{/each}
		<BonusTabs tabs={bonusSmoke.tabs} time={pose.time} />
	</Container>
{/if}
