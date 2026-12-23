<script lang="ts">
	import { MainContainer, OnPressFullScreen } from 'components-layout';
	import { OnHotkey } from 'components-shared';
	import { Text } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { FONT_FAMILY } from '../game/constants';

	type Props = {
		onpress: () => void;
	};

	const props: Props = $props();
	const context = getContext();

	// "press anywhere to continue" at the bottom, in the game's font and the UI's cream (a press or the
	// space bar goes on)
	const FONT_SIZE = 40;
	const BOTTOM_GAP = 60;

	const main = $derived(context.stateLayoutDerived.mainLayout());
</script>

<MainContainer alignVertical="bottom">
	<Text
		anchor={0.5}
		x={main.width * 0.5}
		y={main.height - BOTTOM_GAP - FONT_SIZE * 0.6}
		text="PRESS ANYWHERE TO CONTINUE"
		style={{
			fontFamily: FONT_FAMILY,
			fontSize: FONT_SIZE,
			fill: 0xf1ece1,
			stroke: { color: 0x0a0a0c, width: 6, join: 'round' },
			wordWrap: true,
			wordWrapWidth: main.width * 0.92,
			align: 'center',
		}}
	/>
</MainContainer>
<OnHotkey hotkey="Space" onpress={() => props.onpress()} />
<OnPressFullScreen onpress={() => props.onpress()} />
