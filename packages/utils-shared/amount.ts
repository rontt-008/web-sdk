import { stateI18n } from 'state-shared';

import { BOOK_AMOUNT_MULTIPLIER } from 'constants-shared/bet';
import { stateBet } from 'state-shared';

type CurrencyMeta = {
	// what is shown with the amount, e.g. "$", "CA$", "kr" or "SC"
	symbol: string;
	// the currency's own decimals: 2 for USD, 0 for JPY, 6 for BTC
	decimals: number;
	// "10.00 kr" instead of "kr10.00"
	symbolAfter?: boolean;
};

// every currency exactly as Stake Engine shows it:
// https://studio.engine.io/docs/rgs#supported-currencies
// The browser's own currency formatting (Intl style: 'currency') isn't used: its symbols differ
// from these ("DKK 10.00", "₱10.00" vs "PHP"), change with the language, and it throws for codes
// that aren't exactly 3 letters (USDT, DOGE, TRUMP).
export const CURRENCY_META: Record<string, CurrencyMeta> = {
	USD: { symbol: '$', decimals: 2 },
	CAD: { symbol: 'CA$', decimals: 2 },
	JPY: { symbol: '¥', decimals: 0 },
	EUR: { symbol: '€', decimals: 2 },
	RUB: { symbol: '₽', decimals: 2 },
	CNY: { symbol: 'CN¥', decimals: 2 },
	PHP: { symbol: '₱', decimals: 2 },
	INR: { symbol: '₹', decimals: 2 },
	IDR: { symbol: 'Rp', decimals: 0 },
	KRW: { symbol: '₩', decimals: 0 },
	BRL: { symbol: 'R$', decimals: 2 },
	MXN: { symbol: 'MX$', decimals: 2 },
	DKK: { symbol: 'kr', decimals: 2, symbolAfter: true },
	PLN: { symbol: 'zł', decimals: 2, symbolAfter: true },
	VND: { symbol: '₫', decimals: 0, symbolAfter: true },
	TRY: { symbol: '₺', decimals: 2 },
	CLP: { symbol: 'CLP', decimals: 0, symbolAfter: true },
	ARS: { symbol: 'ARS', decimals: 2, symbolAfter: true },
	PEN: { symbol: 'S/', decimals: 2 },
	NGN: { symbol: '₦', decimals: 2 },
	SAR: { symbol: 'SAR', decimals: 2, symbolAfter: true },
	ILS: { symbol: '₪', decimals: 2 },
	AED: { symbol: 'AED', decimals: 2, symbolAfter: true },
	TWD: { symbol: 'NT$', decimals: 2 },
	NOK: { symbol: 'kr', decimals: 2, symbolAfter: true },
	KWD: { symbol: 'KD', decimals: 3 },
	JOD: { symbol: 'JD', decimals: 3 },
	CRC: { symbol: '₡', decimals: 2 },
	TND: { symbol: 'TND', decimals: 3, symbolAfter: true },
	SGD: { symbol: 'SG$', decimals: 2 },
	MYR: { symbol: 'RM', decimals: 2 },
	OMR: { symbol: 'OMR', decimals: 3, symbolAfter: true },
	QAR: { symbol: 'QAR', decimals: 2, symbolAfter: true },
	BHD: { symbol: 'BD', decimals: 3 },
	PKR: { symbol: '₨', decimals: 2 },
	EGP: { symbol: 'EGP', decimals: 2, symbolAfter: true },
	NZD: { symbol: 'NZ$', decimals: 2 },
	BOB: { symbol: 'Bs', decimals: 2 },
	GHS: { symbol: 'GH₵', decimals: 2 },
	KES: { symbol: 'KSh', decimals: 2 },
	MAD: { symbol: 'MAD', decimals: 2, symbolAfter: true },
	BAM: { symbol: 'KM', decimals: 2 },
	ISK: { symbol: 'kr', decimals: 0, symbolAfter: true },
	TZS: { symbol: 'TSh', decimals: 2 },
	UGX: { symbol: 'USh', decimals: 0 },
	XOF: { symbol: 'CFA', decimals: 0, symbolAfter: true },
	AUD: { symbol: 'A$', decimals: 2 },
	BWP: { symbol: 'P', decimals: 2 },
	GEL: { symbol: '₾', decimals: 2 },
	HNL: { symbol: 'L', decimals: 2 },
	JMD: { symbol: 'J$', decimals: 2 },
	KGS: { symbol: 'KGS', decimals: 2, symbolAfter: true },
	MZN: { symbol: 'MZN', decimals: 2, symbolAfter: true },
	PGK: { symbol: 'K', decimals: 2 },
	TMT: { symbol: 'TMT', decimals: 2, symbolAfter: true },
	TTD: { symbol: 'TT$', decimals: 2 },
	UAH: { symbol: '₴', decimals: 2 },
	XCD: { symbol: 'EC$', decimals: 2 },
	// crypto
	APE: { symbol: 'APE', decimals: 4, symbolAfter: true },
	BCH: { symbol: 'BCH', decimals: 6, symbolAfter: true },
	BNB: { symbol: 'BNB', decimals: 6, symbolAfter: true },
	BTC: { symbol: 'BTC', decimals: 6, symbolAfter: true },
	BUSD: { symbol: 'BUSD', decimals: 2, symbolAfter: true },
	CRO: { symbol: 'CRO', decimals: 4, symbolAfter: true },
	DAI: { symbol: 'DAI', decimals: 2, symbolAfter: true },
	DOGE: { symbol: 'DOGE', decimals: 4, symbolAfter: true },
	EOS: { symbol: 'EOS', decimals: 4, symbolAfter: true },
	ETH: { symbol: 'ETH', decimals: 6, symbolAfter: true },
	LINK: { symbol: 'LINK', decimals: 4, symbolAfter: true },
	LTC: { symbol: 'LTC', decimals: 6, symbolAfter: true },
	POL: { symbol: 'POL', decimals: 4, symbolAfter: true },
	SAND: { symbol: 'SAND', decimals: 4, symbolAfter: true },
	SHIB: { symbol: 'SHIB', decimals: 0, symbolAfter: true },
	SOL: { symbol: 'SOL', decimals: 6, symbolAfter: true },
	TRUMP: { symbol: 'TRUMP', decimals: 4, symbolAfter: true },
	TRX: { symbol: 'TRX', decimals: 4, symbolAfter: true },
	UNI: { symbol: 'UNI', decimals: 4, symbolAfter: true },
	USDC: { symbol: 'USDC', decimals: 2, symbolAfter: true },
	USDT: { symbol: 'USDT', decimals: 2, symbolAfter: true },
	XRP: { symbol: 'XRP', decimals: 4, symbolAfter: true },
	// social casino: "10.00 SC", never a currency symbol
	XGC: { symbol: 'GC', decimals: 2, symbolAfter: true },
	XSC: { symbol: 'SC', decimals: 2, symbolAfter: true },
	XEC: { symbol: 'SC', decimals: 2, symbolAfter: true },
	XRC: { symbol: 'SC', decimals: 2, symbolAfter: true },
	WRW: { symbol: 'SC', decimals: 2, symbolAfter: true },
};

// a code the table doesn't have (the RGS may send one): the code after the amount, with 2 decimals
export const currencyMeta = (currency: string): CurrencyMeta => {
	const code = currency.toUpperCase();
	return CURRENCY_META[code] ?? { symbol: code, decimals: 2, symbolAfter: true };
};

// most decimals shown, for amounts finer than the currency's own decimals (e.g. sub-cent payouts);
// a currency with more of its own (BTC: 6) keeps those
const MAX_FRACTION_DIGITS = 4;
// a balance or a bet always has exactly these, whatever the currency (Stake Engine's requirement)
const FIXED_FRACTION_DIGITS = 2;

// as many decimals as the amount needs, e.g. $0.005 instead of $0.01
const fractionDigits = (value: number, minimumDigits: number) => {
	for (let digits = minimumDigits; digits <= MAX_FRACTION_DIGITS; digits++) {
		if (Math.abs(value - Number(value.toFixed(digits))) < 1e-9) return digits;
	}
	// finer than that isn't a payout: keep the currency's decimals
	return minimumDigits;
};

// the number (in the player's language, e.g. 1,234.50) with the currency's symbol on its side:
// "$10.00", "-$10.00", "10.00 kr", "10.00 SC"
const withSymbol = (value: number, format: (absolute: number) => string, rounded: number) => {
	const meta = currencyMeta(stateBet.currency);
	const number = format(Math.abs(value));
	// no "-$0.00" for an amount that rounds to zero
	const sign = value < 0 && rounded !== 0 ? '-' : '';
	return meta.symbolAfter ? `${sign}${number} ${meta.symbol}` : `${sign}${meta.symbol}${number}`;
};

// bookEventAmount: is the amount or win numbers in the events of books, e.g. the amount in setTotalWin bookEvent
// {
// 	"index": 3,
// 	"type": "setTotalWin",
// 	"amount": 100
// },
// if betting on $1,   100 bookEventAmount equals to $1.    betAmountMultiplier is (100 / BOOK_AMOUNT_MULTIPLIER =) 1
// if betting on $1,    50 bookEventAmount equals to $0.5.  betAmountMultiplier is ( 50 / BOOK_AMOUNT_MULTIPLIER =) 0.5
// if betting on $0.5, 100 bookEventAmount equals to $0.5.  betAmountMultiplier is (100 / BOOK_AMOUNT_MULTIPLIER =) 1
// if betting on $0.5,  50 bookEventAmount equals to $0.25. betAmountMultiplier is ( 50 / BOOK_AMOUNT_MULTIPLIER =) 0.5

export const bookEventAmountToBetAmountMultiplier = (bookEventAmount: number) =>
	bookEventAmount / BOOK_AMOUNT_MULTIPLIER;

export const bookEventAmountToNormalisedAmount = (bookEventAmount: number) => {
	const betAmountMultiplier = bookEventAmountToBetAmountMultiplier(bookEventAmount);
	return stateBet.wageredBetAmount * betAmountMultiplier;
};

export const numberToFloat = (value: number) => Number.parseFloat(`${value}`);

type CurrencyStringOptions = {
	// an in-between value of a count up: only the currency's own decimals, e.g. ¥70 instead of ¥69.6
	counting?: boolean;
	// a balance or a bet (or a cost made from it): exactly two decimals in every currency, e.g. $999.99,
	// ¥1,000.00, KD0.40 or 1.00 BTC, as Stake Engine wants (only wins show the currency's own decimals
	// and the extra ones a sub-cent payout needs)
	fixed?: boolean;
};

export const numberToCurrencyString = (value: number, options: CurrencyStringOptions = {}) => {
	const ownDigits = currencyMeta(stateBet.currency).decimals;
	const digits = options.fixed
		? FIXED_FRACTION_DIGITS
		: options.counting
			? ownDigits
			: fractionDigits(numberToFloat(value), ownDigits);
	return withSymbol(
		value,
		(absolute) =>
			stateI18n.i18n.number(absolute, {
				minimumFractionDigits: digits,
				maximumFractionDigits: digits,
			}),
		Number(value.toFixed(digits)),
	);
};

export const bookEventAmountToCurrencyString = (
	bookEventAmount: number,
	options: CurrencyStringOptions = {},
) => {
	const normalisedAmount = bookEventAmountToNormalisedAmount(bookEventAmount);
	return numberToCurrencyString(normalisedAmount, options);
};
