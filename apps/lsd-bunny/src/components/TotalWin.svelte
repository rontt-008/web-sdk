<script lang="ts">
	import { ColorMatrixFilter } from 'pixi.js';
	import { Container } from 'pixi-svelte';

	import {
		totalFlying,
		totalLetters,
		totalLines,
		totalSmoke,
		totalTextPose,
	} from '../game/totalWin.svelte';
	import GameText from './GameText.svelte';
	import SmokeCloud from './SmokeCloud.svelte';
	import Symbol from './Symbol.svelte';

	// What the free spins won, as they end, and more of them won in them (game/totalWin): on smoke over the board,
	// in the game's font, with smileys and mushrooms flying out from behind its middle cloud. In MainContainer's
	// units, over the board and behind the bunny on his cloud. The text is drawn at SIZE px and scaled to
	// the board; its letters stand on their feet, so they are squashed and stretched from there.
	const SIZE = 100;
	const text = $derived(totalTextPose());
	const letters = $derived(totalLetters());
	const lines = $derived(totalLines());

	// the text's shadow on the cloud: the same letters all in one colour, the clouds' own shade
	const SHADE = { red: 0.42, green: 0.32, blue: 0.72, alpha: 0.42 };
	const shade = new ColorMatrixFilter({ resolution: 'inherit' });
	shade.matrix = [
		...[0, 0, 0, 0, SHADE.red],
		...[0, 0, 0, 0, SHADE.green],
		...[0, 0, 0, 0, SHADE.blue],
		...[0, 0, 0, SHADE.alpha, 0],
	] as typeof shade.matrix;
	const SHADOW = [shade];
	const LINES_SHADOW = 0.007;
</script>

{#snippet written(letter: string, size: number)}
	<GameText y={-size / 2} scale={size / SIZE} text={letter} size={SIZE} />
{/snippet}

{#snippet under()}
	{#each lines as { text, y, size, scale } (text)}
		<GameText {y} scale={(scale * size) / SIZE} {text} size={SIZE} />
	{/each}
{/snippet}

<Container zIndex={0.5} sortableChildren>
	{#each totalSmoke() as { id, ...cloud } (id)}
		<SmokeCloud {...cloud} />
	{/each}
	{#each totalFlying() as { id, name, size, ...at } (id)}
		<Container {...at} zIndex={50}>
			<Symbol {name} {size} />
		</Container>
	{/each}
	{#if text}
		<Container {...text} zIndex={70}>
			<Container filters={SHADOW}>
				{#each letters as { id, letter, size, shadow } (id)}
					<Container {...shadow}>{@render written(letter, size)}</Container>
				{/each}
				<Container y={LINES_SHADOW}>{@render under()}</Container>
			</Container>
			{#each letters as { id, letter, size, pose } (id)}
				<Container {...pose}>{@render written(letter, size)}</Container>
			{/each}
			{@render under()}
		</Container>
	{/if}
</Container>
