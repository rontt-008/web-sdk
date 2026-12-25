// What is loaded: the user's background, board and symbols, the sounds and the song (sound.ts), and the user's UI art and fonts.
export default {
	sound: {
		type: 'audio',
		src: new URL('../../assets/audio/sounds.json', import.meta.url).href,
		preload: true,
	},
	// the song (bgm_main), in a sprite of its own: its audio is fetched once the effects' is in (EnableSound)
	music: {
		type: 'audio',
		src: new URL('../../assets/audio/music.json', import.meta.url).href,
		preload: true,
	},
	// the logo (LogoArt): the user's IDLE/bubble_trouble_logo_idle.blend as Spine (art-source/logo-spine.py); it loads first, for
	// the start screen
	logo: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/logo/logo.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/logo/logo.json', import.meta.url).href,
			scale: 1,
		},
		preload: true,
	},
	// the background: the user's moving sea floor (IDLE/underwater_idle.blend, cut by art-source/background.py; LiveScene):
	// the painting without its moving parts, its cut pieces and bubbles, where the picture moves, and the sun's rays
	background: {
		type: 'sprite',
		src: new URL('../../assets/background.webp', import.meta.url).href,
		preload: true,
	},
	underwaterPieces: {
		type: 'sprite',
		src: new URL('../../assets/underwater-pieces.webp', import.meta.url).href,
		preload: true,
	},
	underwaterMaps: {
		type: 'sprite',
		src: new URL('../../assets/underwater-maps.webp', import.meta.url).href,
		preload: true,
	},
	underwaterRays: {
		type: 'sprite',
		src: new URL('../../assets/underwater-rays.webp', import.meta.url).href,
		preload: true,
	},
	// the bonuses' background: inside the user's sunken ship (IDLE/sunken_ship_idle.blend), the same way, with the sea behind its
	// holes, where it is seen, and the net of light on its floor
	ship: {
		type: 'sprite',
		src: new URL('../../assets/ship.webp', import.meta.url).href,
	},
	shipPieces: {
		type: 'sprite',
		src: new URL('../../assets/ship-pieces.webp', import.meta.url).href,
	},
	shipMaps: {
		type: 'sprite',
		src: new URL('../../assets/ship-maps.webp', import.meta.url).href,
	},
	shipRays: {
		type: 'sprite',
		src: new URL('../../assets/ship-rays.webp', import.meta.url).href,
	},
	shipWater: {
		type: 'sprite',
		src: new URL('../../assets/ship-water.webp', import.meta.url).href,
	},
	shipHoles: {
		type: 'sprite',
		src: new URL('../../assets/ship-holes.webp', import.meta.url).href,
	},
	shipNet: {
		type: 'sprite',
		src: new URL('../../assets/ship-net.webp', import.meta.url).href,
	},
	// the transition into and out of the bonuses: the user's bubble_transition.blend as Spine (art-source/transition.py)
	transition: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/transition/transition.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/transition/transition.json', import.meta.url).href,
			scale: 1,
		},
	},
	// the start screen's card (InfoCard): the user's slab of sandstone, cut by art-source/info-card.py
	infoCard: {
		type: 'sprite',
		src: new URL('../../assets/info-card.webp', import.meta.url).href,
	},
	// the free spins count's sign (FreeSpinCounter): the user's driftwood board, art-source/fs-sign.py
	fsSign: {
		type: 'sprite',
		src: new URL('../../assets/fs-sign.webp', import.meta.url).href,
	},
	// the board: the user's driftwood frame (over the symbols) and its blue panel (behind them): BoardFrame, cut by
	// art-source/board-frame.py
	boardWood: {
		type: 'sprite',
		src: new URL('../../assets/board-wood.webp', import.meta.url).href,
	},
	boardPanel: {
		type: 'sprite',
		src: new URL('../../assets/board-panel.webp', import.meta.url).href,
	},
	// the symbols (constants' SYMBOL_PICTURES): the premiums, the user's reef fish (art-source/premiums-spine.py), the
	// user's letters A K Q J (art-source/letters-spine.py), the user's BONUS and SUPER BONUS chests (art-source/fs-spine.py),
	// and the WILD (art-source/wild-spine.py)
	symbolH1: {
		type: 'sprite',
		src: new URL('../../assets/symbols/H1.webp', import.meta.url).href,
	},
	symbolH2: {
		type: 'sprite',
		src: new URL('../../assets/symbols/H2.webp', import.meta.url).href,
	},
	symbolH3: {
		type: 'sprite',
		src: new URL('../../assets/symbols/H3.webp', import.meta.url).href,
	},
	symbolH4: {
		type: 'sprite',
		src: new URL('../../assets/symbols/H4.webp', import.meta.url).href,
	},
	symbolL1: {
		type: 'sprite',
		src: new URL('../../assets/symbols/L1.webp', import.meta.url).href,
	},
	symbolL2: {
		type: 'sprite',
		src: new URL('../../assets/symbols/L2.webp', import.meta.url).href,
	},
	symbolL3: {
		type: 'sprite',
		src: new URL('../../assets/symbols/L3.webp', import.meta.url).href,
	},
	symbolL4: {
		type: 'sprite',
		src: new URL('../../assets/symbols/L4.webp', import.meta.url).href,
	},
	symbolW: {
		type: 'sprite',
		src: new URL('../../assets/symbols/W.webp', import.meta.url).href,
	},
	// (as 4 of them become: with 8x)
	symbolWBig: {
		type: 'sprite',
		src: new URL('../../assets/symbols/W-big.webp', import.meta.url).href,
	},
	symbolS: {
		type: 'sprite',
		src: new URL('../../assets/symbols/S.webp', import.meta.url).href,
	},
	symbolSS: {
		type: 'sprite',
		src: new URL('../../assets/symbols/SS.webp', import.meta.url).href,
	},
	// the premiums' land, idle and hit (SymbolSpine; constants' SYMBOL_SPINES): the user's .blends as Spine, all four on one atlas
	// (art-source/premiums-spine.py)
	premiumH1: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/premiums/premiums.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/premiums/H1.json', import.meta.url).href,
			scale: 1,
		},
	},
	premiumH2: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/premiums/premiums.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/premiums/H2.json', import.meta.url).href,
			scale: 1,
		},
	},
	premiumH3: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/premiums/premiums.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/premiums/H3.json', import.meta.url).href,
			scale: 1,
		},
	},
	premiumH4: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/premiums/premiums.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/premiums/H4.json', import.meta.url).href,
			scale: 1,
		},
	},
	// the letters' land and hit, the same way (art-source/letters-spine.py)
	letterL1: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/letters/letters.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/letters/L1.json', import.meta.url).href,
			scale: 1,
		},
	},
	letterL2: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/letters/letters.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/letters/L2.json', import.meta.url).href,
			scale: 1,
		},
	},
	letterL3: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/letters/letters.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/letters/L3.json', import.meta.url).href,
			scale: 1,
		},
	},
	letterL4: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/letters/letters.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/letters/L4.json', import.meta.url).href,
			scale: 1,
		},
	},
	// the chests' land, idle and hit, the same way (art-source/fs-spine.py)
	chestS: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/fs/fs.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/fs/S.json', import.meta.url).href,
			scale: 1,
		},
	},
	chestSS: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/fs/fs.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/fs/SS.json', import.meta.url).href,
			scale: 1,
		},
	},
	// the mascot (Mascot): the user's IDLE/pufferfish_idle and pufferfish_bubbles.blend, and pufferfish_hook, _splash, _shocked, _sad and
	// _mad.blend, as one Spine skeleton (art-source/mascot-spine.py); loaded where there is room for him
	mascot: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/mascot/mascot.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/mascot/mascot.json', import.meta.url).href,
			scale: 1,
		},
		lazy: true,
	},
	// the WILD (Symbol; WildSprite), the user's pufferfish_wild_land and _hit.blend and IDLE/pufferfish_wild_idle.blend as one Spine
	// skeleton (art-source/wild-spine.py), and the same with bigger pictures for the big ones
	wild: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/wild/wild.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/wild/wild.json', import.meta.url).href,
			scale: 1,
		},
	},
	wildBig: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/wild/wild-big.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/wild/wild.json', import.meta.url).href,
			scale: 1,
		},
	},
	// the bonus key's art (uiTheme keys.buyBonusArt), drawn over the key's whole face: the new studio's
	// mark, a fishing float, from the user's Bet Panel-project(3).zip (2026-12-22). It is the design's own
	// SVG, art-source/buy-key-art.svg, opened in headless Edge at 464 x 464 (4x) on a clear background:
	// msedge --headless=new --default-background-color=00000000 --window-size=464,464 --screenshot=<png> <svg>
	buyKeyArt: {
		type: 'sprite',
		src: new URL('../../assets/bonus-key-art.png', import.meta.url).href,
	},
	// the UI's and the menus' fonts; the first also has the signs the game's lettering lacks (GameText)
	lilitaOne: {
		type: 'font',
		src: new URL('../../assets/fonts/lilita-one.ttf', import.meta.url).href,
		preload: true,
	},
	inter: {
		type: 'font',
		src: new URL('../../assets/fonts/inter.woff2', import.meta.url).href,
	},
} as const;
