// The anticipation's beat (the user, 2026-12-03: "make a custom reel anticipation that fits the game").
// While a reel that could still give the free spins spins on (Anticipations), the columns' light
// (Anticipation) throbs every BEAT_MS. It has no sound since 2026-12-04 (wind, thumps, dings and last its
// drone all removed by the user: "remove humming during reel anticipation").
export const ANTICIPATION_BEAT_MS = 500;

// `active` while any reel anticipates; `time`: seconds since it began
export const stateAnticipation = $state({ active: false, time: 0 });

// 1 at each beat, dying away before the next
export const throb = (time: number) => Math.exp(-((time * 1000) % ANTICIPATION_BEAT_MS) / 140);

// which beat it is in (0 the first)
export const beatOf = (time: number) => Math.floor((time * 1000) / ANTICIPATION_BEAT_MS);
