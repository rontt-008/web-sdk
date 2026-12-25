// Stands in for Stake Engine's RGS in Storybook, so the game can be played (the PLAY stories), as Crystal
// Hollows' mockRgs does: it keeps a balance, takes each bet at its mode's cost and answers with a round
// from the story books, LSD Bunny's own math's (data/<mode>_books for each bet mode, written by
// math-sdk/games/lsd_bunny/export_story_books.py: a few hundred rounds drawn by their lookup table weights,
// each carrying its share as `weight`, so pickByWeight gives losses, wins, free spins and max wins as often
// as the real game does; data/scatter_books: base spins that start the free spins with 4, 5 or 6 FS, too rare to
// wait for; data/carrot_books: base spins a carrot comes in). Requests to the RGS endpoints are answered here;
// everything else goes through to the network.
import { API_AMOUNT_MULTIPLIER } from 'constants-shared/bet';

import config from '../game/config';
import baseBooks from './data/base_books';
import boostBooks from './data/boost_books';
import superBoostBooks from './data/super_boost_books';
import featureBooks from './data/feature_books';
import bonusBooks from './data/bonus_books';
import bonus4Books from './data/bonus4_books';
import mysteryBooks from './data/mystery_books';
import baseTopBooks from './data/base_books_top';
import boostTopBooks from './data/boost_books_top';
import superBoostTopBooks from './data/super_boost_books_top';
import featureTopBooks from './data/feature_books_top';
import bonusTopBooks from './data/bonus_books_top';
import bonus4TopBooks from './data/bonus4_books_top';
import mysteryTopBooks from './data/mystery_books_top';
import scatterBooks from './data/scatter_books';
import carrotBooks from './data/carrot_books';
import { pickByWeight } from './pickByWeight';

type BetModeName = keyof typeof config.betModes;
type Book = {
	weight?: number;
	payoutMultiplier: number;
	events: { type: string; positions?: unknown[] }[];
};

const triggersFreeSpins = (book: Book) =>
	book.events.some((event) => event.type === 'freeSpinTrigger');
// free spins started by this many FS
const startedBy = (scatters: number) => (book: Book) =>
	book.events.some(
		({ type, positions }) => type === 'freeSpinTrigger' && positions?.length === scatters,
	);
// a win that tumbles (not only a tumble filling the places of collected multipliers)
const tumbles = (book: Book) =>
	book.events.some((event) => event.type === 'winInfo') &&
	book.events.some((event) => event.type === 'tumbleBoard');
const multiplies = (book: Book) => book.events.some((event) => event.type === 'applyMultiplier');
const hasCarrot = (book: Book) => book.events.some((event) => event.type === 'bunnyBite');

const BOOKS: Record<BetModeName, Book[]> = {
	base: baseBooks as Book[],
	boost: boostBooks as Book[],
	super_boost: superBoostBooks as Book[],
	feature: featureBooks as Book[],
	bonus: bonusBooks as Book[],
	bonus4: bonus4Books as Book[],
	mystery: mysteryBooks as Book[],
};
const TOP_BOOKS: Record<BetModeName, Book[]> = {
	base: baseTopBooks as Book[],
	boost: boostTopBooks as Book[],
	super_boost: superBoostTopBooks as Book[],
	feature: featureTopBooks as Book[],
	bonus: bonusTopBooks as Book[],
	bonus4: bonus4TopBooks as Book[],
	mystery: mysteryTopBooks as Book[],
};

// The rounds that start the free spins with this many FS. A spin with 4 or more is too rare to be among its
// mode's: those come from scatterBooks. A buy plays its own rounds: the mystery's with as many FS, the others any; so
// does the feature spin, for its wild reels.
const withScatters = (scatters: number) => (mode: BetModeName) => {
	const own = BOOKS[mode].filter(startedBy(scatters));
	if (config.betModes[mode].buyBonus || mode === 'feature') return own.length ? own : BOOKS[mode];
	return scatters > 3 ? (scatterBooks as Book[]).filter(startedBy(scatters)) : own;
};

// Rounds with a carrot, its reel eaten and all wilds: the base game's come from carrotBooks (not in the free spins),
// the other modes' are their own, any if none has one.
const withCarrots = (mode: BetModeName) => {
	if (mode === 'base') return carrotBooks as Book[];
	const own = BOOKS[mode].filter(hasCarrot);
	return own.length ? own : BOOKS[mode];
};

// which of the bet mode's rounds it answers with: any of them at the real odds; only top wins (500x the
// bet and up, data/<mode>_books_top, all as likely, spread up to the max win); only those that start the
// free spins; only those that tumble; only those whose win multipliers multiply; only those a carrot comes in
// (withCarrots); or only those that start the free spins with 3, 4, 5 or 6 FS (withScatters)
export type MockRounds =
	| 'real odds'
	| 'top wins'
	| 'free spins'
	| 'tumbles'
	| 'multipliers'
	| 'carrots'
	| '3 scatters'
	| '4 scatters'
	| '5 scatters'
	| '6 scatters';

const ROUNDS: Record<MockRounds, (mode: BetModeName) => Book[]> = {
	'real odds': (mode) => BOOKS[mode],
	'top wins': (mode) => TOP_BOOKS[mode],
	'free spins': (mode) => BOOKS[mode].filter(triggersFreeSpins),
	tumbles: (mode) => BOOKS[mode].filter(tumbles),
	multipliers: (mode) => BOOKS[mode].filter(multiplies),
	carrots: withCarrots,
	'3 scatters': withScatters(3),
	'4 scatters': withScatters(4),
	'5 scatters': withScatters(5),
	'6 scatters': withScatters(6),
};

// bet sizes offered, in dollars (the bet menu shows a handful of them)
const BET_LEVELS = [
	0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.2, 1.4, 1.6, 1.8, 2, 2.5, 3, 3.5, 4, 4.5, 5, 6,
	7, 8, 9, 10, 12, 14, 16, 18, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100,
];

type Rgs = { balance: number; roundID: number; unpaid: number; rounds: MockRounds };

// amounts are kept in the API's integer units (1000000 is 1 dollar)
const createRgs = (balance: number, rounds: MockRounds): Rgs => ({
	balance: Math.round(balance * API_AMOUNT_MULTIPLIER),
	roundID: 0,
	unpaid: 0,
	rounds,
});

const balanceObject = (rgs: Rgs) => ({ amount: rgs.balance, currency: 'USD' });

// what a round's win is waiting for: the game ends the round to get paid
const payOut = (rgs: Rgs) => {
	rgs.balance += rgs.unpaid;
	rgs.unpaid = 0;
};

const HANDLERS: Record<string, (rgs: Rgs, body: Record<string, any>) => object> = {
	'/wallet/authenticate': (rgs) => ({
		balance: balanceObject(rgs),
		config: {
			gameID: config.gameID,
			minBet: BET_LEVELS[0] * API_AMOUNT_MULTIPLIER,
			maxBet: BET_LEVELS[BET_LEVELS.length - 1] * API_AMOUNT_MULTIPLIER,
			stepBet: 0.1 * API_AMOUNT_MULTIPLIER,
			defaultBetLevel: API_AMOUNT_MULTIPLIER,
			betLevels: BET_LEVELS.map((level) => Math.round(level * API_AMOUNT_MULTIPLIER)),
			betModes: {},
			jurisdiction: {
				socialCasino: false,
				disabledFullscreen: false,
				disabledTurbo: false,
				disabledSuperTurbo: false,
				disabledAutoplay: false,
				disabledSlamstop: false,
				disabledSpacebar: false,
				disabledBuyFeature: false,
				displayNetPosition: false,
				displayRTP: false,
				displaySessionTimer: false,
				minimumRoundDuration: 0,
			},
		},
		round: null,
	}),
	'/wallet/balance': (rgs) => ({ balance: balanceObject(rgs) }),
	'/wallet/play': (rgs, { mode, amount }) => {
		// a win whose round was never ended is paid first, as the RGS would
		payOut(rgs);

		const name = String(mode).toLowerCase() as BetModeName;
		if (!(name in config.betModes)) {
			return { error: 'ERR_VAL', message: `Unknown bet mode: ${mode}` };
		}
		const books = ROUNDS[rgs.rounds](name);
		if (!books.length) {
			return { error: 'ERR_VAL', message: `No rounds for bet mode ${mode} in the story data` };
		}
		const cost = Math.round(amount * config.betModes[name].cost);
		if (cost > rgs.balance) return { error: 'ERR_IPB', message: 'Insufficient balance' };
		rgs.balance -= cost;

		const book = books[pickByWeight(books.map((book) => ({ weight: book.weight ?? 1 })))];
		rgs.unpaid = Math.round(book.payoutMultiplier * amount);
		rgs.roundID += 1;

		return {
			balance: balanceObject(rgs),
			round: {
				roundID: rgs.roundID,
				amount,
				payout: rgs.unpaid,
				payoutMultiplier: book.payoutMultiplier,
				active: rgs.unpaid > 0,
				mode,
				event: null,
				state: book.events,
			},
		};
	},
	'/wallet/end-round': (rgs) => {
		payOut(rgs);
		return { balance: balanceObject(rgs) };
	},
	'/bet/event': (_rgs, { event }) => ({ event }),
};

let activeRgs: Rgs | null = null;
let installed = false;

// window.fetch is wrapped once; it answers RGS requests while a mock RGS is active
const installFetch = () => {
	if (installed) return;
	installed = true;

	const networkFetch = window.fetch.bind(window);
	window.fetch = async (input, init) => {
		const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url;
		// the game asks https://<rgs_url>/<endpoint>, and Storybook has no rgs_url
		const path = Object.keys(HANDLERS).find((endpoint) => url.endsWith(endpoint));
		if (!activeRgs || !path) return networkFetch(input, init);

		const body = init?.body ? JSON.parse(String(init.body)) : {};
		return new Response(JSON.stringify(HANDLERS[path](activeRgs, body)), {
			status: 200,
			headers: { 'Content-Type': 'application/json' },
		});
	};
};

// Starts a mock RGS with this balance (in dollars), answering with these rounds (see MockRounds).
// Returns a function that stops it.
export const startMockRgs = ({
	balance,
	rounds = 'real odds',
}: {
	balance: number;
	rounds?: MockRounds;
}) => {
	installFetch();
	const rgs = createRgs(balance, rounds);
	activeRgs = rgs;

	return () => {
		if (activeRgs === rgs) activeRgs = null;
	};
};
