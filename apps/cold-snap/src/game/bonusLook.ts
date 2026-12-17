import { MYSTERY_SHARES } from './betModes';
import type { IceColor } from './iceColors';

// The colours the free spins kinds' names are written in, wherever words name them (the rules, GameInfo;
// the mystery bonus's confirm card, IceConfirmCard), so each reads at a glance (the user, 2026-12-05:
// "use different colored font to make it easier to read"): the rarer, the warmer. The BONUS (3 FS) the
// ice's light blue, the SUPER BONUS (4 FS) gold, the MYTHIC BONUS (5 FS) the ice font's violet; no bonus a
// cool grey. The kinds go by the buy menu's names (the user, 2026-12-05, of the mystery card: "change free
// spins into a normal bonus and super bonus"), as the free spins intro names them; their spins are still
// free spins.
export const KIND_COLORS = {
	freeSpins: '#8fdcff',
	superFreeSpins: '#ffd34d',
	hidden: '#e3a8ff',
	none: '#aab6c2',
};

// What a MYSTERY BONUS opens and how often (betModes' MYSTERY_SHARES), the rarest first, in their colours:
// as text (color: the rules) and in the ice font (iceColor: its confirm card, IceConfirmCard)
export const MYSTERY_CHANCES: { name: string; share: number; color: string; iceColor: IceColor }[] = [
	{ name: 'MYTHIC BONUS', share: MYSTERY_SHARES.hidden, color: KIND_COLORS.hidden, iceColor: 'violet' },
	{
		name: 'SUPER BONUS',
		share: MYSTERY_SHARES.superFreeSpins,
		color: KIND_COLORS.superFreeSpins,
		iceColor: 'gold',
	},
	{ name: 'BONUS', share: MYSTERY_SHARES.freeSpins, color: KIND_COLORS.freeSpins, iceColor: 'blue' },
	{ name: 'NO BONUS', share: MYSTERY_SHARES.none, color: KIND_COLORS.none, iceColor: 'grey' },
];

export const sharePercent = (share: number) => `${Math.round(share * 100)}%`;
