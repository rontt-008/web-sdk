import { stateBetDerived } from 'state-shared';

import { HURRY } from './constants';
import { eventEmitter } from './eventEmitter';

// The player hurrying a spin (the user, 2026-12-23: "during reel anticipation u can click on the screen and it goes alot
// faster", then "make the spin go faster if click the screen like in the reel anticipation"): a press anywhere on the screen
// (Game), on the spin button or Space (Board) plays the rest of that spin fast, what is moving already too, in the same
// order: the reels (dropPace), the frog WILD's moves and the lines won (spinPace).
// - `on` from Spin (actor), or a free spin's reveal, till its wins have been shown (bookEventHandlerMap): what comes then goes
//   at its own speed (a big win and the free spins starting have a press of their own), and so does the next spin.
// - The slow drop of an anticipation (constants: slowDrop) starts slow even if the spin was hurried before it, so a press
//   meant for the first reels doesn't skip it; it takes a press of its own. `anticipating` from when the last reel before
//   the slow ones comes down (stateGame) till they are all down (the reveal handler).
const spin = $state({ on: false, pressed: false, anticipating: false, pressedSlow: false });

export const startSpin = () => {
	Object.assign(spin, { on: true, pressed: false, anticipating: false, pressedSlow: false });
};

// (it can't be hurried any more; what is left of it goes on as it was)
export const closeSpin = () => {
	spin.on = false;
};

export const endSpin = () => {
	Object.assign(spin, { on: false, pressed: false, anticipating: false, pressedSlow: false });
};

export const startAnticipation = () => {
	if (spin.anticipating) return;
	spin.anticipating = true;
	// (the spin button may have hurried the reels before it: it can be pressed again)
	eventEmitter.broadcast({ type: 'stopButtonEnable' });
};

export const endAnticipation = () => {
	spin.anticipating = false;
};

export const isSpinOn = () => spin.on;
export const isHurried = () => (spin.anticipating ? spin.pressedSlow : spin.pressed);
export const canHurry = () => spin.on && !isHurried();

export const hurrySpin = () => {
	if (!spin.on) return;
	spin.pressed = true;
	if (spin.anticipating) spin.pressedSlow = true;
};

// How fast a reel drops now (createReelForCascading's dropPace): `slow` for one with anticipation and those after it.
// (turbo's drop is about HURRY.drop's already, so less)
export const dropPace = (slow: boolean) => {
	if (slow && spin.anticipating) return spin.pressedSlow ? HURRY.anticipation : 1;
	return spin.pressed ? HURRY.drop / stateBetDerived.timeScale() : 1;
};

// How fast the symbols' lands and hits, the lines and the frog WILD play now: the game's speed (turbo: 2), or hurried
export const spinPace = () => {
	const pace = stateBetDerived.timeScale() || 1;
	return isHurried() ? Math.max(HURRY.play, pace) : pace;
};
