// LSD Bunny's settings, as the math has them (math-sdk/games/lsd_bunny): 6 reels that each show 2 to 7
// symbols, a new height every spin (numRows is the most); the base spin and the bonus buy; the symbols
// (their art: constants SYMBOL_ART).
export default {
	providerName: 'lsd_bunny',
	gameName: 'lsd_bunny',
	gameID: 'lsd_bunny',
	numReels: 6,
	numRows: [7, 7, 7, 7, 7, 7],
	betModes: {
		base: {
			cost: 1.0,
			buyBonus: false,
			description: 'base spin',
		},
		bonus: {
			cost: 100.0,
			buyBonus: true,
			description: 'free spins',
		},
	},
	// H1-H4 the blotter, mushroom, syringe and bag; L1-L5 the A, K, Q, J and 10; S the FS scatter; M a
	// multiplier (each with its own: RawSymbol multiplier); W the wild (the bunny, on reels 2 to 6)
	symbols: ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5', 'S', 'M', 'W'],
} as const;
