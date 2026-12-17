<script lang="ts">
	import { Container } from 'pixi-svelte';
	import { LoadingBar } from 'components-pixi';
	import { MainContainer } from 'components-layout';

	import { getContext } from '../game/context';
	import { loadingBarTheme } from '../game/uiTheme';
	import PressToContinue from './PressToContinue.svelte';
	import StoneText from './StoneText.svelte';

	// A placeholder start screen: the game's name in the stone lettering (StoneText), the UI's loading bar under it while the
	// assets load, then the press text; a press goes straight into the game.

	type Props = {
		onloaded: () => void;
	};

	const props: Props = $props();
	const context = getContext();
</script>

<MainContainer>
	<Container
		x={context.stateLayoutDerived.mainLayout().width * 0.5}
		y={context.stateLayoutDerived.mainLayout().height * 0.45}
	>
		<StoneText
			text="NEW GAME"
			size={100}
			maxWidth={context.stateLayoutDerived.mainLayout().width * 0.9}
		/>
		{#if !context.stateApp.loaded}
			<LoadingBar y={130} width={420} height={26} theme={loadingBarTheme} />
		{/if}
	</Container>
</MainContainer>

{#if context.stateApp.loaded}
	<PressToContinue onpress={() => props.onloaded()} />
{/if}
