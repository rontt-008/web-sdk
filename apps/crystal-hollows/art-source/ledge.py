"""The user's rock ledge for the buy bonus menu (picture sent in chat 2026-11-23, transparent outside: a long shelf of
the frames' stone with moss and three blue crystal clusters, its underside hanging in points), cut to what is drawn,
made smaller and saved:

  static/assets/ledge.webp   the ledge the bonus cards hang from (Ledge), WIDTH px wide

It prints its size, and where along its height its beam's top surface and its underside (between the points) are, as
fractions of it (Ledge's LEDGE_ART: the ropes come out from under the beam, behind it): the medians over the columns
between the crystals, so the crystals and the points don't count.

Run with Blender's Python (numpy + OpenImageIO):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.2/python/bin/python.exe" -I art-source/ledge.py
"""
import os
import numpy as np
import OpenImageIO as oiio

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(APP, "art-source", "ledge-source.png")
OUT = os.path.join(APP, "static", "assets", "ledge.webp")
WIDTH = 2048  # about its size across four cards on a 1440p screen, at 2x
PAD = 2  # px of transparency kept round the cut, so the edge pixels filter cleanly
SPECK = 4  # alpha this low or lower is leftover haze round the cut-out: cleared
# the stretches between the crystals (fractions of the cut's width), where the beam's top and underside are measured
PLAIN = [(0.15, 0.45), (0.57, 0.85)]


def read(path):
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    inp = oiio.ImageInput.open(path, config)
    a = np.asarray(inp.read_image(format=oiio.UINT8)).copy()
    inp.close()
    return a


img = read(SOURCE)
img[img[..., 3] <= SPECK] = 0
ys, xs = np.where(img[..., 3] > 0)
x0, y0 = max(xs.min() - PAD, 0), max(ys.min() - PAD, 0)
x1, y1 = min(xs.max() + 1 + PAD, img.shape[1]), min(ys.max() + 1 + PAD, img.shape[0])
cut = np.ascontiguousarray(img[y0:y1, x0:x1])
H, W = cut.shape[:2]

# the beam's top surface (the first solid pixel down) and its underside (the last solid one up, above the points:
# the shallowest bottoms, the 25th percentile, being between the points)
solid = cut[..., 3] > 128
columns = [x for a, b in PLAIN for x in range(int(W * a), int(W * b), 3)]
tops = [np.argmax(solid[:, x]) for x in columns]
bottoms = [H - 1 - np.argmax(solid[::-1, x]) for x in columns]
top = float(np.median(tops))
underside = float(np.percentile(bottoms, 25))

# smaller (premultiplied while resizing, so the edges don't darken)
height = round(H * WIDTH / W)
f = cut.astype(np.float32) / 255
f[..., :3] *= f[..., 3:4]
buf = oiio.ImageBuf(oiio.ImageSpec(W, H, 4, oiio.FLOAT))
buf.set_pixels(oiio.ROI(0, W, 0, H, 0, 1, 0, 4), f)
s = np.clip(oiio.ImageBufAlgo.resize(buf, roi=oiio.ROI(0, WIDTH, 0, height, 0, 1, 0, 4)).get_pixels(oiio.FLOAT), 0, 1)
a = s[..., 3:4]
s[..., :3] = np.where(a > 0, s[..., :3] / np.maximum(a, 1e-6), 0)
small = np.clip(np.round(s * 255), 0, 255).astype(np.uint8)

spec = oiio.ImageSpec(WIDTH, height, 4, oiio.UINT8)
spec.attribute("oiio:UnassociatedAlpha", 1)
spec.attribute("compression", "webp:92")
o = oiio.ImageOutput.create(OUT)
o.open(OUT, spec)
o.write_image(small)
o.close()

print("cut %dx%d (x %d y %d of %dx%d), saved %s %dx%d: %d KB" % (
    W, H, x0, y0, img.shape[1], img.shape[0], os.path.basename(OUT), WIDTH, height, os.path.getsize(OUT) // 1024))
print("  aspect (height / width) %.4f" % (H / W))
print("  beam top %.4f, underside %.4f of the height" % (top / H, underside / H))
