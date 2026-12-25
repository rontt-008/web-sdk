<script lang="ts" module>
	import type { getContextSpine } from 'pixi-svelte';

	export type Spine = ReturnType<typeof getContextSpine>;
</script>

<script lang="ts">
	import { getContextSpine as contextSpine } from 'pixi-svelte';

	// Hands over the skeleton it is in (a SpineProvider's child), for who moves it itself (FrogWild)
	const props: { onspine: (spine: Spine) => void } = $props();
	props.onspine(contextSpine());
</script>
