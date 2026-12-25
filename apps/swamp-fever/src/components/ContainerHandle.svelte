<script lang="ts" module>
	import type { getContextParent } from 'pixi-svelte';

	export type Holder = ReturnType<typeof getContextParent>['parent'];
</script>

<script lang="ts">
	import { getContextParent as contextParent } from 'pixi-svelte';

	// Hands over the container it is in (a Container's child), for who moves it itself (FrogWild)
	const props: { oncontainer: (container: Holder) => void } = $props();
	props.oncontainer(contextParent().parent);
</script>
