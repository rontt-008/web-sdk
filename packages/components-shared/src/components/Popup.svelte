<script lang="ts">
	import { blur } from 'svelte/transition';
	import { onMount, type Snippet } from 'svelte';

	import { waitForTimeout } from 'utils-shared/wait';

	import OnHotkey from './OnHotkey.svelte';

	type Props = {
		children: Snippet;
		zIndex: number;
		persistent?: boolean;
		// false: no close button in the corner, for content that has its own (it still closes on a
		// press outside it and on Escape)
		closeButton?: boolean;
		onclose: () => void;
	};

	const props: Props = $props();

	const zIndexInternal = {
		topLayer: 2,
		clickToCloseLayer: 2,
		closeButton: 101,
		contentLayer: 100,
	};

	const closeModal = () => (props.persistent ? undefined : props.onclose());

	let disabled = $state(true);

	onMount(async () => {
		await waitForTimeout(300);

		disabled = false;
	});
</script>

<OnHotkey hotkey="Escape" onpress={closeModal} />

<div class="pop-up-wrap" class:disabled style={`z-index: ${props.zIndex};`}>
	<div class="blur-layer"></div>
	<div
		class="top-layer"
		style="--zIndex: {zIndexInternal.topLayer}"
		in:blur={{ duration: 300, opacity: 0 }}
	>
		<div
			tabindex={0}
			class="click-to-close-layer"
			onclick={closeModal}
			onkeypress={closeModal}
			role="button"
			style="--zIndex: {zIndexInternal.clickToCloseLayer}"
		></div>

		{#if !props.persistent && props.closeButton !== false}
			<div class="close-button-wrap" style="--zIndex: {zIndexInternal.closeButton}">
				<!-- the × drawn rather than typed, so it sits in the middle of the button in any font -->
				<button class="close-button" data-test="close-button" aria-label="close" onclick={closeModal}>
					<svg class="close-icon" viewBox="0 0 16 16" aria-hidden="true">
						<path d="M3.5 3.5l9 9M12.5 3.5l-9 9" />
					</svg>
				</button>
			</div>
		{/if}
		{@render props.children()}
	</div>
</div>

<style lang="scss">
	/* the --ui-* colours come from components-ui-html's theme when the popup is inside its <Modals> */
	.pop-up-wrap {
		font-family: var(--ui-font, 'proxima-nova', system-ui, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif);
		touch-action: manipulation;
		color: var(--ui-text, white);
		position: fixed;
		left: 0;
		top: 0;
		bottom: 0;
		right: 0;

		display: flex !important;
		justify-content: center;
		align-items: center;
		/* content scaled down to fit still takes its full size in the layout */
		overflow: hidden;

		/* its first 300 ms: no taps, so the tap that opened it can't also press what is now under the finger
		   (a phone sends a click after the touch ends, onto the popup; the user's bet went down a level as
		   the bonus menu opened, its dock's - key where the buy key had been, 2026-12-21). Everything in it
		   too: parts of it switch taps back on (pointer-events: auto), which undid this */
		&.disabled,
		&.disabled :global(*) {
			pointer-events: none !important;
		}
	}

	.blur-layer {
		position: absolute;
		left: 0;
		top: 0;
		bottom: 0;
		right: 0;
		background: var(--ui-backdrop, rgba(0, 0, 0, 0.5));
		/* components-ui-html's theme can make it lighter (backdropBlur) */
		backdrop-filter: blur(var(--ui-backdrop-blur, 30px));
		-webkit-backdrop-filter: blur(var(--ui-backdrop-blur, 30px));
	}

	.top-layer {
		width: 100%;
		height: 100%;
		z-index: var(--zIndex);
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
	}

	.click-to-close-layer {
		z-index: var(--zIndex);

		position: absolute;
		width: 100%;
		height: 100%;
	}

	.close-button-wrap {
		position: absolute;
		top: 1rem;
		right: 1rem;
		z-index: var(--zIndex);
	}

	.close-button {
		cursor: pointer;
		display: flex;
		align-items: center;
		justify-content: center;
		padding: 0;
		color: var(--ui-control-text, white);
		background: var(--ui-control-bg, transparent);
		border: var(--ui-control-border, none);
		border-radius: 50%;
		width: 2.75rem;
		height: 2.75rem;
		transition:
			transform 120ms ease,
			background 120ms ease;

		&:hover {
			background: var(--ui-control-bg-hovered, transparent);
			transform: scale(1.06);
		}

		&:active {
			transform: scale(0.95);
		}
	}

	.close-icon {
		display: block;
		width: 1.2rem;
		height: 1.2rem;
		fill: none;
		stroke: currentColor;
		stroke-width: 2.6;
		stroke-linecap: round;
	}
</style>
