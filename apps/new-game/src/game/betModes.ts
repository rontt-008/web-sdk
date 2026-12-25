import { stateMeta, stateUrlDerived, type BetModeMeta } from 'state-shared';
import { DEFAULT_BET_MODE_META } from 'state-shared/src/constants';

import config from './config';

// Bet mode keys sent to the RGS with each spin. They must match the bet modes in the math (config.ts
// betModes, math-sdk games/new_game; the mock RGS in the stories takes them lowercased): boost,
// super_boost, feature_spin, bonus, super_bonus, mystery_bonus (Engine guideline 225: a mode is named the
// same in the game, its replay window and the math). The user's, 2026-12-18: "Boost which is 2x the bet
// but 3x the chance to get a bonus / SuperBoost which gives a higher chance to get a bonus than the normal
// boost but it gives a guaranteed FS symbol on the screen the cost is 10x / a featurespin that gives a
// guarantees a hit and a multiplier on the range 16 - 32768. the cost is 100x / normal bonus is 8 spins and
// should cost 100x / super bonus is 10 spins should cost 250x / hidden bonus is 12 spins and can be only
// acquired from spinning or from the mystery bonus which costs 500x and has a 10% for hidden, 25% for
// super, 25% for normal, 40% for no bonus".
export const BOOST_MODE = 'BOOST';
export const SUPER_BOOST_MODE = 'SUPER_BOOST';
export const FEATURE_SPIN_MODE = 'FEATURE_SPIN';
export const BONUS_MODE = 'BONUS';
export const SUPER_MODE = 'SUPER_BONUS';
export const MYSTERY_MODE = 'MYSTERY_BONUS';

// each spin's cost while BOOST, SUPER BOOST or FEATURE SPIN is on, and the buys' prices, as multiples of
// the bet
export const BOOST_COST = config.betModes.boost.cost;
export const SUPER_BOOST_COST = config.betModes.super_boost.cost;
export const FEATURE_SPIN_COST = config.betModes.feature_spin.cost;
export const BONUS_COST = config.betModes.bonus.cost;
export const SUPER_COST = config.betModes.super_bonus.cost;
export const MYSTERY_COST = config.betModes.mystery_bonus.cost;

// The free spins, as the math has them (math-sdk games/new_game game_config.py BONUS_KINDS): 3 FS FREE
// SPINS, 8 spins; 4 FS SUPER FREE SPINS, 10; 5 FS the HIDDEN BONUS, 12 (only the number of spins differs).
// In them 3, 4 or 5 more FS add 3, 5 or 8 spins (RETRIGGER_SPINS).
export const BONUS_SPINS = { normal: 8, super: 10, hidden: 12 };
export const RETRIGGER_SPINS = { 3: 3, 4: 5, 5: 8 };
export const BONUS_TITLES = {
	normal: 'FREE SPINS',
	super: 'SUPER FREE SPINS',
	hidden: 'HIDDEN BONUS',
} as const;
// The FEATURE SPIN's starting multiplier (game_config.py FEATURE_ODDS): x16 to x32,768, low ones far more
// often; and the most a multiplier can reach (MULT_CAP)
export const FEATURE_MULTIPLIERS = [16, 32768];
export const MULTIPLIER_CAP = 2 ** 18;
// What a MYSTERY BONUS opens (its FS on reels 1 and 2; game_optimization.py MYSTERY_SHARES)
export const MYSTERY_SHARES = { hidden: 0.1, superFreeSpins: 0.25, freeSpins: 0.25, none: 0.4 };

// each mode's volatility, for the bolts on its card in the buy menu, from the real math (the weighted
// publish tables, 2026-12-19), for one press at its price: how often it pays its price back, how much
// of the time it gives back under a tenth of it, its standard deviation and its top 0.1% (all over the
// price). Three tiers, each pair alike (one riskier by its spread, the other by how often it pays little):
//   BOOST          5%  pay back, 81% under a tenth, sd 34.7, top 0.1% 151x
//   SUPER BOOST    5%            87%                  20.7            138x
//   FEATURE SPIN   12%           47%                  9.3              98x
//   MYSTERY BONUS  13%           67%                  4.5              67x
//   BONUS          20%           27%                  3.8              39x
//   SUPER BONUS    20%           28%                  3.9              43x
const VOLATILITY: Record<string, number> = {
	[BOOST_MODE]: 5,
	[SUPER_BOOST_MODE]: 5,
	[FEATURE_SPIN_MODE]: 4,
	[BONUS_MODE]: 3,
	[SUPER_MODE]: 3,
	[MYSTERY_MODE]: 4,
};

// each card's own colour in the buy bonus menu (Modals' bonusColors): its picture's panel, the edge
// beside it and its bolts
export const BONUS_COLORS: Record<string, string> = {
	[BOOST_MODE]: '#4fb8ff',
	[SUPER_BOOST_MODE]: '#ff5f7e',
	[FEATURE_SPIN_MODE]: '#ff7ad9',
	[BONUS_MODE]: '#ffc93c',
	[SUPER_MODE]: '#a98bff',
	[MYSTERY_MODE]: '#5fd39a',
};

// each card's cover picture (Modals' bonusCovers: its well in the buy bonus menu and its confirm's picture),
// instead of the placeholder symbol tiles: its own part of the background's autumn forest turned to its colour
// (the user, 2026-12-19: "the different color cards have a random image of the background but they have
// different hues depending on the colors"; art-source/buy-covers.py, from BONUS_COLORS above)
// (each URL written out, as in assets.ts: with a template string in it Vite looks for the files beside the
// code instead)
export const BONUS_COVERS: Record<string, string> = {
	[BOOST_MODE]: new URL('../../assets/buy-covers/boost.webp', import.meta.url).href,
	[SUPER_BOOST_MODE]: new URL('../../assets/buy-covers/super_boost.webp', import.meta.url).href,
	[FEATURE_SPIN_MODE]: new URL('../../assets/buy-covers/feature_spin.webp', import.meta.url).href,
	[BONUS_MODE]: new URL('../../assets/buy-covers/bonus.webp', import.meta.url).href,
	[SUPER_MODE]: new URL('../../assets/buy-covers/super_bonus.webp', import.meta.url).href,
	[MYSTERY_MODE]: new URL('../../assets/buy-covers/mystery_bonus.webp', import.meta.url).href,
};

// Replace the SDK's sample bet modes with the game's, in this order in the buy menu: BOOST, SUPER BOOST
// and FEATURE SPIN, switched on there (and off there or with the buy bonus button's X: uiTheme
// offWhileOn; 'activate' modes, the SDK's ANTE), and three buys. Taken from the SDK's defaults, which
// stateMeta.betModeMeta no longer has once this has run; it runs every time the game mounts (switching
// stories in Storybook mounts it again). As Snow Blind's (its betModes.ts). Each one's description is the
// one short line its card shows, in plain words (the user, 2026-12-19: "simpler"; no FS); its dialog,
// the fuller words, is on its confirm card.
export const setBetModeMeta = () => {
	// typed the way the SDK uses them for stateMeta.betModeMeta
	const samples = DEFAULT_BET_MODE_META as BetModeMeta;
	// no bet, buy or cost in social mode (Stake Engine's restricted words)
	const social = stateUrlDerived.socialWords();
	const buyButton = social ? 'PLAY' : 'BUY';
	const percent = (share: number) => `${Math.round(share * 100)}%`;
	const withVolatility = <T extends object>(mode: string, data: T) => ({
		...data,
		volatility: VOLATILITY[mode],
	});

	stateMeta.betModeMeta = {
		BASE: samples.BASE,
		// every spin costs 2x and starts free spins 3 times as often, until it is switched off
		[BOOST_MODE]: withVolatility(BOOST_MODE, {
			...samples.ANTE,
			mode: BOOST_MODE,
			costMultiplier: BOOST_COST,
			text: {
				...samples.ANTE.text,
				title: 'BOOST',
				dialog: 'FREE SPINS come 3 times as often. Stays on until you turn it off.',
				description: '3x the chance to get a bonus',
				betAmountLabel: 'BOOST',
				tickerIdle: 'BOOST IS ON',
			},
		}),
		// an FS on every spin's first board, and free spins far more often still
		[SUPER_BOOST_MODE]: withVolatility(SUPER_BOOST_MODE, {
			...samples.SUPERANTE,
			mode: SUPER_BOOST_MODE,
			costMultiplier: SUPER_BOOST_COST,
			text: {
				...samples.SUPERANTE.text,
				title: 'SUPER BOOST',
				dialog:
					'Every spin lands at least one FS, and FREE SPINS and SUPER FREE SPINS come far more often. Stays on until you turn it off.',
				description: 'Guaranteed FS on every spin',
				betAmountLabel: 'SUPER BOOST',
				tickerIdle: 'SUPER BOOST IS ON',
			},
		}),
		// every spin starts its multiplier at x16 to x32,768 and always hits; no free spins
		[FEATURE_SPIN_MODE]: withVolatility(FEATURE_SPIN_MODE, {
			...samples.SUPERSPIN,
			mode: FEATURE_SPIN_MODE,
			costMultiplier: FEATURE_SPIN_COST,
			text: {
				...samples.SUPERSPIN.text,
				title: 'FEATURE SPIN',
				dialog: `Every spin always hits, and its multiplier starts at ${FEATURE_MULTIPLIERS[0]}× to ${FEATURE_MULTIPLIERS[1].toLocaleString('en')}×. Stays on until you turn it off.`,
				description: `Multiplier starts at ${FEATURE_MULTIPLIERS[0]}× or more`,
				betAmountLabel: 'FEATURE SPIN',
				tickerIdle: 'FEATURE SPIN IS ON',
			},
		}),
		[BONUS_MODE]: withVolatility(BONUS_MODE, {
			...samples.BONUS,
			mode: BONUS_MODE,
			costMultiplier: BONUS_COST,
			text: {
				...samples.BONUS.text,
				title: 'BONUS',
				button: buyButton,
				dialog: `Start ${BONUS_SPINS.normal} ${BONUS_TITLES.normal} now.`,
				description: `${BONUS_SPINS.normal} ${BONUS_TITLES.normal}`,
				// (not the sample's PLACE YOUR BET: no restricted words anywhere)
				tickerIdle: 'COME AND PLAY',
				tickerSpin: 'BONUS ACTIVATED',
			},
		}),
		[SUPER_MODE]: withVolatility(SUPER_MODE, {
			...samples.SUPER,
			mode: SUPER_MODE,
			costMultiplier: SUPER_COST,
			text: {
				...samples.SUPER.text,
				title: 'SUPER BONUS',
				button: buyButton,
				dialog: `Start ${BONUS_SPINS.super} ${BONUS_TITLES.super} now.`,
				description: `${BONUS_SPINS.super} ${BONUS_TITLES.super}`,
				tickerIdle: 'COME AND PLAY',
				tickerSpin: 'SUPER BONUS ACTIVATED',
			},
		}),
		[MYSTERY_MODE]: withVolatility(MYSTERY_MODE, {
			...samples.BONUS,
			mode: MYSTERY_MODE,
			costMultiplier: MYSTERY_COST,
			text: {
				...samples.BONUS.text,
				title: 'MYSTERY BONUS',
				button: buyButton,
				// just the chances, one a line (the user, 2026-12-19: "here simply say whats the chances for
				// each"; the confirm keeps the line breaks)
				dialog: [
					`${BONUS_TITLES.hidden}: ${percent(MYSTERY_SHARES.hidden)}`,
					`${BONUS_TITLES.super}: ${percent(MYSTERY_SHARES.superFreeSpins)}`,
					`${BONUS_TITLES.normal}: ${percent(MYSTERY_SHARES.freeSpins)}`,
					`No bonus: ${percent(MYSTERY_SHARES.none)}`,
				].join('\n'),
				description: 'A random bonus, or none',
				tickerIdle: 'COME AND PLAY',
				tickerSpin: 'MYSTERY BONUS ACTIVATED',
			},
		}),
	};
};
