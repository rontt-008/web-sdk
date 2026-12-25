<script lang="ts">
	import { FadeContainer } from 'components-pixi';
	import { MainContainer } from 'components-layout';

	import { getContext } from '../game/context';
	import FadeAsOne from './FadeAsOne.svelte';
	import LoadingBar from './LoadingBar.svelte';
	import Logo from './Logo.svelte';
	import PressToContinue from './PressToContinue.svelte';

	type Props = {
		onloaded: () => void;
	};

	const props: Props = $props();
	const context = getContext();

	// The start screen: the user's logo (Logo) a little above the middle, coming in part by part and then
	// floating, the loading bar in the same crayon (LoadingBar) under it while the game loads, then "press
	// anywhere to continue". A press fades it out and the game comes in. (Info cards, as Crystal Hollows'
	// start screen has, can come later.)
	// The logo: how big what shows of its picture is (px, round its middle), at most `fill` of the screen's
	// width and `tall` of its height, its middle `y` down it; the bar's middle is `gap` under it
	const LOGO = { width: 1682, height: 845, fill: 0.88, tall: 0.54, y: 0.4 };
	const BAR = { width: 500, gap: 60 };

	let leaving = $state(false);

	const main = $derived(context.stateLayoutDerived.mainLayout());
	const logo = $derived({
		x: main.width / 2,
		y: main.height * LOGO.y,
		scale: Math.min((main.width * LOGO.fill) / LOGO.width, (main.height * LOGO.tall) / LOGO.height),
	});
</script>

<FadeAsOne show={!leaving} oncomplete={() => leaving && props.onloaded()}>
	<MainContainer>
		<FadeAsOne
			show={!context.stateApp.loaded}
			x={logo.x}
			y={logo.y + (LOGO.height / 2) * logo.scale + BAR.gap}
		>
			<LoadingBar width={BAR.width} />
		</FadeAsOne>
		<Logo {...logo} />
	</MainContainer>
</FadeAsOne>

<FadeContainer show={!leaving && context.stateApp.loaded}>
	<PressToContinue onpress={() => (leaving = true)} />
</FadeContainer>
