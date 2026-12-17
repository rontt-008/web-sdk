// The anticipation's beat (the user, 2026-12-03: "make a custom reel anticipation that fits the game").
// While a reel that could still give the free spins spins on (Anticipations), the columns' light
// (Anticipation) throbs every BEAT_MS. Its wind, thumps, dings and drone were all removed by the user
// on 2026-12-04 ("remove humming during reel anticipation"). Since 2026-12-06 (feedback: "no scatter
// tease effects or sound?") each anticipated reel plays a rising frost crackle while it waits
// (sfx_anticipation_<n>: no tones at all), and the FS badges already down tease (ScatterTease).
export const ANTICIPATION_BEAT_MS = 500;

// `active` while any reel anticipates; `time`: seconds since it began; `count`: how many reels have
// anticipated since then (the n-th one's crackle is a step higher)
export const stateAnticipation = $state({ active: false, time: 0, count: 0 });

// 1 at each beat, dying away before the next
export const throb = (time: number) => Math.exp(-((time * 1000) % ANTICIPATION_BEAT_MS) / 140);

// which beat it is in (0 the first)
export const beatOf = (time: number) => Math.floor((time * 1000) / ANTICIPATION_BEAT_MS);

// The FS badges already down while the anticipation runs (ScatterTease, ReelSymbol): their own idle
// glow (the light through their ice and the shine down their letters, LetterGlow) plays over and over,
// all of them together. Its ids are below 0, so they are never letterIdle's.
export const teaseGlow = $state({ id: 0, startedAt: 0 });

export const startTeaseGlow = () => {
	teaseGlow.id = Math.min(0, teaseGlow.id) - 1;
	teaseGlow.startedAt = performance.now();
};

// the tease's glow of `id` is over: again, while the anticipation runs (unless one has started since)
export const endTeaseGlow = (id: number) => {
	if (id === teaseGlow.id && stateAnticipation.active) startTeaseGlow();
};

// a slight shiver of the FS badges on each beat, as the cold shakes them (radians; not a swell: the
// user, 2026-12-04, "no popping animation for the fs symbols during it")
export const teaseShiver = (time: number) =>
	0.035 * throb(time) * Math.sin(2 * Math.PI * 13 * ((time * 1000) % ANTICIPATION_BEAT_MS) / 1000);
