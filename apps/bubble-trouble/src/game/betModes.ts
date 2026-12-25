import { stateMeta, type BetModeMeta } from 'state-shared';
import { DEFAULT_BET_MODE_META } from 'state-shared/src/constants';

import config from './config';
import type { BetMode, Chest } from './types';
import type { BonusKind } from './typesBookEvent';

// Bet mode keys sent to the RGS with each spin: the math's bet modes (config.ts betModes), upper case (the mock RGS in the
// stories takes them lowercased). Engine guideline 225: a mode is named the same in the game, its replay window and the math.
// Swamp Fever's, all of them (the user, 2026-12-24: "same gamerule settings"). The epic and the mythical bonus
// can't be started from the menu: their chests start them, or the mystery bonus.
export const BOOST_MODE = 'BOOST';
export const SUPER_BOOST_MODE = 'SUPER_BOOST';
export const FEATURE_SPIN_MODE = 'FEATURE_SPIN';
export const BONUS_MODE = 'BONUS';
export const SUPER_MODE = 'SUPER_BONUS';
export const MYSTERY_MODE = 'MYSTERY_BONUS';

// What the bonuses are (the game has no math of its own yet: Swamp Fever's numbers):
// - the free spins, by which 3 chests start them (the user, 2026-12-25: "3 normal is normal bonus, 2normal and 1 super is
//   superbonus, 1normal and 2super is epicbonus and 3super is mythical bonus ill give more info about the bonuses later"): how
//   many spins, and how many WILDs land on the first one. Both stand-ins till the user says what they are
export const BONUSES: Record<
	BonusKind,
	{ title: string; chests: Chest[]; spins: number; wilds: number }
> = {
	normal: { title: 'BONUS', chests: ['S', 'S', 'S'], spins: 8, wilds: 1 },
	super: { title: 'SUPER BONUS', chests: ['S', 'S', 'SS'], spins: 10, wilds: 2 },
	epic: { title: 'EPIC BONUS', chests: ['S', 'SS', 'SS'], spins: 12, wilds: 3 },
	mythical: { title: 'MYTHICAL BONUS', chests: ['SS', 'SS', 'SS'], spins: 12, wilds: 4 },
};
// - and how many more spins chests of either kind add during them
export const RETRIGGER_SPINS = { 3: 3, 4: 5, 5: 8 };
// - what a WILD lands with (the user: "add "WILD" and "2x" on the symbol")
export const WILD_MULTIPLIER = 2;
// - what a MYSTERY BONUS opens
const MYSTERY_SHARES = { mythical: 0.05, epic: 0.05, super: 0.25, normal: 0.25, none: 0.4 };

// what is written on the chests
export const CHEST_TITLES: Record<Chest, string> = { S: 'BONUS', SS: 'SUPER BONUS' };

const percent = (share: number) => `${Math.round(share * 100)}%`;
// "a WILD", "2 WILDs"
export const wildCount = (count: number) => (count === 1 ? 'a WILD' : `${count} WILDs`);

// "a, b and c"
const all = (items: string[]) => `${items.slice(0, -1).join(', ')} and ${items[items.length - 1]}`;
const ALL_BONUSES = `The ${all(Object.values(BONUSES).map(({ title }) => title))}`;
// "2 BONUS chests and a SUPER BONUS chest"
const chestWords = (chests: Chest[]) =>
	(['S', 'SS'] as const)
		.map((chest) => ({
			name: `${CHEST_TITLES[chest]} chest`,
			count: chests.filter((c) => c === chest).length,
		}))
		.filter(({ count }) => count > 0)
		.map(({ name, count }) => (count === 1 ? `a ${name}` : `${count} ${name}s`))
		.join(' and ');

// The words of a mode that starts a bonus
const bonusWords = ({ title, chests, spins, wilds }: (typeof BONUSES)[BonusKind]) => ({
	title,
	description: `${spins} FREE SPINS, starts with ${wildCount(wilds)}`,
	dialog: `${spins} FREE SPINS, the first one with ${wildCount(wilds)}.`,
	rules: `Starts with a spin that lands ${chestWords(chests)}: ${spins} free spins, with ${wildCount(wilds)} on the first one.`,
});

// The bolts on a mode's card, 1 to 5: from the math's own figure for it (config.ts volatility: the standard deviation of what a press wins, over its price, which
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
// (their keys in assets.ts; mystery: a chest in the dark, with a ? on it)
export type BonusPicture = 'symbolS' | 'symbolSS' | 'symbolWBig' | 'mystery';

const MODES: Record<string, ModeInfo> = {
	[BOOST_MODE]: {
		base: 'ANTE',
		title: 'BOOST',
		description: '3x the chance to get a bonus',
		dialog: 'A bonus comes 3 times as often. Stays on until you turn it off.',
		rules: `${ALL_BONUSES} come 3 times as often.`,
		color: '#4fb8ff',
		art: ['symbolS'],
	},
	[SUPER_BOOST_MODE]: {
		base: 'SUPERANTE',
		title: 'SUPER BOOST',
		description: 'Guaranteed chest on every spin',
		dialog:
			'Every spin lands at least one chest, and a bonus comes far more often than with BOOST. Stays on until you turn it off.',
		rules: `At least one chest lands on every spin. ${ALL_BONUSES} come far more often than with BOOST.`,
		color: '#ff5f7e',
		art: ['symbolS', 'symbolSS'],
	},
	[FEATURE_SPIN_MODE]: {
		base: 'SUPERSPIN',
		title: 'FEATURE SPIN',
		description: 'Guaranteed 2x2 WILD on every spin',
		dialog:
			'Every spin 4 WILDs land in a square and merge into a 2x2 WILD. Stays on until you turn it off.',
		rules:
			'Every spin 4 WILDs land in a square and merge into a 2x2 WILD, their multipliers added together. No free spins.',
		color: '#ff7ad9',
		art: ['symbolWBig'],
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
		art: ['symbolSS', 'symbolS', 'symbolS'],
	},
	[MYSTERY_MODE]: {
		base: 'BONUS',
		title: 'MYSTERY BONUS',
		description: 'A random bonus, or none',
		// (just the chances, one a line, as Mushroom Maniacs' (the user, 2026-12-19: "here simply say whats the chances for each"))
		dialog: [
			`${BONUSES.mythical.title}: ${percent(MYSTERY_SHARES.mythical)}`,
			`${BONUSES.epic.title}: ${percent(MYSTERY_SHARES.epic)}`,
			`${BONUSES.super.title}: ${percent(MYSTERY_SHARES.super)}`,
			`${BONUSES.normal.title}: ${percent(MYSTERY_SHARES.normal)}`,
			`No bonus: ${percent(MYSTERY_SHARES.none)}`,
		].join('\n'),
		rules:
			`A spin with a chest on reels 1 and 2. It starts the ${BONUSES.mythical.title} ${percent(MYSTERY_SHARES.mythical)} of the ` +
			`time, the ${BONUSES.epic.title} ${percent(MYSTERY_SHARES.epic)}, the ${BONUSES.super.title} ` +
			`${percent(MYSTERY_SHARES.super)}, the ${BONUSES.normal.title} ${percent(MYSTERY_SHARES.normal)}, and no bonus ${percent(MYSTERY_SHARES.none)}.`,
		color: '#5fd39a',
		// (the 2 chests its spin lands, and whether there is a third)
		art: ['mystery', 'symbolS', 'symbolSS'],
	},
};

const byMode = <T>(pick: (info: ModeInfo) => T): Record<string, T> =>
	Object.fromEntries(Object.entries(MODES).map(([mode, info]) => [mode, pick(info)]));

// each card's own colour in the bonus menu (Modals' bonusColors): its cover, its edge and its bolts
export const BONUS_COLORS = byMode(({ color }) => color);
// each card's cover picture (Modals' bonusCovers: its well in the bonus menu and its confirm's picture): its own part of the user's
// backgrounds turned to its colour, the sea floor for the spins, the sunken ship for the bonuses (the user, 2026-12-25: "make the
// crad backgrounds"; art-source/bonus-covers.py, from the colours above: run it again when they change)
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
