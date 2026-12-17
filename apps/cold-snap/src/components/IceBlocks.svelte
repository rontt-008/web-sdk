<script lang="ts" module>
	// a block and the multiplier under it (the iceMultipliers book event's; its row counted from the top
	// padding row)
	export type IceBlockData = { reel: number; row: number; value: number; red: boolean };

	export type EmitterEventIceBlocks =
		// the blocks fall onto their cells one after another; done when the last is down
		| { type: 'iceBlocksDrop'; blocks: IceBlockData[] }
		// they all crack at once; each shows its multiplier as it bursts
		// (iceMultiplierReveal; the burst's sound is iceMultipliers'); done when they have burst and gone
		| { type: 'iceBlocksCrack' };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { cubicOut, quadIn } from 'svelte/easing';

	import { Container, SpineProvider, SpineTrack, Sprite } from 'pixi-svelte';
	import { stateBet, stateBetDerived } from 'state-shared';
	import { waitForResolve, waitForTimeout } from 'utils-shared/wait';

	import BoardContainer from './BoardContainer.svelte';
	import { getContext } from '../game/context';
	import { getSymbolX, getSymbolY } from '../game/utils';
	import { impactOnCell } from '../game/impact';
	import { BOARD_SIZES, ICE_BLOCK, ICE_BLOCK_FIT, iceApart } from '../game/constants';

	// The ice blocks an M drops on random symbols when it activates (iceMultipliers), each as tall as its
	// cell (ICE_BLOCK_FIT), drawn over the frame: each falls from above the top of the screen onto its cell
	// (the user, 2026-12-03: "the ice blocks need to fall from top of the screen"), speeding up as it
	// falls, the symbol under it shrinking away just before it lands (the user: "the symbols under the ice
	// need to vanish before the ice cracks"; Board's boardWithVanishSymbols), thuds and settles; then each
	// plays the user's
	// crack (ice_block_crack.blend's Spine `crack`: cracks run over it, it lights up and bursts into shards,
	// ending empty), its multiplier showing as it bursts (IceMultipliers, over the frame).

	const context = getContext();

	type Block = {
		data: IceBlockData;
		// how far above its cell it is
		lift: Tween<number>;
		scale: Tween<number>;
		cracking: boolean;
		gone: boolean;
		oncomplete: () => void;
	};

	let blocks = $state<Block[]>([]);

	context.eventEmitter.subscribeOnMount({
		iceBlocksDrop: async ({ blocks: data }) => {
			const speed = stateBetDerived.timeScale();
			const { fall, settle, vanish } = ICE_BLOCK.drop;
			const apart = iceApart(ICE_BLOCK.drop, data.length);
			// (all of it above the screen)
			const top = context.stateGameDerived.screenTopOnBoard() - ICE_BLOCK_FIT.size;
			blocks = data.map((block) => ({
				data: block,
				lift: new Tween(getSymbolY(block.row - 1) - top),
				scale: new Tween(1),
				cracking: false,
				gone: false,
				oncomplete: () => {},
			}));
			await Promise.all(
				blocks.map(async (block, index) => {
					await waitForTimeout((apart * index) / speed);
					const { reel, row } = block.data;
					const duration = (fall * Math.sqrt(block.lift.current / BOARD_SIZES.height)) / speed;
					waitForTimeout(Math.max(0, duration - vanish / speed)).then(() =>
						context.eventEmitter.broadcastAsync({
							type: 'boardWithVanishSymbols',
							symbolPositions: [{ reel, row }],
						}),
					);
					await block.lift.set(0, { duration, easing: quadIn });
					// (a small jolt and a pulse of frost as it hits: the user, 2026-12-10, "A small board
					// shake or frost pulse when ... a multiplier lands")
					impactOnCell('block', reel, row);
					context.eventEmitter.broadcast({
						type: 'soundOnce',
						name: 'sfx_ice_block_land',
						forcePlay: !stateBet.isTurbo,
					});
					// (a little give as it hits)
					await block.scale.set(0.95, { duration: (settle * 0.35) / speed, easing: cubicOut });
					await block.scale.set(1, { duration: (settle * 0.65) / speed, easing: cubicOut });
				}),
			);
		},
		iceBlocksCrack: async () => {
			const speed = stateBetDerived.timeScale();
			await Promise.all(
				blocks.map(async (block) => {
					const done = waitForResolve((resolve) => (block.oncomplete = resolve));
					block.cracking = true;
					await waitForTimeout((ICE_BLOCK.burst * 1000) / speed);
					context.eventEmitter.broadcast({ type: 'iceMultiplierReveal', block: block.data });
					await done;
					block.gone = true;
				}),
			);
			blocks = [];
		},
	});
</script>

{#if blocks.length}
	<BoardContainer>
		{#each blocks as block, index (index)}
			{#if !block.gone}
				<Container
					x={getSymbolX(block.data.reel)}
					y={getSymbolY(block.data.row - 1) - block.lift.current}
					scale={block.scale.current}
				>
					{#if block.cracking}
						<!-- its root is the artwork's middle, its bounds the artwork's square -->
						<SpineProvider
							key="iceBlockCrack"
							width={ICE_BLOCK_FIT.size}
							height={ICE_BLOCK_FIT.size}
							y={ICE_BLOCK_FIT.y}
						>
							<SpineTrack
								trackIndex={0}
								animationName="crack"
								timeScale={stateBetDerived.timeScale()}
								listener={{ complete: () => block.oncomplete() }}
							/>
						</SpineProvider>
					{:else}
						<Sprite
							key="iceBlock"
							anchor={0.5}
							width={ICE_BLOCK_FIT.size}
							height={ICE_BLOCK_FIT.size}
							y={ICE_BLOCK_FIT.y}
						/>
					{/if}
				</Container>
			{/if}
		{/each}
	</BoardContainer>
{/if}
