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

// a premium's skeleton (its `land` and `hit`, or its `idle`) on the atlas all four share
// (art-source/premiums-spine.py)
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
// placeholders in code (symbol tiles, flat panels, plain text). It loads the user's logo, background (and its
// northern lights), board frame, ice font, start screen card, letter, premium and free spins symbols, snowman
// and bird, the audio sprites (effects and music) made by scripts/generate-sounds.mjs and the buy bonus
// button's logo.
export default {
	// the user's snowy mountains at night (art-source/background.py), on the start screen too
	background: {
		type: 'sprite',
		src: new URL('../../assets/background.webp', import.meta.url).href,
		preload: true,
	},
	// the logo: the user's SNOW BLIND, snow_blind_idle.blend, as Spine, its letters floating
	// (art-source/logo-spine.py; LOGO_ART; not the folder's sprite sheets: their ~57 MB of graphics memory
	// ran an iPhone 12 out of it as a bonus was bought, Stake 2026-12-14). The start screen shows it
	// (LoadingScreen), so it loads first, with the background; in the game it is at the top left on wide
	// screens (Logo)
	logo: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/logo/logo.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/logo/logo.json', import.meta.url).href,
			scale: 1,
		},
		preload: true,
	},

	// the northern lights moving in the background's sky (NorthernLights; the user's
	// IDLE/northern_lights_idle.blend, its layers cut by art-source/background.py): the sky and its stars,
	// the aurora layer, and its motion baked a row per frame. Not preloaded: they come in as the start screen
	// loads, and the lights fade in. (The drifting clouds they took the place of, Clouds.svelte, aren't
	// loaded: art-source/clouds.py; their pictures were moved out of the build, to art-source/clouds/
	// clouds.webp and sky-mask.png, 2026-12-08: put them back in static/assets, or rerun clouds.py, with
	// their entries `clouds` and `skyMask` here.)
	auroraSky: {
		type: 'sprite',
		src: new URL('../../assets/aurora-sky.webp', import.meta.url).href,
	},
	auroraLight: {
		type: 'sprite',
		src: new URL('../../assets/aurora-light.webp', import.meta.url).href,
	},
	auroraMotion: {
		type: 'sprite',
		src: new URL('../../assets/aurora-motion.webp', import.meta.url).href,
	},
	auroraRays: {
		type: 'sprite',
		src: new URL('../../assets/aurora-rays.webp', import.meta.url).href,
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
	// the start screen's info card: the user's tall ice frame round a blue panel (art-source/ice-cards.py;
	// InfoCard). The cards come in once the game has loaded, so it isn't preloaded
	infoCard: {
		type: 'sprite',
		src: new URL('../../assets/info-card.webp', import.meta.url).href,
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
	// with its land and hit (art-source/premiums-spine.py, from the <name>_land and <name>_hit .blends)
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
	// their idles, looped at rest: skeletons of their own on the same atlas (from the IDLE/<name>_idle
	// .blends)
	premiumTreeIdle: premiumSpine(
		new URL('../../assets/spines/premiums/tree_idle.json', import.meta.url).href,
	),
	premiumAntlersIdle: premiumSpine(
		new URL('../../assets/spines/premiums/antlers_idle.json', import.meta.url).href,
	),
	premiumBerriesIdle: premiumSpine(
		new URL('../../assets/spines/premiums/berries_idle.json', import.meta.url).href,
	),
	premiumPineconeIdle: premiumSpine(
		new URL('../../assets/spines/premiums/pinecone_idle.json', import.meta.url).href,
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
	iceBlock: { type: 'sprite', src: new URL('../../assets/ice-block.webp', import.meta.url).href },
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
	// the bird that flies in and lands left of the board as a bonus starts (Bird): the user's
	// bird_land.blend as Spine (its fly, land and idle), its atlas shrunk by art-source/bird-spine.py; only
	// on wide screens, so loaded once the screen is one (Game)
	bird: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/bird/bird.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/bird/bird.json', import.meta.url).href,
			scale: 1,
		},
		lazy: true,
	},
	sound: {
		type: 'audio',
		src: new URL('../../assets/audio/sounds.json', import.meta.url).href,
		preload: true,
	},
	// the music (the bgm_ sounds), in a sprite of its own: its audio is fetched once the effects' is in,
	// so they are ready first (see EnableSound)
	music: {
		type: 'audio',
		src: new URL('../../assets/audio/music.json', import.meta.url).href,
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
