<script lang="ts">
	import { onMount } from 'svelte';
	import { stateBetDerived } from 'state-shared';

	import { getContext } from '../game/context';
	import GameText, { type TextColor } from './GameText.svelte';

	// A win screen's name (BigWin, FreeSpinOutro) in the game's lettering, set on an arc, each letter bobbing on the water after the one
	// before it. Drawn round (0, 0), the middle of the letter in the middle.
	type Props = { text: string; size: number; maxWidth: number; color: TextColor };

	const props: Props = $props();
	const context = getContext();

	// (in capitals and radians; `after`: how far behind the line's middle its end is in the bob)
	const ARC = { down: 0.2, turn: 0.1 };
	const BOB = { rate: 2.6, y: 0.045, turn: 0.025, after: 2.4 };

	let time = $state(0);
	onMount(() => {
		const ticker = context.stateApp.pixiApplication?.ticker;
		const tick = ({ deltaMS }: { deltaMS: number }) => {
			time += (deltaMS / 1000) * stateBetDerived.timeScale();
		};
		ticker?.add(tick);
		return () => ticker?.remove(tick);
	});

	const move = (place: number) => {
		const phase = time * BOB.rate - place * BOB.after;
		return {
			y: ARC.down * place * place + BOB.y * Math.sin(phase),
			rotation: ARC.turn * place + BOB.turn * Math.cos(phase),
		};
	};
</script>

<GameText
	text={props.text}
	size={props.size}
	maxWidth={props.maxWidth}
	color={props.color}
	{move}
/>
