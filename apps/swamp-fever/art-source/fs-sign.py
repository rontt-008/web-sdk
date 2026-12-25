"""The free spins count's sign (FreeSpinCounter): the user's mossy wooden one (2026-12-23: "add this spin counter during a
bonus on the left").

  fs-sign-source.png (this folder: the chat copy, 256 x 128, real alpha)  ->  static/assets/fs-sign.webp, WIDTH px wide

The picture is smaller than the game draws it (up to 400 px wide, twice that on sharp screens), so it is made bigger with
its edges kept sharp (enlarge.py), then brought down to WIDTH. With a bigger original: put it in as the source; from BIG
px wide on it is only made smaller.

Run from apps/swamp-fever (a second or two), then copy the size it prints to FS_SIGN (constants.ts):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/fs-sign.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from enlarge import enlarge, load, resize, save  # noqa: E402

WIDTH = 768
BIG = 700

pixels = load(os.path.join(HERE, "fs-sign-source.png"))
height, width, _ = pixels.shape
if width < BIG:
    pixels = enlarge(pixels)
save(
    resize(pixels, WIDTH, round(height * WIDTH / width)),
    os.path.join(os.path.dirname(HERE), "static", "assets", "fs-sign.webp"),
)
