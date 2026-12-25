// What is loaded: the user's art (below), the sounds and the song (sound.ts), and Mushroom Maniacs' (apps/new-game) UI art and
// fonts.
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
	// the background: the user's moving swamp (IDLE/swamp_idle.blend, cut by art-source/background.py; Swamp): its
	// sky and still water, its cut pieces and its clouds
	background: {
		type: 'sprite',
		src: new URL('../../assets/background.webp', import.meta.url).href,
		preload: true,
	},
	swampPieces: {
		type: 'sprite',
		src: new URL('../../assets/swamp-pieces.webp', import.meta.url).href,
		preload: true,
	},
	swampClouds: {
		type: 'sprite',
		src: new URL('../../assets/swamp-clouds.webp', import.meta.url).href,
		preload: true,
	},
	// the logo (Logo, LoadingScreen): the user's IDLE/swamp_fever_logo_idle.blend as Spine (art-source/logo-spine.py);
	// it loads first, for the start screen
	logo: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/logo/logo.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/logo/logo.json', import.meta.url).href,
			scale: 1,
		},
		preload: true,
	},
	// the start screen's cards (InfoCard): the user's frame of roots round a night swamp, art-source/info-card.py
	infoCard: {
		type: 'sprite',
		src: new URL('../../assets/info-card.webp', import.meta.url).href,
	},
	// the game's lettering: the user's wooden font, a picture per glyph (frames swampFont/<glyph>), cut by
	// art-source/swamp-font.py; drawn by SwampText, the start screen's too
	swampFont: {
		type: 'sprites',
		src: new URL('../../assets/swamp-font.json', import.meta.url).href,
		preload: true,
	},
	// the free spins count's sign (FreeSpinCounter): the user's mossy wooden one, art-source/fs-sign.py
	fsSign: {
		type: 'sprite',
		src: new URL('../../assets/fs-sign.webp', import.meta.url).href,
	},
	// a line win's line (WinLineStroke): the user's, art-source/win-line.py
	winLine: {
		type: 'sprite',
		src: new URL('../../assets/win-line.webp', import.meta.url).href,
	},
	// the frog WILD's tongue and that of the frog by the board (FrogWildTongue, FrogTongue): the user's, art-source/frog-tongue.py
	frogTongue: {
		type: 'sprite',
		src: new URL('../../assets/frog-tongue.webp', import.meta.url).href,
	},
	mascotTongue: {
		type: 'sprite',
		src: new URL('../../assets/mascot-tongue.webp', import.meta.url).href,
	},
	// the frog on the big lily pad (Frog) and as he takes a symbol off the board (FrogSteal): the user's IDLE/frog_idle.blend,
	// frog_tongue, frog_win, frog_losing_streak and frog_sleep.blend as one Spine skeleton, art-source/frog-spine.py; loaded on
	// wide screens at once
	frog: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/frog/frog.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/frog/frog.json', import.meta.url).href,
			scale: 1,
		},
		lazy: true,
	},
	// ... on the others, where he only comes up to take a symbol, after the start screen: just that, half the pictures (Frog)
	frogPeek: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/frog/frog-peek.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/frog/frog-peek.json', import.meta.url).href,
			scale: 1,
		},
		lazy: true,
	},
	// the symbols (constants' SYMBOL_PICTURES; art-source/symbols.py): the user's heron, lotus, fireflies and cattails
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
	// and their wooden A, K, Q, J and 10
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
	symbolL5: {
		type: 'sprite',
		src: new URL('../../assets/symbols/L5.webp', import.meta.url).href,
	},
	// the bonus's fly
	symbolF: {
		type: 'sprite',
		src: new URL('../../assets/symbols/F.webp', import.meta.url).href,
	},
	// and the rare golden one
	symbolG: {
		type: 'sprite',
		src: new URL('../../assets/symbols/G.webp', import.meta.url).href,
	},
	// the scatter: their FS symbol, a gold F and S on a lily pad
	symbolS: {
		type: 'sprite',
		src: new URL('../../assets/symbols/S.webp', import.meta.url).href,
	},
	// their animations (SymbolSpine; constants' SYMBOL_SPINES): the user's .blends as Spine, on an atlas for the premiums
	// (their land, idle and hit) and one for the fly and the golden fly each (their land and idle): art-source/premiums-spine.py
	fly: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/fly/fly.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/fly/F.json', import.meta.url).href,
			scale: 1,
		},
	},
	goldFly: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/gold-fly/gold-fly.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/gold-fly/G.json', import.meta.url).href,
			scale: 1,
		},
	},
	// the FS symbol's (its land and hit): art-source/fs-spine.py
	fs: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/fs/fs.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/fs/S.json', import.meta.url).href,
			scale: 1,
		},
	},
	// the frog WILD (FrogWild), 2 x 2 cells: the user's frog/frog_wild_*.blend as Spine, the water behind him,
	// which the game draws (FrogWildWater), and himself, still, for the rules: art-source/frog-wild-spine.py
	frogWild: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/frog-wild/frog-wild.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/frog-wild/frog-wild.json', import.meta.url).href,
			scale: 1,
		},
	},
	frogWildWater: {
		type: 'sprite',
		src: new URL('../../assets/spines/frog-wild/water.webp', import.meta.url).href,
	},
	frogWildStill: {
		type: 'sprite',
		src: new URL('../../assets/symbols/frog-wild.webp', import.meta.url).href,
	},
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
	// and one for the letters (their land and hit: art-source/letters-spine.py)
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
	letterL5: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/letters/letters.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/letters/L5.json', import.meta.url).href,
			scale: 1,
		},
	},
	// the board: the user's wooden frame (over the symbols) and its teal panel (behind them): BoardFrame, cut by
	// art-source/board-frame.py
	boardWood: {
		type: 'sprite',
		src: new URL('../../assets/board-wood.webp', import.meta.url).href,
	},
	boardPanel: {
		type: 'sprite',
		src: new URL('../../assets/board-panel.webp', import.meta.url).href,
	},
	// the buy bonus key's art (uiTheme keys.buyBonusArt), drawn over the key's whole face: the new studio's
	// mark, a fishing float, from the user's Bet Panel-project(3).zip (2026-12-22). It is the design's own
	// SVG, art-source/buy-key-art.svg, opened in headless Edge at 464 x 464 (4x) on a clear background:
	// msedge --headless=new --default-background-color=00000000 --window-size=464,464 --screenshot=<png> <svg>
	buyKeyArt: {
		type: 'sprite',
		src: new URL('../../assets/bonus-key-art.png', import.meta.url).href,
	},
	// the UI's and the menus' fonts
	lilitaOne: {
		type: 'font',
		src: new URL('../../assets/fonts/lilita-one.ttf', import.meta.url).href,
	},
	inter: {
		type: 'font',
		src: new URL('../../assets/fonts/inter.woff2', import.meta.url).href,
	},
} as const;
