"""Makes a small picture of the user's bigger without it going soft (win-line.py; as Swamp Fever's). It is enlarged twice, x2
each time, and after each its edges are pulled together (`sharpen_edges`: every pixel is taken from a little further off
the nearest edge, which makes a wide soft edge a narrow one without a halo). Pixels are premultiplied, as OpenImageIO
reads them: a see-through edge keeps its colour.
"""
import os

import numpy as np
import OpenImageIO as oiio

PULL = 1.0          # px, at most, a pixel is taken from further off an edge


def load(path):
    pixels = oiio.ImageBuf(path).get_pixels(oiio.FLOAT)
    assert pixels.shape[2] == 4, "no alpha"
    return pixels


def picture(pixels):
    height, width, channels = pixels.shape
    buf = oiio.ImageBuf(oiio.ImageSpec(width, height, channels, oiio.FLOAT))
    buf.set_pixels(oiio.ROI(), np.ascontiguousarray(pixels.astype(np.float32)))
    return buf


def resize(pixels, width, height):
    roi = oiio.ROI(0, width, 0, height, 0, 1, 0, pixels.shape[2])
    return np.clip(oiio.ImageBufAlgo.resize(picture(pixels), "lanczos3", roi=roi).get_pixels(oiio.FLOAT), 0, 1)


def blur(plane, times):
    for _ in range(times):
        for axis in (0, 1):
            pad = np.pad(plane, [(1, 1) if a == axis else (0, 0) for a in (0, 1)], mode="edge")
            cut = [pad.take(range(i, i + plane.shape[axis]), axis=axis) for i in range(3)]
            plane = (cut[0] + 2 * cut[1] + cut[2]) / 4
    return plane


def sharpen_edges(pixels):
    # how much of an edge each pixel is on, in its colour or its outline, 0 to 1
    light = pixels[..., :3] @ np.array([0.3, 0.59, 0.11])
    edge = sum(np.hypot(*np.gradient(blur(plane, 1))) for plane in (light, pixels[..., 3] * 0.6))
    edge = blur(np.minimum(edge / 0.12, 1), 2)
    # away from the edge's middle, where it is steepest
    down, across = np.gradient(edge)
    steep = np.hypot(down, across)
    pull = PULL * np.minimum(steep / 0.12, 1) / np.maximum(steep, 1e-6)
    height, width = light.shape
    y, x = np.mgrid[0:height, 0:width]
    y = np.clip(y - down * pull, 0, height - 1.001)
    x = np.clip(x - across * pull, 0, width - 1.001)
    y0, x0 = y.astype(int), x.astype(int)
    v, u = (y - y0)[..., None], (x - x0)[..., None]
    return (
        (pixels[y0, x0] * (1 - u) + pixels[y0, x0 + 1] * u) * (1 - v)
        + (pixels[y0 + 1, x0] * (1 - u) + pixels[y0 + 1, x0 + 1] * u) * v
    )


def enlarge(pixels):
    """x4"""
    for _ in range(2):
        pixels = sharpen_edges(resize(pixels, pixels.shape[1] * 2, pixels.shape[0] * 2))
    return pixels


def save(pixels, path, compression="lossless"):
    pixels = pixels.copy()
    # (not premultiplied in the file: left to OpenImageIO, half see-through pixels came out darker, a thin dark line)
    pixels[..., :3] = np.clip(pixels[..., :3] / np.maximum(pixels[..., 3:], 1e-6), 0, 1)
    out = picture(pixels)
    out.specmod().attribute("oiio:UnassociatedAlpha", 1)
    out.set_write_format(oiio.UINT8)
    # (lossless: lossy WebP leaves dark, even colours blotchy)
    out.specmod().attribute("compression", compression)
    assert out.write(path), out.geterror()
    height, width, _ = pixels.shape
    print("%s: %d x %d, %d KB" % (os.path.basename(path), width, height, os.path.getsize(path) // 1024))
