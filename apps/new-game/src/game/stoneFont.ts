// Made by art-source/stone-font.py from the user's stone font (art-source/stone-font-source.png):
// don't edit, rerun it. In em (1 = a capital's height, its outline
// included): each glyph's picture (key: its frame in assets stoneFont), its width and height and where its
// top is (above the baseline: negative), all with its clear edge; the spacing between neighbouring
// glyphs' pictures and the space's width.
export const STONE_FONT = {
	// the clear edge round each picture, em (a glyph's own box is that much inside it)
	pad: 0.0136,
	gap: -0.0493,
	space: 0.3200,
	glyphs: {
		"A": { key: 'stoneFont/A', width: 1.0439, height: 1.0395, top: -1.0219 },
		"B": { key: 'stoneFont/B', width: 0.8640, height: 1.0307, top: -1.0132 },
		"C": { key: 'stoneFont/C', width: 0.8202, height: 1.0175, top: -1.0044 },
		"D": { key: 'stoneFont/D', width: 0.8684, height: 1.0088, top: -0.9956 },
		"E": { key: 'stoneFont/E', width: 0.7588, height: 1.0219, top: -1.0175 },
		"F": { key: 'stoneFont/F', width: 0.7544, height: 1.0219, top: -1.0175 },
		"G": { key: 'stoneFont/G', width: 0.8728, height: 1.0219, top: -0.9956 },
		"H": { key: 'stoneFont/H', width: 0.8684, height: 1.0219, top: -1.0175 },
		"I": { key: 'stoneFont/I', width: 0.4737, height: 1.0307, top: -1.0088 },
		"J": { key: 'stoneFont/J', width: 0.7368, height: 1.0439, top: -1.0175 },
		"K": { key: 'stoneFont/K', width: 0.7588, height: 1.0219, top: -1.0175 },
		"L": { key: 'stoneFont/L', width: 0.5395, height: 0.9868, top: -0.9912 },
		"M": { key: 'stoneFont/M', width: 0.7544, height: 1.0000, top: -0.9868 },
		"N": { key: 'stoneFont/N', width: 0.9495, height: 1.0321, top: -1.0206 },
		"O": { key: 'stoneFont/O', width: 0.8807, height: 1.0275, top: -1.0161 },
		"P": { key: 'stoneFont/P', width: 0.8073, height: 1.0459, top: -1.0298 },
		"Q": { key: 'stoneFont/Q', width: 0.9266, height: 1.0642, top: -1.0115 },
		"R": { key: 'stoneFont/R', width: 0.8119, height: 1.0459, top: -1.0344 },
		"S": { key: 'stoneFont/S', width: 0.7798, height: 1.0321, top: -1.0252 },
		"T": { key: 'stoneFont/T', width: 0.7890, height: 1.0367, top: -1.0206 },
		"U": { key: 'stoneFont/U', width: 0.8165, height: 1.0183, top: -1.0023 },
		"V": { key: 'stoneFont/V', width: 0.8119, height: 1.0321, top: -1.0115 },
		"W": { key: 'stoneFont/W', width: 0.9587, height: 1.0183, top: -1.0023 },
		"X": { key: 'stoneFont/X', width: 0.8945, height: 1.0000, top: -0.9977 },
		"Y": { key: 'stoneFont/Y', width: 0.7477, height: 1.0183, top: -0.9977 },
		"Z": { key: 'stoneFont/Z', width: 0.7798, height: 1.0092, top: -0.9977 },
		"0": { key: 'stoneFont/0', width: 0.8770, height: 1.0255, top: -1.0070 },
		"1": { key: 'stoneFont/1', width: 0.5383, height: 1.0394, top: -1.0162 },
		"2": { key: 'stoneFont/2', width: 0.7378, height: 1.0162, top: -1.0116 },
		"3": { key: 'stoneFont/3', width: 0.7100, height: 1.0209, top: -1.0209 },
		"4": { key: 'stoneFont/4', width: 0.7981, height: 1.0209, top: -1.0070 },
		"5": { key: 'stoneFont/5', width: 0.7146, height: 1.0116, top: -1.0116 },
		"6": { key: 'stoneFont/6', width: 0.7378, height: 1.0302, top: -1.0162 },
		"7": { key: 'stoneFont/7', width: 0.7657, height: 1.0023, top: -0.9930 },
		"8": { key: 'stoneFont/8', width: 0.7796, height: 1.0302, top: -1.0162 },
		"9": { key: 'stoneFont/9', width: 0.7981, height: 1.0441, top: -1.0209 },
		"!": { key: 'stoneFont/!', width: 0.4408, height: 1.0209, top: -1.0070 },
		"?": { key: 'stoneFont/?', width: 0.7100, height: 1.0255, top: -1.0116 },
		".": { key: 'stoneFont/.', width: 0.4084, height: 0.4269, top: -0.4548 },
		",": { key: 'stoneFont/,', width: 0.4037, height: 0.5244, top: -0.4548 },
		"%": { key: 'stoneFont/%', width: 0.9606, height: 1.0302, top: -1.0162 },
		"×": { key: 'stoneFont/×', width: 0.7100, height: 0.7193, top: -0.8260 },
	},
} as const;

export type StoneGlyph = keyof typeof STONE_FONT.glyphs;
