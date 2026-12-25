import * as PIXI from 'pixi.js';
import type { getContextSpine } from 'pixi-svelte';

export type SkeletonData = ReturnType<typeof getContextSpine>['skeleton']['data'];
type Region = {
	name: string;
	x: number;
	y: number;
	width: number;
	height: number;
	// (an atlas page's own texture, Pixi's in it)
	page: { texture: { texture: PIXI.Texture } };
};

// The pictures a skeleton is made of, by their names in its atlas, to be drawn on their own (Celebration): the same picture on
// the graphics card, only cut out of it
const cut = new WeakMap<SkeletonData, Record<string, PIXI.Texture>>();

export const spinePictures = (data: SkeletonData) => {
	const had = cut.get(data);
	if (had) return had;
	const pictures: Record<string, PIXI.Texture> = {};
	for (const { attachment } of data.defaultSkin?.getAttachments() ?? []) {
		const region = (attachment as { region?: Region | null }).region;
		if (!region || pictures[region.name]) continue;
		pictures[region.name] = new PIXI.Texture({
			source: region.page.texture.texture.source,
			frame: new PIXI.Rectangle(region.x, region.y, region.width, region.height),
		});
	}
	cut.set(data, pictures);
	return pictures;
};
