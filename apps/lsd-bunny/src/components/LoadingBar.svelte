<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { cubicOut } from 'svelte/easing';
	import { Container, Rectangle, Sprite } from 'pixi-svelte';

	import { getContext } from '../game/context';

	// The loading bar in the logo's crayon (its pictures: art-source/logo-spine.py, BAR): a track of dark
	// smoke in a frame of smoke, filling with the yellow and pink flames of the logo's LSD, which drift
	// along it, and one of the logo's mushrooms riding at the front, leaning back as it moves on and
	// rocking as it waits. Drawn round its middle, `width` wide.
	type Props = { x?: number; y?: number; width: number };
	const props: Props = $props();
	const context = getContext();

	// its pictures' measures, px: how long the bar is, how far in from its ends and how tall the fill is
	// (its edges are under the frame), and how long the fill's picture is, which repeats
	const ART = { width: 1000, inset: 31, fillHeight: 50, fillWidth: 338 };
	const LEFT = ART.inset - ART.width / 2;
	const LENGTH = ART.width - 2 * ART.inset;
	const FILLS = Math.ceil(LENGTH / ART.fillWidth) + 1;
	// px a second the flames drift
	const DRIFT = 45;
	// the mushroom: how near the fill's ends its middle comes and where its foot is, down from the bar's
	// middle (px); how far it rocks (radians, once every `seconds`), and leans back for each percent it is
	// behind, up to `most`
	const MUSHROOM = { ends: 34, foot: 51, rock: 0.05, seconds: 1.8, lean: 0.012, most: 0.22 };

	// assets finish loading in steps: the fill eases on to each
	const progress = $derived(Math.min(100, Math.max(0, context.stateApp.loadingProgress)));
	const shown = new Tween(0, { duration: 450, easing: cubicOut });
	$effect(() => {
		shown.target = progress;
	});

	let seconds = $state(0);
	$effect(() => {
		const ticker = context.stateApp.pixiApplication?.ticker;
		if (!ticker) return;
		const tick = () => (seconds += ticker.deltaMS / 1000);
		ticker.add(tick);
		return () => ticker.remove(tick);
	});

	const filled = $derived(MUSHROOM.ends + (LENGTH - 2 * MUSHROOM.ends) * (shown.current / 100));
	const drifted = $derived((seconds * DRIFT) % ART.fillWidth);
	const turned = $derived(
		MUSHROOM.rock * Math.sin((2 * Math.PI * seconds) / MUSHROOM.seconds) -
			Math.min(MUSHROOM.most, MUSHROOM.lean * Math.max(0, progress - shown.current)),
	);
</script>

<Container x={props.x} y={props.y} scale={props.width / ART.width}>
	<Sprite key="loadingBarTrack" anchor={0.5} />
	<Container>
		{#each { length: FILLS }, k}
			<Sprite
				key="loadingBarFill"
				anchor={{ x: 0, y: 0.5 }}
				x={LEFT + (k - 1) * ART.fillWidth + drifted}
			/>
		{/each}
		<Rectangle isMask x={LEFT} y={-ART.fillHeight / 2} width={filled} height={ART.fillHeight} />
	</Container>
	<Sprite key="loadingBarFrame" anchor={0.5} />
	<Sprite
		key="loadingBarMushroom"
		anchor={{ x: 0.5, y: 0.9 }}
		x={LEFT + filled}
		y={MUSHROOM.foot}
		rotation={turned}
	/>
</Container>
