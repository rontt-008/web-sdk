<script lang="ts">
	import { Container } from 'pixi-svelte';

	import { MULTI, PAYOUT, SMOKE } from '../game/constants';
	import { effects } from '../game/effects.svelte';
	import {
		amountPoses,
		cloudAmount,
		cloudPose,
		cloudTitle,
		multiplierPose,
	} from '../game/payout.svelte';
	import BoardContainer from './BoardContainer.svelte';
	import GameText from './GameText.svelte';
	import SmokeCloud from './SmokeCloud.svelte';
	import SymbolPoof from './SymbolPoof.svelte';
	import WavyText from './WavyText.svelte';

	// What the wins pay (game/payout): the cloud with the spin's win on it (the user's cloud, as the one the
	// bonus's name stands on), on the frame, then in the middle of the board with a word for how good it is, going in
	// a few puffs of smoke; the amounts on the winning symbols, flying to it; and the multiplier flying into it.
	const cloud = $derived(cloudPose());
	const amount = $derived(cloudAmount());
	const title = $derived(cloudTitle());
	const multiplier = $derived(multiplierPose());
	const { text } = PAYOUT;
</script>

<BoardContainer>
	{#if cloud}
		<Container x={cloud.x} y={cloud.y} scale={cloud.scale}>
			<SmokeCloud
				kind="plain"
				x={0}
				y={0}
				scale={PAYOUT.cloud.width / SMOKE.artWidth}
				flip={false}
				rotation={0}
				zIndex={0}
			/>
			{#if title}
				{#key title}
					<WavyText {...text.title} text={title} pops />
				{/key}
			{/if}
			{#if amount.value}
				<WavyText
					text={amount.text}
					size={text.amount.size}
					maxWidth={text.amount.maxWidth}
					{...title ? text.amount.under : text.amount.alone}
				/>
			{/if}
		</Container>
	{/if}
	{#each effects.now as { id, kind, x, y, size, tint, seed } (id)}
		{#if kind === 'puff'}
			<SymbolPoof {x} {y} {size} {tint} {seed} />
		{/if}
	{/each}
	{#each amountPoses() as { id, text: won, size, ...pose } (id)}
		<Container {...pose}>
			<GameText text={won} {size} maxWidth={PAYOUT.amount.maxWidth} />
		</Container>
	{/each}
	{#if multiplier}
		<GameText
			x={multiplier.x}
			y={multiplier.y}
			scale={multiplier.scale}
			text={`x${multiplier.value < 10000 ? multiplier.value : multiplier.value.toLocaleString('en-US')}`}
			{...MULTI.text}
		/>
	{/if}
</BoardContainer>
