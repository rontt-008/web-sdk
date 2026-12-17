<script lang="ts" module>
	import type { UiIconName } from './UiIcon.svelte';

	// the icons the design draws on its keys (its "Game control bar"), in their 24 px box
	const KEY_ICONS = [
		'menu',
		'musicOn',
		'musicOff',
		'soundOn',
		'soundOff',
		'increase',
		'decrease',
		'autoSpin',
		'turbo',
		'spin',
		'stop',
		'menuExit',
	] as const satisfies readonly UiIconName[];

	export const hasKeyIcon = (icon: UiIconName) => (KEY_ICONS as readonly UiIconName[]).includes(icon);
</script>

<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { Container, Graphics } from 'pixi-svelte';

	import UiIcon from './UiIcon.svelte';

	type Props = {
		icon: UiIconName;
		// the design's 24 px box drawn this big
		size: number;
		color: number;
		// the key's face, for the gap cut round the slash of a muted sound
		background: number;
		// degrees (the spin key's arrows turn once each spin)
		rotation?: number;
	};

	const props: Props = $props();

	const BOX = 24;
	const round = { cap: 'round', join: 'round' } as const;

	// [x, y, x, y, ...] as one line
	const line = (g: PIXI.Graphics, points: number[]) => {
		g.moveTo(points[0], points[1]);
		for (let i = 2; i < points.length; i += 2) g.lineTo(points[i], points[i + 1]);
		return g;
	};
	const stroke = (g: PIXI.Graphics, width: number, color = props.color) =>
		g.stroke({ width, color, ...round });

	// a sound's slash, in a gap of the key's face
	const slash = (g: PIXI.Graphics, width: number) => {
		stroke(line(g, [4, 4, 20, 20]), 6.5, props.background);
		stroke(line(g, [4, 4, 20, 20]), width);
	};

	// the two arcs of the design's sync arrows (a 6.6 circle round the middle) and their heads
	const SYNC_ARCS = [
		{ start: Math.atan2(10.85 - 12, 5.5 - 12), end: Math.atan2(7.1 - 12, 16.42 - 12) },
		{ start: Math.atan2(13.15 - 12, 18.5 - 12), end: Math.atan2(16.9 - 12, 7.58 - 12) },
	];
	const SYNC_HEADS = [
		[19.09, 9.5, 18.69, 4.57, 14.14, 9.62],
		[4.91, 14.5, 5.31, 19.43, 9.86, 14.38],
	];

	const draw = (g: PIXI.Graphics) => {
		switch (props.icon) {
			case 'menu':
				for (const y of [6, 12, 18]) stroke(line(g, [4, y, 20, y]), 3);
				break;
			case 'musicOn':
			case 'musicOff':
				stroke(line(g, [9, 18, 9, 5, 21, 3, 21, 16]), 2.75);
				stroke(g.circle(6, 18, 3), 2.75);
				stroke(g.circle(18, 16, 3), 2.75);
				if (props.icon === 'musicOff') slash(g, 2.75);
				break;
			case 'soundOn':
			case 'soundOff': {
				stroke(line(g, [11, 5, 6, 9, 2, 9, 2, 15, 6, 15, 11, 19]).closePath(), 2.75);
				// two waves: arcs of 5 and 10 round a point left of them, 0.775 rad either side
				const spread = Math.atan2(3.5, Math.sqrt(25 - 12.25));
				g.moveTo(15.5, 8.5);
				stroke(g.arc(15.5 - Math.sqrt(25 - 12.25), 12, 5, -spread, spread), 2.75);
				g.moveTo(19, 5);
				stroke(g.arc(19 - Math.sqrt(100 - 49), 12, 10, -spread, spread), 2.75);
				if (props.icon === 'soundOff') slash(g, 2.75);
				break;
			}
			case 'decrease':
				stroke(line(g, [5, 12, 19, 12]), 4);
				break;
			case 'increase':
				stroke(line(g, [12, 5, 12, 19]), 4);
				stroke(line(g, [5, 12, 19, 12]), 4);
				break;
			case 'autoSpin':
				stroke(line(g, [17, 2, 21, 6, 17, 10]), 3);
				g.moveTo(3, 11).lineTo(3, 9).arc(6, 9, 3, Math.PI, Math.PI * 1.5).lineTo(21, 6);
				stroke(g, 3);
				stroke(line(g, [7, 22, 3, 18, 7, 14]), 3);
				g.moveTo(21, 13).lineTo(21, 15).arc(18, 15, 3, 0, Math.PI * 0.5).lineTo(3, 18);
				stroke(g, 3);
				break;
			case 'turbo':
				line(g, [13, 2, 3, 14, 12, 14, 11, 22, 21, 10, 12, 10]).closePath().fill({ color: props.color });
				break;
			case 'spin':
			case 'stop':
				SYNC_ARCS.forEach(({ start, end }, index) => {
					g.moveTo(12 + Math.cos(start) * 6.6, 12 + Math.sin(start) * 6.6);
					stroke(g.arc(12, 12, 6.6, start, end), 3.2);
					line(g, SYNC_HEADS[index]).closePath().fill({ color: props.color });
					stroke(line(g, SYNC_HEADS[index]).closePath(), 1.2);
				});
				break;
			case 'menuExit':
				stroke(line(g, [6, 6, 18, 18]), 4);
				stroke(line(g, [18, 6, 6, 18]), 4);
				break;
		}
	};
</script>

{#if hasKeyIcon(props.icon)}
	<Container scale={props.size / BOX} rotation={((props.rotation ?? 0) * Math.PI) / 180}>
		<Container x={-BOX * 0.5} y={-BOX * 0.5}>
			<Graphics {draw} />
		</Container>
	</Container>
{:else}
	<!-- the UI's own icon for the rest (the menu's pay table, rules, ...) -->
	<UiIcon icon={props.icon} size={props.size} color={props.color} background={props.background} />
{/if}
