import type { Spine } from '../components/SpineHandle.svelte';

// The frog by the board, between the one on the lily pad (Frog) and him taking a symbol off the board (FrogSteal)

// he is at it: he is drawn by FrogSteal, not on the pad
export const frogSteal = $state({ on: false });

// his skeleton on the pad (wide screens only)
export const onPad: { spine?: Spine } = {};
