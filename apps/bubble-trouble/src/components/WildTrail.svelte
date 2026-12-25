<script lang="ts" module>
	import { CanvasSource, Texture, type ICanvas } from 'pixi.js';

	export type Trail = {
		id: number;
		// where the WILD is, by how much of its time (`lasts`, s) has gone (board units), and how many cells wide it is
		way: (share: number) => { x: number; y: number };
		lasts: number;
		size: number;
	};

	// a bubble, as the ones in the WILD's own scene: clear, with a light rim and a shine
	const PX = 64;
	let drawn: Texture | undefined;
	const bubble = () => {
		if (drawn) return drawn;
		const canvas = document.createElement('canvas');
		canvas.width = canvas.height = PX;
		const context = canvas.getContext('2d')!;
		const middle = PX / 2;
		const fill = context.createRadialGradient(middle, middle, PX * 0.12, middle, middle, PX * 0.46);
		fill.addColorStop(0, 'rgba(120, 225, 255, 0.18)');
		fill.addColorStop(0.72, 'rgba(120, 225, 255, 0.4)');
		fill.addColorStop(0.9, 'rgba(225, 250, 255, 0.95)');
		fill.addColorStop(1, 'rgba(225, 250, 255, 0)');
		context.fillStyle = fill;
		context.fillRect(0, 0, PX, PX);
		context.fillStyle = 'rgba(255, 255, 255, 0.95)';
		context.beginPath();
		context.ellipse(PX * 0.36, PX * 0.33, PX * 0.1, PX * 0.055, -0.8, 0, 2 * Math.PI);
		context.fill();
		drawn = new Texture({
			source: new CanvasSource({
				// (Pixi's own type leaves out what an HTML canvas has more)
				resource: canvas as unknown as ICanvas,
				autoGenerateMipmaps: true,
			}),
		});
		return drawn;
	};
</script>

<script lang="ts">
	import { onMount } from 'svelte';

	import { BaseSprite } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { SYMBOL_SIZE, WILD } from '../game/constants';
	import { play } from '../game/play';

	type Props = { trail: Trail; ondone: () => void };

	// The bubbles a WILD leaves behind it as it swims to a new square (Wilds): each comes up where it was then, rises and is gone.
	const props: Props = $props();
	const context = getContext();
	const { way, lasts, size } = props.trail;
	const { each, spreads, rises, lives, sizes } = WILD.trail;

	const between = ([from, to]: readonly number[]) => from + Math.random() * (to - from);
	const count = each * size;
	const bubbles = Array.from({ length: count }, (_, index) => {
		const share = (index + Math.random()) / count;
		const { x, y } = way(share);
		return {
			x: x + between([-spreads, spreads]) * size * SYMBOL_SIZE,
			y: y + between([-spreads, spreads]) * size * SYMBOL_SIZE,
			born: share * lasts,
			life: between(lives),
			size: between(sizes) * SYMBOL_SIZE,
		};
	});
	const total = Math.max(...bubbles.map(({ born, life }) => born + life));

	let time = $state(0);
	onMount(() => {
		const { done, stop } = play(context.stateApp.pixiApplication?.ticker, total, (share) => {
			time = share * total;
		});
		done.then(() => props.ondone());
		return stop;
	});

	const shown = $derived(
		bubbles.flatMap(({ x, y, born, life, size: wide }) => {
			const age = (time - born) / life;
			if (age <= 0 || age >= 1) return [];
			const now = wide * Math.min(1, age * 5) * (1 + 0.25 * age);
			return [
				{ x, y: y - rises * SYMBOL_SIZE * age * age, size: now, alpha: Math.min(1, (1 - age) * 3) },
			];
		}),
	);
</script>

{#each shown as { x, y, size: wide, alpha }, index (index)}
	<BaseSprite texture={bubble()} anchor={0.5} {x} {y} width={wide} height={wide} {alpha} />
{/each}
