<script lang="ts">
	import { MainContainer, OnPressFullScreen } from 'components-layout';
	import { OnHotkey } from 'components-shared';

	import { getContext } from '../game/context';
	import IceText from './IceText.svelte';

	// a press anywhere (or Space) continues; the text at the bottom (in the ice font, IceText) says so
	type Props = {
		onpress: () => void;
		showText?: boolean;
	};

	const props: Props = $props();
	const context = getContext();
</script>

{#if props.showText ?? true}
	<MainContainer alignVertical="bottom">
		<IceText
			anchor={{ x: 0.5, y: 1 }}
			x={context.stateLayoutDerived.mainLayout().width * 0.5}
			y={context.stateLayoutDerived.mainLayout().height * 0.94}
			text="PRESS ANYWHERE TO CONTINUE"
			size={28}
		/>
	</MainContainer>
{/if}
<OnHotkey hotkey="Space" onpress={() => props.onpress()} />
<OnPressFullScreen onpress={() => props.onpress()} />
