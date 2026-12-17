<script lang="ts">
	import type { Snippet } from 'svelte';

	import { Popup } from 'components-shared';
	import { zIndex } from 'constants-shared/zIndex';
	import { stateModal } from 'state-shared';

	import BaseTitle from './BaseTitle.svelte';
	import BaseContent from './BaseContent.svelte';
	import BaseScrollable from './BaseScrollable.svelte';

	type Props = {
		// the game's rules: how its features work, its RTP and max win; a placeholder when left out
		content?: Snippet;
		children: Snippet;
	};

	const props: Props = $props();
</script>

{#if stateModal.modal?.name === 'gameRules'}
	<!-- the solid panel's own backdrop and blur (theme panel.solidBackdrop/solidBackdropBlur, else the
	     other menus'); left out of the theme altogether, the popup's defaults -->
	<div class="rules-backdrop">
		<Popup zIndex={zIndex.modal} onclose={() => (stateModal.modal = null)}>
			<BaseContent maxWidth="80%" solid>
				<BaseScrollable type="column">
					{#if props.content}
						<!-- at the top of the rules, scrolling away with them -->
						<BaseTitle>GAME RULES</BaseTitle>
						{@render props.content()}
					{:else}
						<span>ADD YOUR GAME RULES</span>
					{/if}
					{@render props.children()}
				</BaseScrollable>
			</BaseContent>
		</Popup>
	</div>
{/if}

<style>
	.rules-backdrop {
		display: contents;
		--ui-backdrop: var(--ui-backdrop-solid);
		--ui-backdrop-blur: var(--ui-backdrop-blur-solid);
	}
</style>
