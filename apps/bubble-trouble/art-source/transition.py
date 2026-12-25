"""Bubble Trouble's transition into and out of the bonuses: the user's bubble_transition.blend ('blender stuff'; the user,
2026-12-25: "this is the transition", and later that day "i updated the bubble transition": glass bubbles instead of solid blue
ones), which came with a Spine of its own, folders/bubble_transition/spine. That is taken as it is (its README: 3.4 s, the screen is
fully hidden from 1.13 to 1.46 s, the event `swap` at 1.3 s), its picture as webp. Writes static/assets/spines/transition/
(Transition.svelte).

Only reads the user's files. After they change, run it again, from apps/bubble-trouble:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/transition.py
"""
import os, shutil

import OpenImageIO as oiio

SRC = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff", "folders", "bubble_transition", "spine")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "assets", "spines", "transition")
os.makedirs(OUT, exist_ok=True)

shutil.copyfile(os.path.join(SRC, "bubble_transition.json"), os.path.join(OUT, "transition.json"))

atlas = open(os.path.join(SRC, "bubble_transition.atlas"), encoding="utf-8").read()
assert atlas.count("bubble_transition.png") == 1 and "pma" not in atlas
open(os.path.join(OUT, "transition.atlas"), "w", encoding="utf-8", newline="\n").write(atlas.replace("bubble_transition.png", "transition.webp"))

config = oiio.ImageSpec()
config.attribute("oiio:UnassociatedAlpha", 1)
pixels = oiio.ImageInput.open(os.path.join(SRC, "bubble_transition.png"), config).read_image(oiio.UINT8)
spec = oiio.ImageSpec(pixels.shape[1], pixels.shape[0], 4, oiio.UINT8)
spec.attribute("compression", "webp:92")
spec.attribute("oiio:UnassociatedAlpha", 1)
path = os.path.join(OUT, "transition.webp")
out = oiio.ImageOutput.create(path)
assert out and out.open(path, spec) and out.write_image(pixels) and out.close(), oiio.geterror()
print("WROTE", *("%s %d kB" % (f, os.path.getsize(os.path.join(OUT, f)) // 1024) for f in sorted(os.listdir(OUT))))
