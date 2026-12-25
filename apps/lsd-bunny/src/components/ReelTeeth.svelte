<script lang="ts">
	import { Container, SpineProvider } from 'pixi-svelte';

	import { REEL_HEIGHT, getSymbolX } from '../game/constants';
	import TeethMotion from './TeethMotion.svelte';

	// The bunny's teeth eating a reel (art-source/teeth-spine.py), as they are `time` s into it: from the reel's top and
	// its bottom they bite shut on it, chew, and open again (boardPlay playBite). Over all that is on the reels.
	type Props = { reel: number; time: number };
	const props: Props = $props();
</script>

<Container x={getSymbolX(props.reel)} y={REEL_HEIGHT / 2} zIndex={4}>
	<SpineProvider key="teeth"><TeethMotion time={props.time} /></SpineProvider>
</Container>
