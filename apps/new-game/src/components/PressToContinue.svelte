<script lang="ts">
	import { MainContainer, OnPressFullScreen } from 'components-layout';
	import { OnHotkey } from 'components-shared';

	import { getContext } from '../game/context';
	import StoneText from './StoneText.svelte';

	// A press anywhere (or Space) goes on; the stone lettering (StoneText) says so at the bottom, unless hidden
	// (small wins).

	type Props = {
		onpress: () => void;
		hideText?: boolean;
	};

	const props: Props = $props();
	const context = getContext();
</script>

{#if !props.hideText}
	<MainContainer alignVertical="bottom">
		<StoneText
			anchor={{ x: 0.5, y: 1 }}
			x={context.stateLayoutDerived.mainLayout().width * 0.5}
			y={context.stateLayoutDerived.mainLayout().height - 40}
			text="PRESS ANYWHERE TO CONTINUE"
			size={34}
			maxWidth={context.stateLayoutDerived.mainLayout().width * 0.92}
		/>
	</MainContainer>
{/if}
<OnHotkey hotkey="Space" onpress={() => props.onpress()} />
<OnPressFullScreen onpress={() => props.onpress()} />
