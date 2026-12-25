import type { getContextSpine } from 'pixi-svelte';

type Spine = ReturnType<typeof getContextSpine>;

// Plays a Spine animation once on a track above the others, added on to what they do instead of taking
// over from it: for ones that hold only what they add (the bunny's `throw` and `glow`, from nothing to
// nothing, art-source/bunny-motion.py; the logo's `intro`, logo-spine.py), so nothing under them stops
// and nothing jumps as they start or end. Played again while it is still going, the one before fades out
// under it over MIX s.
const MIX = 0.15;
const ADD = 3; // Spine's MixBlend.add

export const playOnTop = (spine: Spine, track: number, name: string) => {
	const again = spine.state.getCurrent(track)?.animation?.name === name;
	const entry = spine.state.setAnimation(track, name, false);
	entry.mixBlend = ADD;
	entry.mixDuration = again ? MIX : 0;
	spine.state.addEmptyAnimation(track, 0, 0);
	return entry;
};
