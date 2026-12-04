# The background: the user's snowy mountains picture (background-source.png, 2026-11-26) as the WebP the
# game loads (static/assets/background.webp), at its own size. Prints the size for constants.ts
# (BACKGROUND_SIZE).
#
#   "<Blender>/5.2/python/bin/python.exe" -I art-source/background.py

import os

import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'background-source.png')
OUT = os.path.join(HERE, '..', 'static', 'assets', 'background.webp')

image = oiio.ImageBuf(SRC)
spec = image.spec()
# no transparency in a background
if spec.nchannels > 3:
	image = oiio.ImageBufAlgo.channels(image, (0, 1, 2))

out_spec = image.spec()
out_spec.attribute('compression', 'webp:90')
image.set_write_format(oiio.UINT8)
if not image.write(OUT):
	raise RuntimeError(image.geterror())

print(f'{spec.width} x {spec.height} -> {os.path.normpath(OUT)} ({os.path.getsize(OUT) // 1024} KB)')
