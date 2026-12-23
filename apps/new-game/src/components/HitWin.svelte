<script lang="ts" module>
	export type EmitterEventHitWin =
		| { type: 'hitWinShow'; amount: number }
		| { type: 'hitWinHide' };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';

	import { Container } from 'pixi-svelte';
	import { MainContainer } from 'components-layout';
	import { FadeContainer } from 'components-pixi';
	import { stateBetDerived } from 'state-shared';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../game/context';
	import { SYMBOL_SIZE } from '../game/constants';
	import StoneText from './StoneText.svelte';

	// What a hit pays (its ways wins at the multiplier, winInfo's totalWin), in the middle of the board
	// while its winners pulse and go: it pops up and fades out as the board tumbles.

	const context = getContext();

	let show = $state(false);
	let amount = $state(0);
	const scale = new Tween(1);

	context.eventEmitter.subscribeOnMount({
		hitWinShow: (emitterEvent) => {
			amount = emitterEvent.amount;
			show = true;
			scale.set(0.6, { duration: 0 });
			scale.set(1, { duration: 260 / stateBetDerived.timeScale(), easing: backOut });
		},
		hitWinHide: () => (show = false),
	});
</script>

<MainContainer>
	<FadeContainer
		{show}
		x={context.stateGameDerived.boardLayout().x}
		y={context.stateGameDerived.boardLayout().y}
	>
		<Container scale={scale.current}>
			<StoneText
				text={bookEventAmountToCurrencyString(amount)}
				size={SYMBOL_SIZE * 0.56}
				maxWidth={context.stateGameDerived.boardFrameLayout().width * 0.8}
			/>
		</Container>
	</FadeContainer>
</MainContainer>
