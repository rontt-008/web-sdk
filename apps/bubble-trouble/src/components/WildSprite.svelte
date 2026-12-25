<script lang="ts">
	import { untrack } from 'svelte';

	import { Container, SpineProvider } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { SYMBOL_SIZE, WILD } from '../game/constants';
	import { cellMiddle, isInSquare, removeWilds, type Wild } from '../game/wilds.svelte';
	import SymbolSpine from './SymbolSpine.svelte';
	import WildMultiplier from './WildMultiplier.svelte';
	import WinFocus from './WinFocus.svelte';

	type Props = { wild: Wild };

	// One of the WILDs that aren't their reel's any more (wilds.svelte.ts): the symbol's own skeleton, a big one's with pictures as
	// sharp as it needs, where Wilds has it. One that leaves falls with the symbol of its top left cell, and is gone when that set is.
	const props: Props = $props();
	const context = getContext();
	const wild = $derived(props.wild);

	const big = $derived(wild.square.size > 1);
	const picture = $derived(SYMBOL_SIZE * wild.square.size * WILD.picture);
	const scale = $derived(wild.look.cells / wild.square.size);

	const reel = $derived(context.stateGame.board[wild.square.reel].reelState);
	const fallen = $derived(
		wild.leaving ? reel.symbols[wild.square.row].symbolY.current - cellMiddle(wild.square).y : 0,
	);
	const inWin = $derived(
		!!context.stateGame.winFocus?.some((cell) => isInSquare(wild.square, cell)),
	);
	const gone = $derived(wild.leaving && (reel.motion === 'hanging' || reel.motion === 'fallingIn'));
	$effect(() => {
		if (!gone) return;
		const { id } = wild;
		untrack(() => removeWilds((other) => other.id === id));
	});
</script>

<Container
	x={wild.look.x}
	y={wild.look.y + fallen}
	{scale}
	rotation={wild.look.rotation}
	zIndex={wild.play === 'hit' ? 2 : wild.resting ? 0 : 1}
	visible={!gone}
>
	<WinFocus lit={inWin}>
		<SpineProvider key={big ? 'wildBig' : 'wild'} height={picture}>
			<SymbolSpine
				play={wild.play}
				owner={wild}
				from={wild.from}
				turn={wild.turn}
				loose
				oncomplete={() => wild.oncomplete()}
			/>
			<WildMultiplier multiplier={wild.multiplier} {big} />
		</SpineProvider>
	</WinFocus>
</Container>
