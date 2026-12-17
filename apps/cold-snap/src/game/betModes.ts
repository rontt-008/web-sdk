import { stateMeta, stateUrlDerived, type BetModeMeta } from 'state-shared';
import { DEFAULT_BET_MODE_META } from 'state-shared/src/constants';

import config from './config';

// Bet mode keys sent to the RGS with each spin. They must match the bet modes in the math (config.ts
// betModes, math-sdk games/icy_wind; the mock RGS in the stories takes them lowercased): extra_boost,
// super_boost, snap_spin, bonus, super_bonus, mystery_bonus (Engine guideline 225: a mode is named the
// same in the game, its replay window and the math). The booster is EXTRA BOOST since 2026-12-04 (the
// user: "make the booster name EXTRA BOOST and add another mode called SUPER BOOST").
export const EXTRA_BOOST_MODE = 'EXTRA_BOOST';
export const SUPER_BOOST_MODE = 'SUPER_BOOST';
export const SNAP_SPIN_MODE = 'SNAP_SPIN';
export const BONUS_MODE = 'BONUS';
export const SUPER_MODE = 'SUPER_BONUS';
export const MYSTERY_MODE = 'MYSTERY_BONUS';

// each spin's cost while EXTRA BOOST, SUPER BOOST or SNAP SPIN is on, and the buys' prices, as multiples
// of the bet (the user, 2026-12-04: EXTRA BOOST 3x, SUPER BOOST 10x, SNAP SPIN 50x, MYSTERY 500x)
export const EXTRA_BOOST_COST = config.betModes.extra_boost.cost;
export const SUPER_BOOST_COST = config.betModes.super_boost.cost;
export const SNAP_SPIN_COST = config.betModes.snap_spin.cost;
export const BONUS_COST = config.betModes.bonus.cost;
export const SUPER_COST = config.betModes.super_bonus.cost;
export const MYSTERY_COST = config.betModes.mystery_bonus.cost;

// The free spins, as the math has them (math-sdk games/icy_wind game_config.py BONUS_KINDS; the user,
// 2026-12-04): 3 S FREE SPINS, 8 spins; 4 S SUPER FREE SPINS, 10 spins, the frozen snowman far more
// often; 5 S the MYTHIC BONUS, 12 spins, a frozen snowman every spin
export const BONUS_SPINS = { normal: 8, super: 10, hidden: 12 };
// The shatter symbol's ice blocks: how many it drops, and the multipliers under them, blue (added) and red
// (multiplying the rest), as the math has them (game_config.py ICE_BLOCKS, ICE_BLUE_VALUES, ICE_RED_VALUES;
// the rules and the start screen's card say them)
export const ICE = { blocks: [4, 12], blue: [2, 500], red: [2, 10] };
// What a mystery bonus spin opens (its S on reels 1 and 2; game_optimization.py MYSTERY_SHARES; the user:
// "the mystery bonus is 10% for 5fs, 25% for 4fs, 25% for 3fs, 40% for no bonus")
export const MYSTERY_SHARES = { hidden: 0.1, superFreeSpins: 0.25, freeSpins: 0.25, none: 0.4 };

// Replace the SDK's sample bet modes (DOUBLE BOOST, SUPER BOOST, SAMURAI SPIN, a bonus at 100x, a
// super bonus at 200x) with the ones this game has (the user, 2026-12-04: "booster, snap spin (ill explain
// how it works later), normal bonus buy, super bonus buy, and then mystery bonus", then the booster renamed
// EXTRA BOOST and SUPER BOOST added), in that order in the buy menu: EXTRA BOOST, SUPER BOOST and SNAP
// SPIN, switched on there (and off there or with the buy bonus button's X: uiTheme offWhileOn), and three
// buys. Taken from the SDK's defaults, which stateMeta.betModeMeta no longer has once this has run; it
// runs every time the game mounts (switching stories in Storybook mounts it again). As Crystal Hollows'
// (its betModes.ts).
// Each one's description is the one short line its card in the buy menu shows big (IceBonusCard; the user,
// 2026-12-05: "i need these to be bigger u can read the text"); its dialog, the fuller words, is on its
// confirm card (IceConfirmCard).
export const setBetModeMeta = () => {
	// typed the way the SDK uses them for stateMeta.betModeMeta
	const samples = DEFAULT_BET_MODE_META as BetModeMeta;
	// no bet, buy or cost in social mode (Stake Engine's restricted words)
	const social = stateUrlDerived.socialWords();
	const buyButton = social ? 'PLAY' : 'BUY';
	const percent = (share: number) => `${Math.round(share * 100)}%`;

	stateMeta.betModeMeta = {
		BASE: samples.BASE,
		// switched on in the buy menu (an 'activate' mode, the SDK's ANTE): every spin costs more and
		// starts the free spins 5 times as often, until it is switched off there
		[EXTRA_BOOST_MODE]: {
			...samples.ANTE,
			mode: EXTRA_BOOST_MODE,
			costMultiplier: EXTRA_BOOST_COST,
			text: {
				...samples.ANTE.text,
				title: 'EXTRA BOOST',
				dialog: 'The BONUS and the SUPER BONUS come 5 times as often. Stays on until you turn it off.',
				description: 'FREE SPINS 5x as often',
				betAmountLabel: 'EXTRA BOOST',
				tickerIdle: 'EXTRA BOOST IS ON',
			},
		},
		// switched on like EXTRA BOOST: only 4 or 5 S start free spins (SUPER FREE SPINS or the MYTHIC
		// BONUS; the user: "only gives you 4fs and 5fs")
		[SUPER_BOOST_MODE]: {
			...samples.SUPERANTE,
			mode: SUPER_BOOST_MODE,
			costMultiplier: SUPER_BOOST_COST,
			text: {
				...samples.SUPERANTE.text,
				title: 'SUPER BOOST',
				dialog: 'Only the SUPER BONUS or the MYTHIC BONUS start, and far more often. Stays on until you turn it off.',
				description: 'Only SUPER or MYTHIC',
				betAmountLabel: 'SUPER BOOST',
				tickerIdle: 'SUPER BOOST IS ON',
			},
		},
		// switched on like EXTRA BOOST: every spin has a frozen snowman and a win, so it always shatters
		// (the user: "u only get 1 spin that guarantees a shatter and a connection"); no free spins
		[SNAP_SPIN_MODE]: {
			...samples.SUPERSPIN,
			mode: SNAP_SPIN_MODE,
			costMultiplier: SNAP_SPIN_COST,
			text: {
				...samples.SUPERSPIN.text,
				title: 'SNAP SPIN',
				dialog: 'Every spin has a shatter symbol and a win, so its ice multipliers always drop. Stays on until you turn it off.',
				description: 'A shatter every spin',
				betAmountLabel: 'SNAP SPIN',
				tickerIdle: 'SNAP SPIN IS ON',
			},
		},
		[BONUS_MODE]: {
			...samples.BONUS,
			mode: BONUS_MODE,
			costMultiplier: BONUS_COST,
			text: {
				...samples.BONUS.text,
				title: 'BONUS',
				button: buyButton,
				dialog: `Start ${BONUS_SPINS.normal} FREE SPINS now.`,
				description: `${BONUS_SPINS.normal} FREE SPINS`,
				// (not the sample's PLACE YOUR BET: no restricted words anywhere)
				tickerIdle: 'COME AND PLAY',
				tickerSpin: 'BONUS ACTIVATED',
			},
		},
		[SUPER_MODE]: {
			...samples.SUPER,
			mode: SUPER_MODE,
			costMultiplier: SUPER_COST,
			text: {
				...samples.SUPER.text,
				title: 'SUPER BONUS',
				button: buyButton,
				dialog: `Start ${BONUS_SPINS.super} SUPER FREE SPINS now: the shatter symbol comes far more often.`,
				description: `${BONUS_SPINS.super} SUPER FREE SPINS`,
				tickerIdle: 'COME AND PLAY',
				tickerSpin: 'SUPER BONUS ACTIVATED',
			},
		},
		[MYSTERY_MODE]: {
			...samples.BONUS,
			mode: MYSTERY_MODE,
			costMultiplier: MYSTERY_COST,
			text: {
				...samples.BONUS.text,
				title: 'MYSTERY BONUS',
				button: buyButton,
				dialog:
					`MYTHIC BONUS ${percent(MYSTERY_SHARES.hidden)}, ` +
					`SUPER BONUS ${percent(MYSTERY_SHARES.superFreeSpins)}, ` +
					`BONUS ${percent(MYSTERY_SHARES.freeSpins)}, no bonus ${percent(MYSTERY_SHARES.none)}.`,
				description: 'Which bonus will it be?',
				tickerIdle: 'COME AND PLAY',
				tickerSpin: 'MYSTERY BONUS ACTIVATED',
			},
		},
	};
};
