import { stateMeta, stateUrlDerived, type BetModeMeta } from 'state-shared';
import { DEFAULT_BET_MODE_META } from 'state-shared/src/constants';

import config from './config';
import { TALL_WILD } from './constants';

// Bet mode keys sent to the RGS with each spin. They must match the bet modes in the math (config.ts
// betModes; the mock RGS in the stories takes them lowercased). The SUPER BONUS and MYSTERY BONUS are
// super_bonus and mystery_bonus there (they were super and mystery till 2026-11-23: Engine guideline 225,
// a mode is named the same in the game, its replay window and the math).
export const BOOSTER_MODE = 'BOOSTER';
export const BONUS_MODE = 'BONUS';
export const SUPER_MODE = 'SUPER_BONUS';
export const MYSTERY_MODE = 'MYSTERY_BONUS';

// each spin's cost while the booster is on, and the buys' prices, as multiples of the bet
export const BOOSTER_COST = config.betModes.booster.cost;
export const BONUS_COST = config.betModes.bonus.cost;
export const SUPER_COST = config.betModes.super_bonus.cost;
export const MYSTERY_COST = config.betModes.mystery_bonus.cost;
// What a mystery bonus opens, as the math has it (math-sdk games/crystal_hollows game_optimization.py
// MYSTERY_SHARES; the user, 2026-11-23: "50% chance to be normal 40% to be super and 10% to be the hidden
// bonus"): always a bonus, never nothing
export const MYSTERY_SHARES = { freeSpins: 0.5, superFreeSpins: 0.4, hidden: 0.1 };
// the HIDDEN BONUS: started by 5 FS (rare on a spin, 1 mystery bonus in 10): this many free spins, with
// this many bats flying in on the first
export const HIDDEN_BONUS = { scatters: 5, spins: 7, bats: 2 };

// SUPER FREE SPINS always start with 4 FS: this many spins (the math's super_triggers; the user,
// 2026-11-23: "when buying a super bonus it should drop 4 instead of 3")
export const SUPER_SPINS = 7;

// the WILDs' multiplier at the start of the free spins, and of the super free spins (tallWilds)
export const BONUS_WILD_START = TALL_WILD.multiplier.start;
export const SUPER_WILD_START = TALL_WILD.multiplier.superStart;

// Replace the SDK's sample bet modes (DOUBLE BOOST, SUPER BOOST, SAMURAI SPIN, a bonus at 100x, a
// super bonus at 200x) with the ones this game has (the user, 2026-11-17: "make these have only the
// booster and normal bonus buy, super bonus buy and gamble bonus buy"; the gamble then renamed: "make
// the gamble say mysterybonus instead"), in that order in the buy menu: the booster, switched on there
// (and switched off there or with the buy bonus button's X: uiTheme offWhileOn), and three buys. Taken from the SDK's defaults, which
// stateMeta.betModeMeta no longer has once this has run; it runs every time the game mounts (switching
// stories in Storybook mounts it again). As RuneFall's (apps/my-cluster-game betModes).
export const setBetModeMeta = () => {
	// typed the way the SDK uses them for stateMeta.betModeMeta
	const samples = DEFAULT_BET_MODE_META as BetModeMeta;
	// no bet, buy or cost in social mode (Stake Engine's restricted words)
	const social = stateUrlDerived.socialWords();
	const buyButton = social ? 'PLAY' : 'BUY';
	// The confirm dialogs (ConfirmStone) kept short and simple (the user, 2026-11-23: "make these texts way
	// simplier"): the price is right under them, and the rules (GameInfo) have the details. The mystery
	// bonus's tells its chances, one bonus a line ("make the mystery tell the chances").
	const percent = (share: number) => `${Math.round(share * 100)}%`;

	stateMeta.betModeMeta = {
		BASE: samples.BASE,
		// switched on in the buy menu (an 'activate' mode, the SDK's ANTE): every spin costs more and
		// starts the free spins far more often, until it is switched off there
		[BOOSTER_MODE]: {
			...samples.ANTE,
			mode: BOOSTER_MODE,
			costMultiplier: BOOSTER_COST,
			text: {
				...samples.ANTE.text,
				title: 'BOOSTER',
				dialog: 'FREE SPINS come much more often. Stays on until you turn it off.',
				description: 'Greatly increases your chance of triggering FREE SPINS.',
				betAmountLabel: 'BOOSTER',
				tickerIdle: 'BOOSTER IS ON',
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
				dialog: `Start FREE SPINS now. Sticky bat WILDs start at x${BONUS_WILD_START}.`,
				description: `FREE SPINS: sticky bat WILDs that start at x${BONUS_WILD_START}.`,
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
				dialog: `Start ${SUPER_SPINS} SUPER FREE SPINS now. Sticky bat WILDs start at x${SUPER_WILD_START}.`,
				description: `${SUPER_SPINS} SUPER FREE SPINS: every bat WILD starts at x${SUPER_WILD_START}.`,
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
				dialog: [
					'A surprise bonus:',
					`FREE SPINS ${percent(MYSTERY_SHARES.freeSpins)}`,
					`SUPER FREE SPINS ${percent(MYSTERY_SHARES.superFreeSpins)}`,
					`HIDDEN BONUS ${percent(MYSTERY_SHARES.hidden)}`,
				].join('\n'),
				description: 'FREE SPINS, SUPER FREE SPINS or the rare HIDDEN BONUS.',
				tickerIdle: 'COME AND PLAY',
				tickerSpin: 'MYSTERY BONUS ACTIVATED',
			},
		},
	};
};
