// The game's assets: the background, the font its own text is written in, the loading screen's logo and
// bar, the board's frame and symbols, and the bunny. What the loading screen shows is loaded before
// anything shows (preload).
export default {
	// the room behind everything (art-source/background.png), covering the screen (Background), and the
	// layers of what moves in it (BackgroundFx), all cut from it by art-source/background-layers.py: the
	// room with its lamp taken out (the plate), the window's sky, mountains, pane, horizon glow and lit
	// frame, the lamp, a soft glow and a puff of smoke. Preloaded so they are behind the loading screen too
	background: {
		type: 'sprite',
		src: new URL('../../assets/background/plate.webp', import.meta.url).href,
		preload: true,
	},
	bgSky: {
		type: 'sprite',
		src: new URL('../../assets/background/sky.webp', import.meta.url).href,
		preload: true,
	},
	bgMountains: {
		type: 'sprite',
		src: new URL('../../assets/background/mountains.webp', import.meta.url).href,
		preload: true,
	},
	bgPaneMask: {
		type: 'sprite',
		src: new URL('../../assets/background/pane-mask.png', import.meta.url).href,
		preload: true,
	},
	bgHorizon: {
		type: 'sprite',
		src: new URL('../../assets/background/horizon.webp', import.meta.url).href,
		preload: true,
	},
	bgWindowLight: {
		type: 'sprite',
		src: new URL('../../assets/background/window-light.webp', import.meta.url).href,
		preload: true,
	},
	bgLamp: {
		type: 'sprite',
		src: new URL('../../assets/background/lamp.webp', import.meta.url).href,
		preload: true,
	},
	bgGlow: {
		type: 'sprite',
		src: new URL('../../assets/background/glow.webp', import.meta.url).href,
		preload: true,
	},
	bgSmoke: {
		type: 'sprite',
		src: new URL('../../assets/background/smoke.webp', import.meta.url).href,
		preload: true,
	},
	// the font of everything the game itself writes (GameText): the user's letters (font.png) and currency
	// signs (currency.png) as a picture font, by art-source/font-art.py; its name is in the file, 'LSD Bunny'
	// (constants FONT_FAMILY)
	lsdBunny: {
		type: 'font',
		src: new URL('../../assets/fonts/lsd-bunny/lsd-bunny.xml', import.meta.url).href,
		preload: true,
	},
	// the loading screen (LoadingScreen): the user's logo as a Spine skeleton (Logo): its "idle" loop, and
	// "intro" to add on top of it as it comes in; and the pictures of the bar under it (LoadingBar). All
	// from the user's lsdbunnylogo.png by art-source/logo-spine.py. The logo's origin is its middle, 1 unit
	// = 1 pixel of the picture
	logo: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/logo/logo.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/logo/logo.json', import.meta.url).href,
			scale: 1,
		},
		preload: true,
	},
	loadingBarTrack: {
		type: 'sprite',
		src: new URL('../../assets/loading-bar/track.webp', import.meta.url).href,
		preload: true,
	},
	loadingBarFill: {
		type: 'sprite',
		src: new URL('../../assets/loading-bar/fill.webp', import.meta.url).href,
		preload: true,
	},
	loadingBarFrame: {
		type: 'sprite',
		src: new URL('../../assets/loading-bar/frame.webp', import.meta.url).href,
		preload: true,
	},
	loadingBarMushroom: {
		type: 'sprite',
		src: new URL('../../assets/loading-bar/marker.webp', import.meta.url).href,
		preload: true,
	},
	// the soft shadow it casts on the room's wall, where it hangs in the game (RoomLogo), by the same script
	logoShadow: {
		type: 'sprite',
		src: new URL('../../assets/logo-shadow.webp', import.meta.url).href,
	},
	// the board: the user's cloud frame and its panel (BoardFrame), and the symbols cut from their sheet
	// and the wild (Symbol, constants SYMBOL_ART), all by art-source/board-art.py (but the FS: fs-spine.py)
	grid: { type: 'sprite', src: new URL('../../assets/grid.webp', import.meta.url).href },
	gridFront: { type: 'sprite', src: new URL('../../assets/grid-front.webp', import.meta.url).href },
	gridShadow: {
		type: 'sprite',
		src: new URL('../../assets/grid-shadow.webp', import.meta.url).href,
	},
	gridClearCorner: {
		type: 'sprite',
		src: new URL('../../assets/grid-clear-corner.webp', import.meta.url).href,
	},
	gridClearHill: {
		type: 'sprite',
		src: new URL('../../assets/grid-clear-hill.webp', import.meta.url).href,
	},
	symbolA: { type: 'sprite', src: new URL('../../assets/symbols/a.webp', import.meta.url).href },
	symbolK: { type: 'sprite', src: new URL('../../assets/symbols/k.webp', import.meta.url).href },
	symbolQ: { type: 'sprite', src: new URL('../../assets/symbols/q.webp', import.meta.url).href },
	symbolJ: { type: 'sprite', src: new URL('../../assets/symbols/j.webp', import.meta.url).href },
	symbol10: { type: 'sprite', src: new URL('../../assets/symbols/10.webp', import.meta.url).href },
	symbolFs: { type: 'sprite', src: new URL('../../assets/symbols/fs.webp', import.meta.url).href },
	symbolBag: {
		type: 'sprite',
		src: new URL('../../assets/symbols/bag.webp', import.meta.url).href,
	},
	symbolSyringe: {
		type: 'sprite',
		src: new URL('../../assets/symbols/syringe.webp', import.meta.url).href,
	},
	symbolMushroom: {
		type: 'sprite',
		src: new URL('../../assets/symbols/mushroom.webp', import.meta.url).href,
	},
	symbolBlotter: {
		type: 'sprite',
		src: new URL('../../assets/symbols/blotter.webp', import.meta.url).href,
	},
	symbolWild: {
		type: 'sprite',
		src: new URL('../../assets/symbols/wild.webp', import.meta.url).href,
	},
	symbolCarrot: {
		type: 'sprite',
		src: new URL('../../assets/symbols/carrot.webp', import.meta.url).href,
	},
	// the wild reel's picture, shorter, for the buy menu (BonusArt), by art-source/wildreel-spine.py
	wildReelCard: {
		type: 'sprite',
		src: new URL('../../assets/symbols/wildreel.webp', import.meta.url).href,
	},
	// the paper tabs that tell what a bonus has, from a row's left, a tab's soft shadow, and the sign under them (BonusTabs,
	// constants TABS), by art-source/tabs-art.py
	tab1: { type: 'sprite', src: new URL('../../assets/tabs/tab1.webp', import.meta.url).href },
	tab2: { type: 'sprite', src: new URL('../../assets/tabs/tab2.webp', import.meta.url).href },
	tab3: { type: 'sprite', src: new URL('../../assets/tabs/tab3.webp', import.meta.url).href },
	tab4: { type: 'sprite', src: new URL('../../assets/tabs/tab4.webp', import.meta.url).href },
	tabShadow: {
		type: 'sprite',
		src: new URL('../../assets/tabs/shadow.webp', import.meta.url).href,
	},
	tabSign: { type: 'sprite', src: new URL('../../assets/tabs/sign.webp', import.meta.url).href },
	// the multiplier balloons cut from the user's sheet, each with its number in it (MultiplierSymbol, constants
	// MULTI_ART), by art-source/multi-art.py
	multi2: {
		type: 'sprite',
		src: new URL('../../assets/symbols/multi/x2.webp', import.meta.url).href,
	},
	multi3: {
		type: 'sprite',
		src: new URL('../../assets/symbols/multi/x3.webp', import.meta.url).href,
	},
	multi5: {
		type: 'sprite',
		src: new URL('../../assets/symbols/multi/x5.webp', import.meta.url).href,
	},
	multi10: {
		type: 'sprite',
		src: new URL('../../assets/symbols/multi/x10.webp', import.meta.url).href,
	},
	multi15: {
		type: 'sprite',
		src: new URL('../../assets/symbols/multi/x15.webp', import.meta.url).href,
	},
	multi50: {
		type: 'sprite',
		src: new URL('../../assets/symbols/multi/x50.webp', import.meta.url).href,
	},
	multi100: {
		type: 'sprite',
		src: new URL('../../assets/symbols/multi/x100.webp', import.meta.url).href,
	},
	multi250: {
		type: 'sprite',
		src: new URL('../../assets/symbols/multi/x250.webp', import.meta.url).href,
	},
	multi500: {
		type: 'sprite',
		src: new URL('../../assets/symbols/multi/x500.webp', import.meta.url).href,
	},
	multi1000: {
		type: 'sprite',
		src: new URL('../../assets/symbols/multi/x1000.webp', import.meta.url).href,
	},
	// the symbols' skeletons (SymbolRig, constants SYMBOL_RIG): their pictures as Spine, idling, landing and
	// hitting, one each on the atlas they share (art-source/symbols-spine.py). 1 unit = 1 px of the picture
	rigBlotter: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/symbols/symbols.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/symbols/blotter.json', import.meta.url).href,
			scale: 1,
		},
	},
	rigMushroom: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/symbols/symbols.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/symbols/mushroom.json', import.meta.url).href,
			scale: 1,
		},
	},
	rigSyringe: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/symbols/symbols.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/symbols/syringe.json', import.meta.url).href,
			scale: 1,
		},
	},
	rigBag: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/symbols/symbols.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/symbols/bag.json', import.meta.url).href,
			scale: 1,
		},
	},
	rigA: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/symbols/symbols.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/symbols/a.json', import.meta.url).href,
			scale: 1,
		},
	},
	rigK: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/symbols/symbols.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/symbols/k.json', import.meta.url).href,
			scale: 1,
		},
	},
	rigQ: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/symbols/symbols.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/symbols/q.json', import.meta.url).href,
			scale: 1,
		},
	},
	rigJ: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/symbols/symbols.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/symbols/j.json', import.meta.url).href,
			scale: 1,
		},
	},
	rig10: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/symbols/symbols.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/symbols/10.json', import.meta.url).href,
			scale: 1,
		},
	},
	// (the FS is made of parts, on an atlas of its own: art-source/fs-spine.py)
	rigFs: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/fs/fs.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/fs/fs.json', import.meta.url).href,
			scale: 1,
		},
	},
	rigWild: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/symbols/symbols.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/symbols/wild.json', import.meta.url).href,
			scale: 1,
		},
	},
	rigCarrot: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/symbols/symbols.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/symbols/carrot.json', import.meta.url).href,
			scale: 1,
		},
	},
	// a whole reel of wilds (WildReel): the user's wildreel.png as a Spine skeleton (art-source/wildreel-spine.py), its
	// bunny moving: "show", as the teeth open on it, "idle" and "hit". Its origin is its middle, 1 unit = 1 px of it
	wildReel: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/wildreel/wildreel.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/wildreel/wildreel.json', import.meta.url).href,
			scale: 1,
		},
	},
	// the bunny's teeth that eat the reel (ReelTeeth), by art-source/teeth-spine.py: "bite", once. 1 unit = 1 board unit,
	// its origin the reel's middle
	teeth: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/teeth/teeth.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/teeth/teeth.json', import.meta.url).href,
			scale: 1,
		},
	},
	// the light in the reels that could still bring the third FS (Bait), by art-source/bait-spine.py: "column",
	// one reel's, and "fs", behind an FS already down. 1 unit = 1 board unit
	bait: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/bait/bait.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/bait/bait.json', import.meta.url).href,
			scale: 1,
		},
	},
	// the puff of smoke a winning symbol goes up in (SymbolPoof), by art-source/poof-spine.py: "poof", once; white,
	// to be tinted. Its origin is the symbol's middle; 100 units = the symbol's size
	poof: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/poof/poof.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/poof/poof.json', import.meta.url).href,
			scale: 1,
		},
	},
	// the multiplier balloons as a skeleton (MultiplierRig), by art-source/multi-spine.py: a skin for each ("x2" ...), its
	// "land", "idle", "spin" (on top of those) and its hit, "swell" and then "burst". 100 units = the ball's width, its
	// origin the ball's middle
	multi: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/multi/multi.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/multi/multi.json', import.meta.url).href,
			scale: 1,
		},
	},
	// the user's bunny.png as a Spine skeleton (art-source/bunny-spine.py): its "idle" loop, and "throw"
	// and "glow" to add on top of it (bunny-motion.py).
	// Its origin is between its feet; 1 unit = 1 pixel of the 1024x1536 drawing, scaled 0.6 in the atlas
	bunny: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/bunny/bunny.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/bunny/bunny.json', import.meta.url).href,
			scale: 1,
		},
	},
	// the smoke that fills the board as the free spins come (SmokeCloud): the user's onlycloud.png as a Spine
	// skeleton (art-source/cloud-spine.py), its "idle" loop; which cloud or puff it shows is the attachment on
	// its slot `cloud`. Its origin is the cloud's middle; 1 unit = 1 pixel of the picture
	cloud: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/cloud/cloud.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/cloud/cloud.json', import.meta.url).href,
			scale: 1,
		},
	},
	// the bunny riding it through them (CloudBunny): the user's cloudbunny.png as a Spine skeleton
	// (art-source/cloud-bunny-spine.py): "idle", "throw" and "glow" as the bunny's, "land" as he comes down on
	// it (all three to add on top), and "cloud", which hides him. Its origin is under the cloud's middle
	cloudBunny: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/cloud-bunny/cloud-bunny.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/cloud-bunny/cloud-bunny.json', import.meta.url).href,
			scale: 1,
		},
	},
	// the Bet Panel design's art on its buy bonus key (its "Game control bar"), drawn over the key's whole
	// face, and its fonts: Lilita One for titles, amounts and buttons, Inter for the bonuses' words (both
	// OFL, licences beside them). Pixi names each after its file: 'Lilita One', 'Inter'
	buyKeyArt: {
		type: 'sprite',
		src: new URL('../../assets/buy-key-art.png', import.meta.url).href,
	},
	lilitaOne: {
		type: 'font',
		src: new URL('../../assets/fonts/lilita-one.ttf', import.meta.url).href,
	},
	inter: {
		type: 'font',
		src: new URL('../../assets/fonts/inter.woff2', import.meta.url).href,
	},
} as const;
