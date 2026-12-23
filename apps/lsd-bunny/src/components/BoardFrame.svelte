<script lang="ts">
	import { Sprite } from 'pixi-svelte';

	import { FRAME } from '../game/constants';
	import BoardContainer from './BoardContainer.svelte';

	type Props = {
		// the clouds only, drawn over the reels
		front?: boolean;
	};

	const props: Props = $props();
</script>

<!-- the user's cloud frame round its swirl panel, the reels filling the panel (constants GRID_ART): the
	 whole picture under the reels, and its clouds again over them (`front`), so the symbols tuck under
	 the rounded corners and the swirls at the sides -->
<BoardContainer>
	<Sprite key={props.front ? 'gridFront' : 'grid'} x={FRAME.x} y={FRAME.y} scale={FRAME.scale} />
</BoardContainer>
