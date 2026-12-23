<script lang="ts" module>
	export type WinAmount = { amount: number; reel: number; row: number };

	export type EmitterEventWinAmounts =
		| { type: 'winAmountsShow'; wins: WinAmount[] }
		// they fly into the left slot of the frame's top ice (the spin's win so far: IceMultipliers) and
		// are gone; done when the last is in
		| { type: 'winAmountsCollect' }
		| { type: 'winAmountsHide' };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn, cubicInOut, cubicOut } from 'svelte/easing';
	import { Container } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';
	import { waitForTimeout } from 'utils-shared/wait';

	import BoardContainer from './BoardContainer.svelte';
	import IceText, { iceTextWidth } from './IceText.svelte';
	import SoftShadow from './SoftShadow.svelte';
	import { getContext } from '../game/context';
	import { getSymbolX, getSymbolY } from '../game/utils';
	import { SYMBOL_SIZE, REEL_WIDTH } from '../game/constants';

	// What each win pays, on its cell (the win's overlay, a cell in the middle of its symbols; rows counted
	// from the top padding row) while its symbols go (winInfo). Since 2026-12-10 (Engine: "The win messages
	// lack clarity and visual polish"; it was small ice lettering straight over the symbols) bigger, with a
	// soft shadow under it (SoftShadow; no frame: the user, 2026-12-10, of a pill of dark ice round it,
	// "these frames are not it") so it reads over anything, popping up one after another and rising a
	// little; then, as the symbols are gone, each flies up into the left slot of the frame (the spin's win
	// so far, IceMultipliers), shrinking into it, and the slot takes the new amount as they arrive. In board
	// units; times in ms, at the game's speed.
	const TEXT = SYMBOL_SIZE * 0.46;
	const MAX_WIDTH = REEL_WIDTH * 2.2;
	// the shadow's box round the lettering
	const SHADE = { pad: TEXT * 0.2, height: TEXT * 1.15 };
	const POP = { ms: 340, apart: 70, from: 0.3, rise: SYMBOL_SIZE * 0.12, riseMs: 1100 };
	const FLY = { ms: 380, apart: 45, scale: 0.45 };

	const context = getContext();
	const slots = $derived(context.stateGameDerived.frameSlots());

	type Shown = {
		win: WinAmount;
		text: string;
		width: number;
		x: Tween<number>;
		y: Tween<number>;
		scale: Tween<number>;
		alpha: Tween<number>;
	};

	let shown = $state<Shown[]>([]);

	context.eventEmitter.subscribeOnMount({
		winAmountsShow: ({ wins }) => {
			const speed = stateBetDerived.timeScale();
			shown = wins.map((win) => {
				const text = bookEventAmountToCurrencyString(win.amount);
				const width = Math.min(iceTextWidth(text, TEXT), MAX_WIDTH);
				return {
					win,
					text,
					width,
					x: new Tween(getSymbolX(win.reel)),
					y: new Tween(getSymbolY(win.row - 1)),
					scale: new Tween(POP.from),
					alpha: new Tween(0),
				};
			});
			shown.forEach(async (item, index) => {
				await waitForTimeout((POP.apart * index) / speed);
				item.alpha.set(1, { duration: 120 / speed });
				item.scale.set(1, { duration: POP.ms / speed, easing: backOut });
				item.y.set(item.y.target - POP.rise, { duration: POP.riseMs / speed, easing: cubicOut });
			});
		},
		winAmountsCollect: async () => {
			const speed = stateBetDerived.timeScale();
			const target = slots.win;
			await Promise.all(
				shown.map(async (item, index) => {
					await waitForTimeout((FLY.apart * index) / speed);
					const duration = FLY.ms / speed;
					await Promise.all([
						item.x.set(target.x, { duration, easing: cubicInOut }),
						item.y.set(target.y, { duration, easing: cubicInOut }),
						item.scale.set(FLY.scale, { duration, easing: cubicIn }),
						item.alpha.set(0, { duration, easing: (t) => cubicIn(Math.max(0, t - 0.5) * 2) }),
					]);
				}),
			);
			shown = [];
		},
		winAmountsHide: () => (shown = []),
	});
</script>

{#if shown.length}
	<BoardContainer>
		{#each shown as item}
			<Container
				x={item.x.current}
				y={item.y.current}
				scale={item.scale.current}
				alpha={item.alpha.current}
			>
				<SoftShadow width={item.width + SHADE.pad} height={SHADE.height} />
				<IceText text={item.text} size={TEXT} maxWidth={MAX_WIDTH} />
			</Container>
		{/each}
	</BoardContainer>
{/if}
