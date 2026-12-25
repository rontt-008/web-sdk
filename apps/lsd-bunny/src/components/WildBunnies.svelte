<script lang="ts">
	import { Container } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { BITE, REEL_HEIGHT, TUMBLE, getSymbolX } from '../game/constants';
	import { hasWon, hitOf, teethPose, wildReelPose } from '../game/boardPlay.svelte';
	import { winShade } from '../game/payout.svelte';
	import BoardContainer from './BoardContainer.svelte';
	import WildReel from './WildReel.svelte';

	// The bunnies of the whole reels of wilds (WildReel) over the frame: its clouds lie over the last reel's edge, and he
	// reaches out of his reel in front of them. He is there twice, doing the same at the same time: on his reel, under the
	// frame, and here, from when the teeth are off him till the next spin takes his reel away.
	const context = getContext();
	const teeth = $derived(teethPose());

	const bunnies = $derived(
		context.stateGame.board.flatMap(({ reelState }, reel) => {
			const top = reelState.symbols.find(({ rawSymbol }) => rawSymbol.part === 0);
			return top && !reelState.scrolling ? [{ reel, index: top.symbolIndex, id: top.id }] : [];
		}),
	);

	// whether the teeth are still on him (at once, not bit by bit: half here he would be see-through over the frame)
	const covered = (reel: number) => teeth?.reel === reel && 1000 * teeth.time < BITE.clear;

	// the reels go violet but for the winners (Board): so does he
	const shaded = $derived(
		[16, 8, 0].reduce((color, bits) => {
			const part = (TUMBLE.shade >> bits) & 0xff;
			return color | (Math.round(255 + (part - 255) * winShade()) << bits);
		}, 0),
	);
</script>

<BoardContainer>
	{#each bunnies as { reel, index, id } (id)}
		{@const { scale, alpha } = wildReelPose(reel)}
		<Container
			x={getSymbolX(reel)}
			y={REEL_HEIGHT / 2}
			{scale}
			alpha={covered(reel) ? 0 : alpha}
			tint={hasWon(reel, index) ? 0xffffff : shaded}
		>
			<WildReel bunny hits={hitOf(reel, index)} />
		</Container>
	{/each}
</BoardContainer>
