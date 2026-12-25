<script lang="ts" module>
	type Point = { x: number; y: number };
	/** From his mouth to `tip`, as big as his head (1: at rest, in his skeleton's units), or put away */
	export type DrawTongue = (tongue?: { mouth: Point; tip: Point; scale: number }) => void;
</script>

<script lang="ts">
	import { NineSliceSprite, type Texture } from 'pixi.js';
	import { getContextParent as contextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { FROG_STEAL } from '../game/constants';

	// The tongue of the frog by the board: the user's (2026-12-23: "use this as the frogs tongue"; art-source/frog-tongue.py).
	// Only its even strip stretches to what he is after: its round tip, and its root in his mouth, stay as they are. (The frog
	// WILD's: FrogWildTongue.)
	// Hands over what draws it, for who moves it (FrogSteal)
	type Props = { ondraw: (draw: DrawTongue) => void };
	const props: Props = $props();

	const context = getContext();
	const { width, back, picture } = FROG_STEAL.tongue;
	const sprite = new NineSliceSprite({
		texture: context.stateApp.loadedAssets.mascotTongue as Texture,
		leftWidth: picture.root,
		rightWidth: picture.tip,
		topHeight: 0,
		bottomHeight: 0,
		anchor: { x: 0, y: picture.middle },
		visible: false,
	});
	contextParent().addToParent(sprite);

	props.ondraw((tongue) => {
		const x = tongue ? tongue.tip.x - tongue.mouth.x : 0;
		const y = tongue ? tongue.tip.y - tongue.mouth.y : 0;
		const long = Math.hypot(x, y);
		sprite.visible = long > 0;
		if (!tongue || !long) return;
		// its picture's px past his mouth and past the tip, and at least between the two: shorter than that, all of it is
		// smaller
		const past = back + picture.past;
		const least = picture.root + picture.tip - past;
		const size = Math.min((tongue.scale * width) / picture.thick, long / least);
		sprite.width = long / size + past;
		// (the light on it stays on its upper side)
		sprite.scale.set(size, x < 0 ? -size : size);
		sprite.rotation = Math.atan2(y, x);
		const behind = (back * size) / long;
		sprite.position.set(tongue.mouth.x - x * behind, tongue.mouth.y - y * behind);
	});
</script>
