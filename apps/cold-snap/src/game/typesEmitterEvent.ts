import type { EmitterEventBoard } from '../components/Board.svelte';
import type { EmitterEventTumbleBoard } from '../components/TumbleBoard.svelte';
import type { EmitterEventWinAmounts } from '../components/WinAmounts.svelte';
import type { EmitterEventFreeSpinIntro } from '../components/FreeSpinIntro.svelte';
import type { EmitterEventFreeSpinCounter } from '../components/FreeSpinCounter.svelte';
import type { EmitterEventFreeSpinOutro } from '../components/FreeSpinOutro.svelte';
import type { EmitterEventWin } from '../components/Win.svelte';
import type { EmitterEventSound } from '../components/Sound.svelte';
import type { EmitterEventSnowTransition } from '../components/SnowTransition.svelte';
import type { EmitterEventSnowman } from '../components/Snowman.svelte';
import type { EmitterEventBird } from '../components/Bird.svelte';
import type { EmitterEventIceBlocks } from '../components/IceBlocks.svelte';
import type { EmitterEventIceMultipliers } from '../components/IceMultipliers.svelte';
import type { EmitterEventFrostPulse } from '../components/FrostPulses.svelte';

export type EmitterEventGame =
	| EmitterEventBoard
	| EmitterEventTumbleBoard
	| EmitterEventWinAmounts
	| EmitterEventIceBlocks
	| EmitterEventIceMultipliers
	| EmitterEventFrostPulse
	| EmitterEventSnowman
	| EmitterEventBird
	| EmitterEventWin
	| EmitterEventFreeSpinIntro
	| EmitterEventFreeSpinCounter
	| EmitterEventFreeSpinOutro
	| EmitterEventSound
	| EmitterEventSnowTransition;
