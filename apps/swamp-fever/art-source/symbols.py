"""The symbols' pictures (Symbol, the rules page, the bonus menu's cards), 256 x 256 each, with some 5 px clear round
them. Kept as they came in art-source/symbols/, written here as they are, only as smaller files:
static/assets/symbols/<symbol>.webp. All the user's (2026-12-22):

  H1-H4  the premiums, a heron, a lotus, fireflies and cattails: the still pictures of their animations' .blends (blender
         stuff/folders/swamp_<name>_idle/export/swamp_<name>_still.png), the best paying first (the user's pay table,
         2026-12-23)
  F      the bonus's fly (the same way: swamp_fly_idle)
  G      its rare golden one (swamp_gold_fly_idle; 2026-12-23)
  L1-L5  the wooden letters (SwampFever_RottenWood_256.zip: "heres the new letter symbols"; the first ones, from the same
         day, are in art-source/symbols/previous/), by value as cards go, A the best

(The FS symbol's, S.webp, is fs-spine.py's.)

When a symbol gets its picture: save it (256 x 256) in art-source/symbols/, add it here, to src/game/assets.ts and to
src/game/constants.ts's SYMBOL_PICTURES.

Run with Blender's Python (OpenImageIO), from apps/swamp-fever:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe" -I art-source/symbols.py
"""
import os

import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "static", "assets", "symbols")
PICTURES = {
    "H1": "bird", "H2": "lotus", "H3": "fireflies", "H4": "cattails",
    "F": "fly", "G": "gold_fly",
    "L1": "a", "L2": "k", "L3": "q", "L4": "j", "L5": "10",
}
SIZE = 256           # constants' SYMBOL_SIZE
QUALITY = 95

os.makedirs(OUT, exist_ok=True)
for symbol, name in PICTURES.items():
    source = os.path.join(HERE, "symbols", name + ".png")
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    picture = oiio.ImageInput.open(source, config)
    spec = picture.spec()
    assert (spec.width, spec.height, spec.nchannels) == (SIZE, SIZE, 4), "%s: %d x %d" % (name, spec.width, spec.height)
    pixels = picture.read_image(format="uint8")
    picture.close()

    path = os.path.join(OUT, symbol + ".webp")
    spec = oiio.ImageSpec(SIZE, SIZE, 4, oiio.UINT8)
    spec.attribute("oiio:UnassociatedAlpha", 1)
    spec.attribute("compression", "webp:%d" % QUALITY)
    out = oiio.ImageOutput.create(path)
    assert out.open(path, spec), out.geterror()
    out.write_image(pixels)
    out.close()
    print("%s = %-9s  %d KB -> %d KB" % (symbol, name, os.path.getsize(source) // 1024, os.path.getsize(path) // 1024))
