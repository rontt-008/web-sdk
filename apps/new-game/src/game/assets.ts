// the premiums' skeletons (Symbol), on one atlas page (art-source/premiums-spine.py), loaded with the loading bar
const premiumSpine = (skeleton: string) =>
	({
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/premiums/premiums.atlas', import.meta.url).href,
			skeleton,
			scale: 1,
		},
	}) as const;

// the unframed mushroom symbols' skeletons (the wild and the others: Symbol), on one atlas page
// (art-source/mushrooms-spine.py)
const mushroomSpine = (skeleton: string) =>
	({
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/mushrooms/mushrooms.atlas', import.meta.url).href,
			skeleton,
			scale: 1,
		},
	}) as const;

// the lows' stone letters' skeletons (Symbol), on one atlas page (art-source/mushrooms-spine.py -- letters)
const letterSpine = (skeleton: string) =>
	({
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/letters/letters.atlas', import.meta.url).href,
			skeleton,
			scale: 1,
		},
	}) as const;

// Placeholders only: every Mining Mayhem spine, sprite and bitmap font of the sample is gone, and the game
// draws its symbols, board and texts in code (constants' SYMBOL_LOOK, COLORS, textStyle). Left: the
// audio sprites made by scripts/generate-sounds.mjs (the effects, and the music: an ElevenLabs song), the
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
	// the premiums H1-H3: the user's framed mushrooms, each landing (`land`) and looping its idle (`idle`)
	// (art-source/premiums-spine.py, constants PREMIUM_ART; Symbol, PremiumSpine). H4 and H5: below
	premiumMascot: premiumSpine(
		new URL('../../assets/spines/premiums/mascot.json', import.meta.url).href,
	),
	premiumChanterelle: premiumSpine(
		new URL('../../assets/spines/premiums/chanterelle.json', import.meta.url).href,
	),
	premiumOyster: premiumSpine(
		new URL('../../assets/spines/premiums/oyster.json', import.meta.url).href,
	),
	// the FS symbol (S, the scatter): the user's gold F and S on a stone circle, dropping (`land`) and bursting
	// out like jelly when it starts free spins (`hit`); at rest its setup pose (art-source/fs-spine.py, constants
	// SCATTER_ART; Symbol, PremiumSpine)
	fsSymbol: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/fs/fs.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/fs/fs.json', import.meta.url).href,
			scale: 1,
		},
	},
	// the unframed mushroom symbols, on one atlas page (art-source/mushrooms-spine.py; constants PREMIUM_ART;
	// Symbol, PremiumSpine), each dropping (`land`), idling (`idle`) and popping away in a burst when it wins
	// (`hit`, ends gone), as a premium's. The WILD (W): the user's gold WILD letters in front of a white mushroom
	wildSymbol: mushroomSpine(
		new URL('../../assets/spines/mushrooms/wild.json', import.meta.url).href,
	),
	// H4: two glowing blue mushrooms on a mossy log
	blueLogSymbol: mushroomSpine(
		new URL('../../assets/spines/mushrooms/blue_log.json', import.meta.url).href,
	),
	// H5: three orange mushrooms on a mossy skull
	mossySkullSymbol: mushroomSpine(
		new URL('../../assets/spines/mushrooms/mossy_skull.json', import.meta.url).href,
	),
	// the lows' stone letters, L1-L5 = A K Q J 10 (constants PREMIUM_ART; Symbol, PremiumSpine): each dropping
	// (`land`) and, when it wins, crouching, springing, rocking and popping away in a burst (`hit`, ends gone); at
	// rest its setup pose, the still
	letterA: letterSpine(new URL('../../assets/spines/letters/a.json', import.meta.url).href),
	letterK: letterSpine(new URL('../../assets/spines/letters/k.json', import.meta.url).href),
	letterQ: letterSpine(new URL('../../assets/spines/letters/q.json', import.meta.url).href),
	letterJ: letterSpine(new URL('../../assets/spines/letters/j.json', import.meta.url).href),
	letter10: letterSpine(new URL('../../assets/spines/letters/10.json', import.meta.url).href),
	// the letters' stills, the user's pictures (art-source/symbol-pictures.py), for the rules' pay table (GameInfo)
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
	// the free spins count's sign (FreeSpinCounter): the user's mossy wooden sign (art-source/fs-sign.py)
	fsSign: {
		type: 'sprite',
		src: new URL('../../assets/fs-sign.webp', import.meta.url).href,
	},
	// the logo: the user's MUSHROOM MANIACS (IDLE/mushroom_maniacs_idle.blend) as Spine, its letters floating
	// and its two big mushrooms swaying (art-source/logo-spine.py; LOGO_ART; not the folder's sprite sheets:
	// Snow Blind's ran an iPhone 12 out of graphics memory). The start screen shows it (LoadingScreen), so
	// it loads first; in the game it is at the top right on wide screens (Logo)
	logo: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/logo/logo.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/logo/logo.json', import.meta.url).href,
			scale: 1,
		},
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
	// the mascot right of the board (Mascot): the user's grumpy smoking mushroom as Spine, his idle, big win
	// and shocked reaction in one skeleton (mushroom_mascot_big_win.blend's export), its atlas shrunk by
	// art-source/mascot-spine.py; only on wide screens, so loaded once the screen is one (Game)
	mascot: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/mascot/mushroom_mascot.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/mascot/mushroom_mascot.json', import.meta.url).href,
			scale: 1,
		},
		lazy: true,
	},
	sound: {
		type: 'audio',
		src: new URL('../../assets/audio/sounds.json', import.meta.url).href,
		preload: true,
	},
	// the music (the song, bgm_main), in a sprite of its own: its audio is fetched once the effects' is in,
	// so they are ready first (see EnableSound; Cold Snap's way)
	music: {
		type: 'audio',
		src: new URL('../../assets/audio/music.json', import.meta.url).href,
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
