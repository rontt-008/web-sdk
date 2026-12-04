<script lang="ts" module>
	export type WinAmount = { amount: number; reel: number; row: number };

	export type EmitterEventWinAmounts =
		| { type: 'winAmountsShow'; wins: WinAmount[] }
		| { type: 'winAmountsHide' };
</script>

<script lang="ts">
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import BoardContainer from './BoardContainer.svelte';
	import IceText from './IceText.svelte';
	import { getContext } from '../game/context';
	import { getSymbolX, getSymbolY } from '../game/utils';
	import { SYMBOL_SIZE, REEL_WIDTH } from '../game/constants';

	// What each win pays, in the ice font (IceText) on its cell (the win's overlay, a cell in the middle of
	// its symbols; rows counted from the top padding row) while its symbols go (winInfo)

	const context = getContext();

	let wins = $state<WinAmount[]>([]);

	context.eventEmitter.subscribeOnMount({
		winAmountsShow: (emitterEvent) => (wins = emitterEvent.wins),
		winAmountsHide: () => (wins = []),
	});
</script>

{#if wins.length}
	<BoardContainer>
		{#each wins as win}
			<IceText
				x={getSymbolX(win.reel)}
				y={getSymbolY(win.row - 1)}
				text={bookEventAmountToCurrencyString(win.amount)}
				size={SYMBOL_SIZE * 0.32}
				maxWidth={REEL_WIDTH * 2.2}
			/>
		{/each}
	</BoardContainer>
{/if}
