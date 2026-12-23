<script lang="ts">
	import { Text } from 'pixi-svelte';
	import { FadeContainer, LoadingBar } from 'components-pixi';
	import { MainContainer } from 'components-layout';

	import { getContext } from '../game/context';
	import { FONT_FAMILY } from '../game/constants';
	import { loadingBarTheme } from '../game/uiTheme';
	import PressToContinue from './PressToContinue.svelte';

	type Props = {
		onloaded: () => void;
	};

	const props: Props = $props();
	const context = getContext();

	// The start screen: the game's name a little above the middle, the loading bar in the UI's colours
	// under it while it loads, then "press anywhere to continue". A press fades it out and the game
	// comes in. (A logo and info cards, as Crystal Hollows' start screen has, can come later.)
	const TITLE = { y: 0.42, fontSize: 130, outline: 12, maxWidth: 0.9 };
	const BAR = { width: 420, height: 22, gap: 110 };

	let leaving = $state(false);

	const main = $derived(context.stateLayoutDerived.mainLayout());
</script>

<FadeContainer show={!leaving} oncomplete={() => leaving && props.onloaded()}>
	<MainContainer>
		<Text
			anchor={0.5}
			x={main.width / 2}
			y={main.height * TITLE.y}
			text="LSD BUNNY"
			style={{
				fontFamily: FONT_FAMILY,
				fontSize: TITLE.fontSize,
				fill: 0xffffff,
				stroke: { color: 0x0a0a0c, width: TITLE.outline, join: 'round' },
				dropShadow: { color: 0x000000, alpha: 0.6, angle: Math.PI / 2, distance: 8, blur: 0 },
				wordWrap: true,
				wordWrapWidth: main.width * TITLE.maxWidth,
				align: 'center',
			}}
		/>
		<!-- (the bar is drawn round its middle) -->
		<FadeContainer
			show={!context.stateApp.loaded}
			x={main.width / 2}
			y={main.height * TITLE.y + BAR.gap}
		>
			<LoadingBar width={BAR.width} height={BAR.height} theme={loadingBarTheme} />
		</FadeContainer>
	</MainContainer>
</FadeContainer>

<FadeContainer show={!leaving && context.stateApp.loaded}>
	<PressToContinue onpress={() => (leaving = true)} />
</FadeContainer>
