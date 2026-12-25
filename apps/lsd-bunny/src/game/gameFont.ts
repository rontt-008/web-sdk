import * as PIXI from 'pixi.js';

import { FONT_FAMILY } from './constants';

// The game's own font: the user's letters, digits and currency signs (art-source/font-art.py) as a picture
// font. GameText writes with it: a pixi Text can't, and its letters have their own colours and outline, so
// they are tinted white, which leaves them as they are.
export const gameTextStyle = (size: number) => ({
	fontFamily: FONT_FAMILY,
	fontSize: size,
	fill: 0xffffff,
	align: 'center' as const,
});

// A text in the font's characters: it has capitals only, a times sign for the x of "x12" and "50,000x", and
// the currency sheet's own R for Brazil's R$.
export const inGameFont = (text: string) =>
	text
		.toUpperCase()
		.replace(/(\d)X/g, '$1\u00d7')
		.replace(/X(\d)/g, '\u00d7$1')
		.replace(/R\$/g, '\ue000$');

// how wide a text is with letters `size` tall
export const gameTextWidth = (text: string, size: number) => {
	const style = new PIXI.TextStyle(gameTextStyle(size));
	const { width, scale } = PIXI.BitmapFontManager.measureText(inGameFont(text), style);
	return width * scale;
};

// a text's letters (its spaces left out) and where each one's middle is, from the middle of the text, with letters
// `size` tall: for texts whose letters move on their own
export const gameTextLetters = (text: string, size: number) => {
	const letters = [...inGameFont(text)];
	const widthOf = (count: number) => gameTextWidth(letters.slice(0, count).join(''), size);
	const whole = widthOf(letters.length);
	return letters.flatMap((letter, i) =>
		letter.trim()
			? [{ letter, x: widthOf(i + 1) - gameTextWidth(letter, size) / 2 - whole / 2 }]
			: [],
	);
};

// The letters are mostly drawn much smaller than they are in the font's picture: pixi then draws them from
// smaller copies of it (mipmaps), or their edges would be rough. To be called before the first text is drawn.
export const smoothGameFont = () => {
	const font = PIXI.Cache.get<PIXI.BitmapFont>(`${FONT_FAMILY}-bitmap`);
	font?.pages.forEach(({ texture }) => (texture.source.autoGenerateMipmaps = true));
};
