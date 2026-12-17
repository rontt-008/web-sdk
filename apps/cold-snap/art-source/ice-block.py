# The ice block that drops on symbols when an M activates (IceBlocks.svelte; the user, 2026-12-03: "ice blocks drop on
# random symbols then this crack animation plays and theres a multi under it"): ice_block_crack.blend's own Spine
# export (blender stuff/folders/ice_block_crack/spine: the skeleton `crack`, 42 frames at 30 fps, checked against
# Blender by its export_spine.py) and its artwork, copied into the game:
#
#   "<Blender>/5.3/python/bin/python.exe" -I art-source/ice-block.py
#
# - static/assets/spines/ice-block/: the skeleton, its atlas (filter Linear, no mipmaps, so it is as sharp as the
#   still) and its page. The skeleton's bounds are set to the 256 px artwork's square round its origin (the art's
#   middle), so the game sizes it by the artwork as it does the still (its shards fly up to 64 px further out).
# - static/assets/ice-block.webp: the artwork, the block as it drops (the animation's first frames are exactly it).
# Both pictures are written as lossy WebP (quality 92), not the .blend's PNGs: 0.85 MB less to load, no visible change
# (2026-12-05, the user: "optimize the game before building it").
#
# If the .blend changes, rerun its own scripts (its README) and then this.

import json
import os

import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'static', 'assets')
SOURCE = os.path.join(os.path.expanduser('~'), 'Downloads', 'blender stuff', 'folders', 'ice_block_crack')
ART = 256

out = os.path.join(ASSETS, 'spines', 'ice-block')
os.makedirs(out, exist_ok=True)

with open(os.path.join(SOURCE, 'spine', 'ice_block_crack.json'), encoding='utf-8') as f:
	skeleton = json.load(f)
assert 'crack' in skeleton['animations'], 'no `crack` animation'
skeleton['skeleton'].update({'x': -ART / 2, 'y': -ART / 2, 'width': ART, 'height': ART})
with open(os.path.join(out, 'ice-block.json'), 'w', encoding='utf-8', newline='\n') as f:
	json.dump(skeleton, f, separators=(',', ':'))

with open(os.path.join(SOURCE, 'spine', 'ice_block_crack.atlas'), encoding='utf-8') as f:
	atlas = f.read()
assert 'filter: Linear, Linear' in atlas, 'the atlas should not ask for mipmaps'
with open(os.path.join(out, 'ice-block.atlas'), 'w', encoding='utf-8', newline='\n') as f:
	f.write(atlas.replace('ice_block_crack.png', 'ice-block.webp', 1))


def write_webp(src, dst, quality=92):
	pixels = oiio.ImageBuf(src).get_pixels(oiio.UINT8)
	spec = oiio.ImageSpec(pixels.shape[1], pixels.shape[0], pixels.shape[2], oiio.UINT8)
	spec.attribute('compression', f'webp:{quality}')
	spec.attribute('CompressionQuality', quality)
	output = oiio.ImageOutput.create(dst)
	output.open(dst, spec)
	output.write_image(pixels)
	output.close()


write_webp(os.path.join(SOURCE, 'spine', 'ice_block_crack.png'), os.path.join(out, 'ice-block.webp'))
write_webp(os.path.join(SOURCE, 'source', 'ice_block.png'), os.path.join(ASSETS, 'ice-block.webp'))

length = max(
	key.get('time', 0)
	for timelines in skeleton['animations']['crack'].values()
	for target in timelines.values()
	for keys in target.values()
	for key in (keys if isinstance(keys, list) else [])
)
print(f'ice-block: {len(skeleton["bones"])} bones, {len(skeleton["slots"])} slots, crack {length:.3f} s')
