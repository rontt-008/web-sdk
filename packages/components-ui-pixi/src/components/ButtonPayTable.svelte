<script lang="ts">
	import { stateModal } from 'state-shared';

	import UiButton from './UiButton.svelte';
	import type { UiButtonOptions } from '../types';
	import { getContext } from '../context';
	import { UI_BASE_SIZE } from '../constants';

	const props: UiButtonOptions = $props();
	const context = getContext();
	const sizes = { width: UI_BASE_SIZE * 1.3, height: UI_BASE_SIZE * 1.3 };

	const onpress = () => {
		context.eventEmitter.broadcast({ type: 'soundPressGeneral' });
		stateModal.modal = { name: 'payTable' };
	};
</script>

<UiButton {...props} {sizes} {onpress} icon="payTable" variant="light" />
