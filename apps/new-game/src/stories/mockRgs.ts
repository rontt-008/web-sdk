// Stands in for Stake Engine's RGS in Storybook, so the game can be played like the real thing (the PLAY
// story, as Snow Blind's and Crystal Hollows'): it keeps a balance, takes each bet at its mode's cost and
// answers with a round from the story books. The game's math is a PLACEHOLDER (math-sdk games/new_game:
// 243 ways, tumbles, the doubling multiplier; export_story_books.py wrote data/base_books, 525 rounds,
// and data/bonus_books, 165), picked at random: a random draw of its rounds, so about as its math plays
// (1 base round in 10 starts free spins, as its criteria force), plus some big wins. Spins and the modes switched on (the boosts, samurai
// spin) play base rounds; the bought bonuses play bonus rounds. Requests to the RGS endpoints are answered
// here; everything else goes through to the network.
import { API_AMOUNT_MULTIPLIER } from 'constants-shared/bet';
import { stateMeta } from 'state-shared';
import { currencyMeta } from 'utils-shared/amount';

import config from '../game/config';
import baseBooks from './data/base_books';
import bonusBooks from './data/bonus_books';

type Book = { id?: number; payoutMultiplier: number; events: unknown[] };

// bet sizes offered, in dollars (the bet menu and the buy menu's slider step through them)
const BET_LEVELS = [
	0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.2, 1.4, 1.6, 1.8, 2, 2.5, 3, 3.5, 4, 4.5, 5, 6,
	7, 8, 9, 10, 12, 14, 16, 18, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100,
];

// amounts are kept in the API's integer units (1000000 is 1 dollar)
type Rgs = { balance: number; roundID: number; unpaid: number };

// the balance's currency: USD, or the story url's &currency=, e.g. &currency=XSC or &currency=BTC, to
// see the game in any of Stake Engine's currencies
const currency = () => new URL(window.location.href).searchParams.get('currency')?.toUpperCase() || 'USD';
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

		// the mode as the buy menu has it (betModes.ts: the SDK's sample modes), for its cost and kind
		const betMode = stateMeta.betModeMeta[String(mode).toUpperCase()];
		if (!betMode) return { error: 'ERR_VAL', message: `Unknown bet mode: ${mode}` };
		const cost = Math.round(amount * betMode.costMultiplier);
		if (cost > rgs.balance) return { error: 'ERR_IPB', message: 'Insufficient balance' };
		rgs.balance -= cost;

		const books: Book[] = betMode.type === 'buy' ? bonusBooks : baseBooks;
		const book = books[Math.floor(Math.random() * books.length)];
		// which one it is (the browser console), to tell rounds apart when reporting one
		console.info(`mock rgs: ${betMode.mode}: book ${book.id}, ${book.payoutMultiplier}x`);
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

// Starts a mock RGS with this balance (in dollars). Returns a function that stops it.
export const startMockRgs = ({ balance }: { balance: number }) => {
	installFetch();
	const rgs: Rgs = { balance: toApi(balance), roundID: 0, unpaid: 0 };
	activeRgs = rgs;

	return () => {
		if (activeRgs === rgs) activeRgs = null;
	};
};
