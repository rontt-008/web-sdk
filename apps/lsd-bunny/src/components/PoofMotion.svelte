<script lang="ts">
	import { getContextSpine } from 'pixi-svelte';

	// What the puff of smoke's skeleton plays (SymbolPoof): its `poof`, once.
	const spine = getContextSpine();
	spine.state.setAnimation(0, 'poof', false);
	// posed at once: left to its own ticker, it could be drawn a frame before that, showing nothing
	spine.update(0);
</script>
