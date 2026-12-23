import type { ReelSymbol } from './stateGame.svelte';

// The faint copies of the ice multipliers left on their cells (the user, 2026-12-04: "when the multies leave
// make a slight opaque shadow of the number stay behind and when u spin it should behave like a symbol"):
// as each multiplier flies off its cell into the slot (IceMultipliers' collect) its ghost is put on the
// cell's reel symbol (whose symbol has shrunk away under the ice block), which draws it in the symbol's
// place (ReelSymbol, IceGhost). So it is the symbol: on the next spin it falls out of the board with the
// old set. The reels drop new sets into the same reel symbols (createReelForCascading only gives them new
// raw symbols), so a ghost belongs to the raw symbol it was left on: it is gone once the reel symbol has
// another (the new set, or the board settled to another).
// (The reel symbol is reactive state, so the ghost set on it shows at once.)

export type IceGhost = { value: number; red: boolean };

type Haunting = IceGhost & { on: ReelSymbol['rawSymbol'] };
type Haunted = ReelSymbol & { iceGhost?: Haunting };

export const leaveIceGhost = (reelSymbol: ReelSymbol, ghost: IceGhost) => {
	(reelSymbol as Haunted).iceGhost = { ...ghost, on: reelSymbol.rawSymbol };
};

export const iceGhostOf = (reelSymbol: ReelSymbol): IceGhost | undefined => {
	const ghost = (reelSymbol as Haunted).iceGhost;
	return ghost && ghost.on === reelSymbol.rawSymbol ? ghost : undefined;
};
