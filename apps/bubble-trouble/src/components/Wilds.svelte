<script lang="ts" module>
	import type { Position } from '../game/types';

	// (squares by their top left cells: wilds.svelte.ts)
	export type EmitterEventWilds =
		// they swim over to new squares, all at once
		| { type: 'wildsMove'; moves: { from: Position; to: Position }[] }
		// these go together into one `size` cells wide at `position`, with what their multipliers add up to
		| {
				type: 'wildsMerge';
				from: Position[];
				position: Position;
				size: number;
				multiplier: number;
		  }
		// the ones on these cells play their hit
		| { type: 'wildsWin'; cells: Position[] }
		// their multipliers go up, as they come down again in the hit that starts now
		| { type: 'wildsDouble'; wilds: { position: Position; multiplier: number }[] }
		// the ones that don't move go with the set on the board as it falls out
		| { type: 'wildsLeave' }
		// gone at once
		| { type: 'wildsHide' };
</script>

<script lang="ts">
	import { backOut, sineInOut } from 'svelte/easing';

	import { Container } from 'pixi-svelte';
	import { waitForResolve } from 'utils-shared/wait';

	import { getContext } from '../game/context';
	import { WILD } from '../game/constants';
	import { play } from '../game/play';
	import {
		addWild,
		isInSquare,
		removeWilds,
		squareMiddle,
		wildAt,
		wilds,
		type Square,
		type Wild,
	} from '../game/wilds.svelte';
	import BoardContainer from './BoardContainer.svelte';
	import WildSprite from './WildSprite.svelte';
	import WildTrail, { type Trail } from './WildTrail.svelte';

	// The WILDs that aren't their reel's any more, over the symbols and the frame, and what all of them do (the user,
	// 2026-12-25: "every hit it doubles and in a bonus each spin the wild moves to a new square, when 4 are touching like in a
	// square so 2x2 they merge the into a big 2x2 and their multi adds up"). Its moves go at the spin's speed (play).
	// - move: in the free spins each swims to its new square as the old set falls out from under it, in an arc, leaning into it, with
	//   bubbles behind it; the new set comes down behind them.
	// - merge: they draw back a little, rush together, and one big one bursts out of them: the end of his hit.
	const context = getContext();
	const ticker = () => context.stateApp.pixiApplication?.ticker;
	const move = (seconds: number, draw: (share: number) => void) =>
		play(ticker(), seconds, draw).done;
	const wait = (seconds: number) => move(seconds, () => {});

	const sound = (name: 'sfx_wild_grab' | 'sfx_wild_spawn' | 'sfx_multiplier_up') =>
		context.eventEmitter.broadcast({ type: 'soundOnce', name, forcePlay: true });

	const reelSymbol = ({ reel, row }: Position) =>
		context.stateGame.board[reel].reelState.symbols[row];

	// there is nothing on its cells till the next set
	const empty = (square: Square) =>
		context.stateGame.board.forEach((reel, reelIndex) =>
			reel.reelState.symbols.forEach((symbol, row) => {
				if (!isInSquare(square, { reel: reelIndex, row })) return;
				symbol.rawSymbol = { ...symbol.rawSymbol, eaten: true };
			}),
		);

	// The WILD there, off its square: one of the list, or the reel's own, which is one of the list from now on
	const take = (position: Position): Wild | undefined => {
		let wild = wildAt(position);
		if (!wild) {
			const { name, eaten, multiplier = 1 } = reelSymbol(position).rawSymbol;
			if (name !== 'W' || eaten) return;
			wild = addWild({ ...position, size: 1, multiplier });
		}
		empty(wild.square);
		wild.resting = false;
		return wild;
	};

	const startHit = (wild: Wild, from = 0) => {
		wild.from = from;
		wild.play = 'hit';
		wild.turn += 1;
		// (whoever waits for the last one goes on)
		wild.oncomplete();
		return waitForResolve((resolve) => {
			wild.oncomplete = () => {
				wild.oncomplete = () => {};
				resolve();
			};
		});
	};
	const hit = async (wild: Wild, from = 0) => {
		const { turn } = wild;
		await startHit(wild, from);
		if (wild.turn === turn + 1) wild.play = 'idle';
	};

	let trails = $state.raw<Trail[]>([]);
	let trailIds = 0;

	const swim = async (wild: Wild, to: Square, delay: number) => {
		const { lasts, bends, leans, lifts, settles, gives } = WILD.move;
		const [from, end] = [squareMiddle(wild.square), squareMiddle(to)];
		const [dx, dy] = [end.x - from.x, end.y - from.y];
		// (over the straight way, or to its left going straight up or down)
		const side = dx < 0 ? 1 : -1;
		const bend = { x: -dy * side * bends, y: dx * side * bends };
		const way = (share: number) => {
			const t = sineInOut(share);
			const arc = Math.sin(Math.PI * t);
			return { x: from.x + dx * t + bend.x * arc, y: from.y + dy * t + bend.y * arc };
		};
		const { size } = to;

		wild.square = to;
		await wait(delay);
		trails = [...trails, { id: ++trailIds, way, lasts, size }];
		await move(lasts, (share) => {
			const arc = Math.sin(Math.PI * share);
			wild.look = {
				...way(share),
				cells: size * (1 + lifts * arc),
				rotation: leans * Math.sign(dx) * Math.sin(Math.PI * sineInOut(share)),
			};
		});
		wild.resting = true;
		await move(settles, (share) => {
			const give = Math.sin(2 * Math.PI * share) * (1 - share);
			wild.look = { ...end, cells: size * (1 - gives * give), rotation: 0 };
		});
	};

	context.eventEmitter.subscribeOnMount({
		wildsMove: async ({ moves }) => {
			// (all are taken off first: one may go where another was)
			const swims = moves.flatMap(({ from, to }) => {
				const wild = take(from);
				return wild ? [{ wild, to: { ...to, size: wild.square.size } }] : [];
			});
			if (!swims.length) return;
			sound('sfx_wild_grab');
			await Promise.all(
				swims.map(({ wild, to }, index) => swim(wild, to, index * WILD.move.apart)),
			);
		},
		wildsMerge: async ({ from, position, size, multiplier }) => {
			const { rushes, drawsBack, meets, swells, grows, from: starts, bursts } = WILD.merge;
			const square = { ...position, size };
			const middle = squareMiddle(square);
			const parts = from.flatMap((part) => take(part) ?? []);
			const were = parts.map(({ look }) => ({ ...look }));
			await move(rushes, (share) => {
				// (back a little, then faster and faster together)
				const t = share * share * ((drawsBack + 1) * share - drawsBack) * meets;
				parts.forEach((wild, index) => {
					const { x, y, cells } = were[index];
					wild.look = {
						x: x + (middle.x - x) * t,
						y: y + (middle.y - y) * t,
						cells: cells * (1 + swells * share),
						rotation: 0,
					};
				});
			});
			const ids = parts.map(({ id }) => id);
			const wild = addWild({ ...square, multiplier });
			removeWilds((other) => ids.includes(other.id));
			empty(square);
			sound('sfx_wild_spawn');
			// (his hit plays on to its end; the round goes on as he is down again, or a line's hit takes over from it)
			hit(wild, bursts);
			await move(grows, (share) => {
				wild.look = {
					...middle,
					cells: size * (starts + (1 - starts) * backOut(share)),
					rotation: 0,
				};
			});
			await wait(Math.max(0, WILD.thump - bursts - grows + WILD.merge.after));
		},
		wildsWin: async ({ cells }) => {
			const winners = wilds.list.filter(({ square }) =>
				cells.some((cell) => isInSquare(square, cell)),
			);
			await Promise.all(winners.map((wild) => hit(wild)));
		},
		wildsDouble: async ({ wilds: doubled }) => {
			await wait(WILD.thump);
			doubled.forEach(({ position, multiplier }) => {
				const wild = wildAt(position);
				if (wild) wild.multiplier = multiplier;
				else reelSymbol(position).rawSymbol.multiplier = multiplier;
			});
			sound('sfx_multiplier_up');
		},
		wildsLeave: () => {
			wilds.list.forEach((wild) => {
				if (wild.leaving || !wild.resting) return;
				// (there is nothing under it as it falls)
				empty(wild.square);
				wild.resting = false;
				wild.leaving = true;
			});
		},
		wildsHide: () => {
			wilds.list = [];
			// (the board stays till the next spin)
			context.stateGameDerived.refillBoard();
		},
	});
</script>

<BoardContainer>
	<Container>
		{#each trails as trail (trail.id)}
			<WildTrail {trail} ondone={() => (trails = trails.filter((other) => other !== trail))} />
		{/each}
	</Container>
	<Container sortableChildren>
		{#each wilds.list.filter(({ leaving }) => !leaving) as wild (wild.id)}
			<WildSprite {wild} />
		{/each}
	</Container>
</BoardContainer>
