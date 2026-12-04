// Stands in for Stake Engine's RGS in Storybook, so the game can be played like the real thing (the PLAY
// stories, as RuneFall's and Cat Hunt's): it keeps a balance, takes each bet at its mode's cost and answers
// with a round from the story books: Crystal Hollows' own math's (data/<mode>_books, written by
// math-sdk/games/crystal_hollows/export_story_books.py: a few hundred rounds drawn by their lookup table
// weights, each carrying its share as `weight`, so pickByWeight gives losses, wins, free spins and max wins
// as often as the real game does). Requests to the RGS endpoints are answered here; everything else goes
// through to the network.
import { API_AMOUNT_MULTIPLIER } from 'constants-shared/bet';
import { currencyMeta } from 'utils-shared/amount';

import config from '../game/config';
import baseBooks from './data/base_books';
import boosterBooks from './data/booster_books';
import bonusBooks from './data/bonus_books';
import superBooks from './data/super_bonus_books';
import mysteryBooks from './data/mystery_bonus_books';
import baseTopBooks from './data/base_books_top';
import boosterTopBooks from './data/booster_books_top';
import bonusTopBooks from './data/bonus_books_top';
import superTopBooks from './data/super_bonus_books_top';
import mysteryTopBooks from './data/mystery_bonus_books_top';
import baseMaxBooks from './data/base_books_max';
import boosterMaxBooks from './data/booster_books_max';
import bonusMaxBooks from './data/bonus_books_max';
import superMaxBooks from './data/super_bonus_books_max';
import mysteryMaxBooks from './data/mystery_bonus_books_max';
import { pickByWeight } from './pickByWeight';

type BetModeName = keyof typeof config.betModes;
type Book = {
	weight?: number;
	id?: number;
	payoutMultiplier: number;
	events: { type: string; board?: { name: string }[][] }[];
};

// the base spin's board (its first reveal; some rounds go on into free spins), without the padding rows
const firstBoard = (book: Book) =>
	(book.events.find((event) => event.type === 'reveal')?.board ?? []).map((reel) =>
		reel.slice(1, -1),
	);
const triggersFreeSpins = (book: Book) =>
	book.events.some((event) => event.type === 'freeSpinTrigger');
const landsRings = (book: Book) =>
	firstBoard(book).some((reel) => reel.some((symbol) => symbol.name === 'W'));

const books = {
	base: baseBooks as Book[],
	booster: boosterBooks as Book[],
	bonus: bonusBooks as Book[],
	super_bonus: superBooks as Book[],
	mystery_bonus: mysteryBooks as Book[],
};

// which rounds it answers with: any of the books at the real odds; only top wins (1000x the bet and up,
// data/<mode>_books_top: 48 spread up to the max win, biggest first); only max wins (25,000x the bet,
// data/<mode>_books_max: 12, each kind of bonus in turn, the HIDDEN BONUS's too); only rounds whose spin
// triggers the free spins; only rounds whose spin lands bat rings (each a tall wild). The buys always play
// their own mode's books (since 2026-11-23 the math has every mode: before, the booster, super and mystery
// bonus were made up from the base game's and bonus's).
export type MockRounds = 'real odds' | 'top wins' | 'max wins' | 'free spins' | 'tall wild';
// these play their rounds in order (each mode its own, from the first again after the last), so every one
// can be seen without repeats; the others pick by weight
const IN_ORDER: MockRounds[] = ['top wins', 'max wins'];

const spins = (filter: (book: Book) => boolean) => ({
	...books,
	base: books.base.filter(filter),
	booster: books.booster.filter(filter),
});

const ROUNDS: Record<MockRounds, Partial<Record<BetModeName, Book[]>>> = {
	'real odds': books,
	'top wins': {
		base: baseTopBooks as Book[],
		booster: boosterTopBooks as Book[],
		bonus: bonusTopBooks as Book[],
		super_bonus: superTopBooks as Book[],
		mystery_bonus: mysteryTopBooks as Book[],
	},
	'max wins': {
		base: baseMaxBooks as Book[],
		booster: boosterMaxBooks as Book[],
		bonus: bonusMaxBooks as Book[],
		super_bonus: superMaxBooks as Book[],
		mystery_bonus: mysteryMaxBooks as Book[],
	},
	'free spins': spins(triggersFreeSpins),
	'tall wild': spins(landsRings),
};

// bet sizes offered, in dollars (the bet menu shows a handful of them)
const BET_LEVELS = [
	0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.2, 1.4, 1.6, 1.8, 2, 2.5, 3, 3.5, 4, 4.5, 5, 6,
	7, 8, 9, 10, 12, 14, 16, 18, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100,
];

// next: for the rounds played in order, each mode's next one
type Rgs = {
	balance: number;
	roundID: number;
	unpaid: number;
	rounds: MockRounds;
	next: Partial<Record<BetModeName, number>>;
};

// amounts are kept in the API's integer units (1000000 is 1 dollar)
const createRgs = (balance: number, rounds: MockRounds): Rgs => ({
	balance: toApi(balance),
	roundID: 0,
	unpaid: 0,
	rounds,
	next: {},
});

// the balance's currency: USD, or the story url's &currency=, e.g. &currency=XSC or &currency=BTC, to
// see the game in any of Stake Engine's currencies
const currency = () => new URL(window.location.href).searchParams.get('currency')?.toUpperCase() || 'USD';
// one without decimals (JPY, KRW, IDR...) gets its bet levels and balance 100x, as a real RGS would
// (¥10 to ¥10,000)
const levelScale = () => (currencyMeta(currency()).decimals === 0 ? 100 : 1);
const toApi = (amount: number) => Math.round(amount * levelScale() * API_AMOUNT_MULTIPLIER);
const balanceObject = (rgs: Rgs) => ({ amount: rgs.balance, currency: currency() });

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
			minBet: toApi(BET_LEVELS[0]),
			maxBet: toApi(BET_LEVELS[BET_LEVELS.length - 1]),
			stepBet: toApi(0.1),
			defaultBetLevel: toApi(1),
			betLevels: BET_LEVELS.map(toApi),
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
		const books = ROUNDS[rgs.rounds][name];
		if (!books?.length) {
			return { error: 'ERR_VAL', message: `No rounds for bet mode ${mode} in the story data` };
		}
		const cost = Math.round(amount * config.betModes[name].cost);
		if (cost > rgs.balance) return { error: 'ERR_IPB', message: 'Insufficient balance' };
		rgs.balance -= cost;

		let book: Book;
		if (IN_ORDER.includes(rgs.rounds)) {
			const index = (rgs.next[name] ?? 0) % books.length;
			rgs.next[name] = index + 1;
			book = books[index];
			// which one it is (the browser console), to tell rounds apart when reporting one
			console.info(
				`mock rgs: ${rgs.rounds} ${name} ${index + 1}/${books.length}: book ${book.id}, ${book.payoutMultiplier}x`,
			);
		} else {
			book = books[pickByWeight(books.map((book) => ({ weight: book.weight ?? 1 })))];
		}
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
	'/bet/event': (_, { event }) => ({ event }),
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
