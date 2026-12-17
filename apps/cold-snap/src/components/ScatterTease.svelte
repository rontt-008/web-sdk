<script lang="ts">
	import { onDestroy } from 'svelte';
	import * as PIXI from 'pixi.js';
	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { stateAnticipation, throb } from '../game/anticipation.svelte';

	// An FS badge already down while the reels after it anticipate (2026-12-06, feedback: "no scatter
	// tease effects or sound?"), drawn behind it (ReelSymbol): an icy light round it, in the anticipation
	// columns' light blue, swelling a little on each beat (the light, not the badge: the user didn't want
	// the badges popping), and glints winking on and off round its rim. Fades in as it starts and out
	// as it ends (active). The badge itself plays its glow over and over meanwhile and shivers on the
	// beats (teaseGlow, teaseShiver).
	type Props = { active: boolean; size: number };

	const props: Props = $props();
	const context = getContext();
	const parent = getContextParent();
	const app = context.stateApp.pixiApplication;
	const twinkleTexture = context.stateApp.loadedAssets?.freeSpinsTwinkle as PIXI.Texture | undefined;

	const LOOK = {
		// the light: its reach (of the badge's size), its rings from the rim to the middle (each adds a
		// little, so it is brightest in the middle), and how bright it is at rest and on a beat
		radius: 0.86,
		rings: 14,
		outer: 0x3fb4ff,
		inner: 0xc8f2ff,
		rest: 0.6,
		beat: 0.4,
		swell: 0.06,
		// the glints: how many round the rim, how far out (of the size), how big, and how long each wink
		glints: 5,
		ring: 0.47,
		glintSize: 0.6,
		wink: 0.9,
		// seconds to fade in and out
		fadeIn: 0.3,
		fadeOut: 0.2,
	};

	const mix = (a: number, b: number, t: number) => {
		const channel = (shift: number) =>
			Math.round(((a >> shift) & 255) * (1 - t) + ((b >> shift) & 255) * t) << shift;
		return channel(16) | channel(8) | channel(0);
	};

	const node = new PIXI.Container({ alpha: 0 });
	const light = new PIXI.Graphics({ blendMode: 'add' });
	for (let k = 0; k < LOOK.rings; k++) {
		const t = k / (LOOK.rings - 1);
		const radius = props.size * LOOK.radius * (1 - 0.85 * t);
		light.circle(0, 0, radius).fill({ color: mix(LOOK.outer, LOOK.inner, t), alpha: 0.1 });
	}
	node.addChild(light);
	const glints = twinkleTexture
		? Array.from({ length: LOOK.glints }, (_, k) => {
				const angle = -Math.PI / 2 + (2 * Math.PI * k) / LOOK.glints + 0.3;
				const sprite = new PIXI.Sprite({
					texture: twinkleTexture,
					anchor: 0.5,
					blendMode: 'add',
					x: Math.cos(angle) * props.size * LOOK.ring,
					y: Math.sin(angle) * props.size * LOOK.ring,
				});
				node.addChild(sprite);
				// (each winks in its own turn: about two a beat)
				return { sprite, offset: (k * 0.37) % 1 };
			})
		: [];
	parent.addToParent(node);

	let shown = 0;
	const tick = () => {
		const dt = Math.min(0.05, (app?.ticker.deltaMS ?? 16) / 1000);
		shown = props.active
			? Math.min(1, shown + dt / LOOK.fadeIn)
			: Math.max(0, shown - dt / LOOK.fadeOut);
		const fade = shown * shown * (3 - 2 * shown);
		node.visible = fade > 0;
		if (!node.visible) return;
		const time = stateAnticipation.time;
		const beat = throb(time);
		node.alpha = fade;
		light.alpha = LOOK.rest + LOOK.beat * beat;
		light.scale.set(1 + LOOK.swell * beat);
		for (const glint of glints) {
			const phase = (time / LOOK.wink + glint.offset) % 1;
			// (on for the first half of its turn: up and back down, turning a little)
			const on = phase < 0.5 ? Math.sin((phase / 0.5) * Math.PI) : 0;
			glint.sprite.visible = on > 0.01;
			glint.sprite.width = glint.sprite.height = props.size * LOOK.glintSize * on;
			glint.sprite.rotation = phase * 1.4;
			glint.sprite.alpha = on;
		}
	};
	tick();

	$effect(() => {
		const ticker = app?.ticker;
		if (!ticker) return;
		ticker.add(tick);
		return () => ticker.remove(tick);
	});

	onDestroy(() => node.destroy({ children: true }));
</script>
