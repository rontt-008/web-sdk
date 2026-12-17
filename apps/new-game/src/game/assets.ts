// Placeholders only: every Mining Mayhem spine, sprite and bitmap font of the sample is gone, and the game
// draws its symbols, board and texts in code (constants' SYMBOL_LOOK, COLORS, textStyle). Left: the
// audio sprite made by scripts/generate-sounds.mjs (simple synthesised blips, the music silent), the
// buy bonus button's logo (the same red swoosh as the other games) and the menus' two fonts. Since
// 2026-12-15 the background is the user's own: the autumn forest (below).
export default {
	// The background: the user's autumn forest (IDLE/autumn_forest_idle.blend, cut by art-source/background.py;
	// AutumnForest): the picture without its branches, the branches packed, and what hides their cut ends. All
	// preloaded: the branches are much of the picture, so it is never seen without them
	background: {
		type: 'sprite',
		src: new URL('../../assets/background.webp', import.meta.url).href,
		preload: true,
	},
	forestBranches: {
		type: 'sprite',
		src: new URL('../../assets/forest-branches.webp', import.meta.url).href,
		preload: true,
	},
	forestHide: {
		type: 'sprite',
		src: new URL('../../assets/forest-hide.webp', import.meta.url).href,
		preload: true,
	},
	// the low symbols: the user's stone letters, L1-L5 = A K Q J 10 (art-source/letter-symbols.py; Symbol)
	symbolL1: {
		type: 'sprite',
		src: new URL('../../assets/symbols/l1.webp', import.meta.url).href,
		preload: true,
	},
	symbolL2: {
		type: 'sprite',
		src: new URL('../../assets/symbols/l2.webp', import.meta.url).href,
		preload: true,
	},
	symbolL3: {
		type: 'sprite',
		src: new URL('../../assets/symbols/l3.webp', import.meta.url).href,
		preload: true,
	},
	symbolL4: {
		type: 'sprite',
		src: new URL('../../assets/symbols/l4.webp', import.meta.url).href,
		preload: true,
	},
	symbolL5: {
		type: 'sprite',
		src: new URL('../../assets/symbols/l5.webp', import.meta.url).href,
		preload: true,
	},
	// the game's lettering: the user's stone font, a picture per glyph (frames stoneFont/<glyph>), cut by
	// art-source/stone-font.py; drawn by StoneText, the start screen's too
	stoneFont: {
		type: 'sprites',
		src: new URL('../../assets/stone-font.json', import.meta.url).href,
		preload: true,
	},
	// The board: the user's frame (art-source/board-frame.py; BoardFrame): its brown panel behind the
	// symbols and the frame over them
	boardPanel: {
		type: 'sprite',
		src: new URL('../../assets/board-panel.webp', import.meta.url).href,
	},
	boardWood: {
		type: 'sprite',
		src: new URL('../../assets/board-wood.webp', import.meta.url).href,
	},
	// the free spins counter's panel (FreeSpinCounter): the frame's sign made taller (art-source/fs-panel.py)
	fsPanel: {
		type: 'sprite',
		src: new URL('../../assets/fs-panel.webp', import.meta.url).href,
	},
	// the mascot right of the board (Mascot): the user's grumpy smoking mushroom, IDLE/mushroom_mascot_idle.blend
	// as Spine, its atlas shrunk by art-source/mascot-spine.py; only on wide screens, so loaded once the
	// screen is one (Game)
	mascot: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/mascot/mushroom_mascot_idle.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/mascot/mushroom_mascot_idle.json', import.meta.url)
				.href,
			scale: 1,
		},
		lazy: true,
	},
	sound: {
		type: 'audio',
		src: new URL('../../assets/audio/sounds.json', import.meta.url).href,
		preload: true,
	},
	buyBonusLogo: {
		type: 'sprite',
		src: new URL('../../assets/buy-bonus-logo.webp', import.meta.url).href,
	},
	// the same logo grown by its outline's width, drawn behind it
	buyBonusLogoOutline: {
		type: 'sprite',
		src: new URL('../../assets/buy-bonus-logo-outline.webp', import.meta.url).href,
	},
	// the design's art on its buy bonus key (the user's Bet Panel design, 2026-12-15: its "Game control
	// bar"): a white S in a crown, drawn over the key's whole face
	buyKeyArt: {
		type: 'sprite',
		src: new URL('../../assets/buy-key-art.png', import.meta.url).href,
	},
	// the menus' fonts from the user's Bet Panel design (2026-12-15): Lilita One for titles, amounts and
	// buttons, Inter (its latin letters) for the bonuses' words; both OFL, Google Fonts (their licences
	// beside them). Pixi names each after its file: 'Lilita One', 'Inter'
	lilitaOne: {
		type: 'font',
		src: new URL('../../assets/fonts/lilita-one.ttf', import.meta.url).href,
	},
	inter: {
		type: 'font',
		src: new URL('../../assets/fonts/inter.woff2', import.meta.url).href,
	},
} as const;
