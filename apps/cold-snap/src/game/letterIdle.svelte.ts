import { BOARD_DIMENSIONS, LETTER_IDLE, SYMBOL_ART, SYMBOL_SIZE } from './constants';
import type { Reel } from './stateGame.svelte';
import type { SymbolName } from './types';

// Which letter plays its idle (its glow, LetterGlow) now: every one of that letter at rest on the board,
// together (from startedAt, performance.now() ms), and never two different letters at once (the user,
// 2026-12-02: "when A is glowing every single A should be, but no 2 different should be active at the
// same time"); name '' = none. A new one replaces the last (whose light is long out by then, see
// LETTER_IDLE).
export const letterIdle = $state({ id: 0, name: '' as SymbolName | '', startedAt: 0 });

// the idle of id is over (it ended, or its letters left their rest: a spin, a win): unless another has
// started since
export const endLetterIdle = (id: number) => {
	if (letterIdle.id === id) letterIdle.name = '';
};

// the letters at rest on the board (on a stopped reel, showing in the board's rows, not spinning, landing
// or winning), each once
const restingLetters = (board: Reel[]) => {
	const names = new Set<SymbolName>();
	for (const reel of board) {
		if (reel.reelState.motion !== 'stopped') continue;
		for (const reelSymbol of reel.reelState.symbols) {
			const y = reelSymbol.symbolY.current;
			const showing = y >= 0 && y <= SYMBOL_SIZE * BOARD_DIMENSIONS.y;
			const resting =
				reelSymbol.symbolState === 'static' || reelSymbol.symbolState === 'postWinStatic';
			if (showing && resting && SYMBOL_ART[reelSymbol.rawSymbol.name]?.idle) {
				names.add(reelSymbol.rawSymbol.name);
			}
		}
	}
	return [...names];
};

// Starts a letter's idle every LETTER_IDLE.startMs (at random), on one of the letters at rest picked at
// random; returns the function that stops it
export const runLetterIdles = (board: () => Reel[]) => {
	let timer: ReturnType<typeof setTimeout>;
	const wait = () => {
		const { min, max } = LETTER_IDLE.startMs;
		return min + Math.random() * (max - min);
	};
	const next = () => {
		const letters = restingLetters(board());
		if (!letters.length) {
			timer = setTimeout(next, LETTER_IDLE.retryMs);
			return;
		}
		letterIdle.id += 1;
		letterIdle.name = letters[Math.floor(Math.random() * letters.length)];
		letterIdle.startedAt = performance.now();
		timer = setTimeout(next, wait());
	};
	timer = setTimeout(next, wait());
	return () => {
		clearTimeout(timer);
		endLetterIdle(letterIdle.id);
	};
};
