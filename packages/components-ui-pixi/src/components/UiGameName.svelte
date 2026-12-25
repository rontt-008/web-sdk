<script lang="ts">
	import { SvelteDate } from 'svelte/reactivity';

	import { Text, REM } from 'pixi-svelte';
	import { UI_FONT_FAMILY } from 'constants-shared/fonts';
	import { WHITE } from 'constants-shared/colors';

	type Props = {
		name: string;
		// the font size in px (REM * 1.5 when not given): smaller on phones
		size?: number;
		// a thin outline in this colour, for a bright background (none when not given)
		outline?: number;
	};

	const props: Props = $props();
	const reactiveDate = new SvelteDate();
	const clock = $derived(
		reactiveDate.toLocaleTimeString('en-US', {
			hour: 'numeric',
			minute: 'numeric',
			hour12: false,
		}),
	);
	const size = $derived(props.size ?? REM * 1.5);
	const textProps = $derived({
		style: {
			fontFamily: UI_FONT_FAMILY,
			fontSize: size,
			fontWeight: '600' as const,
			lineHeight: (size * 4) / 3,
			fill: WHITE,
			...(props.outline === undefined
				? {}
				: { stroke: { color: props.outline, width: size / 6, join: 'round' as const } }),
		},
	});

	let clockSizes = $state({ width: 0, height: 0 });

	$effect(() => {
		const interval = setInterval(() => {
			reactiveDate.setTime(Date.now());
		}, 1000);

		return () => {
			clearInterval(interval);
		};
	});
</script>

<Text text={clock} onresize={(value) => (clockSizes = value)} {...textProps} />
<Text text={props.name} x={clockSizes.width + (size * 5) / 24} {...textProps} />
