import { BONUS_MODE, SUPER_MODE, MYSTERY_MODE } from './betModes';
import { LOGO_TEXT_COLORS } from './textStyles';

// How a bonus looks in the buy bonus menu (BonusStone, ConfirmStone, BonusShatter): its colour, one of
// the rock lettering's (textStyles LOGO_TEXT_COLORS), for its name, its button's label, its emblem's
// flare and the light through its cracks as it shatters. The BOOSTER in the money's
// gold, the BONUS in the free spins sign's blue, the SUPER BONUS in its pink, and the MYSTERY BONUS in
// the whole logo's cyan to pink.
export type BonusColour = 'gold' | 'blue' | 'pink' | 'logo';

export const bonusColour = (mode: string): BonusColour =>
	mode === BONUS_MODE
		? 'blue'
		: mode === SUPER_MODE
			? 'pink'
			: mode === MYSTERY_MODE
				? 'logo'
				: 'gold';

export const cssColour = (color: number) => `#${color.toString(16).padStart(6, '0')}`;

// a crystal's faces in each colour: the lit one, the one in front, and its glow (the light through
// the cracks), from the lettering's stops
const facesOf = (colour: BonusColour) => {
	const stops = LOGO_TEXT_COLORS[colour].stops;
	return {
		light: cssColour(stops[0].color),
		front: cssColour(stops[colour === 'logo' ? 2 : 1].color),
		glow: cssColour(stops[colour === 'logo' ? 0 : 1].color),
	};
};
export const CRYSTAL_FACES: Record<BonusColour, ReturnType<typeof facesOf>> = {
	gold: facesOf('gold'),
	blue: facesOf('blue'),
	pink: facesOf('pink'),
	logo: facesOf('logo'),
};

// The user's cartoon stone (sampled from the info card's frame, static/assets/info-card.webp): its lit
// tops, faces and shade, the near-black navy it is outlined in, and the dark blue panel inside it. The
// rock chips thrown as a card shatters are drawn in it.
export const STONE = {
	lit: '#d6d3ee',
	face: '#b0aed7',
	side: '#9698c3',
	shade: '#6e70a8',
	deep: '#50528a',
	outline: '#11152a',
	panel: '#1f2b5f',
};
