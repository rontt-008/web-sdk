<script lang="ts">
	import { MainContainer, OnPressFullScreen } from 'components-layout';
	import { OnHotkey } from 'components-shared';

	import { getContext } from '../game/context';
	import SwampText from './SwampText.svelte';

	// A press anywhere (or Space) goes on; the text at the bottom (SwampText) says so.

	type Props = {
		onpress: () => void;
	};

	const props: Props = $props();
	const context = getContext();
	const main = $derived(context.stateLayoutDerived.mainLayout());
</script>

<MainContainer alignVertical="bottom">
	<SwampText
		x={main.width * 0.5}
		y={main.height - 40}
		anchor={{ x: 0.5, y: 1 }}
		text="PRESS ANYWHERE TO CONTINUE"
		size={40}
		maxWidth={main.width * 0.92}
	/>
</MainContainer>
<OnHotkey hotkey="Space" onpress={() => props.onpress()} />
<OnPressFullScreen onpress={() => props.onpress()} />
