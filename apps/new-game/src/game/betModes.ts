import { stateMeta, type BetModeMeta } from 'state-shared';
import { DEFAULT_BET_MODE_META } from 'state-shared/src/constants';

// Placeholders until the game has its own bet modes: the SDK's sample ones (DOUBLE BOOST, SUPER BOOST,
// SAMURAI SPIN switched on, BONUS and SUPER BONUS bought), each with a volatility for the bolts on its
// card in the buy bonus menu.
const VOLATILITY: Record<string, number> = {
	ANTE: 2,
	SUPERANTE: 3,
	SUPERSPIN: 4,
	BONUS: 4,
	SUPER: 5,
};

// each card's own colour in the buy bonus menu (Modals' bonusColors): its picture's panel, the edge
// beside it and its bolts
export const BONUS_COLORS: Record<string, string> = {
	ANTE: '#4fb8ff',
	SUPERANTE: '#ff5f7e',
	SUPERSPIN: '#ff7ad9',
	BONUS: '#ffc93c',
	SUPER: '#a98bff',
};

// what each card's placeholder picture shows: the game's symbol tiles (BonusArt)
export const BONUS_ART: Record<string, string[]> = {
	ANTE: ['S'],
	SUPERANTE: ['S', 'S'],
	SUPERSPIN: ['W'],
	BONUS: ['S', 'S', 'S'],
	SUPER: ['S', 'W', 'S'],
};

// runs every time the game mounts (switching stories in Storybook mounts it again), from the samples,
// which stateMeta.betModeMeta no longer has once this has run
export const setBetModeMeta = () => {
	const samples = DEFAULT_BET_MODE_META as BetModeMeta;
	stateMeta.betModeMeta = Object.fromEntries(
		Object.entries(samples).map(([key, data]) => [
			key,
			VOLATILITY[key] ? { ...data, volatility: VOLATILITY[key] } : data,
		]),
	);
};
