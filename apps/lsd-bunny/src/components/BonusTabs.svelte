<script lang="ts">
	import { cubicIn } from 'svelte/easing';

	import { Container, Sprite } from 'pixi-svelte';

	import { clamp, popIn } from '../game/bonusSmoke.svelte';
	import { TABS, type Tab } from '../game/constants';
	import { gameTextWidth } from '../game/gameFont';
	import GameText, { SHADOW, SHADOW_COPIES } from './GameText.svelte';

	// What a bonus has, under its name on the smoke (constants TABS): a row of perforated paper tabs, a picture and a few
	// words on each, stamped onto it one after another, and then the sign that says how to start. In BonusName's
	// container, whose unit is the frame's height, `time` ms after the smoke began to pour.
	type Props = {
		tabs: Tab[];
		time: number;
	};

	const { tabs, time }: Props = $props();

	const DEGREES = Math.PI / 180;
	const unit = TABS.height / TABS.paper;
	const size = $derived(tabs.length > 3 ? TABS.four : 1);

	// a tab's words, from its foot up: how big each line is and where its middle is
	const linesOf = (words: string[]) => {
		const { width, most, three, foot, line, gap } = TABS.words;
		const biggest = words.length > 2 ? three : most;
		let y = foot;
		return [...words].reverse().map((text) => {
			const size = biggest * Math.min(1, width / gameTextWidth(text, biggest));
			const middle = y - (size * line) / 2;
			y -= size * line + gap;
			return { text, size, y: middle };
		});
	};
	const laid = $derived(
		tabs.map(({ picture, words }, i) => {
			const middle = (tabs.length - 1) / 2;
			const less = words.length > 2 ? TABS.picture.three : 1;
			return {
				x: (i - middle) * TABS.step,
				y: (i - middle) ** 2 * TABS.hang,
				lean: ((i - middle) / middle) * TABS.lean,
				art: TABS.pictures[picture],
				// (smaller, its top stays where it is)
				picture: { y: TABS.picture.y - ((1 - less) * TABS.picture.height) / 2, scale: less },
				lines: linesOf(words),
			};
		}),
	);

	// Where a tab is in its stamping (null: not yet): `up` is how far it is over the smoke (1 to 0), growing smaller and
	// straightening out as it comes down. It gives a little as it hits it, and its picture jumps; then it sways.
	const moveOf = (i: number) => {
		const t = time - TABS.at - i * TABS.every;
		if (t <= 0) return null;
		const u = clamp(t / TABS.fall);
		const up = 1 - cubicIn(u);
		const s = Math.max(0, t - TABS.fall) / 1000;
		const sways = 1 - Math.exp(-2 * s);
		const seconds = time / 1000;
		return {
			up,
			alpha: clamp(u / 0.2),
			scale: 1 + TABS.near * up - 0.06 * Math.exp(-8 * s) * Math.sin(24 * s),
			turn: (i % 2 ? 1 : -1) * TABS.twist * up + 0.8 * sways * Math.sin(seconds * 1.1 + i * 2.1),
			y: 2 * sways * Math.sin(seconds * 1.7 + i * 1.4),
			jump: Math.exp(-6 * s) * Math.sin(17 * s),
			bob: 1.5 * sways * Math.sin(seconds * 2.2 + i * 0.9),
		};
	};
	const moves = $derived(laid.map((_, i) => moveOf(i)));
	const sign = $derived(
		popIn(time, TABS.sign.at).scale * (1 + 0.012 * Math.sin((time - TABS.sign.at) / 380)),
	);
</script>

<Container y={TABS.y} scale={unit * size}>
	{#each laid as tab, i (i)}
		{@const move = moves[i]}
		{#if move}
			<Sprite
				key="tabShadow"
				anchor={0.5}
				x={tab.x + 5 + 45 * move.up}
				y={tab.y + move.y + 11 + 80 * move.up}
				rotation={(tab.lean + move.turn) * DEGREES}
				scale={move.scale}
				alpha={0.42 * (1 - move.up)}
			/>
		{/if}
	{/each}
	{#each laid as tab, i (i)}
		{@const move = moves[i]}
		{#if move}
			<Container
				x={tab.x}
				y={tab.y + move.y}
				rotation={(tab.lean + move.turn) * DEGREES}
				scale={move.scale}
				alpha={move.alpha}
			>
				<Sprite key="tab{i + 1}" anchor={0.5} scale={1 / TABS.art} />
				<Container
					y={tab.picture.y - 9 * move.jump - move.bob}
					scale={tab.picture.scale * (1 + 0.13 * move.jump)}
				>
					{#each tab.art as { key, x, y, scale, turn }, part (part)}
						{@const sprite = { key, anchor: 0.5, scale, rotation: turn * DEGREES }}
						{#each SHADOW_COPIES as copy, n (n)}
							<Sprite
								{...sprite}
								x={x + copy.x * TABS.shadow}
								y={y + copy.y * TABS.shadow}
								tint={SHADOW.color}
								alpha={SHADOW.alpha}
							/>
						{/each}
						<Sprite {...sprite} {x} {y} />
					{/each}
				</Container>
				{#each tab.lines as { text, size, y } (text)}
					<GameText {text} {size} {y} shadow />
				{/each}
			</Container>
		{/if}
	{/each}
</Container>
{#if sign > 0}
	<Container y={TABS.sign.y} scale={unit * sign}>
		<Sprite key="tabSign" anchor={0.5} scale={1 / TABS.art} />
		<GameText text="PRESS ANYWHERE TO START" size={TABS.sign.size} shadow />
	</Container>
{/if}
