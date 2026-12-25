<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { AlphaFilter } from 'pixi.js';
	import { Container, type ContainerProps } from 'pixi-svelte';

	// Fades in as it comes up, and out and in as `show` changes, as components-pixi's FadeContainer does,
	// but all that is in it as one picture: where things lie over each other (the logo's parts, the loading
	// bar's) the ones under don't show through. (A container's alpha fades each thing in it on its own.)
	type Props = ContainerProps & { show: boolean; oncomplete?: () => void };
	const { show, oncomplete, children, ...rest }: Props = $props();

	const alpha = new Tween(0);
	$effect(() => {
		alpha.set(show ? 1 : 0).then(() => oncomplete?.());
	});

	// only while it fades: all there, it is drawn as it is
	const fade = new AlphaFilter({ alpha: 0, resolution: 'inherit' });
	const FADING = [fade];
	const THERE: AlphaFilter[] = [];
	const filters = $derived(alpha.current < 1 ? FADING : THERE);
	$effect(() => {
		fade.alpha = alpha.current;
	});
</script>

{#if show || alpha.current > 0}
	<Container {...rest} {filters}>
		{@render children()}
	</Container>
{/if}
