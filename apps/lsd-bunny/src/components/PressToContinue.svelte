<script lang="ts">
	import { MainContainer, OnPressFullScreen } from 'components-layout';
	import { OnHotkey } from 'components-shared';

	import { getContext } from '../game/context';
	import GameText from './GameText.svelte';

	type Props = {
		onpress: () => void;
	};

	const props: Props = $props();
	const context = getContext();

	// "press anywhere to continue" at the bottom, in the game's font (a press or the space bar goes on)
	const SIZE = 42;
	const BOTTOM_GAP = 60;

	const main = $derived(context.stateLayoutDerived.mainLayout());
</script>

<MainContainer alignVertical="bottom">
	<GameText
		x={main.width * 0.5}
		y={main.height - BOTTOM_GAP - SIZE * 0.5}
		text="PRESS ANYWHERE TO CONTINUE"
		size={SIZE}
		maxWidth={main.width * 0.92}
	/>
</MainContainer>
<OnHotkey hotkey="Space" onpress={() => props.onpress()} />
<OnPressFullScreen onpress={() => props.onpress()} />
