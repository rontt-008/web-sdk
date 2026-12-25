<script lang="ts">
	import { onDestroy } from 'svelte';

	import Bunny from '../components/Bunny.svelte';
	import CloudBunny from '../components/CloudBunny.svelte';
	import GameText from '../components/GameText.svelte';
	import type { Cheer } from '../game/cheer.svelte';
	import { CHEER, PAYOUT } from '../game/constants';
	import { levelOf } from '../game/payout.svelte';

	// For the stories: the bunny (`cloud`: on his cloud) celebrating wins that count up beside him, one of WINS after the
	// other. What he celebrates is this story's own, not the game's (game/cheer): the stories share the game's state, so he
	// would do it in the PLAY ones too.
	type Props = { cloud?: boolean };
	const { cloud = false }: Props = $props();

	// the book's amounts, and how long (ms) each counts, shows and is gone
	const WINS = [310, 1240, 23400];
	const TIME = { count: 4200, show: 2400, gone: 1200 };

	const cheers: Cheer = $state({ on: false, dancing: false, heat: 0, ends: 0, end: '', time: 0 });
	let amount = $state(0);

	const start = performance.now();
	let frame = 0;
	const step = (now: number) => {
		frame = requestAnimationFrame(step);
		const past = Math.max(0, now - start);
		const every = TIME.count + TIME.show + TIME.gone;
		const win = WINS[Math.floor(past / every) % WINS.length];
		const at = past % every;
		cheers.on = at < TIME.count + TIME.show;
		amount = cheers.on ? Math.floor(win * Math.min(1, at / TIME.count) ** 2) : 0;
		cheers.heat = PAYOUT.levels.indexOf(levelOf(amount));
		const counting = at < TIME.count - CHEER.lead;
		if (cheers.dancing && !counting) {
			cheers.end = levelOf(win).cheer;
			cheers.time = CHEER.lead + TIME.show;
			cheers.ends += 1;
		}
		cheers.dancing = counting;
	};
	frame = requestAnimationFrame(step);
	onDestroy(() => cancelAnimationFrame(frame));
</script>

{#if amount}
	<GameText text={levelOf(amount).title} size={52} x={330} y={330} />
	<GameText text={`$${(amount / 100).toFixed(2)}`} size={96} x={330} y={410} />
{/if}
{#if cloud}
	<CloudBunny x={860} y={720} scale={0.42} floor={760} {cheers} />
{:else}
	<Bunny x={860} y={740} scale={0.4} flip shadow {cheers} />
{/if}
