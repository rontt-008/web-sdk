import type { FirstArgOf } from 'utils-shared/types';

import type { createReelForSpinning } from './createReelForSpinning.svelte';
import type { createReelForCascading } from './createReelForCascading.svelte';

export type SpinType = 'normal' | 'fast' | 'anticipated';

export type SpinningReelSpinOptions = {
	// speed (pixel / ms)
	reelPreSpinSpeed: number;
	reelBounceBackSpeed: number;
	reelSpinSpeed: number;
	reelSpinSpeedBeforeBounce: number;
	// size
	reelBounceSizeMulti: number;
	// extra padding
	reelPaddingMultiplierNormal: number;
	reelPaddingMultiplierAnticipated: number;
	reelSpinDelay: number;
	// Anticipated reels (out of turbo) slow right down at the end, so it is clear what landed: from
	// brakeSymbols + crawlSymbols before the stop they brake from full speed to crawlSpeed, then
	// creep the last crawlSymbols in, slowing to endSpeed (pixel / ms). Without it they stop as
	// normal reels do.
	reelAnticipatedSlowdown?: {
		brakeSymbols: number;
		crawlSymbols: number;
		crawlSpeed: number;
		endSpeed: number;
	};
	// How a reel starts from rest: it lifts a little against the spin (lift, in symbols, over
	// liftDuration ms), then speeds up smoothly to reelSpinSpeed over accelerateDuration ms and keeps
	// it. Without it, a reel starting a spin jumps straight to reelSpinSpeed, and the pre-spin winds
	// up with backIn at reelPreSpinSpeed, which ends at almost 5 times that speed.
	reelStart?: {
		lift: number;
		liftDuration: number;
		accelerateDuration: number;
	};
};

export type CascadingReelSpinOptions = {
	// speed (pixel / ms) and intervals(ms) between reels/symbols
	symbolFallInSpeed: number;
	symbolFallInInterval: number;
	symbolFallInBounceSpeed: number;
	symbolFallInBounceSizeMulti: number;
	symbolFallOutSpeed: number;
	symbolFallOutInterval: number;
	// reel
	reelFallInDelay: number;
	// extra padding
	reelPaddingMultiplierNormal: number;
	reelPaddingMultiplierAnticipated: number;
	reelFallOutDelay: number;
	// How symbols move as they fall out of the board and into it (to their bounce, before it), over
	// the same time their speed gives: e.g. quadIn, dropping from rest and speeding up as if under
	// gravity. Without them they move at their speed all the way.
	symbolFallOutEasing?: (t: number) => number;
	symbolFallInEasing?: (t: number) => number;
	// The new set falling in one symbol after another: the board's rows symbolFallInInterval apart from
	// the bottom up, the padding rows with the board rows next to them (so the hidden ones add no wait
	// before the first or after the last). Without it every row, padding rows too, is an interval apart.
	symbolFallInOneByOne?: boolean;
};

type ReelCreateOptions<TRawSymbol extends object, TSymbolState extends string> = {
	initialSymbols: TRawSymbol[];
	initialSymbolState: TSymbolState;
	reelIndex: number;
	symbolHeight: number;
	onReelStopping: () => void;
	// symbolIndex: its row on the reel, counting the padding row above the board (which lands too)
	onSymbolLand: (args: { rawSymbol: TRawSymbol; symbolIndex: number }) => void;
};

export type SpinningReelCreateOptions<
	TRawSymbol extends object,
	TSymbolState extends string,
> = ReelCreateOptions<TRawSymbol, TSymbolState> & {
	// For land animations that fall in before they hit the ground: the reel's symbols go to 'land'
	// this long (ms) before the reel reaches the bottom of its slide (where it hits and bounces back),
	// while it is still coming down, so they hit as the reel does. onSymbolLand is still called once
	// the reel has stopped. Without it (or when the reel skips its slide, e.g. stopped in turbo), they
	// land once the reel has bounced back and stopped.
	landLead?: () => number;
	// For reels whose symbols aren't all as tall (Megaways: a reel shows a few big ones or many small
	// ones, LSD Bunny): how tall each is (pixel), symbolHeight then being only the usual one, which the
	// paddings, the lift and the bounce go by. All of them move at the same speed, big or small. As such
	// reels' pre-spin laps don't all end together, their spin goes on from right where each is, rather
	// than from the end of its lap. Without it every symbol is symbolHeight tall.
	getSymbolHeight?: (rawSymbol: TRawSymbol) => number;
	// Called for each of the reel's symbols the moment its land starts: with landLead, while the reel
	// is still coming down (as they go to 'land'); otherwise once it has stopped, just before
	// onSymbolLand. For sounds that should come with what is seen rather than after the bounce back.
	onSymbolLandStart?: (args: { rawSymbol: TRawSymbol; symbolIndex: number }) => void;
	// Called once for each of the spin's result symbols as it first comes into view on its way down:
	// the moment its lowest quarter is past the board's top edge (y 0). On a reel creeping in its
	// last symbols (an anticipation) that is long before they land. Every result row is told, the
	// padding rows' too (the one below the board passes through it): the game picks the rows it shows.
	onSymbolInView?: (args: { rawSymbol: TRawSymbol; symbolIndex: number }) => void;
};

export type CascadingReelCreateOptions<
	TRawSymbol extends object,
	TSymbolState extends string,
> = ReelCreateOptions<TRawSymbol, TSymbolState> & {
	// As for spinning reels, for land animations that fall in before they hit the ground: each symbol
	// goes to 'land' this long (ms) before it reaches its place as it falls in, so it hits as it
	// arrives. onSymbolLand is still called as it arrives.
	landLead?: () => number;
	// Called for each symbol the moment its land starts: with landLead, while it is still falling in
	// (as it goes to 'land'); otherwise as it arrives, just before onSymbolLand.
	onSymbolLandStart?: (args: { rawSymbol: TRawSymbol; symbolIndex: number }) => void;
	// Called once for each symbol of the new set as it first comes into view falling in: the moment its
	// lowest quarter is past the board's top edge (y 0). The padding rows' too (the one below the board
	// falls through it): the game picks the rows it shows.
	onSymbolInView?: (args: { rawSymbol: TRawSymbol; symbolIndex: number }) => void;
	// How fast the old set falls out and the new one drops in, their waits included: 1 as the spinOptions give it, 5 five
	// times as fast. Asked every frame, so a game can hurry a drop that is on its way already (stop and skip only cut the
	// wait before one short). Reels that share it keep their order. Without it a drop's times are fixed as it starts.
	dropPace?: () => number;
};

export type SpinningReel<TRawSymbol extends object, TSymbolState extends string> = ReturnType<
	typeof createReelForSpinning<TRawSymbol, TSymbolState>
>;
export type CascadingReel<TRawSymbol extends object, TSymbolState extends string> = ReturnType<
	typeof createReelForCascading<TRawSymbol, TSymbolState>
>;

export type Reel<TRawSymbol extends object, TSymbolState extends string> =
	| SpinningReel<TRawSymbol, TSymbolState>
	| CascadingReel<TRawSymbol, TSymbolState>;

export type FallOptionsTurbo = {
	fallInSpeedTurbo: number;
	fallInIntervalTurbo: number;
	fallInBounceTurbo: number;
	fallInBounceDistanceTurbo: number;

	fallOutSpeedTurbo: number;
	fallOutIntervalTurbo: number;
};

export type GetRawSymbolFromReel<TReel extends Reel<any, any>> = NonNullable<
	FirstArgOf<TReel['setSymbolsWithRawSymbols']>
>[number];
