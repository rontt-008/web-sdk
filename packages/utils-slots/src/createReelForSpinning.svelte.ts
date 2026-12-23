import _ from 'lodash';
import { Tween } from 'svelte/motion';
import { sineOut, backIn, linear } from 'svelte/easing';

import { stateBet } from 'state-shared';
import { waitForTimeout } from 'utils-shared/wait';
import { createInterruptible } from 'utils-shared/interruptible';

import type { SpinningReelCreateOptions, SpinningReelSpinOptions, SpinType } from './types';

export type SpinningReelMotion = 'spinning' | 'bouncing' | 'stopped';
export type SpinningReelSymbolState = 'static' | 'land' | 'spin';

export function createReelForSpinning<TRawSymbol extends object, TSymbolState extends string>(
	reelOptions: SpinningReelCreateOptions<TRawSymbol, TSymbolState>,
) {
	// how tall a symbol is: symbolHeight, unless the game gives each its own (getSymbolHeight)
	const heightOf = (rawSymbol: TRawSymbol) =>
		reelOptions.getSymbolHeight?.(rawSymbol) ?? reelOptions.symbolHeight;

	// reelSymbols
	const createReelSymbol = (reelSymbolOptions: { rawSymbol: TRawSymbol; symbolIndex: number }) => {
		const rawSymbol = reelSymbolOptions.rawSymbol;
		const symbolIndex = reelSymbolOptions.symbolIndex;
		// how far down the reel it starts (stackSymbols)
		const top = symbolIndex * reelOptions.symbolHeight;
		const symbolState = reelOptions.initialSymbolState;
		const symbolY = () => reelY.current + reelSymbol.top + heightOf(reelSymbol.rawSymbol) / 2;
		const oncomplete = () => {};

		const reelSymbol = $state({
			id: {},
			rawSymbol,
			symbolIndex,
			top,
			symbolState,
			symbolY,
			oncomplete,
		});

		return reelSymbol;
	};

	type ReelSymbol = ReturnType<typeof createReelSymbol>;

	// places symbols on the reel from its top down, each right under the one before; how tall they are
	// together
	const stackSymbols = (reelSymbols: ReelSymbol[]) => {
		let height = 0;
		reelSymbols.forEach((reelSymbol, symbolIndex) => {
			reelSymbol.symbolIndex = symbolIndex;
			reelSymbol.top = height;
			height += heightOf(reelSymbol.rawSymbol);
		});
		return height;
	};

	const createReelSymbols: (value: TRawSymbol[]) => ReelSymbol[] = (rawSymbols) => {
		const reelSymbols = rawSymbols.map((rawSymbol, symbolIndex) =>
			createReelSymbol({ rawSymbol, symbolIndex }),
		);
		stackSymbols(reelSymbols);

		return reelSymbols;
	};

	const updateAllReelSymbolState = (value: SpinningReelSymbolState) => {
		reelState.symbols.forEach((reelSymbol, symbolIndex) => {
			reelSymbol.symbolState = value as TSymbolState;
			if (value === 'land') {
				reelOptions.onSymbolLandStart?.({ rawSymbol: reelSymbol.rawSymbol, symbolIndex });
				reelOptions.onSymbolLand({ rawSymbol: reelSymbol.rawSymbol, symbolIndex });
			}
		});
	};

	// constants
	const defaultY = -reelOptions.symbolHeight;
	const reelLength = reelOptions.initialSymbols.length;
	// where the reel is with these at rest on it: the first, the padding one, just above the board
	const restY = (reelSymbols: ReelSymbol[] = targetSymbols) =>
		reelSymbols.length > 0 ? -heightOf(reelSymbols[0].rawSymbol) : defaultY;

	// interruptible
	const interruptible = createInterruptible();
	// the reels from the first anticipated one on (noStop) ignore stop, so skip interrupts them on its own
	const skipInterruptible = createInterruptible();

	// reactive states
	const reelState = $state({
		symbols: createReelSymbols(reelOptions.initialSymbols),
		motion: 'stopped' as SpinningReelMotion,
		// from the moment it starts to spin (its pre-spin too) until it stops and bounces back: its
		// symbols just scroll by, at rest, so a game can draw them more simply meanwhile
		scrolling: false,
		spinType: 'normal' as SpinType,
		anticipating: false,
		readyToSpin: () => {},
		spinOptions: () => ({}) as SpinningReelSpinOptions,
	});
	const reelY = new Tween(restY(reelState.symbols));
	const basePaddingSize = () => reelLength * reelState.spinOptions().reelPaddingMultiplierNormal;
	const anticipatedPaddingSize = () =>
		reelLength * reelState.spinOptions().reelPaddingMultiplierAnticipated;

	// internal states
	let isPreSpinning = false;
	let targetPaddingPosition = reelLength - 1;
	// what the reel goes on from as it spins, and where it is with only that on it
	let prevSymbols: ReelSymbol[] = createReelSymbols(reelOptions.initialSymbols);
	let prevY = restY(prevSymbols);
	let targetSymbols: ReelSymbol[] = createReelSymbols(reelOptions.initialSymbols);
	let paddingRawReel: TRawSymbol[] = reelOptions.initialSymbols;
	let onSpinFinishing: () => void = () => {};
	let noStop = false;
	// set by skip during a spin, until the spin ends
	let skipRequested = false;
	let paddingSize = 0;
	// when the slide now playing is due to end (performance.now); it does on the first frame after that
	let slideEnd = 0;
	// the board's symbols landing before the reel hits the bottom of its slide (landLead): where
	// that is, and once its last stretch there starts, when they land
	let landEarly:
		| { stopY: number; timer?: ReturnType<typeof setTimeout>; done: boolean }
		| undefined;

	// a slide starting now, taking duration ms: if it is the last stretch to the bottom, the symbols
	// land landLead before it ends (at once if it is shorter)
	const scheduleLand = (targetY: number, duration: number) => {
		if (!landEarly || landEarly.done || targetY !== landEarly.stopY) return;
		const early = landEarly;
		clearTimeout(early.timer);
		early.timer = setTimeout(
			() => {
				early.done = true;
				targetSymbols.forEach((reelSymbol) => (reelSymbol.symbolState = 'land' as TSymbolState));
				targetSymbols.forEach((reelSymbol, symbolIndex) =>
					reelOptions.onSymbolLandStart?.({ rawSymbol: reelSymbol.rawSymbol, symbolIndex }),
				);
			},
			Math.max(0, duration - (reelOptions.landLead?.() ?? 0)),
		);
	};

	const getPaddingRawSymbol = ({
		paddingRawReel,
		index,
	}: {
		paddingRawReel: TRawSymbol[];
		index: number;
	}) => {
		const length = paddingRawReel.length;
		if (index >= length) return paddingRawReel[index % length];
		if (index <= -1) return paddingRawReel[length + index];
		return paddingRawReel[index];
	};

	const getPaddingRawSymbols = ({
		paddingRawReel,
		start,
		length,
	}: {
		paddingRawReel: TRawSymbol[];
		start: number;
		length: number;
	}) =>
		_.range(length).map((index) => {
			const targetIndex = start + index;
			return getPaddingRawSymbol({ paddingRawReel, index: targetIndex });
		});

	// What the reel goes on from as it spins: the symbols it is to stop with, or already has. With
	// getSymbolHeight, it is those of reelSymbols (now on the reel) from the top of the board down:
	// the one above it would make the way longer or shorter by its own height.
	const keepPrevSymbols = (reelSymbols: ReelSymbol[]) => {
		prevSymbols = targetSymbols;
		prevY = restY(prevSymbols);
		if (!reelOptions.getSymbolHeight) return;
		prevSymbols = reelSymbols.filter(
			({ rawSymbol, top }) => reelY.current + top + heightOf(rawSymbol) > 1,
		);
		prevY = reelY.current + (prevSymbols[0]?.top ?? 0);
	};

	// (all in one go, not async: nothing sees the new symbols before the reel is moved to go with them)
	const addPadding = (paddingSizeValue: number) => {
		const paddingRawSymbols = getPaddingRawSymbols({
			paddingRawReel,
			start: targetPaddingPosition,
			length: paddingSizeValue,
		});
		const paddingSymbols = createReelSymbols(paddingRawSymbols);
		const symbolsForSpin: ReelSymbol[] = [...targetSymbols, ...paddingSymbols, ...prevSymbols];
		const height = stackSymbols(symbolsForSpin);
		reelState.symbols = [...symbolsForSpin];

		// where the reel starts so the previous symbols stay where they were
		const topY = prevY - (prevSymbols[0]?.top ?? height);
		return topY;
	};

	const slideY = async ({
		reelY: targetY,
		speed,
		easing = undefined,
	}: {
		reelY: number;
		speed: number;
		easing?: (value: number) => number;
	}) => {
		const currentY = reelY.current;
		const distance = Math.abs(targetY - currentY);
		const duration = distance / speed; // (speed unit: pixel / ms)

		slideEnd = performance.now() + duration;
		scheduleLand(targetY, duration);
		await reelY.set(targetY, { duration, easing });
	};

	// slides to targetY slowing evenly from one speed to the other (pixel / ms)
	const slideYSlowingDown = async ({
		reelY: targetY,
		fromSpeed,
		toSpeed,
	}: {
		reelY: number;
		fromSpeed: number;
		toSpeed: number;
	}) => {
		const distance = Math.abs(targetY - reelY.current);
		const duration = (2 * distance) / (fromSpeed + toSpeed);
		// the part of the distance covered by time t (0 to 1), as the speed falls in a straight line
		const easing = (t: number) =>
			(2 * (fromSpeed * t - ((fromSpeed - toSpeed) * t * t) / 2)) / (fromSpeed + toSpeed);

		scheduleLand(targetY, duration);
		await reelY.set(targetY, { duration, easing });
	};

	// Slides to targetY starting from rest, as reelStart has it: lifted a little against the way it
	// goes and settled, then speeding up smoothly to speed, then keeping it. The easing is where
	// along the way the reel is at each moment (below 0 while lifted).
	const slideYFromRest = async ({ reelY: targetY, speed }: { reelY: number; speed: number }) => {
		const reelStart = reelState.spinOptions().reelStart;
		const distance = Math.abs(targetY - reelY.current);
		if (!reelStart || distance === 0) return slideY({ reelY: targetY, speed });
		const lift = reelStart.lift * reelOptions.symbolHeight;
		const liftDuration = lift > 0 ? reelStart.liftDuration : 0;
		// a short way: it speeds up for as long as the way allows
		const accelerate = Math.min(reelStart.accelerateDuration, (2 * (distance + lift)) / speed);
		const cruise = (distance + lift) / speed - accelerate / 2;
		const duration = liftDuration + accelerate + cruise;
		const at = (time: number) => {
			if (time < liftDuration) return (-lift / 2) * (1 - Math.cos((Math.PI * time) / liftDuration));
			const u = accelerate > 0 ? Math.min(time - liftDuration, accelerate) / accelerate : 1;
			// the speed rises as sin² from 0 to speed, so it neither jerks into nor out of it
			const ramped = speed * accelerate * (u / 2 - Math.sin(Math.PI * u) / (2 * Math.PI));
			return -lift + ramped + speed * Math.max(0, time - liftDuration - accelerate);
		};

		slideEnd = performance.now() + duration;
		scheduleLand(targetY, duration);
		await reelY.set(targetY, { duration, easing: (t) => at(t * duration) / distance });
	};

	// The first stretch of a spin that starts from rest speeds up (see slideYFromRest) rather than
	// starting at full speed; a reel already going (pre-spinning) keeps its speed.
	let fromRest = false;
	const slideYAtSpeed = async (options: { reelY: number; speed: number }) => {
		if (!fromRest) return slideY(options);
		fromRest = false;
		await slideYFromRest(options);
	};

	const placeY = (targetY: number) => reelY.set(targetY, { duration: 0 });

	const removePaddingAndBounceBack = async () => {
		reelState.symbols = [...targetSymbols];
		placeY(restY() + reelOptions.symbolHeight * reelState.spinOptions().reelBounceSizeMulti);
		await slideY({
			reelY: restY(),
			speed: reelState.spinOptions().reelBounceBackSpeed,
			easing: sineOut,
		});
		setSymbolsWithReelSymbols(targetSymbols);
	};

	// a lap of the pre-spin, late ms into it already
	const preSpinPadding = async ({
		preSpinPaddingRawReel,
		late = 0,
	}: {
		preSpinPaddingRawReel: TRawSymbol[];
		late?: number;
	}) => {
		const randomStart = Math.floor(Math.random() * preSpinPaddingRawReel.length);
		keepPrevSymbols(targetSymbols);
		const targetRawSymbols = getPaddingRawSymbols({
			paddingRawReel: preSpinPaddingRawReel,
			start: randomStart,
			length: reelLength,
		});
		targetSymbols = createReelSymbols(targetRawSymbols);
		const topY = addPadding(0);
		const ahead = Math.min(late * reelState.spinOptions().reelSpinSpeed, (restY() - topY) / 2);
		await placeY(topY + ahead);
	};

	const preSpinSlideDownLoop = async ({
		isTurboBeforeAll,
		preSpinPaddingRawReel,
	}: {
		isTurboBeforeAll: boolean;
		preSpinPaddingRawReel: TRawSymbol[];
	}) => {
		let started = false;
		while (isPreSpinning) {
			if (!started && reelState.spinOptions().reelStart) {
				// winds up to the speed of the laps after it, so it goes on into them smoothly
				await slideYFromRest({ reelY: restY(), speed: reelState.spinOptions().reelSpinSpeed });
			} else {
				const speed = started
					? reelState.spinOptions().reelSpinSpeed
					: reelState.spinOptions().reelPreSpinSpeed;
				const easing = started || isTurboBeforeAll ? linear : backIn;
				await slideY({ reelY: restY(), speed, easing });
			}
			// (getSymbolHeight) by the frame it ends on, a lap is over by part of a frame: the next goes on
			// from there, or the reel would hang for a moment every lap
			const late = reelOptions.getSymbolHeight ? performance.now() - slideEnd : 0;
			await preSpinPadding({ preSpinPaddingRawReel, late });
			if (!started) {
				reelState.motion = 'spinning';
				updateAllReelSymbolState('spin');
				started = true;
			}
		}
	};

	const delaySpinByReelIndex = async () => {
		await waitForTimeout(reelState.spinOptions().reelSpinDelay * reelOptions.reelIndex);
	};

	const preSpin = async ({
		isTurboBeforeAll,
		preSpinPaddingReel,
	}: {
		isTurboBeforeAll: boolean; // To avoid previous spinType has effect on "getSpinOption" in "preSpinSlideDownLoop"
		preSpinPaddingReel: TRawSymbol[];
	}) => {
		const preSpinPaddingRawReel = preSpinPaddingReel;

		isPreSpinning = true;
		skipRequested = false;
		reelState.scrolling = true;
		reelState.spinType = isTurboBeforeAll ? 'fast' : 'normal';
		await preSpinPadding({ preSpinPaddingRawReel });
		if (!isTurboBeforeAll) await delaySpinByReelIndex();
		preSpinSlideDownLoop({ isTurboBeforeAll, preSpinPaddingRawReel });
	};

	// The spin's result symbols coming into view (onSymbolInView): watched each frame from when they
	// are placed above the board until the reel is down; the returned stop tells any that came into
	// view at the last moment (a skip puts them in place at once), then stops watching.
	const watchSymbolsComingIntoView = () => {
		const onSymbolInView = reelOptions.onSymbolInView;
		if (!onSymbolInView || typeof requestAnimationFrame === 'undefined') return () => {};
		const symbols = targetSymbols;
		const height = reelOptions.symbolHeight;
		const inView = (reelSymbol: ReelSymbol) =>
			reelY.current + (reelSymbol.symbolIndex + 0.5) * height > -0.25 * height;
		const pending = new Set(symbols.filter((reelSymbol) => !inView(reelSymbol)));
		let watching = true;
		const check = () => {
			pending.forEach((reelSymbol) => {
				if (!inView(reelSymbol)) return;
				pending.delete(reelSymbol);
				onSymbolInView({
					rawSymbol: reelSymbol.rawSymbol,
					symbolIndex: symbols.indexOf(reelSymbol),
				});
			});
		};
		const frame = () => {
			if (!watching) return;
			check();
			if (pending.size) requestAnimationFrame(frame);
		};
		requestAnimationFrame(frame);
		return () => {
			if (!watching) return;
			check();
			watching = false;
		};
	};

	const generalSpinWith = async ({ slideDown }: { slideDown: () => Promise<void> }) => {
		const isSpinning = reelState.motion === 'spinning';

		const topY = addPadding(paddingSize);
		await placeY(topY);
		const stopWatching = watchSymbolsComingIntoView();

		if (!isSpinning) {
			reelState.motion = 'spinning';
			updateAllReelSymbolState('spin');
		}

		const bounceSize = reelOptions.symbolHeight * reelState.spinOptions().reelBounceSizeMulti;
		landEarly = reelOptions.landLead ? { stopY: restY() + bounceSize, done: false } : undefined;

		// Q: When to skip the slideDown?
		// A: When skip was called, or when it's preSpinning(isSpinning) and stop button is clicked(isTurbo)
		// and is noStop is false. Only skip cuts the noStop reels (e.g. the anticipated ones) short.
		if (skipRequested) {
			// skip
		} else if (noStop) {
			await skipInterruptible.add(slideDown);
		} else if (stateBet.isTurbo && isSpinning) {
			// skip
		} else {
			await interruptible.add(slideDown);
		}

		// landed already (landLead) or not: no later than now (a slide cut short or skipped lands them
		// as it always has, once the reel has stopped)
		clearTimeout(landEarly?.timer);
		const landedEarly = landEarly?.done ?? false;
		landEarly = undefined;

		// stopping: from here (with its symbols back to the board's) they are drawn as usual
		reelState.scrolling = false;
		reelState.motion = 'bouncing';
		onSpinFinishing();
		const bouncingBack = removePaddingAndBounceBack();
		// (down at the bottom of its bounce now: any result symbol a skip put in view is told now)
		stopWatching();
		await bouncingBack;
		reelState.motion = 'stopped';
		if (landedEarly) {
			// landing already, as they hit: the game is told now, as it always is
			reelState.symbols.forEach((reelSymbol, symbolIndex) =>
				reelOptions.onSymbolLand({ rawSymbol: reelSymbol.rawSymbol, symbolIndex }),
			);
		} else {
			updateAllReelSymbolState('land');
		}
	};

	// down to the stop, the last stretch (basePaddingSize symbols) at its own speed; if that is the
	// same, in one go
	const slideToStop = async () => {
		const spinOptions = reelState.spinOptions();
		const bounceSize = reelOptions.symbolHeight * spinOptions.reelBounceSizeMulti;

		if (spinOptions.reelSpinSpeedBeforeBounce !== spinOptions.reelSpinSpeed) {
			await slideYAtSpeed({
				reelY: defaultY * basePaddingSize(),
				speed: spinOptions.reelSpinSpeed,
			});
		}
		await slideYAtSpeed({
			reelY: restY() + bounceSize,
			speed: spinOptions.reelSpinSpeedBeforeBounce,
		});
	};

	const fastSpin = () =>
		generalSpinWith({
			slideDown: async () => {
				const bounceSize = reelOptions.symbolHeight * reelState.spinOptions().reelBounceSizeMulti;

				await slideYAtSpeed({
					reelY: restY() + bounceSize,
					speed: reelState.spinOptions().reelSpinSpeed,
				});
			},
		});

	const normalSpin = () => generalSpinWith({ slideDown: slideToStop });

	const anticipatedSpin = () =>
		generalSpinWith({
			slideDown: async () => {
				const spinOptions = reelState.spinOptions();
				const bounceSize = reelOptions.symbolHeight * spinOptions.reelBounceSizeMulti;
				const slowdown = stateBet.isTurbo ? undefined : spinOptions.reelAnticipatedSlowdown;

				if (slowdown) {
					// full speed until a few symbols before the stop, then it brakes to a crawl and creeps
					// the last symbols in
					const stopY = restY() + bounceSize;
					const crawlY = stopY - slowdown.crawlSymbols * reelOptions.symbolHeight;
					const brakeY = crawlY - slowdown.brakeSymbols * reelOptions.symbolHeight;
					if (reelY.current < brakeY) {
						await slideYAtSpeed({ reelY: brakeY, speed: spinOptions.reelSpinSpeed });
					}
					await slideYSlowingDown({
						reelY: crawlY,
						fromSpeed: spinOptions.reelSpinSpeed,
						toSpeed: slowdown.crawlSpeed,
					});
					await slideYSlowingDown({
						reelY: stopY,
						fromSpeed: slowdown.crawlSpeed,
						toSpeed: slowdown.endSpeed,
					});
					return;
				}

				await slideToStop();
			},
		});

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
		paddingReel: TRawSymbol[];
		onSpinFinishing: () => void;
		previousPaddingSize: number;
	}) => {
		reelState.spinType = prepareToSpinOptions.spinType;

		noStop = prepareToSpinOptions.noStop;
		keepPrevSymbols(reelState.symbols);
		targetPaddingPosition = prepareToSpinOptions.paddingPosition;
		targetSymbols = createReelSymbols(prepareToSpinOptions.symbols);
		paddingRawReel = prepareToSpinOptions.paddingReel;
		onSpinFinishing = prepareToSpinOptions.onSpinFinishing;

		const GET_PADDING_SIZE_MAP = {
			fast: prepareToSpinOptions.previousPaddingSize + 0,
			normal: prepareToSpinOptions.previousPaddingSize + basePaddingSize(),
			anticipated: prepareToSpinOptions.previousPaddingSize + anticipatedPaddingSize(),
		};

		paddingSize = GET_PADDING_SIZE_MAP[prepareToSpinOptions.spinType];

		return paddingSize;
	};

	const spin = async () => {
		// neither pre-spinning nor moving: it starts from rest
		fromRest = !isPreSpinning && reelState.motion === 'stopped';
		isPreSpinning = false;
		reelState.scrolling = true;

		await SPIN_MAP[reelState.spinType]();

		fromRest = false;
		interruptible.clear();
		skipInterruptible.clear();
		skipRequested = false;
	};

	const setSymbolsWithReelSymbols = (reelSymbols?: ReelSymbol[]) => {
		reelState.motion = 'stopped';
		reelState.scrolling = false;
		if (reelSymbols) {
			prevSymbols = [...reelSymbols];
			targetSymbols = [...reelSymbols];
			paddingRawReel = reelOptions.initialSymbols;
			reelState.symbols = [...reelSymbols];
		}
		placeY(restY());
	};

	const setSymbolsWithRawSymbols = (rawSymbols?: TRawSymbol[]) => {
		const newSymbols = rawSymbols ? createReelSymbols(rawSymbols) : undefined;
		setSymbolsWithReelSymbols(newSymbols);
	};

	const stop = () => {
		interruptible.interrupt();
	};

	// Like stop, but it also cuts short the reels stop leaves alone (from the first anticipated reel
	// on), and a reel that hasn't started sliding down yet stops as soon as it would.
	const skip = () => {
		if (isPreSpinning || reelState.motion !== 'stopped') skipRequested = true;
		interruptible.interrupt();
		skipInterruptible.interrupt();
	};

	const readyToSpinEffect = () => {
		$effect(() => {
			if (reelY.current === restY()) {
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
		// where the reel is (pixel), e.g. to tell how fast it moves; it jumps back as it moves its
		// symbols round for each lap
		position: () => reelY.current,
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
