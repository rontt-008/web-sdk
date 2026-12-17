<script lang="ts">
	import { stateUi } from 'state-shared';

	import UiButton from './UiButton.svelte';
	import type { UiButtonOptions } from '../types';
	import { getContext } from '../context';
	import { UI_BASE_SIZE } from '../constants';

	const props: UiButtonOptions = $props();
	const context = getContext();
	const sizes = { width: UI_BASE_SIZE, height: UI_BASE_SIZE };

	const onpress = () => {
		context.eventEmitter.broadcast({ type: 'soundPressGeneral' });
		stateUi.menuOpen = false;
	};
</script>

<UiButton {...props} {sizes} {onpress} icon="menuExit" />
