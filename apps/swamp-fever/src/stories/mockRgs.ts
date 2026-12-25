// Stands in for Stake Engine's RGS in Storybook, so the game can be played like the real thing (the PLAY
// stories, as the user's other games'): it keeps a balance, takes each bet at its mode's cost and answers
// with a round from the story books, SWAMP FEVER's own math's (data/<mode>_books*, written by
// math-sdk/games/swamp_fever/export_story_books.py). <mode>_books carry `weight`, their share of the real
// odds, so pickByWeight plays losses, wins, free spins and big wins as often as the real game does.
// Requests to the RGS endpoints are answered here; everything else goes through to the network.
import { API_AMOUNT_MULTIPLIER } from 'constants-shared/bet';
import { currencyMeta } from 'utils-shared/amount';

import config from '../game/config';
import baseBooks from './data/base_books';
import boostBooks from './data/boost_books';
import superBoostBooks from './data/super_boost_books';
import featureSpinBooks from './data/feature_spin_books';
import bonusBooks from './data/bonus_books';
import superBonusBooks from './data/super_bonus_books';
import mysteryBonusBooks from './data/mystery_bonus_books';
import baseBigBooks from './data/base_books_big';
import boostBigBooks from './data/boost_books_big';
import superBoostBigBooks from './data/super_boost_books_big';
import featureSpinBigBooks from './data/feature_spin_books_big';
import bonusBigBooks from './data/bonus_books_big';
import superBonusBigBooks from './data/super_bonus_books_big';
import mysteryBonusBigBooks from './data/mystery_bonus_books_big';
import baseMaxBooks from './data/base_books_max';
import boostMaxBooks from './data/boost_books_max';
import superBoostMaxBooks from './data/super_boost_books_max';
import featureSpinMaxBooks from './data/feature_spin_books_max';
import bonusMaxBooks from './data/bonus_books_max';
import superBonusMaxBooks from './data/super_bonus_books_max';
import mysteryBonusMaxBooks from './data/mystery_bonus_books_max';
import { pickByWeight } from './pickByWeight';

type BetModeName = keyof typeof config.betModes;
type Book = { weight?: number; id?: number; payoutMultiplier: number; events: unknown[] };

// which rounds it answers with, in every mode (each plays its own mode's books):
// - real odds: any round, as often as the real game gives it
// - big wins: only rounds that end on a big win screen (data/<mode>_books_big: 3 each of BIG WIN 15x+,
//   SUPER WIN 30x+, MEGA WIN 50x+, EPIC WIN 100x+ and EPIC WIN 1000x+, taking turns from BIG up)
// - max wins: only max wins, 25,000x the bet (data/<mode>_books_max: up to 8, each kind of round in turn:
//   the BONUS, the SUPER BONUS, the HIDDEN BONUS, a spin's with the frog WILD)
export type MockRounds = 'real odds' | 'big wins' | 'max wins';
// these play their rounds in order (each mode its own, from the first again after the last), so every one
// can be seen without repeats; real odds picks by weight
const IN_ORDER: MockRounds[] = ['big wins', 'max wins'];

const ROUNDS: Record<MockRounds, Record<BetModeName, Book[]>> = {
	'real odds': {
		base: baseBooks,
		boost: boostBooks,
		super_boost: superBoostBooks,
		feature_spin: featureSpinBooks,
		bonus: bonusBooks,
		super_bonus: superBonusBooks,
		mystery_bonus: mysteryBonusBooks,
	},
	'big wins': {
		base: baseBigBooks,
		boost: boostBigBooks,
		super_boost: superBoostBigBooks,
		feature_spin: featureSpinBigBooks,
		bonus: bonusBigBooks,
		super_bonus: superBonusBigBooks,
		mystery_bonus: mysteryBonusBigBooks,
	},
	'max wins': {
		base: baseMaxBooks,
		boost: boostMaxBooks,
		super_boost: superBoostMaxBooks,
		feature_spin: featureSpinMaxBooks,
		bonus: bonusMaxBooks,
		super_bonus: superBonusMaxBooks,
		mystery_bonus: mysteryBonusMaxBooks,
	},
} as Record<MockRounds, Record<BetModeName, Book[]>>;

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
const currency = () =>
	new URL(window.location.href).searchParams.get('currency')?.toUpperCase() || 'USD';
// one without decimals (JPY, KRW, IDR...) gets its bet levels and balance 100x, as a real RGS would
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
			return {
				error: 'ERR_VAL',
				message: `No ${rgs.rounds} rounds for bet mode ${mode} in the story data`,
			};
		}
		const cost = Math.round(amount * config.betModes[name].cost);
		if (cost > rgs.balance) return { error: 'ERR_IPB', message: 'Insufficient balance' };
		rgs.balance -= cost;

		let book: Book;
		if (IN_ORDER.includes(rgs.rounds)) {
			const index = (rgs.next[name] ?? 0) % books.length;
			rgs.next[name] = index + 1;
			book = books[index];
		} else {
			book = books[pickByWeight(books.map((book) => ({ weight: book.weight ?? 1 })))];
		}
		// which one it is (the browser console), to tell rounds apart when reporting one
		console.info(`mock rgs: ${rgs.rounds} ${name}: book ${book.id}, ${book.payoutMultiplier}x`);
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
