// a letter's skeleton (its drop, `land`) on the atlas all four share (art-source/letters-spine.py)
const letterSpine = (skeleton: string) =>
	({
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/letters/letters.atlas', import.meta.url).href,
			skeleton,
			scale: 1,
		},
	}) as const;

// a premium's skeleton (its `land`) on the atlas all four share (art-source/premiums-spine.py)
const premiumSpine = (skeleton: string) =>
	({
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/premiums/premiums.atlas', import.meta.url).href,
			skeleton,
			scale: 1,
		},
	}) as const;

// Every Mining Mayhem spine, sprite and bitmap font of the sample was removed and the game draws simple
// placeholders in code (symbol tiles, flat panels, plain text). It loads the user's logo, background, clouds,
// board frame, ice font, letter, premium and free spins symbols and snowman, the placeholder audio sprite made by scripts/generate-sounds.mjs
// and the buy bonus button's logo.
export default {
	// the user's snowy mountains (art-source/background.py), on the start screen too
	background: {
		type: 'sprite',
		src: new URL('../../assets/background.webp', import.meta.url).href,
		preload: true,
	},
	// the logo: the user's COLD SNAP, cold_snap_idle.blend, as Spine, its letters floating
	// (art-source/logo-spine.py; LOGO_ART). The start screen shows it (LoadingScreen), so it loads first,
	// with the background; in the game it is at the top left on wide screens (Logo)
	logo: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/logo/logo.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/logo/logo.json', import.meta.url).href,
			scale: 1,
		},
		preload: true,
	},
	// the user's band of clouds drifting across the sky, and the sky mask it goes behind the mountains
	// with (art-source/clouds.py; Clouds.svelte)
	clouds: {
		type: 'sprite',
		src: new URL('../../assets/clouds.webp', import.meta.url).href,
		preload: true,
	},
	skyMask: {
		type: 'sprite',
		src: new URL('../../assets/sky-mask.png', import.meta.url).href,
		preload: true,
	},
	// the game's lettering: the user's ice font, a picture per glyph (frames iceFont/<glyph>), cut by
	// art-source/ice-font.py; drawn by IceText, the start screen's too
	iceFont: {
		type: 'sprites',
		src: new URL('../../assets/ice-font.json', import.meta.url).href,
		preload: true,
	},
	// the board: the user's ice frame, split round its panel (art-source/board-frame.py): the panel goes
	// behind the symbols, the ice over them (BoardFrame.svelte)
	boardPanel: {
		type: 'sprite',
		src: new URL('../../assets/board-panel.webp', import.meta.url).href,
	},
	boardIce: {
		type: 'sprite',
		src: new URL('../../assets/board-ice.webp', import.meta.url).href,
	},
	// the free spins counter's panel: the user's ice frame round a blue panel (art-source/fs-counter.py)
	freeSpinCounter: {
		type: 'sprite',
		src: new URL('../../assets/fs-counter.webp', import.meta.url).href,
	},
	// the low symbols: the user's snowy ice letters, a still each, a skeleton with its drop and the masks
	// its idle's glow lights (art-source/letters-spine.py, from the ice_<letter>_drop and _idle .blends)
	symbolA: { type: 'sprite', src: new URL('../../assets/symbols/a.webp', import.meta.url).href },
	symbolK: { type: 'sprite', src: new URL('../../assets/symbols/k.webp', import.meta.url).href },
	symbolQ: { type: 'sprite', src: new URL('../../assets/symbols/q.webp', import.meta.url).href },
	symbolJ: { type: 'sprite', src: new URL('../../assets/symbols/j.webp', import.meta.url).href },
	letterA: letterSpine(new URL('../../assets/spines/letters/a.json', import.meta.url).href),
	letterK: letterSpine(new URL('../../assets/spines/letters/k.json', import.meta.url).href),
	letterQ: letterSpine(new URL('../../assets/spines/letters/q.json', import.meta.url).href),
	letterJ: letterSpine(new URL('../../assets/spines/letters/j.json', import.meta.url).href),
	glowA: { type: 'sprite', src: new URL('../../assets/symbols/a-glow.png', import.meta.url).href },
	glowK: { type: 'sprite', src: new URL('../../assets/symbols/k-glow.png', import.meta.url).href },
	glowQ: { type: 'sprite', src: new URL('../../assets/symbols/q-glow.png', import.meta.url).href },
	glowJ: { type: 'sprite', src: new URL('../../assets/symbols/j-glow.png', import.meta.url).href },
	// the high symbols: the user's snowy tree, antlers, berries and pine cone, a still each and a skeleton
	// with its land (art-source/premiums-spine.py, from the <name>_land .blends)
	symbolTree: {
		type: 'sprite',
		src: new URL('../../assets/symbols/tree.webp', import.meta.url).href,
	},
	symbolAntlers: {
		type: 'sprite',
		src: new URL('../../assets/symbols/antlers.webp', import.meta.url).href,
	},
	symbolBerries: {
		type: 'sprite',
		src: new URL('../../assets/symbols/berries.webp', import.meta.url).href,
	},
	symbolPinecone: {
		type: 'sprite',
		src: new URL('../../assets/symbols/pinecone.webp', import.meta.url).href,
	},
	premiumTree: premiumSpine(
		new URL('../../assets/spines/premiums/tree.json', import.meta.url).href,
	),
	premiumAntlers: premiumSpine(
		new URL('../../assets/spines/premiums/antlers.json', import.meta.url).href,
	),
	premiumBerries: premiumSpine(
		new URL('../../assets/spines/premiums/berries.json', import.meta.url).href,
	),
	premiumPinecone: premiumSpine(
		new URL('../../assets/spines/premiums/pinecone.json', import.meta.url).href,
	),
	// the free spins symbol (S): the user's icy FS badge, its still, its land's and win's frames, the masks
	// its idle lights and its twinkle (art-source/free-spins.py, from the ice_fs_drop, ice_fs_trigger and
	// IDLE/ice_fs_idle .blends)
	symbolFreeSpins: {
		type: 'sprite',
		src: new URL('../../assets/symbols/free-spins.webp', import.meta.url).href,
	},
	freeSpinsDrop: {
		type: 'spriteSheet',
		src: new URL('../../assets/sprites/freeSpinsDrop/freeSpinsDrop.json', import.meta.url).href,
	},
	freeSpinsTrigger: {
		type: 'spriteSheet',
		src: new URL('../../assets/sprites/freeSpinsTrigger/freeSpinsTrigger.json', import.meta.url)
			.href,
	},
	glowFreeSpins: {
		type: 'sprite',
		src: new URL('../../assets/symbols/free-spins-glow.png', import.meta.url).href,
	},
	freeSpinsTwinkle: {
		type: 'sprite',
		src: new URL('../../assets/symbols/free-spins-twinkle.webp', import.meta.url).href,
	},
	// the snowman standing on the cliff right of the board (Snowman): the user's IDLE/snowman_idle.blend
	// as Spine, its atlas shrunk by art-source/snowman-spine.py; only on wide screens, so loaded once the
	// screen is one (Game)
	// M, the ice multiplier symbol: the user's frozen snowman, its still and its land's and trigger's
	// frames (art-source/frozen-snowman.py, from frozen_snowman_land and _trigger .blend)
	symbolFrozenSnowman: {
		type: 'sprite',
		src: new URL('../../assets/symbols/frozen-snowman.webp', import.meta.url).href,
	},
	frozenSnowmanDrop: {
		type: 'spriteSheet',
		src: new URL('../../assets/sprites/frozenSnowmanDrop/frozenSnowmanDrop.json', import.meta.url)
			.href,
	},
	frozenSnowmanTrigger: {
		type: 'spriteSheet',
		src: new URL(
			'../../assets/sprites/frozenSnowmanTrigger/frozenSnowmanTrigger.json',
			import.meta.url,
		).href,
	},
	// the ice block an M drops on a symbol, and its crack (art-source/ice-block.py)
	iceBlock: { type: 'sprite', src: new URL('../../assets/ice-block.png', import.meta.url).href },
	iceBlockCrack: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/ice-block/ice-block.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/ice-block/ice-block.json', import.meta.url).href,
			scale: 1,
		},
	},
	snowman: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/snowman/snowman.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/snowman/snowman.json', import.meta.url).href,
			scale: 1,
		},
		lazy: true,
	},
	sound: {
		type: 'audio',
		src: new URL('../../assets/audio/sounds.json', import.meta.url).href,
		preload: true,
	},
	// the red swoosh on the buy bonus button: white on transparent, tinted by the UI (see uiTheme's
	// buyBonus), the same as RuneFall's, Lazy Evening's and Crystal Hollows'
	buyBonusLogo: {
		type: 'sprite',
		src: new URL('../../assets/buy-bonus-logo.webp', import.meta.url).href,
	},
	// the same logo grown by its outline's width, drawn behind it
	buyBonusLogoOutline: {
		type: 'sprite',
		src: new URL('../../assets/buy-bonus-logo-outline.webp', import.meta.url).href,
	},
} as const;
