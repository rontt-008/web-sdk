<script lang="ts" module>
	// the letters, their outlines, their marks on the box and the shine on them
	const LETTERING = /^(lit_|socket2?_|shine\d_)?([SUNOB]|[repus]2)(_ring)?$/;
	const HIT_MIX = 0.1;
</script>

<script lang="ts">
	import { untrack } from 'svelte';
	import { getContextSpine } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	// A free spins symbol's skeleton (art-source/fs-spine.py) as nothing but its chest, without its lettering (Celebration): it bursts
	// open, its `hit`, each time `bursts` goes up and as it comes up, and idles between, at the game's speed.
	type Props = { bursts: number };

	const props: Props = $props();
	const spine = getContextSpine();
	const { state, skeleton } = spine;

	const letters = skeleton.slots.filter(({ data }) => LETTERING.test(data.name));
	spine.beforeUpdateWorldTransforms = () => {
		for (const slot of letters) slot.setAttachment(null);
	};

	$effect(() => {
		void props.bursts;
		untrack(() => {
			state.timeScale = stateBetDerived.timeScale();
			const open = !!state.getCurrent(0);
			state.setAnimation(0, 'hit', false).mixDuration = open ? HIT_MIX : 0;
			state.addAnimation(0, 'idle', true, 0);
			if (!open) spine.update(0);
		});
	});
</script>
