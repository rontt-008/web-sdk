<script lang="ts">
	import { onMount } from 'svelte';
	import { Tween } from 'svelte/motion';

	import { CanvasResolution, EnablePixiExtension } from 'components-pixi';
	import { EnableHotkey } from 'components-shared';
	import { MainContainer, OnPressFullScreen } from 'components-layout';
	import { App, Container } from 'pixi-svelte';
	import { stateModal } from 'state-shared';

	import { UI, UiGameName } from 'components-ui-pixi';
	import { GameVersion, Modals } from 'components-ui-html';

	import { getContext } from '../game/context';
	import { uiTheme, uiHtmlTheme } from '../game/uiTheme';
	import { setBetModeMeta, BONUS_COLORS } from '../game/betModes';
	import BonusArt from './BonusArt.svelte';
	import EnableGameActor from './EnableGameActor.svelte';
	import ResumeBet from './ResumeBet.svelte';
	import RoomLogo from './RoomLogo.svelte';
	import Background from './Background.svelte';
	import LoadingScreen from './LoadingScreen.svelte';
	import Bait from './Bait.svelte';
	import BoardFrame from './BoardFrame.svelte';
	import Board from './Board.svelte';
	import BoardHud from './BoardHud.svelte';
	import BoardFx from './BoardFx.svelte';
	import BonusSmoke from './BonusSmoke.svelte';
	import BonusStart from './BonusStart.svelte';
	import Bunny from './Bunny.svelte';
	import CloudBunny from './CloudBunny.svelte';
	import ThrownSymbol from './ThrownSymbol.svelte';
	import WildBunnies from './WildBunnies.svelte';
	import WinCloud from './WinCloud.svelte';
	import TotalWin from './TotalWin.svelte';
	import TotalWinPress from './TotalWinPress.svelte';
	import { boardPlay, bunnyReleased } from '../game/boardPlay.svelte';
	import { bait } from '../game/bait.svelte';
	import { cheer } from '../game/cheer.svelte';
	import { payout } from '../game/payout.svelte';
	import { bonusSmoke, bunnyPose, cloudBunnyPose } from '../game/bonusSmoke.svelte';

	const context = getContext();
	// the bunny beside the board on wide screens (stateGame bunnyLayout)
	const bunny = $derived(context.stateGameDerived.bunnyLayout());
	// and as the free spins come: on its way to its cloud, and the cloud, which it rides through them
	const standing = $derived(bunnyPose());
	const cloud = $derived(cloudBunnyPose());

	// the boosts and the bonus buy in the menus
	setBetModeMeta();

	// the UI bar fades out under the buy bonus menu and its confirm dialog: the menu's own balance and
	// bet panel takes its place
	const buyMenuOpen = $derived(
		['buyBonus', 'buyBonusConfirm'].includes(stateModal.modal?.name ?? ''),
	);
	const uiAlpha = new Tween(1, { duration: 200 });
	$effect(() => {
		uiAlpha.target = buyMenuOpen ? 0 : 1;
	});

	context.eventEmitter.subscribeOnMount({
		buyBonusConfirm: () => {
			stateModal.modal = { name: 'buyBonusConfirm' };
		},
	});

	onMount(() => (context.stateLayout.showLoadingScreen = true));
</script>

<!-- LSD Bunny: 6 reels of 2 to 7 symbols in the cloud frame, wins tumbling, free spins in which the 3 to 6 FS
	 that started them say what the multipliers do (BoardHud shows the ways and the free spins); the bunny beside it on wide
	 screens (and the logo on the wall at its other side: RoomLogo), throwing a symbol onto the board that turns every symbol of the kind it hits into it
	 (ThrownSymbol: its flight and the ring where it lands), taking a bite as a carrot lands (its teeth eat the
	 carrot's reel: ReelTeeth, a whole reel of wilds then: WildReel), dancing as wins count up and going crazy as a good one
	 is all there (BunnyCheer), its eyes flashing as multipliers land (they
	 pop like balloons and fly to the frame's top right cloud and multiply the spin's win at its end:
	 BoardHud, BoardFx; the symbols idle, land and hit as skeletons, a wild going crazy; winners go up in smoke, and
	 what they pay gathers on a cloud: WinCloud). Once two FS are
	 down the reels still to come wait empty and lit, dropping their symbols one by one (Bait). As the free spins
	 come the bong's smoke fills the board, the bonus's name in it, then goes to the bunny as the cloud he
	 rides through them (BonusSmoke, CloudBunny); as they end what they won comes on smoke out of that cloud
	 (TotalWin). And
	 the user's Bet Panel design's bar and menus (uiTheme). No sound yet. -->
<App>
	<EnableHotkey />
	<EnableGameActor />
	<EnablePixiExtension />
	<!-- drawn at 2x on 1x screens, or the bar's keys are stepped at the edges (as in New Game) -->
	<CanvasResolution min={2} />

	<Background />

	{#if context.stateLayout.showLoadingScreen}
		<LoadingScreen onloaded={() => (context.stateLayout.showLoadingScreen = false)} />
	{:else}
		<ResumeBet />

		<!-- the bunny stands in front of the board and its frame, what he throws in front of him (their zIndex) -->
		<MainContainer>
			<RoomLogo />
			{#if bunny.shown && standing.shown}
				<Bunny
					x={bunny.x + standing.x}
					y={bunny.y}
					scale={bunny.scale}
					flip
					shadow
					throws={boardPlay.throws}
					holding={boardPlay.holding}
					glows={boardPlay.glows}
					bites={boardPlay.bites}
					cheers={cheer}
					lift={standing.lift}
					squash={standing.squash}
					zIndex={1}
					jumps={bonusSmoke.jumps}
					drops={bonusSmoke.drops}
					dropping={bonusSmoke.off !== null}
					onrelease={bunnyReleased}
				/>
			{/if}
			{#if bunny.shown && cloud}
				<CloudBunny
					x={cloud.x}
					y={cloud.y}
					scale={cloud.scale}
					alone={cloud.alone}
					floor={bunny.y}
					zIndex={1}
					throws={boardPlay.throws}
					holding={boardPlay.holding}
					glows={boardPlay.glows}
					bites={boardPlay.bites}
					cheers={cheer}
					lands={bonusSmoke.lands}
					onrelease={bunnyReleased}
				/>
			{/if}
			<BoardFrame />
			<Bait />
			<Board />
			<BoardFrame front />
			<WildBunnies />
			<BoardFx />
			<BoardHud />
			<WinCloud />
			<ThrownSymbol />
			<TotalWin />
			<BonusSmoke />
		</MainContainer>

		<!-- a press anywhere but on the bar (over it) skips the bait or hurries a win, as the spin button does -->
		{#if bait.since !== null || payout.showing}
			<OnPressFullScreen
				onpress={() => context.eventEmitter.broadcast({ type: 'stopButtonClick' })}
			/>
		{/if}

		<Container alpha={uiAlpha.current}>
			<UI theme={uiTheme}>
				{#snippet gameName()}
					<UiGameName name="LSD BUNNY" />
				{/snippet}
				<!-- no logo in the corner, as in the other games -->
				{#snippet logo()}{/snippet}
			</UI>
		</Container>

		<BonusStart />
		<TotalWinPress />
	{/if}
</App>

<!-- the menus as the bar's design, the buy bonus menu's cards its wide ones; a replay's card waits for the loading screen to be pressed -->
<Modals
	theme={uiHtmlTheme}
	hideReplayCard={context.stateLayout.showLoadingScreen}
	bonusCardLayout="wide"
	bonusColors={BONUS_COLORS}
>
	{#snippet version()}
		<GameVersion version="0.0.0" />
	{/snippet}
	{#snippet bonusArt(betModeData)}
		<BonusArt {betModeData} />
	{/snippet}
</Modals>
