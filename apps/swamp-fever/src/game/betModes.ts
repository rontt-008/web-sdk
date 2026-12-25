import { stateMeta, type BetModeMeta } from 'state-shared';
import { DEFAULT_BET_MODE_META } from 'state-shared/src/constants';

import config from './config';
import type { BetMode } from './types';
import type { BonusKind } from './typesBookEvent';

// Bet mode keys sent to the RGS with each spin: the math's bet modes (config.ts betModes, math-sdk games/swamp_fever), upper
// case (the mock RGS in the stories takes them lowercased). Engine guideline 225: a mode is named the same in the game, its
// replay window and the math. The user's, 2026-12-23: "boost: 2x bet, 3x change of a bonus / superboost: 10x bet, guaranteed
// one fs symbol per spin, higher chance of bonus than normal boos / featurespin: cost 100x, guaranteed golden fly and a random
// multiplier on the range 5 - 1000 / bonus: 8 spins, cost 100x ... 2x to start / super bonus: 10 spins, cost 300x ... 5x /
// hidden bonus: 12 spins, cant be bought, can be only accessed if the mystery bonus gives it ... 25x / mystery bonus: every
// spin the first 2 reels have a bonus symbol the chances: 10% for hidden, 25 for super, 25 for normal, 40 for nothing"; and
// later that day "make it you can spin into a 5fs hidden bonus it must be rare": 5 FS start it in the base game and with
// BOOST and SUPER BOOST too.
export const BOOST_MODE = 'BOOST';
export const SUPER_BOOST_MODE = 'SUPER_BOOST';
export const FEATURE_SPIN_MODE = 'FEATURE_SPIN';
export const BONUS_MODE = 'BONUS';
export const SUPER_MODE = 'SUPER_BONUS';
export const MYSTERY_MODE = 'MYSTERY_BONUS';

// The math's (its game_config.py and game_optimization.py):
// - the free spins, by how many FS start them: how many spins, and the frog WILD's multiplier as he lands
export const BONUSES: Record<
	BonusKind,
	{ title: string; fs: number; spins: number; multiplier: number }
> = {
	normal: { title: 'BONUS', fs: 3, spins: 8, multiplier: 2 },
	super: { title: 'SUPER BONUS', fs: 4, spins: 10, multiplier: 5 },
	hidden: { title: 'HIDDEN BONUS', fs: 5, spins: 12, multiplier: 25 },
};
// - and how many more spins FS add during them
export const RETRIGGER_SPINS = { 3: 3, 4: 5, 5: 8 };
// - the frog WILD's random multiplier in the base game and in a FEATURE SPIN is one of these, the low ones far more often
export const FROG_MULTIPLIERS = [5, 10, 20, 30, 50, 100, 200, 300, 500, 1000];
// - what a MYSTERY BONUS opens
const MYSTERY_SHARES = { hidden: 0.1, super: 0.25, normal: 0.25, none: 0.4 };

const multiplier = (value: number) => `x${value.toLocaleString('en-US')}`;
const percent = (share: number) => `${Math.round(share * 100)}%`;
const FROG_RANGE = `${multiplier(FROG_MULTIPLIERS[0])} to ${multiplier(Math.max(...FROG_MULTIPLIERS))}`;

// The words of a mode that starts a bonus
const bonusWords = ({ title, fs, spins, multiplier: start }: (typeof BONUSES)[BonusKind]) => ({
	title,
	description: `${spins} FREE SPINS, frog WILD from ${multiplier(start)}`,
	dialog: `${spins} FREE SPINS. The frog WILD starts at ${multiplier(start)}.`,
	rules: `Starts with a spin that lands ${fs} FS: ${spins} free spins, the frog WILD starting at ${multiplier(start)}.`,
});

// The bolts on a mode's card, 1 to 5 (the user, 2026-12-23: "make sure the each modes volatility is displayed correctly"):
// from the math's own figure for it (config.ts volatility: the standard deviation of what a press wins, over its price, which
// is what Stake Engine's risk checks call volatility), so they change with it. Each bolt more is twice as volatile.
const BOLTS_FROM = [0, 1.25, 2.5, 5, 10];
const bolts = (mode: string) => {
	const { volatility } = config.betModes[mode.toLowerCase() as BetMode];
	return BOLTS_FROM.filter((from) => volatility >= from).length;
};

// base: the SDK's sample mode it is made from; description: its card's one short line, dialog: its confirm's, rules: the
// rules' (GameInfo); color: its card's; art: the pictures on its card, over its cover (BonusArt).
type ModeInfo = {
	base: 'ANTE' | 'SUPERANTE' | 'SUPERSPIN' | 'BONUS' | 'SUPER';
	title: string;
	description: string;
	dialog: string;
	rules: string;
	color: string;
	art: BonusPicture[];
};
// (their keys in assets.ts; mystery: an FS in the dark, with a ? on it)
export type BonusPicture = 'symbolS' | 'symbolG' | 'frogWildStill' | 'mystery';

const MODES: Record<string, ModeInfo> = {
	[BOOST_MODE]: {
		base: 'ANTE',
		title: 'BOOST',
		description: '3x the chance to get a bonus',
		dialog: 'A bonus comes 3 times as often. Stays on until you turn it off.',
		rules: `The ${BONUSES.normal.title}, the ${BONUSES.super.title} and the ${BONUSES.hidden.title} come 3 times as often.`,
		color: '#4fb8ff',
		art: ['symbolS'],
	},
	[SUPER_BOOST_MODE]: {
		base: 'SUPERANTE',
		title: 'SUPER BOOST',
		description: 'Guaranteed FS on every spin',
		dialog:
			'Every spin lands at least one FS, and a bonus comes far more often than with BOOST. Stays on until you turn it off.',
		rules:
			`At least one FS lands on every spin, and the ${BONUSES.normal.title}, the ${BONUSES.super.title} and the ` +
			`${BONUSES.hidden.title} come far more often than with BOOST.`,
		color: '#ff5f7e',
		art: ['symbolS', 'symbolS'],
	},
	[FEATURE_SPIN_MODE]: {
		base: 'SUPERSPIN',
		title: 'FEATURE SPIN',
		description: `Guaranteed golden fly, ${FROG_RANGE}`,
		dialog: `Every spin the frog WILD eats a golden fly, grows to 3x3 and gets a multiplier of ${FROG_RANGE}. Stays on until you turn it off.`,
		rules:
			`Every spin the frog WILD lands and eats a golden fly: he grows to 3x3 and gets a random multiplier of ${FROG_RANGE}. ` +
			'Every spin wins. No free spins.',
		color: '#ff7ad9',
		art: ['frogWildStill', 'symbolG'],
	},
	[BONUS_MODE]: {
		base: 'BONUS',
		...bonusWords(BONUSES.normal),
		color: '#ffc93c',
		art: ['symbolS', 'symbolS', 'symbolS'],
	},
	[SUPER_MODE]: {
		base: 'SUPER',
		...bonusWords(BONUSES.super),
		color: '#a98bff',
		art: ['symbolS', 'symbolS', 'symbolS', 'symbolS'],
	},
	[MYSTERY_MODE]: {
		base: 'BONUS',
		title: 'MYSTERY BONUS',
		description: 'A random bonus, or none',
		// (just the chances, one a line, as Mushroom Maniacs' (the user, 2026-12-19: "here simply say whats the chances for each"))
		dialog: [
			`${BONUSES.hidden.title}: ${percent(MYSTERY_SHARES.hidden)}`,
			`${BONUSES.super.title}: ${percent(MYSTERY_SHARES.super)}`,
			`${BONUSES.normal.title}: ${percent(MYSTERY_SHARES.normal)}`,
			`No bonus: ${percent(MYSTERY_SHARES.none)}`,
		].join('\n'),
		rules:
			`A spin with an FS on reels 1 and 2. It starts the ${BONUSES.hidden.title} ${percent(MYSTERY_SHARES.hidden)} of the ` +
			`time, the ${BONUSES.super.title} ${percent(MYSTERY_SHARES.super)}, the ${BONUSES.normal.title} ` +
			`${percent(MYSTERY_SHARES.normal)}, and no bonus ${percent(MYSTERY_SHARES.none)}.`,
		color: '#5fd39a',
		// (the 2 FS its spin lands, and whether there are more)
		art: ['mystery', 'symbolS', 'symbolS'],
	},
};

const byMode = <T>(pick: (info: ModeInfo) => T): Record<string, T> =>
	Object.fromEntries(Object.entries(MODES).map(([mode, info]) => [mode, pick(info)]));

// each card's own colour in the bonus menu (Modals' bonusColors): its cover, its edge and its bolts
export const BONUS_COLORS = byMode(({ color }) => color);
// each card's cover picture (Modals' bonusCovers: its well in the bonus menu and its confirm's picture), instead of the flat
// placeholder: its own part of the background's swamp turned to its colour (the user, 2026-12-23: "make custom ui for the
// placeholders here just like in mushroom maniacs take images from the background with different hues and use it";
// art-source/bonus-covers.py, from the colours above: run it again when they change)
// (each URL written out, as in assets.ts: with a template string in it Vite looks for the files beside the code instead)
export const BONUS_COVERS: Record<string, string> = {
	[BOOST_MODE]: new URL('../../assets/bonus-covers/boost.webp', import.meta.url).href,
	[SUPER_BOOST_MODE]: new URL('../../assets/bonus-covers/super_boost.webp', import.meta.url).href,
	[FEATURE_SPIN_MODE]: new URL('../../assets/bonus-covers/feature_spin.webp', import.meta.url).href,
	[BONUS_MODE]: new URL('../../assets/bonus-covers/bonus.webp', import.meta.url).href,
	[SUPER_MODE]: new URL('../../assets/bonus-covers/super_bonus.webp', import.meta.url).href,
	[MYSTERY_MODE]: new URL('../../assets/bonus-covers/mystery_bonus.webp', import.meta.url).href,
};
export const BONUS_ART = byMode(({ art }) => art);
export const BONUS_RULES = byMode(({ rules }) => rules);

// Replace the SDK's sample bet modes with these, in this order in the bonus menu: three switched on there
// ('activate') and three that start a bonus ('buy'). Taken from the SDK's defaults, which
// stateMeta.betModeMeta no longer has once this has run; it runs every time the game mounts (switching
// stories in Storybook mounts it again).
export const setBetModeMeta = () => {
	// typed the way the SDK uses them for stateMeta.betModeMeta
	const samples = DEFAULT_BET_MODE_META as BetModeMeta;
	stateMeta.betModeMeta = {
		BASE: samples.BASE,
		...Object.fromEntries(
			Object.entries(MODES).map(([mode, { base, title, description, dialog }]) => {
				const sample = samples[base];
				const activates = sample.type === 'activate';
				return [
					mode,
					{
						...sample,
						mode,
						costMultiplier: config.betModes[mode.toLowerCase() as BetMode].cost,
						volatility: bolts(mode),
						text: {
							...sample.text,
							title,
							description,
							dialog,
							...(activates
								? { betAmountLabel: title, tickerIdle: `${title} IS ON` }
								: // (none of the samples' words: they have Stake Engine's restricted ones in them)
									{
										button: 'PLAY',
										tickerIdle: 'COME AND PLAY',
										tickerSpin: `${title} ACTIVATED`,
									}),
						},
					},
				];
			}),
		),
	};
};
