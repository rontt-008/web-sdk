// LSD Bunny's settings, as the math has them (math-sdk/games/lsd_bunny): 6 reels that each show 2 to 7
// symbols, a new height every spin (numRows is the most); the bet modes (what they offer: betModes) and
// the max win, both x the bet; the symbols (their art: constants SYMBOL_ART).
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
		boost: {
			cost: 2.0,
			buyBonus: false,
			description: 'free spins 3 times as often',
		},
		super_boost: {
			cost: 10.0,
			buyBonus: false,
			description: 'a FS on every board, free spins far more often',
		},
		feature: {
			cost: 50.0,
			buyBonus: false,
			description: '2 wild reels and a multiplier on every spin',
		},
		bonus: {
			cost: 100.0,
			buyBonus: true,
			description: 'free spins with 3 FS',
		},
		bonus4: {
			cost: 250.0,
			buyBonus: true,
			description: 'free spins with 4 FS',
		},
		mystery: {
			cost: 150.0,
			buyBonus: true,
			description: '2 to 6 FS, free spins from 3 on',
		},
	},
	maxWin: 50000,
	// H1-H4 the blotter, mushroom, syringe and bag; L1-L5 the A, K, Q, J and 10; S the FS scatter; M a
	// multiplier (each with its own: RawSymbol multiplier); W the wild (the bunny, on reels 2 to 6); C the carrot
	// (on those too; it pays nothing: the bunny eats its whole reel, which becomes wilds)
	symbols: ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5', 'S', 'M', 'W', 'C'],
} as const;
