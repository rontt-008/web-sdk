<script lang="ts">
	// What moves in the room, over the still picture, in its px (inside Background's container): the
	// window's sky drifting and its light swelling and dimming, the lamp swinging and flickering, and
	// smoke rising from the bong (BG_FX, its layers from art-source/background-layers.py). Plain pixi
	// objects moved every frame; any layer that did not load is left out.
	import * as PIXI from 'pixi.js';
	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { BG_FX } from '../game/constants';

	const context = getContext();
	const parent = getContextParent();
	const app = context.stateApp.pixiApplication;
	const assets = context.stateApp.loadedAssets;
	const texture = (key: string) => assets?.[key] as PIXI.Texture | undefined;

	const TAU = Math.PI * 2;
	const smoothstep = (e0: number, e1: number, v: number) => {
		const t = Math.min(1, Math.max(0, (v - e0) / (e1 - e0)));
		return t * t * (3 - 2 * t);
	};
	// 0xffffff to `to` by t
	const towards = (to: number, t: number) => {
		const mix = (shift: number) => Math.round(255 + (((to >> shift) & 255) - 255) * t) << shift;
		return mix(16) | mix(8) | mix(0);
	};

	const root = new PIXI.Container();
	parent.addToParent(root);

	// --- the window: its sky, mountains and horizon glow seen through its pane; its lit frame on top
	const W = BG_FX.window;
	const sky = texture('bgSky');
	const mountains = texture('bgMountains');
	const paneMask = texture('bgPaneMask');
	const horizon = texture('bgHorizon');
	const windowLight = texture('bgWindowLight');
	const pane = new PIXI.Container();
	const skySprite = sky && new PIXI.Sprite({ texture: sky, x: W.skyX, y: W.pane.y });
	const horizonSprite = horizon && new PIXI.Sprite({ texture: horizon, ...W.pane, alpha: 0 });
	const spill =
		windowLight && new PIXI.Sprite({ texture: windowLight, ...W.light, alpha: 0, blendMode: 'add' });
	if (sky && mountains && paneMask) {
		const mask = new PIXI.Sprite({ texture: paneMask, ...W.pane });
		pane.addChild(skySprite!, new PIXI.Sprite({ texture: mountains, ...W.pane }));
		if (horizonSprite) pane.addChild(horizonSprite);
		root.addChild(pane, mask);
		pane.mask = mask;
	}
	if (spill) root.addChild(spill);

	// --- the lamp, swinging from above the picture, its glow on its bulb
	const L = BG_FX.lamp;
	const lamp = texture('bgLamp');
	const glow = texture('bgGlow');
	const swing = new PIXI.Container({ x: L.pivot.x, y: L.pivot.y });
	const lampSprite =
		lamp && new PIXI.Sprite({ texture: lamp, x: L.x - L.pivot.x, y: L.y - L.pivot.y });
	const glowSprite =
		glow &&
		new PIXI.Sprite({
			texture: glow,
			anchor: 0.5,
			x: L.bulb.x - L.pivot.x,
			y: L.bulb.y - L.pivot.y,
			scale: (L.glow.radius * 2) / glow.width,
			tint: L.glow.color,
			blendMode: 'add',
		});
	if (lampSprite) {
		swing.addChild(lampSprite);
		if (glowSprite) swing.addChild(glowSprite);
		root.addChild(swing);
	}

	// --- the bong's smoke: puffs rising in turn
	const S = BG_FX.smoke;
	const smoke = texture('bgSmoke');
	const puffs = smoke
		? Array.from({ length: S.puffs }, () => new PIXI.Sprite({ texture: smoke, anchor: 0.5, tint: S.tint }))
		: [];
	if (puffs.length) root.addChild(...puffs);

	// the lamp's flicker: mostly steady, a quick stutter every ~7 s
	const flicker = (t: number) => {
		const u = t % 7.3;
		if (u < 5.2 || u > 5.75) return 1;
		return 0.45 + 0.55 * Math.abs(Math.sin(u * 37));
	};

	let seconds = 0;
	const pose = () => {
		const t = seconds;
		// window
		if (skySprite) skySprite.x = W.skyX + W.drift * Math.sin((TAU * t) / W.driftSeconds);
		const wave = Math.sin((TAU * t) / W.lightSeconds);
		const swell = Math.max(0, wave) ** 2;
		const dim = Math.max(0, -wave) ** 2;
		if (horizonSprite) horizonSprite.alpha = W.glow * swell;
		if (spill) spill.alpha = W.spill * swell;
		pane.tint = towards(W.dusk, dim);
		// lamp
		const f = flicker(t);
		swing.rotation =
			((L.swing * Math.sin((TAU * t) / L.swingSeconds) +
				L.shake * Math.sin((TAU * t) / L.shakeSeconds + 1.3)) *
				Math.PI) /
			180;
		if (glowSprite) glowSprite.alpha = L.glow.alpha * (0.9 + 0.1 * Math.sin(TAU * t * 1.7)) * f;
		if (lampSprite) lampSprite.tint = towards(0x9a8478, 1 - f);
		// smoke
		puffs.forEach((puff, k) => {
			const a = (t / S.seconds + k / puffs.length) % 1;
			puff.x = S.x + (S.sway * Math.sin(TAU * (a * 0.8 + k * 0.37)) + S.lean) * a;
			puff.y = S.y - S.rise * a;
			puff.scale = (S.size / smoke!.width) * (1 + S.grow * a);
			puff.rotation = k * 1.7 + a * (k % 2 ? 1.2 : -1.2);
			puff.alpha = S.alpha * smoothstep(0, 0.12, a) * (1 - smoothstep(0.45, 1, a));
		});
	};
	pose();

	$effect(() => {
		const ticker = app?.ticker;
		if (!ticker) return;
		const tick = () => {
			seconds += ticker.deltaMS / 1000;
			pose();
		};
		ticker.add(tick);
		return () => ticker.remove(tick);
	});
</script>
