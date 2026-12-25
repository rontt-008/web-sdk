// @ts-nocheck (a plain Node script, not part of the game)
// The stories' test rounds (src/stories/data), only for trying the game out: it has no math of its own yet (the user, 2026-12-25:
// "no math yet"). How often things come and what they give is made up here; what counts is that every round follows the rules:
// - a WILD lands with 2x, stands in for any symbol but the chests, and multiplies the lines it is in (their multipliers added up)
// - each one that is in a win doubles, once a spin, after that spin's wins
// - 4 single ones that fill a square of 2 x 2 merge, and all in an area of 3 x 3 that is only WILDs, their multipliers added up
//   (the 3 x 3 first, also with a 2 x 2 in it)
// - in the free spins they all stay, and each goes to a new square with every spin
//
//     node scripts/test-rounds.mjs
//
// It gives the same rounds each time. The pays and lines are config.ts's; BONUSES and RETRIGGERS go with betModes.ts.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const APP = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(APP, 'src/stories/data');
const HEADER =
	'// Test rounds on the 5 x 4 board, only for trying the game out: it has no math of its own yet (scripts/test-rounds.mjs).\n';

const source = fs.readFileSync(path.join(APP, 'src/game/config.ts'), 'utf8');
const config = JSON.parse(
	source
		.slice(source.indexOf('export default') + 14)
		.trim()
		.replace(/;$/, '')
		.replace(/,(\s*[}\]])/g, '$1'),
);
const LINES = Object.values(config.paylines);
const PAYS = Object.fromEntries(
	Object.entries(config.symbols)
		.filter(([, { paytable }]) => paytable)
		.map(([name, { paytable }]) => [name, Object.assign({}, ...paytable)]),
);
const PADDING = config.paddingReels.basegame.map((reel) => reel.length);
const [REELS, ROWS] = [config.numReels, config.numRows[0]];
const MAX_WIN = 25000;

const BONUSES = {
	normal: { chests: ['S', 'S', 'S'], spins: 8, wilds: 1 },
	super: { chests: ['S', 'S', 'SS'], spins: 10, wilds: 2 },
	epic: { chests: ['S', 'SS', 'SS'], spins: 12, wilds: 3 },
	mythical: { chests: ['SS', 'SS', 'SS'], spins: 12, wilds: 4 },
};
const RETRIGGERS = { 3: 3, 4: 5, 5: 8 };
const WILD_MULTIPLIER = 2;

// ---------------------------------------------------------------------------------------------
// chance

let state = 20261225;
const random = () => {
	state = (state + 0x6d2b79f5) | 0;
	let t = Math.imul(state ^ (state >>> 15), 1 | state);
	t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
	return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const below = (n) => Math.floor(random() * n);
const pick = (list) => list[below(list.length)];
const by = (weights) => {
	let left = random() * Object.values(weights).reduce((sum, weight) => sum + weight, 0);
	return Object.keys(weights).find((key) => (left -= weights[key]) < 0) ?? Object.keys(weights)[0];
};
const shuffled = (list) =>
	list
		.map((item) => [random(), item])
		.sort(([a], [b]) => a - b)
		.map(([, item]) => item);
const range = (n) => Array.from({ length: n }, (_, index) => index);

// ---------------------------------------------------------------------------------------------
// the board (rows from 1, 0 and 5 are the padding rows, as in the books)

// about 42 of 100 are premiums; the rich ones are for the biggest rounds
const SYMBOLS = { H1: 7, H2: 9, H3: 12, H4: 14, L1: 14, L2: 14, L3: 15, L4: 15 };
const RICH = { H1: 45, H2: 25, H3: 15, H4: 5, L1: 3, L2: 3, L3: 2, L4: 2 };
const AGAIN = 0.25; // how often a symbol is the same as the one above it

const CELLS = range(REELS).flatMap((reel) => range(ROWS).map((row) => ({ reel, row: row + 1 })));
const inside = ({ reel, row, size }, cell) =>
	cell.reel >= reel && cell.reel < reel + size && cell.row >= row && cell.row < row + size;
const same = (a, b) => a.reel === b.reel && a.row === b.row;
const at = ({ reel, row }) => ({ reel, row });
const overlap = (a, b) =>
	a.reel < b.reel + b.size &&
	b.reel < a.reel + a.size &&
	a.row < b.row + b.size &&
	b.row < a.row + a.size;
// every place a square this big can be
const squares = (size) =>
	CELLS.filter(({ reel, row }) => reel + size <= REELS && row + size <= ROWS + 1);

// `chests` on the reels that have one: [name or undefined] x 5; `wilds`: the cells that have one for sure; `taken`: the
// WILDs that are there already; `chance`: another one's, a cell
const makeBoard = ({ chests = [], wilds = [], taken = [], chance = 0, rich = false }) => {
	const board = range(REELS).map(() => {
		const reel = [];
		range(ROWS + 2).forEach((row) => {
			const again = row > 0 && random() < AGAIN;
			reel.push({ name: again ? reel[row - 1].name : by(rich ? RICH : SYMBOLS) });
		});
		return reel;
	});
	const isFree = (cell) =>
		!taken.some((wild) => inside(wild, cell)) && !wilds.some((wild) => same(wild, cell));
	chests.forEach((name, reel) => {
		if (!name) return;
		const free = CELLS.filter((cell) => cell.reel === reel && isFree(cell));
		if (free.length) board[reel][pick(free).row] = { name, scatter: true };
	});
	const wild = { name: 'W', multiplier: WILD_MULTIPLIER };
	wilds.forEach(({ reel, row }) => (board[reel][row] = { ...wild }));
	CELLS.forEach((cell) => {
		if (isFree(cell) && !board[cell.reel][cell.row].scatter && random() < chance)
			board[cell.reel][cell.row] = { ...wild };
	});
	return board;
};

// (a reel is slow once 2 chests are down, till the third is in the base game)
const anticipationOf = (board, gameType) => {
	let [chests, slow] = [0, 0];
	return board.map((reel) => {
		const waits = gameType === 'basegame' ? chests === 2 : chests >= 2;
		if (waits) slow += 1;
		chests += reel.slice(1, -1).filter(({ scatter }) => scatter).length;
		return waits ? slow : 0;
	});
};
const revealOf = (board, gameType) => ({
	type: 'reveal',
	board,
	paddingPositions: PADDING.map(below),
	gameType,
	anticipation: anticipationOf(board, gameType),
});
const chestsOn = (board) => CELLS.filter(({ reel, row }) => board[reel][row].scatter);
const wildsOn = (board) =>
	CELLS.filter(({ reel, row }) => board[reel][row].name === 'W').map((cell) => ({
		...cell,
		size: 1,
		multiplier: board[cell.reel][cell.row].multiplier,
	}));

// ---------------------------------------------------------------------------------------------
// the WILDs

// the next ones that merge: an area of 3 x 3 with only whole WILDs in it, else 4 single ones in a square
const nextMerge = (wilds) => {
	for (const size of [3, 2])
		for (const place of squares(size)) {
			const square = { ...place, size };
			const parts = wilds.filter((wild) => overlap(wild, square));
			const whole = parts.every(
				(wild) =>
					wild.size < size &&
					inside(square, wild) &&
					wild.reel + wild.size <= place.reel + size &&
					wild.row + wild.size <= place.row + size,
			);
			const cells = parts.reduce((sum, wild) => sum + wild.size ** 2, 0);
			if (whole && cells === size ** 2) return { square, parts };
		}
};
// (changes the list)
const merge = (wilds) => {
	const events = [];
	for (let next = nextMerge(wilds); next; next = nextMerge(wilds)) {
		const { square, parts } = next;
		const multiplier = parts.reduce((sum, wild) => sum + wild.multiplier, 0);
		events.push({
			type: 'wildMerge',
			from: parts.map(at),
			position: at(square),
			size: square.size,
			multiplier,
		});
		parts.forEach((part) => wilds.splice(wilds.indexOf(part), 1));
		wilds.push({ ...square, multiplier });
	}
	return events;
};

// Where each goes to next: a square it wasn't on, clear of the others. `gather`: how often they come together, if there are enough
const newSquares = (wilds, gather) => {
	const singles = wilds.filter(({ size }) => size === 1);
	const doubles = wilds.filter(({ size }) => size === 2);
	for (let tries = 0; tries < 400; tries++) {
		const placed = new Map();
		const isNew = (wild, place) => !same(wild, place);
		const fits = (wild, place) =>
			isNew(wild, place) &&
			![...placed].some(([other, there]) =>
				overlap({ ...place, size: wild.size }, { ...there, size: other.size }),
			);
		const fill = (size, parts) => {
			const area = { ...pick(squares(size)), size };
			for (const wild of parts) {
				const places = squares(wild.size).filter(
					(place) =>
						inside(area, place) &&
						inside(area, { reel: place.reel + wild.size - 1, row: place.row + wild.size - 1 }) &&
						fits(wild, place),
				);
				if (!places.length) return false;
				placed.set(wild, pick(places));
			}
			return true;
		};
		if (random() < gather) {
			let done = true;
			if (doubles.length && singles.length >= 5)
				done = fill(3, [doubles[0], ...shuffled(singles).slice(0, 5)]);
			else if (singles.length >= 9) done = fill(3, shuffled(singles).slice(0, 9));
			else if (singles.length >= 4) done = fill(2, shuffled(singles).slice(0, 4));
			if (!done) continue;
		}
		const rest = wilds.filter((wild) => !placed.has(wild)).sort((a, b) => b.size - a.size);
		const all = rest.every((wild) => {
			const places = squares(wild.size).filter((place) => fits(wild, place));
			if (places.length) placed.set(wild, pick(places));
			return places.length;
		});
		if (all) return wilds.map((wild) => placed.get(wild));
	}
	throw new Error('no room for the WILDs');
};

// ---------------------------------------------------------------------------------------------
// what a spin wins (amounts in hundredths of the bet)

const winsOf = (board, wilds, popped) => {
	const wildAt = (cell) => wilds.find((wild) => inside(wild, cell));
	const wins = LINES.flatMap((line, lineIndex) => {
		const cells = line.map((row, reel) => ({ reel, row: row + 1 }));
		const names = cells.map((cell) =>
			wildAt(cell) ? 'W' : popped && same(popped, cell) ? 'S' : board[cell.reel][cell.row].name,
		);
		// the best one of all the symbols the line starts with, WILDs or not
		let best;
		Object.entries(PAYS).forEach(([symbol, pays]) => {
			const end = names.findIndex((name) => name !== symbol && name !== 'W');
			const kind = end < 0 ? REELS : end;
			if (pays[kind] > (best?.pay ?? 0)) best = { symbol, kind, pay: pays[kind] };
		});
		if (!best) return [];
		const positions = cells.slice(0, best.kind);
		const inLine = [...new Set(positions.map(wildAt).filter(Boolean))];
		const multiplier = inLine.reduce((sum, wild) => sum + wild.multiplier, 0) || 1;
		const winWithoutMult = Math.round(best.pay * 100);
		return [
			{
				inLine,
				win: {
					symbol: best.symbol,
					kind: best.kind,
					win: winWithoutMult * multiplier,
					positions,
					meta: {
						lineIndex,
						multiplier,
						winWithoutMult,
						globalMult: 1,
						lineMultiplier: multiplier,
					},
				},
			},
		];
	});
	// each WILD in any of them doubles, with the last one it is in
	wilds.forEach((wild) => {
		const last = wins.findLast(({ inLine }) => inLine.includes(wild));
		if (!last) return;
		wild.multiplier *= 2;
		(last.win.wilds ??= []).push({ position: at(wild), multiplier: wild.multiplier });
	});
	return wins.map(({ win }) => win);
};
const LEVELS = [100, 200, 500, 1500, 3000, 5000, 10000];
const levelOf = (amount) =>
	amount >= MAX_WIN * 100 ? 10 : 2 + LEVELS.filter((from) => amount >= from).length;

// A spin once its symbols are down: merges, wins, totals. True once the round has won the most there is
const settle = (events, round, board, wilds, popped) => {
	events.push(...merge(wilds));
	const wins = winsOf(board, wilds, popped);
	const won = wins.reduce((sum, { win }) => sum + win, 0);
	const isMax = round.total + won >= MAX_WIN * 100;
	round.total = Math.min(MAX_WIN * 100, round.total + won);
	if (won) {
		events.push({ type: 'winInfo', totalWin: won, wins });
		events.push(
			isMax
				? { type: 'wincap', amount: round.total }
				: { type: 'setWin', amount: won, winLevel: levelOf(won) },
		);
	}
	events.push({ type: 'setTotalWin', amount: round.total });
	return isMax;
};

// ---------------------------------------------------------------------------------------------
// rounds

// chests in a free spin: how many, any kind
const FREE_CHESTS = { 0: 52, 1: 36, 2: 9.5, 3: 2, 4: 0.4, 5: 0.1 };
const chestReels = (names) => {
	const chests = Array(REELS).fill(undefined);
	const reels = shuffled(range(REELS)).slice(0, names.length);
	names.forEach((name, index) => (chests[reels[index]] = name));
	return chests;
};
const anyChest = () => (random() < 0.8 ? 'S' : 'SS');
// WILDs don't cover more than this many cells before another one lands
const MOST_CELLS = 11;

const playFreeSpins = (
	events,
	round,
	kind,
	{ chance = 0.022, gather = 0.3, rich = 0, first } = {},
) => {
	const { spins, wilds: starts } = BONUSES[kind];
	const before = round.total;
	let [total, wilds] = [spins, []];
	for (let spin = 0; spin < total; spin++) {
		events.push({ type: 'updateFreeSpin', amount: spin, total });
		if (wilds.length) {
			const next = newSquares(wilds, gather);
			events.push({
				type: 'wildMove',
				moves: wilds.map((wild, index) => ({ from: at(wild), to: at(next[index]) })),
			});
			wilds.forEach((wild, index) => Object.assign(wild, next[index]));
		}
		const board = makeBoard({
			chests: chestReels(range(Number(by(FREE_CHESTS))).map(anyChest)),
			wilds: spin === 0 ? (first ?? shuffled(CELLS).slice(0, starts)) : [],
			taken: wilds,
			chance: wilds.reduce((sum, { size }) => sum + size ** 2, 0) < MOST_CELLS ? chance : 0,
			rich: random() < rich,
		});
		events.push(revealOf(board, 'freegame'));
		wilds.push(...wildsOn(board));
		if (settle(events, round, board, wilds)) break;
		const chests = chestsOn(board);
		if (RETRIGGERS[chests.length]) {
			total += RETRIGGERS[chests.length];
			events.push({ type: 'freeSpinRetrigger', totalFs: total, positions: chests });
		}
	}
	const won = round.total - before;
	events.push({ type: 'freeSpinEnd', amount: won, winLevel: levelOf(won) });
};

// `chests`: names by reel; `bonus`: the free spins these start; `pop`: the last of its chests is behind a symbol
const playRound = ({ chests = [], bonus, pop = false, board: options = {}, free } = {}) => {
	const [events, round] = [[], { total: 0 }];
	if (bonus) chests = chests.length ? chests : chestReels(shuffled(BONUSES[bonus].chests));
	const names = [...chests];
	let popReel;
	if (pop) {
		popReel = pick(range(REELS).filter((reel) => chests[reel] && !(pop.not ?? []).includes(reel)));
		names[popReel] = undefined;
	}
	const board = makeBoard({ chests: names, ...options });
	events.push(revealOf(board, 'basegame'));
	const wilds = wildsOn(board);
	const found = chestsOn(board);
	let popped;
	if (pop) {
		const reel = popReel;
		popped = {
			reel,
			row: pick(CELLS.filter((cell) => cell.reel === reel && board[reel][cell.row].name !== 'W'))
				.row,
		};
		events.push({ type: 'symbolPop', position: popped, symbol: chests[reel] });
	}
	const isMax = settle(events, round, board, wilds, popped);
	if (bonus && !isMax) {
		const positions = [...found, ...(popped ? [popped] : [])].sort((a, b) => a.reel - b.reel);
		events.push({ type: 'freeSpinTrigger', totalFs: BONUSES[bonus].spins, positions, bonus });
		playFreeSpins(events, round, bonus, free);
	}
	events.push({ type: 'finalWin', amount: round.total });
	return {
		payoutMultiplier: round.total / 100,
		events: events.map((event, index) => ({ index, ...event })),
	};
};

// ---------------------------------------------------------------------------------------------
// what each mode plays

const square = (size) => {
	const place = pick(squares(size));
	return CELLS.filter((cell) => inside({ ...place, size }, cell));
};
const has = (book, type) => book.events.some((event) => event.type === type);
const until = (make, ok, tries = 20000) => {
	for (let i = 0; i < tries; i++) {
		const made = make(i);
		if (ok(made)) return made;
	}
	throw new Error('no such round');
};

const BASE_CHANCE = 0.022;
const FEW_CHESTS = { 0: 60, 1: 30, 2: 10 };
// a spin with no bonus; `least` chests on it
const plain = (least = 0, board = {}) => {
	const count = Math.max(least, Number(by(FEW_CHESTS)));
	return playRound({
		chests: chestReels(range(count).map(anyChest)),
		board: { chance: BASE_CHANCE, ...board },
	});
};
const triggered = (bonus, more = {}) =>
	playRound({ bonus, pop: random() < 0.35 && {}, board: { chance: BASE_CHANCE }, ...more });
const LUCKY = { chance: 0.05, gather: 0.6, rich: 0.75 };
// (the 2 chests on the first reels are always there, the third may be behind a symbol)
const mystery = (bonus, free) => {
	if (!bonus) return playRound({ chests: [anyChest(), anyChest()], board: { chance: 0 } });
	const names = shuffled(BONUSES[bonus].chests);
	const third = 2 + below(3);
	const chests = range(REELS).map((reel) =>
		reel < 2 ? names[reel] : reel === third ? names[2] : undefined,
	);
	return playRound({
		bonus,
		chests,
		pop: random() < 0.6 && { not: [0, 1] },
		board: { chance: BASE_CHANCE },
		free,
	});
};
const feature = (more = {}) => playRound({ board: { wilds: square(2), chance: 0.02, ...more } });

const KINDS = Object.keys(BONUSES);
// `n` of many, from the smallest win to the biggest, evenly, no max wins
const spread = (n, make) => {
	const all = range(n * 4)
		.map(make)
		.filter(({ payoutMultiplier }) => payoutMultiplier < MAX_WIN)
		.sort((a, b) => a.payoutMultiplier - b.payoutMultiplier);
	return range(n).map((index) => all[Math.floor(((index + 0.5) * all.length) / n)]);
};
// `share` of all the rounds for these, the small wins more often
const weighed = (share, books) => {
	const weights = books.map(({ payoutMultiplier }) => 1 / (3 + payoutMultiplier));
	const sum = weights.reduce((a, b) => a + b, 0);
	return books.map((book, index) => ({ weight: (share * weights[index]) / sum, ...book }));
};

const baseBooks = (least, bonuses) => {
	const merges = (size) => () => plain(least, { wilds: square(size) });
	return [
		...weighed(
			1 - bonuses - 0.05,
			spread(125, () => plain(least)),
		),
		...weighed(0.04, spread(14, merges(2))),
		...weighed(0.01, spread(6, merges(3))),
		...weighed(
			bonuses * 0.7,
			spread(24, () => triggered('normal')),
		),
		...weighed(
			bonuses * 0.24,
			spread(18, () => triggered('super')),
		),
		...weighed(
			bonuses * 0.04,
			spread(10, () => triggered('epic')),
		),
		...weighed(
			bonuses * 0.02,
			spread(8, () => triggered('mythical')),
		),
	];
};
const bonusBooks = (kind, n) => [
	...weighed(
		0.98,
		spread(n - 6, () => triggered(kind)),
	),
	// (some with more WILDs, so that the big ones are seen)
	...weighed(
		0.02,
		spread(6, () => triggered(kind, { free: { chance: 0.06, gather: 0.8 } })),
	),
];

const lucky = (kind) => triggered(kind, { free: LUCKY });
const MODES = {
	base: {
		books: () => baseBooks(0, 0.012),
		any: (i) =>
			i % 2
				? triggered(pick(KINDS))
				: plain(0, { wilds: square(i % 4 ? 2 : 3), rich: random() < 0.3 }),
		max: (kind) => lucky(kind),
	},
	boost: {
		books: () => baseBooks(0, 0.036),
		any: (i) =>
			i % 2
				? triggered(pick(KINDS))
				: plain(0, { wilds: square(i % 4 ? 2 : 3), rich: random() < 0.3 }),
		max: (kind) => lucky(kind),
	},
	super_boost: {
		books: () => baseBooks(1, 0.1),
		any: (i) =>
			i % 2
				? triggered(pick(KINDS))
				: plain(1, { wilds: square(i % 4 ? 2 : 3), rich: random() < 0.3 }),
		max: (kind) => lucky(kind),
	},
	feature_spin: {
		books: () => [
			...weighed(
				0.97,
				spread(48, () => feature()),
			),
			...weighed(
				0.03,
				spread(7, () => feature({ wilds: square(3) })),
			),
		],
		any: () =>
			feature(random() < 0.5 ? { wilds: square(3), rich: true } : { rich: random() < 0.5 }),
	},
	bonus: {
		books: () => bonusBooks('normal', 61),
		any: () => triggered('normal', { free: random() < 0.5 ? LUCKY : {} }),
		max: () => lucky('normal'),
	},
	super_bonus: {
		books: () => bonusBooks('super', 43),
		any: () => triggered('super', { free: random() < 0.5 ? LUCKY : {} }),
		max: () => lucky('super'),
	},
	mystery_bonus: {
		books: () => [
			...weighed(
				0.4,
				range(9).map(() =>
					until(
						() => mystery(),
						({ payoutMultiplier }) => !payoutMultiplier,
					),
				),
			),
			...weighed(
				0.25,
				spread(20, () => mystery('normal')),
			),
			...weighed(
				0.25,
				spread(19, () => mystery('super')),
			),
			...weighed(
				0.05,
				spread(15, () => mystery('epic')),
			),
			...weighed(
				0.05,
				spread(15, () => mystery('mythical')),
			),
		],
		any: () => mystery(pick(KINDS), random() < 0.3 ? LUCKY : {}),
		max: (kind) => mystery(kind, LUCKY),
	},
};

// 3 of each, taking turns
const BIG = [15, 30, 50, 100, 1000, MAX_WIN];
const bigBooks = (any) =>
	range(3 * (BIG.length - 1)).map((index) => {
		const [from, to] = BIG.slice(index % (BIG.length - 1));
		return until(any, ({ payoutMultiplier: won }) => won >= from && won < to);
	});
const maxBooks = (max) =>
	range(8).map((index) =>
		until(
			() => max(KINDS[index % KINDS.length]),
			({ payoutMultiplier }) => payoutMultiplier >= MAX_WIN,
		),
	);
// (one spin can't win as much: its biggest)
const biggest = (any) =>
	range(3000)
		.map(any)
		.sort((a, b) => b.payoutMultiplier - a.payoutMultiplier)
		.slice(0, 8);

const write = (name, content) => {
	fs.writeFileSync(path.join(OUT, `${name}.ts`), `${HEADER}export default ${content};\n`);
};
const writeBooks = (name, books) => {
	const lines = books.map(({ weight, ...book }, index) =>
		JSON.stringify({ ...(weight ? { weight } : {}), id: index + 1, ...book }),
	);
	write(name, `[\n${lines.join(',\n')}\n]`);
	const wins = books.map(({ payoutMultiplier }) => payoutMultiplier);
	const count = (type) => books.filter((book) => has(book, type)).length;
	console.log(
		`${name}: ${books.length} rounds, ${wins.filter((win) => !win).length} win nothing, up to ${Math.max(...wins)}x; ` +
			`${count('freeSpinTrigger')} bonuses, ${count('wildMerge')} with a merge`,
	);
};
Object.entries(MODES).forEach(([mode, { books, any, max }]) => {
	writeBooks(`${mode}_books`, shuffled(books()));
	writeBooks(`${mode}_books_big`, bigBooks(any));
	writeBooks(`${mode}_books_max`, max ? maxBooks(max) : biggest(any));
});

// ---------------------------------------------------------------------------------------------
// the single events' and spins' stories

const first = (book, type) => book.events.find((event) => event.type === type);
// a book's spins, each up to the next one
const spinsOf = (book, start) => {
	const spins = [];
	book.events.forEach((event) => {
		if (event.type === start) spins.push([]);
		spins[spins.length - 1]?.push(event);
	});
	return spins;
};
const winning = (book) => has(book, 'winInfo') && book.payoutMultiplier < 200;
const between = (least, most) => (book) =>
	book.payoutMultiplier >= least && book.payoutMultiplier <= most;
const count = (event) => event?.wins.length ?? 0;
const few = (book) => winning(book) && count(first(book, 'winInfo')) <= 3;
// (the base game's part of a round: to the free spins' intro)
const upToTrigger = (book) =>
	book.events.slice(0, book.events.findIndex(({ type }) => type === 'freeSpinTrigger') + 1);
const quietTrigger = (bonus, pop) =>
	upToTrigger(
		until(
			() => playRound({ bonus, pop: pop && {} }),
			(book) =>
				!has({ events: upToTrigger(book) }, 'winInfo') &&
				(!pop || first(book, 'symbolPop').symbol === pop),
		),
	);
const wholeBonus = until(() => triggered('normal'), between(5, 14));
const popSpin = until(
	() => playRound({ bonus: 'normal', pop: {}, board: { chance: BASE_CHANCE } }),
	(book) => has({ events: upToTrigger(book) }, 'winInfo'),
);
const oneWild = until(
	() =>
		playRound({ board: { wilds: [pick(CELLS.filter(({ reel }) => reel === 1 || reel === 2))] } }),
	(book) => few(book) && first(book, 'winInfo').wins.some(({ wilds }) => wilds),
);
const merged = (size) =>
	until(
		() => playRound({ board: { wilds: square(size) } }),
		(book) => has(book, 'winInfo') && count(first(book, 'winInfo')) <= (size === 2 ? 3 : 6),
	);
write(
	'base_events',
	JSON.stringify(
		{
			reveal: first(popSpin, 'reveal'),
			winInfo: first(oneWild, 'winInfo'),
			setWin: first(oneWild, 'setWin'),
			setTotalWin: first(oneWild, 'setTotalWin'),
			freeSpinTrigger: first(wholeBonus, 'freeSpinTrigger'),
			updateFreeSpin: first(wholeBonus, 'updateFreeSpin'),
			freeSpinEnd: first(wholeBonus, 'freeSpinEnd'),
			finalWin: wholeBonus.events[wholeBonus.events.length - 1],
			symbolPop: quietTrigger('normal', 'S'),
			symbolPopSuper: quietTrigger('super', 'SS'),
			symbolPopEpic: quietTrigger('epic', 'SS'),
			normalTrigger: quietTrigger('normal'),
			superTrigger: quietTrigger('super'),
			epicTrigger: quietTrigger('epic'),
			mythicalTrigger: quietTrigger('mythical'),
			wildHit: oneWild.events,
			wildMerge: merged(2).events,
			wildMergeBig: merged(3).events,
			featureSpin: until(() => feature(), few).events,
		},
		null,
		'\t',
	),
);

// the free spins of a round, one after another, from the first one on
const freeSpins = (book) =>
	spinsOf(
		{ events: book.events.filter(({ type }) => type !== 'freeSpinEnd' && type !== 'finalWin') },
		'updateFreeSpin',
	);
const event = (spin, type) => spin.find((other) => other.type === type);
// one WILD that wins, goes to a new square and wins there again, twice
const moving = freeSpins(
	until(
		() => triggered('normal', { pop: false, free: { chance: 0 } }),
		(book) => {
			const spins = freeSpins(book).slice(0, 3);
			return spins.every((spin) => {
				const wins = event(spin, 'winInfo');
				return count(wins) > 0 && count(wins) <= 2 && wins.wins.some(({ wilds }) => wilds);
			});
		},
	),
).slice(0, 3);
// four of them that swim into a square
const gathering = freeSpins(
	until(
		() => triggered('mythical', { pop: false, free: { chance: 0, gather: 1 } }),
		(book) => {
			const [one, two, three] = freeSpins(book);
			return (
				three &&
				!event(one, 'wildMerge') &&
				event(two, 'wildMerge') &&
				count(event(one, 'winInfo')) <= 2 &&
				count(event(two, 'winInfo')) > 0 &&
				count(event(two, 'winInfo')) <= 4 &&
				count(event(three, 'winInfo')) <= 4
			);
		},
	),
).slice(0, 3);
// a 2 x 2 one and 5 more that fill an area of 3 x 3
const nine = [
	...CELLS.filter((cell) => inside({ reel: 3, row: 1, size: 2 }, cell)),
	...[
		[0, 1],
		[0, 4],
		[2, 2],
		[2, 4],
		[4, 4],
	].map(([reel, row]) => ({ reel, row })),
];
const swallowing = freeSpins(
	until(
		() => triggered('mythical', { pop: false, free: { chance: 0, gather: 1, first: nine } }),
		(book) => {
			const [one, two] = freeSpins(book);
			return (
				two &&
				!event(one, 'freeSpinRetrigger') &&
				event(two, 'wildMerge')?.size === 3 &&
				count(event(one, 'winInfo')) <= 2 &&
				count(event(two, 'winInfo')) > 0 &&
				count(event(two, 'winInfo')) <= 6
			);
		},
	),
).slice(0, 2);
const more = until(
	() => triggered('normal', { free: { chance: 0 } }),
	(book) =>
		freeSpins(book)
			.slice(1)
			.some((spin) => event(spin, 'freeSpinRetrigger') && !event(spin, 'winInfo')),
);
const spinWithMore = freeSpins(more).find(
	(spin, index) => index && event(spin, 'freeSpinRetrigger') && !event(spin, 'winInfo'),
);
write(
	'bonus_events',
	JSON.stringify(
		{
			reveal: event(moving[0], 'reveal'),
			winInfo: event(moving[0], 'winInfo'),
			setWin: event(moving[0], 'setWin'),
			setTotalWin: event(moving[0], 'setTotalWin'),
			freeSpinTrigger: first(wholeBonus, 'freeSpinTrigger'),
			updateFreeSpin: first(wholeBonus, 'updateFreeSpin'),
			freeSpinEnd: first(wholeBonus, 'freeSpinEnd'),
			finalWin: wholeBonus.events[wholeBonus.events.length - 1],
			wildMove: moving.flat(),
			wildMerge: gathering.flat(),
			wildMergeInside: swallowing.flat(),
			retrigger: spinWithMore.filter(
				({ type }) => type !== 'updateFreeSpin' && type !== 'wildMove',
			),
		},
		null,
		'\t',
	),
);
