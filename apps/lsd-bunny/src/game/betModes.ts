import { stateMeta, type BetModeMeta } from 'state-shared';
import { DEFAULT_BET_MODE_META } from 'state-shared/src/constants';

import config from './config';

export const BONUS_MODE = 'BONUS';
export const BONUS_COST = config.betModes.bonus.cost;

// The base spin and the bonus buy (the math's two modes), from the SDK's samples (DOUBLE BOOST, SUPER
// BOOST, SAMURAI SPIN and the super bonus left out, so nothing in the menus offers them). Runs every time
// the game mounts, as Crystal Hollows' setBetModeMeta.
export const setBetModeMeta = () => {
	// typed the way the SDK uses them for stateMeta.betModeMeta
	const samples = DEFAULT_BET_MODE_META as BetModeMeta;

	stateMeta.betModeMeta = {
		BASE: samples.BASE,
		[BONUS_MODE]: {
			...samples.BONUS,
			mode: BONUS_MODE,
			costMultiplier: BONUS_COST,
			text: {
				...samples.BONUS.text,
				title: 'FREE SPINS',
				dialog: `Go straight to FREE SPINS for ${BONUS_COST}x your bet. Every tumble adds x1 to the win multiplier, and it keeps growing till the free spins end.`,
				description: 'FREE SPINS: the win multiplier grows with every tumble.',
				tickerIdle: 'COME AND PLAY',
				tickerSpin: 'BONUS ACTIVATED',
			},
		},
	};
};
