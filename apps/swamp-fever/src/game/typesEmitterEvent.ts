import type { EmitterEventBoard } from '../components/Board.svelte';
import type { EmitterEventFreeSpinIntro } from '../components/FreeSpinIntro.svelte';
import type { EmitterEventFreeSpinCounter } from '../components/FreeSpinCounter.svelte';
import type { EmitterEventFreeSpinOutro } from '../components/FreeSpinOutro.svelte';
import type { EmitterEventFreeSpinsAdded } from '../components/FreeSpinsAdded.svelte';
import type { EmitterEventFrogSteal } from '../components/FrogSteal.svelte';
import type { EmitterEventFrogReaction } from '../components/FrogSpine.svelte';
import type { EmitterEventFrogWild } from '../components/FrogWild.svelte';
import type { EmitterEventWin } from '../components/Win.svelte';
import type { EmitterEventWinLine } from '../components/WinLine.svelte';
import type { EmitterEventSound } from '../components/Sound.svelte';
import type { EmitterEventTransition } from '../components/Transition.svelte';

export type EmitterEventGame =
	| EmitterEventBoard
	| EmitterEventWin
	| EmitterEventWinLine
	| EmitterEventFreeSpinIntro
	| EmitterEventFreeSpinCounter
	| EmitterEventFreeSpinOutro
	| EmitterEventFreeSpinsAdded
	| EmitterEventFrogSteal
	| EmitterEventFrogReaction
	| EmitterEventFrogWild
	| EmitterEventSound
	| EmitterEventTransition;
