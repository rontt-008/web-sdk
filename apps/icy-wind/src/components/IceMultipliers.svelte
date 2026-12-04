<script lang="ts" module>
	import type { IceBlockData } from './IceBlocks.svelte';

	export type EmitterEventIceMultipliers =
		// the slots empty (a new spin)
		| { type: 'iceSlotsClear' }
		// the spin's win so far, in the left slot
		| { type: 'iceSlotWin'; amount: number }
		// a block has burst: its multiplier shows on its cell
		| { type: 'iceMultiplierReveal'; block: IceBlockData }
		// they fly into the right slot one after another, the blue ones first, adding up there, then the
		// red ones, multiplying it; done when the last is in
		| { type: 'iceMultipliersCollect' }
		// the win and the multiplier fly out of their slots to the middle and pop up as the win they make
		// (amount), shown for a moment; done when it's gone
		| { type: 'iceWinMerge'; amount: number; onpop?: () => void };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn, cubicInOut, cubicOut } from 'svelte/easing';

	import { Container } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';
	import { waitForTimeout } from 'utils-shared/wait';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import BoardContainer from './BoardContainer.svelte';
	import IceText from './IceText.svelte';
	import { getContext } from '../game/context';
	import { getSymbolX, getSymbolY } from '../game/utils';
	import { leaveIceGhost } from '../game/iceGhosts';
	import {
		BOARD_SIZES,
		ICE_BLOCK,
		ICE_CELL_TEXT,
		REEL_WIDTH,
		SYMBOL_SIZE,
		iceApart,
	} from '../game/constants';

	// The ice multipliers (the user, 2026-12-03), drawn over the frame: the two slots in its top ice, the
	// spin's win so far on the left (from its first win) and the multiplier on the right; each block's
	// multiplier on its cell as the block bursts (IceBlocks), blue or red (IceText's red ice). They fly
	// into the right slot, the blues adding up, then the reds multiplying that ("it multiplies the multi
	// last"; the slot's multiplier stays blue); then the win and the multiplier fly to the middle of the
	// board, merge and pop up as the win they make ("when everything ends it merges and pops in the middle
	// of the screen"). All in board units (BoardContainer); the slots' places from the frame (frameSlots).

	const context = getContext();
	const slots = $derived(context.stateGameDerived.frameSlots());
	// the slots' lettering: a capital's height, of the slot's
	const SLOT_TEXT = 0.62;
	// a multiplier on its cell (as its ghost left there: IceGhost)
	const CELL_TEXT = ICE_CELL_TEXT;
	// the merged win
	const MERGED_TEXT = SYMBOL_SIZE * 0.62;
	// the win and the multiplier side by side in the middle before they merge: their lettering, the gap
	// between them and how wide each may be
	const SIDE_TEXT = SYMBOL_SIZE * 0.5;
	const SIDE_GAP = SYMBOL_SIZE * 0.3;
	const SIDE_WIDTH = BOARD_SIZES.width * 0.44;

	type Flyer = {
		data: IceBlockData;
		x: Tween<number>;
		y: Tween<number>;
		scale: Tween<number>;
		alpha: Tween<number>;
	};

	// the slots' values (undefined: empty) and how they pop as they change
	let slotWin = $state<number>();
	let slotMultiplier = $state<number>();
	const winPop = new Tween(1);
	const multiplierPop = new Tween(1);
	// the slots' values flying to the middle (from their slots): where they are, their lettering, how wide
	// they may be, which of their points is there (anchor: 0.5 their middle, as in the slots; the win ends
	// on its right end, the multiplier on its left, so they sit side by side) and how see-through
	const createFly = () => ({
		x: new Tween(0),
		y: new Tween(0),
		size: new Tween(0),
		maxWidth: new Tween(0),
		anchor: new Tween(0.5),
		alpha: new Tween(1),
	});
	const winFly = createFly();
	const multiplierFly = createFly();
	let merging = $state(false);
	// the win they make, popping up in the middle
	let merged = $state<number>();
	const mergedScale = new Tween(0);
	const mergedAlpha = new Tween(1);

	let flyers = $state<Flyer[]>([]);

	const pop = async (tween: Tween<number>) => {
		const speed = stateBetDerived.timeScale();
		await tween.set(1.3, { duration: 90 / speed, easing: cubicOut });
		await tween.set(1, { duration: 200 / speed, easing: cubicInOut });
	};

	const multiplierText = (value: number) => `X${value}`;

	context.eventEmitter.subscribeOnMount({
		iceSlotsClear: () => {
			slotWin = undefined;
			slotMultiplier = undefined;
			flyers = [];
			merged = undefined;
		},
		iceSlotWin: ({ amount }) => {
			const changed = slotWin !== amount;
			slotWin = amount;
			if (changed) pop(winPop);
		},
		iceMultiplierReveal: async ({ block }) => {
			const speed = stateBetDerived.timeScale();
			const flyer: Flyer = {
				data: block,
				x: new Tween(getSymbolX(block.reel)),
				y: new Tween(getSymbolY(block.row - 1)),
				scale: new Tween(0.4),
				alpha: new Tween(0),
			};
			flyers = [...flyers, flyer];
			flyer.alpha.set(1, { duration: 120 / speed });
			await flyer.scale.set(1, { duration: 380 / speed, easing: backOut });
		},
		iceMultipliersCollect: async () => {
			const { fly, pause } = ICE_BLOCK.collect;
			const apart = iceApart(ICE_BLOCK.collect, flyers.length);
			const speed = stateBetDerived.timeScale();
			// (the blues, then the reds, each in the order they burst)
			const order = [
				...flyers.filter((flyer) => !flyer.data.red),
				...flyers.filter((flyer) => flyer.data.red),
			];
			await waitForTimeout(pause / speed);
			const target = slots.multiplier;
			// the slot's value as each comes in
			let blue = 0;
			let total = 1;
			await Promise.all(
				order.map(async (flyer, index) => {
					await waitForTimeout((apart * index) / speed);
					// its ghost stays on the cell as it leaves (iceGhosts: on the cell's reel symbol, its row
					// counted from the padding row as the board's are)
					const { reel, row, value, red } = flyer.data;
					const cell = context.stateGame.board[reel]?.reelState.symbols[row];
					if (cell) leaveIceGhost(cell, { value, red });
					const duration = fly / speed;
					// the slot's lettering is smaller than the cell's
					const slotScale = (slots.multiplier.height * SLOT_TEXT) / CELL_TEXT;
					await Promise.all([
						flyer.x.set(target.x, { duration, easing: cubicInOut }),
						flyer.y.set(target.y, { duration, easing: cubicInOut }),
						flyer.scale.set(slotScale, { duration, easing: cubicInOut }),
					]);
					flyer.alpha.set(0, { duration: 0 });
					if (flyer.data.red) {
						total *= flyer.data.value;
					} else {
						blue += flyer.data.value;
						total = blue;
					}
					slotMultiplier = total;
					// every one heard as it lands in the slot, even while the one before still sounds (the
					// user, 2026-12-04: "make sure every multi makes a sound not just one")
					context.eventEmitter.broadcast({
						type: 'soundOnce',
						name: flyer.data.red ? 'sfx_multiplier_times' : 'sfx_multiplier_add',
						forcePlay: true,
					});
					// (not awaited: with many they come in closer than a pop lasts, and a Tween set over
					// another never resolves the one it cut off, which hung the round)
					pop(multiplierPop);
				}),
			);
			// (the reds come after every blue is in, so the slot ends on the spin's multiplier; it stays blue,
			// the user: "when the red multi multiplies the multi it turns red keep it blue")
			flyers = [];
		},
		iceWinMerge: async ({ amount, onpop }) => {
			const { fly, side, together, pop: popIn, hold, fade } = ICE_BLOCK.merge;
			const speed = stateBetDerived.timeScale();
			const middle = { x: BOARD_SIZES.width / 2, y: BOARD_SIZES.height / 2 };
			// the win left of the middle, the multiplier right of it (the user, 2026-12-03: "they need to be
			// side to side in the middle before merging")
			const flights = [
				{ fly: winFly, slot: slots.win, x: middle.x - SIDE_GAP / 2, anchor: 1 },
				{ fly: multiplierFly, slot: slots.multiplier, x: middle.x + SIDE_GAP / 2, anchor: 0 },
			];
			for (const { fly: tween, slot } of flights) {
				tween.x.set(slot.x, { duration: 0 });
				tween.y.set(slot.y, { duration: 0 });
				tween.size.set(slot.height * SLOT_TEXT, { duration: 0 });
				tween.maxWidth.set(slot.width * 0.92, { duration: 0 });
				tween.anchor.set(0.5, { duration: 0 });
				tween.alpha.set(1, { duration: 0 });
			}
			merging = true;
			// out of the slots to the middle, side by side and bigger
			const flyIn = { duration: fly / speed, easing: cubicInOut };
			await Promise.all(
				flights.map(({ fly: tween, x, anchor }) =>
					Promise.all([
						tween.x.set(x, flyIn),
						tween.y.set(middle.y, flyIn),
						tween.size.set(SIDE_TEXT, flyIn),
						tween.maxWidth.set(SIDE_WIDTH, flyIn),
						tween.anchor.set(anchor, flyIn),
					]),
				),
			);
			await waitForTimeout(side / speed);
			// then together into the middle, shrinking into each other
			const close = { duration: together / speed, easing: cubicIn };
			await Promise.all(
				flights.map(({ fly: tween }) =>
					Promise.all([
						tween.x.set(middle.x, close),
						tween.size.set(SIDE_TEXT * 0.3, close),
						tween.alpha.set(0, close),
					]),
				),
			);
			merging = false;
			slotWin = undefined;
			slotMultiplier = undefined;
			merged = amount;
			mergedAlpha.set(1, { duration: 0 });
			mergedScale.set(0, { duration: 0 });
			context.eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_multiplier_win' });
			onpop?.();
			await mergedScale.set(1, { duration: popIn / speed, easing: backOut });
			await waitForTimeout(hold / speed);
			await mergedAlpha.set(0, { duration: fade / speed });
			merged = undefined;
		},
	});
</script>

<BoardContainer>
	<!-- the slots -->
	{#if slotWin !== undefined && !merging}
		<Container x={slots.win.x} y={slots.win.y} scale={winPop.current}>
			<IceText
				text={bookEventAmountToCurrencyString(slotWin)}
				size={slots.win.height * SLOT_TEXT}
				maxWidth={slots.win.width * 0.92}
			/>
		</Container>
	{/if}
	{#if slotMultiplier !== undefined && !merging}
		<Container x={slots.multiplier.x} y={slots.multiplier.y} scale={multiplierPop.current}>
			<IceText
				text={multiplierText(slotMultiplier)}
				size={slots.multiplier.height * SLOT_TEXT}
				maxWidth={slots.multiplier.width * 0.92}
			/>
		</Container>
	{/if}

	<!-- the multipliers on their cells, and flying into the right slot -->
	{#each flyers as flyer, index (index)}
		<Container
			x={flyer.x.current}
			y={flyer.y.current}
			alpha={flyer.alpha.current}
			scale={flyer.scale.current}
		>
			<IceText
				text={multiplierText(flyer.data.value)}
				size={CELL_TEXT}
				maxWidth={REEL_WIDTH * 0.92}
				red={flyer.data.red}
			/>
		</Container>
	{/each}

	<!-- the win and the multiplier flying together, and the win they make -->
	{#if merging && slotWin !== undefined}
		<IceText
			text={bookEventAmountToCurrencyString(slotWin)}
			x={winFly.x.current}
			y={winFly.y.current}
			size={winFly.size.current}
			maxWidth={winFly.maxWidth.current}
			anchor={{ x: winFly.anchor.current, y: 0.5 }}
			alpha={winFly.alpha.current}
		/>
	{/if}
	{#if merging && slotMultiplier !== undefined}
		<IceText
			text={multiplierText(slotMultiplier)}
			x={multiplierFly.x.current}
			y={multiplierFly.y.current}
			size={multiplierFly.size.current}
			maxWidth={multiplierFly.maxWidth.current}
			anchor={{ x: multiplierFly.anchor.current, y: 0.5 }}
			alpha={multiplierFly.alpha.current}
		/>
	{/if}
	{#if merged !== undefined}
		<Container
			x={BOARD_SIZES.width / 2}
			y={BOARD_SIZES.height / 2}
			scale={mergedScale.current}
			alpha={mergedAlpha.current}
		>
			<IceText
				text={bookEventAmountToCurrencyString(merged)}
				size={MERGED_TEXT}
				maxWidth={BOARD_SIZES.width * 0.9}
			/>
		</Container>
	{/if}
</BoardContainer>
