import type { ReelSymbol } from './stateGame.svelte';

// The faint copies of the ice multipliers left on their cells (the user, 2026-12-04: "when the multies leave
// make a slight opaque shadow of the number stay behind and when u spin it should behave like a symbol"):
// as each multiplier flies off its cell into the slot (IceMultipliers' collect) its ghost is put on the
// cell's reel symbol (whose symbol has shrunk away under the ice block), which draws it in the symbol's
// place (ReelSymbol, IceGhost). So it is the symbol: on the next spin it scrolls down off the board with
// its reel (the reel's old symbols go round below the new ones), and it is gone with that reel symbol
// once the spin lands or the board is settled (both make new ones).
// (The reel symbol is reactive state, so the ghost set on it shows at once.)

export type IceGhost = { value: number; red: boolean };

type Haunted = ReelSymbol & { iceGhost?: IceGhost };

export const leaveIceGhost = (reelSymbol: ReelSymbol, ghost: IceGhost) => {
	(reelSymbol as Haunted).iceGhost = ghost;
};

export const iceGhostOf = (reelSymbol: ReelSymbol) => (reelSymbol as Haunted).iceGhost;
