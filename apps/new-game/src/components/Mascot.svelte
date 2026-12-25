<script lang="ts" module>
	export type EmitterEventMascot =
		// a win: his big win reaction (a double take, a smirk, a drag and a nod), if he is in his idle
		| { type: 'mascotWin' }
		// a spin that won nothing: his no-win reaction (an eye roll and a sigh of smoke), now and then (NO_WIN)
		| { type: 'mascotNoWin' }
		// the bonus won: his shocked reaction (his jaw drops, the cigarette falls): resolves as it ends (the
		// bonus doesn't wait for it), and he holds its end (the cigarette on the ground) till mascotIdle
		| { type: 'mascotShocked' }
		// back to his idle at once, if he is shocked (under the transition's black, so it isn't seen)
		| { type: 'mascotIdle' };
</script>

<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { Container, Graphics, SpineProvider } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import MascotSpine from './MascotSpine.svelte';

	// The mascot (the user, 2026-12-16: "add this mascot to the right of the slot"): the grumpy smoking
	// mushroom as a Spine skeleton (art-source/mascot-spine.py) in its `idle` loop (breaths, a slow sway, a
	// side-eye glance, a drag on the cigarette, its smoke rising), standing on the forest floor right of
	// the board (stateGame mascotLayout, MASCOT: his feet on the user's blue line, his cap reaching a
	// little over the frame). Drawn in front of the board (Game: the user, 2026-12-18, "make the character
	// be on top of the board"), his cap over the frame's right edge. Only on wide screens (phones and
	// tablets have no room beside the board) and once it is loaded (it is lazy, loaded by Game when the
	// screen is wide). A win makes him react (mascotWin: the user, 2026-12-20, "add this animation to the
	// mascot when you get a win"; bookEventHandlerMap winInfo, not waited for), and so does the bonus
	// (mascotShocked: "and the shocked one when u get a bonus"; freeSpinTrigger, not waited for since
	// 2026-12-21, then mascotIdle under the transition's black), and so does a spin that wins nothing, now and then
	// (mascotNoWin: the user, 2026-12-21, "add this animation to the character and trigger when a dead
	// spin"; NO_WIN). See MascotSpine. A soft shadow lies under his boots (SHADOW).
	const context = getContext();

	// How often he sighs at spins that win nothing (the user, 2026-12-21: "limit it so it doesnt constantly
	// play if the player is having bad luck and gets many in row"): at most perStreak times in a row of
	// spins that win nothing (a win, mascotWin, starts a new row), never within cooldown ms of his last sigh
	// starting (it is 6 s long itself), and only from his idle (MascotSpine: one asked for while he is in
	// another reaction is not played, and doesn't count).
	const NO_WIN = { perStreak: 2, cooldown: 30_000 };

	// A little shadow on the ground under his boots (the user, 2026-12-21: "add a little shadow to the
	// characters feet"), drawn behind him, in his skeleton's px from his feet's origin (Pixi's y: down). His
	// left boot spans x -197..-30 and his right 152..300 (idle frame 1, the export's frames: picture px - 600),
	// their soles on the ground (y -7 and 3); his feet never move. An oval under both boots and a darker one
	// under each, each of `rings` ovals stacked, each smaller than the one under it, so it is darkest in the
	// middle and fades out to its edge (no blur filter). alpha: its middle's.
	const SHADOW = {
		color: 0x120a05,
		rings: 14,
		ovals: [
			{ x: 52, y: 2, rx: 280, ry: 34, alpha: 0.75 },
			{ x: -113, y: -7, rx: 105, ry: 16, alpha: 0.65 },
			{ x: 226, y: 3, rx: 95, ry: 16, alpha: 0.65 },
		],
	};
	const drawShadow = (graphics: PIXI.Graphics) => {
		for (const { x, y, rx, ry, alpha } of SHADOW.ovals) {
			const ring = 1 - Math.pow(1 - alpha, 1 / SHADOW.rings);
			for (let i = 0; i < SHADOW.rings; i++) {
				const k = 1 - i / SHADOW.rings;
				graphics.ellipse(x, y, rx * k, ry * k).fill({ color: SHADOW.color, alpha: ring });
			}
		}
	};

	const layout = $derived(context.stateGameDerived.mascotLayout());

	const shown = $derived(
		context.stateLayoutDerived.layoutType() === 'desktop' && !!context.stateApp.loadedAssets.mascot,
	);

	// the latest win reaction, no-win reaction (MascotSpine calls started if it plays it), shock (it calls
	// done when it ends) and return to his idle asked for
	let win = $state(0);
	let noWin = $state<{ id: number; started: () => void }>();
	let shocked = $state<{ id: number; done: () => void }>();
	let idle = $state(0);
	// (NO_WIN: his sighs in this row of spins that won nothing, and when the last one started)
	let sighsInRow = 0;
	let lastSigh = -Infinity;
	context.eventEmitter.subscribeOnMount({
		mascotWin: () => {
			sighsInRow = 0;
			win += 1;
		},
		mascotNoWin: () => {
			if (!shown || sighsInRow >= NO_WIN.perStreak) return;
			if (performance.now() - lastSigh < NO_WIN.cooldown) return;
			noWin = {
				id: (noWin?.id ?? 0) + 1,
				started: () => {
					sighsInRow += 1;
					lastSigh = performance.now();
				},
			};
		},
		mascotShocked: () =>
			new Promise<void>((resolve) => {
				if (!shown) return resolve();
				shocked = { id: (shocked?.id ?? 0) + 1, done: resolve };
			}),
		mascotIdle: () => {
			idle += 1;
		},
	});
</script>

{#if shown}
	<Container x={layout.x} y={layout.y} scale={layout.scale}>
		<Graphics draw={drawShadow} />
		<SpineProvider key="mascot">
			<MascotSpine {win} {noWin} {shocked} {idle} />
		</SpineProvider>
	</Container>
{/if}
