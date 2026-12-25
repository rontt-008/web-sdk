# The free spins count's sign (FreeSpinCounter.svelte): the user's mossy wooden sign (2026-12-19, "add this
# as the spin count sign"), art-source/fs-sign-source.png, made smaller for the game:
#
#   "<Blender>/5.3/python/bin/python.exe" -I art-source/fs-sign.py
#
# It writes static/assets/fs-sign.webp, WIDTH px wide, and prints its size for FS_SIGN (constants.ts).

import os

import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, 'fs-sign-source.png')
DST = os.path.join(HERE, '..', 'static', 'assets', 'fs-sign.webp')
WIDTH = 1024

src = oiio.ImageBuf(SOURCE)
spec = src.spec()
height = round(spec.height * WIDTH / spec.width)
# (premultiplied as read, so the see-through edge doesn't go dark; written back straight)
out = oiio.ImageBufAlgo.resize(src, roi=oiio.ROI(0, WIDTH, 0, height, 0, 1, 0, spec.nchannels))
out.set_write_format(oiio.UINT8)
out.specmod().attribute('compression', 'webp:92')
if not out.write(DST):
	raise RuntimeError(out.geterror())
print(f'fs-sign.webp: {WIDTH} x {height} ({os.path.getsize(DST) // 1024} KB), from {spec.width} x {spec.height}')
