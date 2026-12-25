import { stateMeta, type BetModeMeta } from 'state-shared';
import { DEFAULT_BET_MODE_META } from 'state-shared/src/constants';

import config from './config';
import { BONUSES, MULTI_ART } from './constants';

// The keys sent to the RGS with each spin: the math's bet modes (config betModes; the stories' mock RGS
// takes them lowercased)
export const BOOST_MODE = 'BOOST';
export const SUPER_BOOST_MODE = 'SUPER_BOOST';
export const FEATURE_MODE = 'FEATURE';
export const BONUS_MODE = 'BONUS';
export const BONUS4_MODE = 'BONUS4';
export const MYSTERY_MODE = 'MYSTERY';

// The buys are one spin that starts with a FS on each of the first two reels. BONUS and BONUS4 have this many in
// all (the bait stops once they are down); the mystery bonus any from 2, no free spins, to 6 (how often: percent)
export const BOUGHT_FS: Record<string, number> = { [BONUS_MODE]: 3, [BONUS4_MODE]: 4 };
const MYSTERY_ODDS = { 3: 20, 4: 20, 5: 5, 6: 1 };
const MYSTERY_NOTHING = 100 - Object.values(MYSTERY_ODDS).reduce((sum, odds) => sum + odds, 0);

// how many free spins there are, and how many times as often as the base spin's 1 in 200 each boost starts them (the
// math's, as the mystery's odds: math-sdk/games/lsd_bunny game_config FREE_SPINS, weights BONUS_ODDS, MYSTERY_ODDS)
const FREE_SPINS = 8;
const BOOST_TIMES = 3;
const SUPER_BOOST_TIMES = 19;
// the feature spin: how many wild reels every spin has (two carrots land on its board, and the bunny eats them), and
// what its multiplier can be (at least one lands): any there is (the math's FEATURE_CARROTS, FEATURE_VALUES)
export const FEATURE_REELS = 2;
const MULTIPLIERS = Object.keys(MULTI_ART).map(Number);
const FEATURE_MULTIPLIER = `a multiplier, x${Math.min(...MULTIPLIERS)} to x${Math.max(...MULTIPLIERS)},`;

// Each card's colour in the buy bonus menu (Modals' bonusColors): its volatility bolts, the tint behind its
// picture and the picture's badge. The boosts blue and purple, the feature spin gold as the wild reels' frames, the 3 FS
// bonus the Bet Panel design's pink
export const BONUS_COLORS: Record<string, string> = {
	[BOOST_MODE]: '#2D9CFF',
	[SUPER_BOOST_MODE]: '#A66BFF',
	[FEATURE_MODE]: '#FFD23F',
	[BONUS_MODE]: '#FF5C7A',
	[BONUS4_MODE]: '#FF9A3C',
	[MYSTERY_MODE]: '#3DDC84',
};

// Each card's picture (BonusArt): how many FS (what the bonus has, or starts with), and a badge on it: how many
// times as often a boost brings the free spins, the FS on every board, and that nobody knows how many. The feature
// spin's is its wild reels with a multiplier in front of them
export const BONUS_FS: Record<string, number> = { ...BOUGHT_FS, [MYSTERY_MODE]: 2 };
export const BONUS_BADGES: Record<string, string> = {
	[BOOST_MODE]: `${BOOST_TIMES}x`,
	[SUPER_BOOST_MODE]: '1+',
	[MYSTERY_MODE]: '?',
};

// The math's bet modes in the menus, in this order in the buy menu: BOOST, SUPER BOOST and FEATURE SPIN, switched on
// there (and off there or with the buy bonus key's X: uiTheme offWhileOn), and the bonuses, bought.
// From the SDK's samples (the ones the game doesn't have left out, so nothing in the menus offers them).
// Runs every time the game mounts, as Crystal Hollows' setBetModeMeta.
export const setBetModeMeta = () => {
	// typed the way the SDK uses them for stateMeta.betModeMeta
	const samples = DEFAULT_BET_MODE_META as BetModeMeta;

	stateMeta.betModeMeta = {
		BASE: samples.BASE,
		[BOOST_MODE]: {
			...samples.ANTE,
			mode: BOOST_MODE,
			costMultiplier: config.betModes.boost.cost,
			volatility: 3,
			text: {
				...samples.ANTE.text,
				title: 'BOOST',
				dialog: `FREE SPINS come ${BOOST_TIMES} times as often. Stays on until you turn it off.`,
				description: `FREE SPINS ${BOOST_TIMES}x as often.`,
				betAmountLabel: 'BOOST',
				tickerIdle: 'BOOST IS ON',
			},
		},
		[SUPER_BOOST_MODE]: {
			...samples.SUPERANTE,
			mode: SUPER_BOOST_MODE,
			costMultiplier: config.betModes.super_boost.cost,
			volatility: 4,
			text: {
				...samples.SUPERANTE.text,
				title: 'SUPER BOOST',
				dialog: `At least one FS on every spin, and FREE SPINS come ${SUPER_BOOST_TIMES} times as often. Stays on until you turn it off.`,
				description: `At least 1 FS on every spin. FREE SPINS ${SUPER_BOOST_TIMES}x as often.`,
				betAmountLabel: 'SUPER BOOST',
				tickerIdle: 'SUPER BOOST IS ON',
			},
		},
		[FEATURE_MODE]: {
			...samples.SUPERSPIN,
			mode: FEATURE_MODE,
			costMultiplier: config.betModes.feature.cost,
			volatility: 5,
			text: {
				...samples.SUPERSPIN.text,
				title: 'FEATURE SPIN',
				dialog: `${FEATURE_REELS} wild reels and ${FEATURE_MULTIPLIER} are guaranteed on every spin. Stays on until you turn it off.`,
				description: `${FEATURE_REELS} wild reels and ${FEATURE_MULTIPLIER} guaranteed every spin.`,
				betAmountLabel: 'FEATURE SPIN',
				tickerIdle: 'FEATURE SPIN IS ON',
			},
		},
		[BONUS_MODE]: {
			...samples.BONUS,
			mode: BONUS_MODE,
			costMultiplier: config.betModes.bonus.cost,
			// of 5, as on the design's Free Spins card
			volatility: 4,
			text: {
				...samples.BONUS.text,
				title: BONUSES[BOUGHT_FS[BONUS_MODE]].name.join(' '),
				dialog: `Go straight to ${FREE_SPINS} FREE SPINS with 3 FS. A carrot can drop on any spin, and the bunny turns its reel wild. A spin's multipliers add up and multiply its win.`,
				description: `${FREE_SPINS} FREE SPINS with wild reels. A spin's multipliers add up and multiply its win.`,
				tickerIdle: 'COME AND PLAY',
				tickerSpin: 'BONUS ACTIVATED',
			},
		},
		[BONUS4_MODE]: {
			...samples.BONUS,
			mode: BONUS4_MODE,
			costMultiplier: config.betModes.bonus4.cost,
			volatility: 5,
			text: {
				...samples.BONUS.text,
				title: BONUSES[BOUGHT_FS[BONUS4_MODE]].name.join(' '),
				dialog: `Go straight to ${FREE_SPINS} FREE SPINS with 4 FS. A carrot can drop on any spin, and the reel the bunny turns wild stays wild to the end. The multipliers add up and stay too.`,
				description: `${FREE_SPINS} FREE SPINS: the wild reels and the multipliers stay to the end.`,
				tickerIdle: 'COME AND PLAY',
				tickerSpin: 'SUPER BONUS ACTIVATED',
			},
		},
		[MYSTERY_MODE]: {
			...samples.BONUS,
			mode: MYSTERY_MODE,
			costMultiplier: config.betModes.mystery.cost,
			volatility: 5,
			text: {
				...samples.BONUS.text,
				title: 'MYSTERY BONUS',
				// (three lines, as the dialog keeps them)
				dialog: [
					'Starts with 2 FS, and up to 4 more can land:',
					`${Object.entries(MYSTERY_ODDS)
						.map(([scatters, odds]) => `${scatters} FS ${odds}%`)
						.join(', ')}.`,
					`${MYSTERY_NOTHING}% of the time none do, and there are no FREE SPINS.`,
				].join('\n'),
				description: `Starts with 2 FS. ${100 - MYSTERY_NOTHING}% chance of FREE SPINS with 3 to 6 FS.`,
				tickerIdle: 'COME AND PLAY',
				tickerSpin: 'MYSTERY BONUS ACTIVATED',
			},
		},
	};
};
