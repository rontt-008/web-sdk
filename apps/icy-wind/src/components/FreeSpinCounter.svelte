<script lang="ts" module>
	export type EmitterEventFreeSpinCounter =
		| { type: 'freeSpinCounterShow' }
		| { type: 'freeSpinCounterHide' }
		| { type: 'freeSpinCounterUpdate'; current?: number; total?: number };
</script>

<script lang="ts">
	import { MainContainer } from 'components-layout';
	import { FadeContainer } from 'components-pixi';
	import { Container, Sprite } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { FREE_SPIN_COUNTER_ROWS, SYMBOL_SIZE } from '../game/constants';
	import IceText from './IceText.svelte';

	// The free spins counter, in the bonus: the user's ice panel (the user, 2026-12-03: "add this, in the
	// bonus this has the free spin counter"; art-source/fs-counter.py) left of the board's frame, level
	// with its top (on wide screens under the logo at the top left instead, Logo), FREE SPINS / n OF m in
	// the ice font (IceText) on its blue inside.
	// FREE_SPIN_COUNTER_ROWS symbols wide ("make the spin counter bigger": it was 1.9); the board leaves
	// it room on wide screens (stateGame FREE_SPINS_ROOM), and where the screen is too narrow for it, it
	// is drawn smaller, its right end kept by the frame and its left end MARGIN in from the screen's.
	// Its text ("make spin counter text bigger": it was 0.22 and 0.32 symbols tall) fills the inside.

	const context = getContext();
	// the picture's width / height, and its blue inside (fractions of it), as fs-counter.py prints them
	const PICTURE = {
		aspect: 1.653,
		inside: { left: 0.0622, top: 0.1182, right: 0.9332, bottom: 0.9039 },
	};
	const PANEL = {
		width: SYMBOL_SIZE * FREE_SPIN_COUNTER_ROWS,
		height: (SYMBOL_SIZE * FREE_SPIN_COUNTER_ROWS) / PICTURE.aspect,
	};
	const INSIDE = {
		x: PANEL.width * ((PICTURE.inside.left + PICTURE.inside.right) / 2),
		y: PANEL.height * PICTURE.inside.top,
		width: PANEL.width * (PICTURE.inside.right - PICTURE.inside.left),
		height: PANEL.height * (PICTURE.inside.bottom - PICTURE.inside.top),
	};
	// the lines' capitals' heights and their middles (of the inside's height), at most WIDE of its width
	const TEXT = {
		title: { size: SYMBOL_SIZE * 0.32, y: 0.3 },
		count: { size: SYMBOL_SIZE * 0.5, y: 0.69 },
		wide: 0.94,
	};
	const GAP = SYMBOL_SIZE * 0.2;
	const MARGIN = SYMBOL_SIZE * 0.12;
	// where the logo is shown at the top left (wide screens, Logo), it goes below it, centred under it,
	// this far down from the logo's bottom
	const UNDER_LOGO = SYMBOL_SIZE * 0.2;
	const position = $derived.by(() => {
		const board = context.stateGameDerived.boardLayout();
		const main = context.stateLayoutDerived.mainLayout();
		const canvas = context.stateLayoutDerived.canvasSizes();
		const logo = context.stateGameDerived.logoLayout();
		const right = context.stateGameDerived.boardFrameLayout().x - GAP;
		const screenLeft = main.width / 2 - canvas.width / 2 / main.scale + MARGIN;
		const scale = Math.max(0, Math.min(1, (right - screenLeft) / PANEL.width));
		if (logo.shown) {
			return {
				x: logo.middle - (PANEL.width * scale) / 2,
				y: logo.bottom + UNDER_LOGO,
				scale,
			};
		}
		return {
			x: right - PANEL.width * scale,
			y: board.y - board.height * 0.5 * board.scale,
			scale,
		};
	});

	let show = $state(false);
	let current = $state(0);
	let total = $state(0);

	context.eventEmitter.subscribeOnMount({
		freeSpinCounterShow: () => (show = true),
		freeSpinCounterHide: () => (show = false),
		freeSpinCounterUpdate: (emitterEvent) => {
			if (emitterEvent.current !== undefined) current = emitterEvent.current;
			if (emitterEvent.total !== undefined) total = emitterEvent.total;
		},
	});
</script>

<MainContainer>
	<FadeContainer {show} x={position.x} y={position.y}>
		<Container scale={position.scale}>
			<Sprite key="freeSpinCounter" {...PANEL} />
			<IceText
				x={INSIDE.x}
				y={INSIDE.y + INSIDE.height * TEXT.title.y}
				text="FREE SPINS"
				size={TEXT.title.size}
				maxWidth={INSIDE.width * TEXT.wide}
			/>
			<IceText
				x={INSIDE.x}
				y={INSIDE.y + INSIDE.height * TEXT.count.y}
				text={`${current} OF ${total}`}
				size={TEXT.count.size}
				maxWidth={INSIDE.width * TEXT.wide}
			/>
		</Container>
	</FadeContainer>
</MainContainer>
