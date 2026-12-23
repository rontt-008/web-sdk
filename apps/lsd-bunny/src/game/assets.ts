// The game's assets: the background, the font its own text is written in, the board's frame and
// symbols, and the bunny. Germania One (OFL, Google Fonts), the font of RuneFall and Crystal Hollows;
// pixi names it after the file, fontFamily 'Germania One' (constants FONT_FAMILY). Loaded before
// anything shows (preload), so the title on the loading screen is in it from the start.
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
	germaniaOne: {
		type: 'font',
		src: new URL('../../assets/fonts/germaniaOne/germania-one.ttf', import.meta.url).href,
		preload: true,
	},
	// the board: the user's cloud frame and its panel (BoardFrame), and the symbols cut from their sheet
	// and the wild (Symbol, constants SYMBOL_ART), all by art-source/board-art.py
	grid: { type: 'sprite', src: new URL('../../assets/grid.webp', import.meta.url).href },
	gridFront: { type: 'sprite', src: new URL('../../assets/grid-front.webp', import.meta.url).href },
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
	// the multiplier orbs cut from the user's sheet (MultiplierSymbol, constants MULTI_ART), by
	// art-source/multi-art.py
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
	rigFs: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/symbols/symbols.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/symbols/fs.json', import.meta.url).href,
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
	// the user's bunny.png as a Spine skeleton (art-source/bunny-spine.py): one animation, "idle", a
	// 2.4 s loop of breathing, head and ear sway, a wagging tongue and the spirals in its eyes turning.
	// Its origin is between its feet; 1 unit = 1 pixel of the 1024x1536 drawing, scaled 0.6 in the atlas
	bunny: {
		type: 'spine',
		src: {
			atlas: new URL('../../assets/spines/bunny/bunny.atlas', import.meta.url).href,
			skeleton: new URL('../../assets/spines/bunny/bunny.json', import.meta.url).href,
			scale: 1,
		},
	},
} as const;
