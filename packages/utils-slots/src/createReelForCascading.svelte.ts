import { backOut } from 'svelte/easing';
import { Tween } from 'svelte/motion';

import { stateBet } from 'state-shared';
import { waitForTimeout } from 'utils-shared/wait';
import { createInterruptible } from 'utils-shared/interruptible';

import type { CascadingReelCreateOptions, CascadingReelSpinOptions, SpinType } from './types';

export type CascadingReelMotion = 'fallingOut' | 'hanging' | 'fallingIn' | 'stopped';
export type CascadingReelSymbolState = 'static' | 'land' | 'spin';

export function createReelForCascading<TRawSymbol extends object, TSymbolState extends string>(
	reelOptions: CascadingReelCreateOptions<TRawSymbol, TSymbolState>,
) {
	// reelSymbols
	const getSymbolY = (symbolIndexOfBoard: number) =>
		(symbolIndexOfBoard + 0.5) * reelOptions.symbolHeight;

	const createReelSymbol = (reelSymbolOptions: { rawSymbol: TRawSymbol; symbolIndex: number }) => {
		const symbolIndexOfBoard = reelSymbolOptions.symbolIndex - 1;
		const rawSymbol = reelSymbolOptions.rawSymbol;
		const symbolState = reelOptions.initialSymbolState;

		const initY = getSymbolY(symbolIndexOfBoard);
		const symbolY = new Tween(initY);
		const oncomplete = () => {};

		const reelSymbol = $state({
			rawSymbol,
			symbolIndexOfBoard,
			symbolY,
			symbolState,
			oncomplete,
		});

		return reelSymbol;
	};

	type ReelSymbol = ReturnType<typeof createReelSymbol>;

	const createReelSymbols: (value: TRawSymbol[]) => ReelSymbol[] = (rawSymbols) => {
		const reelSymbols = rawSymbols.map((rawSymbol, symbolIndex) =>
			createReelSymbol({ rawSymbol, symbolIndex }),
		);

		return reelSymbols;
	};

	const updateSymbols = (value: TRawSymbol[]) =>
		reelState.symbols.map((reelSymbol, symbolIndex) => {
			reelSymbol.rawSymbol = value[symbolIndex];
			reelSymbol.symbolState = 'static' as TSymbolState;
		});

	// constants
	const reelLength = reelOptions.initialSymbols.length;
	const reelLengthInBoard = reelLength - 2;

	// interruptible
	const interruptible = createInterruptible();
	// (the wait of a reel that may not be stopped early, an anticipated one: only skip cuts it short)
	const anticipationInterruptible = createInterruptible();
	let skipped = false;

	// reactive states
	const reelState = $state({
		symbols: createReelSymbols(reelOptions.initialSymbols),
		motion: 'stopped' as CascadingReelMotion,
		spinType: 'normal' as SpinType,
		anticipating: false,
		readyToSpin: () => {},
		spinOptions: () => ({}) as CascadingReelSpinOptions,
	});
	const basePaddingSize = () => reelLength * reelState.spinOptions().reelPaddingMultiplierNormal;
	const anticipatedPaddingSize = () =>
		reelLength * reelState.spinOptions().reelPaddingMultiplierAnticipated;

	// internal states
	let targetSymbols = reelOptions.initialSymbols;
	let onSpinFinishing: () => void = () => {};
	let noStop = false;
	let paddingSize = 0;

	const delaySpinByReelIndex = async () => {
		await waitAtPace(reelState.spinOptions().reelFallOutDelay * reelOptions.reelIndex);
	};

	const preSpin = async ({
		isTurboBeforeAll,
	}: {
		isTurboBeforeAll: boolean; // To avoid previous spinType has effect on "getSpinOption" in "slideDownLoop"
	}) => {
		reelState.spinType = isTurboBeforeAll ? 'fast' : 'normal';
		if (!isTurboBeforeAll) await delaySpinByReelIndex();
		await fallOut();
	};

	const moveAllSymbolsWith = async (moveSymbol: (reelSymbol: ReelSymbol) => Promise<void>) => {
		await Promise.all(reelState.symbols.map(moveSymbol));
	};

	const fallOut = async () => {
		reelState.motion = 'fallingOut';

		await moveAllSymbolsWith(async (reelSymbol) => {
			const oldSymbolY = reelSymbol.symbolY.current;
			const newSymbolY = getSymbolY(reelSymbol.symbolIndexOfBoard + reelLength);
			const distance = newSymbolY - oldSymbolY;
			const duration = distance / reelState.spinOptions().symbolFallOutSpeed;
			const delay =
				reelState.spinOptions().symbolFallOutInterval *
				(reelLengthInBoard - reelSymbol.symbolIndexOfBoard);

			await waitAtPace(delay);
			reelSymbol.symbolState = 'spin' as TSymbolState;
			await fallTo(reelSymbol, newSymbolY, {
				duration,
				easing: reelState.spinOptions().symbolFallOutEasing,
			});
		});

		reelState.motion = 'hanging';
	};

	const hanging = async () => {
		updateSymbols(targetSymbols);

		await moveAllSymbolsWith(async (reelSymbol) => {
			const newSymbolY = getSymbolY(reelSymbol.symbolIndexOfBoard - reelLength + 0.5);
			const duration = 0;

			await reelSymbol.symbolY.set(newSymbolY, { duration });
		});
	};

	// A symbol of the new set coming into view as it falls in (onSymbolInView): watched each frame until
	// its lowest quarter is past the board's top edge (y 0); the returned stop tells it then if it is in
	// view by now (it has arrived), and stops watching.
	const watchComingIntoView = (reelSymbol: ReelSymbol) => {
		const onSymbolInView = reelOptions.onSymbolInView;
		if (!onSymbolInView || typeof requestAnimationFrame === 'undefined') return () => {};
		const inView = () => reelSymbol.symbolY.current > -0.25 * reelOptions.symbolHeight;
		let told = false;
		const check = () => {
			if (told || !inView()) return;
			told = true;
			onSymbolInView({
				rawSymbol: reelSymbol.rawSymbol,
				symbolIndex: reelSymbol.symbolIndexOfBoard + 1,
			});
		};
		let watching = true;
		const frame = () => {
			if (!watching) return;
			check();
			if (!told) requestAnimationFrame(frame);
		};
		requestAnimationFrame(frame);
		return () => {
			if (!watching) return;
			check();
			watching = false;
		};
	};

	// With dropPace: the time a part of the drop takes (ms at pace 1), run frame by frame at the pace of the moment.
	// onframe gets how much of it has gone by, and how long the rest will take at this pace.
	const runAtPace = (
		time: number,
		pace: () => number,
		onframe?: (args: { gone: number; left: number }) => void,
	) =>
		new Promise<void>((resolve) => {
			let gone = 0;
			let last = performance.now();
			const frame = (now: number) => {
				const speed = pace();
				gone = Math.min(time, gone + Math.max(0, now - last) * speed);
				last = Math.max(last, now);
				onframe?.({ gone, left: (time - gone) / speed });
				if (gone < time) requestAnimationFrame(frame);
				else resolve();
			};
			if (time > 0) requestAnimationFrame(frame);
			else {
				onframe?.({ gone: 0, left: 0 });
				resolve();
			}
		});

	const waitAtPace = (time: number) =>
		reelOptions.dropPace ? runAtPace(time, reelOptions.dropPace) : waitForTimeout(time);

	// A symbol's way down to `y`, `delay` from now. onfalling: with dropPace, each frame till it is there, how long that
	// will still take (ms).
	const fallTo = async (
		reelSymbol: ReelSymbol,
		y: number,
		{
			delay = 0,
			duration,
			easing,
			onfalling,
		}: {
			delay?: number;
			duration: number;
			easing?: (t: number) => number;
			onfalling?: (left: number) => void;
		},
	) => {
		const pace = reelOptions.dropPace;
		if (!pace) {
			await reelSymbol.symbolY.set(y, { duration, delay, easing });
			return;
		}
		const from = reelSymbol.symbolY.current;
		await runAtPace(delay + duration, pace, ({ gone, left }) => {
			const share = duration > 0 ? Math.max(0, gone - delay) / duration : 1;
			reelSymbol.symbolY.set(share < 1 ? from + (y - from) * (easing?.(share) ?? share) : y, {
				duration: 0,
			});
			if (left > 0) onfalling?.(left);
		});
	};

	const fallIn = async () => {
		const fallInDelayMultiplier = paddingSize / reelLength - 1;
		const waitToStartFallingIn = async () => {
			await waitAtPace(reelState.spinOptions().reelFallInDelay * fallInDelayMultiplier);
		};

		// Q: When to skip the waitToStartFallingIn?
		// A: When stop button is clicked(isTurbo) and is noStop is false, or always once skip is called
		if (skipped) {
			// skip
		} else if (noStop) {
			await anticipationInterruptible.add(waitToStartFallingIn);
		} else if (stateBet.isTurbo) {
			// skip
		} else {
			await interruptible.add(waitToStartFallingIn);
		}

		reelState.motion = 'fallingIn';
		const landLead = () => reelOptions.landLead?.() ?? 0;

		await moveAllSymbolsWith(async (reelSymbol) => {
			const oldSymbolY = reelSymbol.symbolY.current;
			const newSymbolY = getSymbolY(reelSymbol.symbolIndexOfBoard);
			const distance = newSymbolY - oldSymbolY;
			// (one by one: the n-th board row from the bottom n intervals on, a padding row with its neighbour)
			const intervals = reelState.spinOptions().symbolFallInOneByOne
				? Math.min(
						reelLengthInBoard - 1,
						Math.max(0, reelLengthInBoard - 1 - reelSymbol.symbolIndexOfBoard),
					)
				: reelLengthInBoard - reelSymbol.symbolIndexOfBoard;
			const delay = reelState.spinOptions().symbolFallInInterval * intervals;
			const bounceDistance =
				reelOptions.symbolHeight * reelState.spinOptions().symbolFallInBounceSizeMulti;
			const bounceDuration = bounceDistance / reelState.spinOptions().symbolFallInBounceSpeed;
			const landDuration = (distance - bounceDistance) / reelState.spinOptions().symbolFallInSpeed;

			// (landLead: it goes to 'land' that long before it arrives, unless it has arrived already)
			let arrived = false;
			let landStarted = false;
			const startLand = () => {
				reelSymbol.symbolState = 'land' as TSymbolState;
				if (landStarted) return;
				landStarted = true;
				reelOptions.onSymbolLandStart?.({
					rawSymbol: reelSymbol.rawSymbol,
					symbolIndex: reelSymbol.symbolIndexOfBoard + 1,
				});
			};
			const lead = landLead();
			if (lead > 0 && !reelOptions.dropPace) {
				waitForTimeout(delay + Math.max(0, landDuration - lead)).then(() => {
					if (!arrived) startLand();
				});
			}
			const stopWatching = watchComingIntoView(reelSymbol);
			await fallTo(reelSymbol, newSymbolY - bounceDistance, {
				duration: landDuration,
				delay,
				easing: reelState.spinOptions().symbolFallInEasing,
				onfalling: (left) => {
					if (!landStarted && left <= landLead()) startLand();
				},
			});
			arrived = true;
			stopWatching();
			startLand();
			reelOptions.onSymbolLand({
				rawSymbol: reelSymbol.rawSymbol,
				symbolIndex: reelSymbol.symbolIndexOfBoard + 1,
			});
			if (reelSymbol.symbolIndexOfBoard === reelLengthInBoard - 1) {
				onSpinFinishing();
			}
			await fallTo(reelSymbol, newSymbolY, { duration: bounceDuration, easing: backOut });
		});

		reelState.motion = 'stopped';
	};

	const generalSpin = async () => {
		const isHanging = reelState.motion === 'hanging';

		if (!isHanging) await fallOut();
		await hanging();
		await fallIn();
	};

	// Keep redundancy here for the comparison to createSpinningReel
	const fastSpin = () => generalSpin();
	const normalSpin = () => generalSpin();
	const anticipatedSpin = () => generalSpin();

	const SPIN_MAP = {
		fast: fastSpin,
		normal: normalSpin,
		anticipated: anticipatedSpin,
	};

	const prepareToSpin = (prepareToSpinOptions: {
		noStop: boolean;
		spinType: SpinType;
		symbols: TRawSymbol[];
		paddingPosition: number;
		onSpinFinishing: () => void;
		previousPaddingSize: number;
	}) => {
		reelState.spinType = prepareToSpinOptions.spinType;

		skipped = false;
		noStop = prepareToSpinOptions.noStop;
		targetSymbols = prepareToSpinOptions.symbols;
		onSpinFinishing = prepareToSpinOptions.onSpinFinishing;

		const GET_PADDING_SIZE_MAP = {
			fast: 0,
			normal: prepareToSpinOptions.previousPaddingSize + basePaddingSize(),
			anticipated: prepareToSpinOptions.previousPaddingSize + anticipatedPaddingSize(),
		};

		paddingSize = GET_PADDING_SIZE_MAP[prepareToSpinOptions.spinType];

		return paddingSize;
	};

	const spin = async () => {
		await SPIN_MAP[reelState.spinType]();
	};

	const setSymbolsWithRawSymbols = (value?: TRawSymbol[]) => {
		reelState.motion = 'stopped';
		if (value) {
			updateSymbols(value);
		}
	};

	const stop = () => {
		interruptible.interrupt();
	};

	// Drops the reel's new set in at once: as stop, and an anticipated reel too (stop leaves it waiting)
	const skip = () => {
		skipped = true;
		interruptible.interrupt();
		anticipationInterruptible.interrupt();
	};

	const readyToSpinEffect = () => {
		$effect(() => {
			if (reelState.motion === 'hanging') {
				reelState.readyToSpin();
			}
		});
	};

	return {
		// from options
		reelIndex: reelOptions.reelIndex,
		symbolHeight: reelOptions.symbolHeight,
		onReelStopping: reelOptions.onReelStopping,
		reelLength,
		// reactive states
		reelState,
		// methods
		preSpin,
		prepareToSpin,
		spin,
		stop,
		skip,
		setSymbolsWithRawSymbols,
		readyToSpinEffect,
	};
}
