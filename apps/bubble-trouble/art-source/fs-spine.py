"""The two free spins symbols' animations (SymbolSpine.svelte): the user's treasure chests, BONUS and SUPER BONUS ('blender
stuff': <bonus|super_bonus>_land.blend, _trigger.blend, IDLE/_idle.blend; 2026-12-25: "add these 2 fs symbol theres also idle
somewhere for each"), as one Spine 4.2 skeleton each, and their still pictures:

  static/assets/symbols/<S|SS>.webp         the still (Symbol, the rules, the bonus menu's cards), 256 x 256: the user's
                                            folders/<symbol>_trigger/export/<symbol>_still.png
  static/assets/spines/fs/<S|SS>.json       its `land`, `idle` and `hit` (the user's trigger), round the middle of its 256 px cell
    land   drops in (hits the board at IMPACT), its lid flies up, coins and bubbles jump out, and a shine runs over it
    idle   a 4 s loop from the still
    hit    (the free spins are won) it rattles and bursts open: light, coins, gems and bubbles, its letters jump one after
           another; SUPER BONUS bursts twice. It ends on the still.
  static/assets/spines/fs/fs.atlas, fs.webp    every picture of both on one page. No mipmaps, as the stills have none

Each .blend is flat cards, one picture each (how they were made: blender stuff/folders/<symbol>_<animation>/README.md): the
chest's pieces and its letters on the empty `symbol`, and what flies about (coins, gems, bubbles, glints, rays, rings, light) on its
own. A card's properties say how opaque it is (alpha), how much it is lit up (flash), which of its strip's pictures it shows
(cell) and where the band of light is on it (shine). Their depth is their order. 1 unit = 100 px of the symbol.

How it becomes a skeleton (the .blends are opened only, never saved):
- A piece has a slot, and a bone where Blender has it, on `symbol` (pieces that move alike share one). What flies about has slots
  and bones of its own, used again by another coin in another animation; the idle's are only the idle's, so that nothing flies across
  as the idle goes over into the hit.
- flash: over the piece, its shape in the light's colour, as opaque as the material lights it (its bright parts; the dark
  outlines stay dark), and the slot as opaque as the flash.
- shine: the same for the pieces as they show at rest (it only runs when they are, give or take a few px), SHINE_STEPS times over,
  each clipped to a narrower band than the one before, which adds up to the band's softness.
- Keys: every Blender frame, thinned to those a straight line can't do without (KEY_TOL). What can't be seen has no picture in its
  slot, so it costs nothing.

Run in Blender after the .blends change (~30 s), from apps/bubble-trouble:
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python-exit-code 1 --python art-source/fs-spine.py
  ... -- <check.json>    also writes where Blender has every card's corners, how opaque it is and their order, to compare with Spine's
"""
import json
import math
import os
import sys

import bpy
import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from spine_keys import (  # noqa: E402
    at, held, longest_rising, pixels_of, pose_of, pose_timelines, shown, smaller, timeline, times_, undone, write_webp)
from spine_mesh import skyline_pack  # noqa: E402

ASSETS = os.path.join(os.path.dirname(HERE), "static", "assets")
OUT = os.path.join(ASSETS, "spines", "fs")
BLENDER_STUFF = os.path.join(os.path.expanduser("~"), "Downloads", "blender stuff")
SYMBOLS = {"S": "bonus", "SS": "super_bonus"}
ANIMATIONS = {"land": "land", "idle": "idle", "hit": "trigger"}
CELL = 256           # px: the still, the cell (constants' SYMBOL_SIZE)
PPU = 100            # px per Blender unit
IMPACT = 0.1         # s into the land it first hits the board: constants' LAND_IMPACT_MS
KEY_TOL = 0.12       # px a key left out may move any point,
KEY_TOL_FLYING = 0.4 # and of what flies about
ALPHA_TOL = 1 / 255
STILL = 0.02         # px: this near its place it is at rest
UNSEEN = 1.5 / 255   # an opacity (or a size) under this isn't drawn
PAGE_W, PAGE_MOST = 2048, 2048
# how many times smaller than in Blender the pictures are in the atlas: the pieces (4 x the symbol's px there) then 2 x, as
# the premiums'; what is soft or small less (a coin is 8 x there, a bubble 6, a glint 8)
SHRINK = {"fx_glow": 4, "fx_rays": 2, "fx_ring": 2, "fx_beam": 3, "fx_glint": 4, "fx_coin": 3, "fx_bubble": 3}
SHRINK_PIECE, SHRINK_LIT = 2, 3
# the light, as build_scene.py's material has it: its colour, how strong the shine is, how far its band reaches to each side of
# its middle (px of x + y / 2, y down) and what it lights: brighter than `dark`, `gain` times
LIGHT = {"color": (1.0, 0.985, 0.90), "strong": 0.72, "half": 15.0, "dark": 0.26, "gain": 2.6}
SHINE_STEPS = 4      # (each is clipped again every frame, which costs)

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []


# ---------------------------------------------------------------- reading a .blend
def read(path):
    """Every card at every frame: its matrix (a b x / c d y, px from the middle of the cell, y up), how opaque, lit and shined on it
    is, which cell of its strip it shows, its depth; what it is; and where `symbol` is"""
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False)
    scene = bpy.context.scene
    assert scene.frame_start == 1
    count, fps = scene.frame_end, scene.render.fps / scene.render.fps_base
    symbol = bpy.data.objects["symbol"]
    obs = [ob for ob in bpy.data.objects if ob.type == "MESH" and not ob.hide_render]
    cards = {}
    for ob in obs:
        corners = np.array([v.co[:] for v in ob.data.vertices])[:, [0, 2]] * PPU
        u = max(d.uv[0] for d in ob.data.uv_layers[0].data)
        picture = ob.data.materials[0].name
        (image,) = [n.image for n in ob.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE"]
        flying = picture.startswith("fx_") or ob.name.startswith("fly_")    # (some of the light is on `symbol` too)
        assert flying or symbol in (ob.parent, ob.parent.parent)
        cards[ob.name] = dict(picture=picture, image=image, cells=round(1 / u), box=[*corners.min(0), *corners.max(0)], flying=flying,
                              at=np.zeros((count, 2, 3)), alpha=np.zeros(count), flash=np.zeros(count), shine=np.zeros(count),
                              cell=np.zeros(count, int), depth=np.zeros(count))

    def matrix(ob):
        m = ob.matrix_world
        return np.array([[m[0][0], m[0][2], m[0][3] * PPU - CELL / 2], [m[2][0], m[2][2], m[2][3] * PPU - CELL / 2]])

    carried = np.zeros((count, 2, 3))
    for i in range(count):
        scene.frame_set(i + 1)
        carried[i] = matrix(symbol)
        for ob in obs:
            card = cards[ob.name]
            card["at"][i] = matrix(ob)
            card["alpha"][i], card["flash"][i], card["shine"][i] = (float(ob.get(k, d)) for k, d in (("alpha", 1), ("flash", 0), ("shine", -999)))
            card["cell"][i], card["depth"][i] = round(ob.get("cell", 0)), ob.matrix_world[1][3]
    for card in cards.values():
        a = card["at"]
        card["size"] = np.sqrt(np.abs(a[:, 0, 0] * a[:, 1, 1] - a[:, 0, 1] * a[:, 1, 0]))
        card["alpha"] = np.clip(card["alpha"], 0, 1)
        card["seen"] = (card["alpha"] > UNSEEN) & (card["size"] > 2 * UNSEEN)
        card["pixels"] = card.pop("image")
    seen = {}
    for card in cards.values():
        name = card["picture"]
        if name not in seen:
            seen[name] = pixels_of(card["pixels"])
        card["pixels"] = seen[name]
    return dict(cards=cards, carried=carried, fps=fps, count=count)


# ---------------------------------------------------------------- pictures
regions = {}


def region(name, pixels):
    """Puts a picture on the page; one that is there already (the coins', the same for both) is shared"""
    for other, there in regions.items():
        if there.shape == pixels.shape and np.array_equal(there, pixels):
            return other
    assert name not in regions, name
    regions[name] = pixels
    return name


def attachment(name, pixels, box, shrink):
    """A picture on the page, cut to what shows of it, as a region: box is where all of it lies, px from its bone, y up"""
    height, width = pixels.shape[:2]
    ys, xs = np.nonzero(pixels[..., 3] > 0.5 / 255)
    margin = 2 * shrink
    x0, y0 = (max(0, v - margin) // shrink * shrink for v in (xs.min(), ys.min()))
    x1, y1 = (min(size, v + 1 + margin) for v, size in ((xs.max(), width), (ys.max(), height)))
    small = smaller(pixels[y0:y1, x0:x1], shrink)
    h, w = small.shape[:2]
    across, down = (box[2] - box[0]) / width, (box[3] - box[1]) / height
    wide, tall = w * shrink * across, h * shrink * down
    path = region(name, small)
    return {"path": path, "x": round(float(box[0] + x0 * across + wide / 2), 3), "y": round(float(box[3] - y0 * down - tall / 2), 3),
            "width": round(float(wide), 3), "height": round(float(tall), 3)}


def lit(pixels):
    """What the light does to a picture: its colour, as opaque as it is mixed in"""
    bright = np.clip(np.clip(pixels[..., :3].max(-1) - LIGHT["dark"], 0, 1) * LIGHT["gain"], 0, 1)
    return np.dstack([np.broadcast_to(np.array(LIGHT["color"]), pixels[..., :3].shape), bright * pixels[..., 3]]).astype(np.float32)


def takes_light(picture):
    return not (picture.startswith(("fx_", "socket")) or picture.endswith("_ring") or picture in ("pile", "box"))


# ---------------------------------------------------------------- a symbol
def export(symbol, chest, check):
    runs = {}
    for name, theirs in ANIMATIONS.items():
        folder = ["IDLE"] if name == "idle" else []
        runs[name] = read(os.path.join(BLENDER_STUFF, *folder, "%s_%s.blend" % (chest, theirs)))
    rest = runs["idle"]
    pieces = [n for n, c in sorted(rest["cards"].items(), key=lambda item: -item[1]["depth"][0]) if not c["flying"]]
    place = {n: rest["cards"][n]["at"][0] for n in pieces}                  # (where each is at rest)
    foot = rest["carried"][0]
    assert np.allclose(foot[:, :2], np.eye(2), atol=1e-5)

    for name, run in runs.items():
        cards = run["cards"]
        assert {n for n, c in cards.items() if not c["flying"]} == set(pieces), name
        for n in pieces:
            assert cards[n]["picture"] == rest["cards"][n]["picture"] and np.allclose(cards[n]["box"], rest["cards"][n]["box"], atol=1e-3)
            assert np.array_equal(cards[n]["pixels"], rest["cards"][n]["pixels"]), "%s's %s is another picture" % (name, n)
            assert cards[n]["cells"] == 1
        # it starts and ends on the still
        for f in [0] * (name != "land") + [-1] * (name != "idle"):
            for n in pieces:
                x0, y0, x1, y1 = cards[n]["box"]
                off = (cards[n]["at"][f] - place[n]) @ np.array([[x0, x1, x0, x1], [y0, y0, y1, y1], [1, 1, 1, 1]])
                assert np.abs(off).max() < STILL and cards[n]["alpha"][f] > 0.999, "%s %s: %s isn't at rest at frame %d" % (symbol, name, n, f)
            assert not any(c["seen"][f] and c["flying"] for c in cards.values()), "%s %s: something flies at frame %d" % (symbol, name, f)
    down = runs["land"]["carried"][:, 1, 2] - foot[1, 2]
    impact = np.nonzero(np.abs(down) < STILL)[0][0] / runs["land"]["fps"]
    assert abs(impact - IMPACT) < 1e-4, "%s lands at %.4f s: change LAND_IMPACT_MS" % (chest, impact)

    # the times: a frame's, and the loop's end, which is its start again. What does nothing any more at the end is left off
    for name, run in runs.items():
        cards, count = run["cards"], run["count"]
        if name == "idle":
            for card in cards.values():
                for k in ("at", "alpha", "flash", "shine", "cell", "depth", "size", "seen"):
                    card[k] = np.concatenate([card[k], card[k][:1]])
            run["carried"] = np.concatenate([run["carried"], run["carried"][:1]])
        else:
            busy = np.zeros(count, bool)
            for n, card in cards.items():
                shines = card["shine"] > -100
                busy |= card["seen"] if card["flying"] else (np.abs(card["at"] - place[n]).max((1, 2)) > STILL / 10) | (card["flash"] > UNSEEN) | shines | ~card["seen"]
            last = np.nonzero(busy)[0][-1] + 2
            for card in cards.values():
                for k in ("at", "alpha", "flash", "shine", "cell", "depth", "size", "seen"):
                    card[k] = card[k][:last]
            run["carried"] = run["carried"][:last]
        run["times"] = np.arange(len(run["carried"])) / run["fps"]

    # ------------------------------------------------ the pieces' bones: those that move alike in all three share one
    local = {n: np.concatenate([times_(undone(run["carried"]), run["cards"][n]["at"]) for run in runs.values()]) for n in pieces}
    bones = [{"name": "root"}, {"name": "symbol", "parent": "root", "x": round(foot[0, 2], 3) or 0, "y": round(foot[1, 2], 3)}]
    bone_of, movers = {}, {}                                                # (piece -> its bone; bone -> the piece it was made for)
    for n in pieces:
        if np.abs(local[n] - np.eye(3)[:2]).max() < 1e-4:
            bone_of[n] = "symbol"
            continue
        like = next((b for b, other in movers.items() if np.abs(local[n] - local[other]).max() < 1e-3), None)
        if not like:
            like = n
            movers[like] = n
            bones.append({"name": like, "parent": "symbol", "x": round(local[n][-1, 0, 2], 3) or 0, "y": round(local[n][-1, 1, 2], 3) or 0})
        bone_of[n] = like

    # ------------------------------------------------ slots and pictures
    slots, skin, reach = {}, {}, {b: 1.0 for b in ["symbol", *movers]}
    pages = {}                                                              # (a picture's attachment, made once)

    def picture(card, cell=0, light=False):
        name, columns = card["picture"], card["cells"]
        key = (name, cell, light)
        if key not in pages:
            pixels = card["pixels"]
            w = pixels.shape[1] // columns
            pixels = pixels[:, cell * w : (cell + 1) * w]
            pages[key] = attachment("%s/%s%s%s" % (symbol, name, "_%d" % cell if columns > 1 else "", "_lit" if light else ""),
                                    lit(pixels) if light else pixels, card["box"], SHRINK_LIT if light else SHRINK.get(name, SHRINK_PIECE))
        return key, dict(pages[key])

    def put(slot, key, what):
        label = key[0].removeprefix("fx_") + ("_%d" % key[1] if key[1] or key[0] in ("fx_coin", "fx_bubble") else "") + ("_lit" if key[2] else "")
        skin.setdefault(slot, {})[label] = what
        return label

    flashing = [n for n in pieces if any((run["cards"][n]["flash"] > UNSEEN).any() for run in runs.values())]
    assert all(takes_light(rest["cards"][n]["picture"]) for n in flashing)
    for n in pieces:
        card = rest["cards"][n]
        slots[n] = bone_of[n]
        shown_as = put(n, *picture(card))
        assert shown_as == card["picture"]
        if n in flashing:
            slots["lit_" + n] = bone_of[n]
            put("lit_" + n, *picture(card, light=True))
        x0, y0, x1, y1 = card["box"]
        corners = np.array([[x0, x1, x0, x1], [y0, y0, y1, y1], [1, 1, 1, 1]])
        there = (place[n] - np.column_stack([np.zeros((2, 2)), foot[:, 2]])) @ corners
        reach["symbol"] = max(reach["symbol"], np.abs(there).max())
        if bone_of[n] != "symbol":
            reach[bone_of[n]] = max(reach[bone_of[n]], np.hypot(*corners[:2]).max())

    # ------------------------------------------------ the shine: what shows of each piece at rest, in the light's colour
    scale = 4                                                               # (the pieces' pictures: 4 x the symbol's px)
    size = CELL * scale
    shining = [n for n in pieces if any((run["cards"][n]["shine"] > -100).any() for run in runs.values())]     # (the letters and the lid)
    assert all(takes_light(rest["cards"][n]["picture"]) for n in shining)
    showing, clear = {}, np.ones((size, size), np.float32)
    for n in reversed(pieces):                                              # (from the front to the back)
        card = rest["cards"][n]
        pixels = card["pixels"]
        x0, y0, x1, y1 = card["box"]
        h, w = pixels.shape[:2]
        assert abs(w - (x1 - x0) * scale) < 0.01 and abs(h - (y1 - y0) * scale) < 0.01, n
        left, top = (x0 + place[n][0, 2] + CELL / 2) * scale, (CELL / 2 - y1 - place[n][1, 2]) * scale
        assert abs(left - round(left)) < 0.02 and abs(top - round(top)) < 0.02, (n, left, top)
        left, top = round(left), round(top)
        # (a picture may reach past the cell's edge a little)
        a, b, c, d = max(0, top), min(size, top + h), max(0, left), min(size, left + w)
        part = pixels[a - top : b - top, c - left : d - left]
        if n in shining:
            light = np.zeros((h, w, 4), np.float32)
            light[..., :3] = LIGHT["color"]
            light[a - top : b - top, c - left : d - left] = lit(part)
            light[a - top : b - top, c - left : d - left, 3] *= clear[a:b, c:d]
            showing[n] = (light, (a, b, c, d), (left, top))
        clear[a:b, c:d] *= 1 - part[..., 3]
    shines = {n: (bone_of[n], attachment("%s/%s_shine" % (symbol, n), showing[n][0], rest["cards"][n]["box"], SHRINK_LIT)) for n in shining}
    letters = [n for n in shining if n != "lid"]
    bones.append({"name": "shine", "parent": "symbol"})
    # the steps: together, over one another, they are as strong as the band where each ends
    levels = [LIGHT["strong"] * k / SHINE_STEPS for k in range(SHINE_STEPS + 1)]
    band_slots = []
    for k in range(SHINE_STEPS):
        opaque = 1 - (1 - levels[k + 1]) / (1 - levels[k])
        half = LIGHT["half"] * (1 - (k + 0.5) / SHINE_STEPS)
        names = ["shine%d_%s" % (k, n) for n in shines]
        band = "band%d" % k
        # where x + y / 2 (px of the symbol from its top left corner, y down) is within `half` of the bone's
        edge = lambda side, y: (side * half - y / 2 - CELL / 2 - foot[0, 2], CELL / 2 - y - foot[1, 2])
        corners = [edge(-1, -20), edge(1, -20), edge(1, CELL + 20), edge(-1, CELL + 20)]
        slots[band] = "shine"
        skin[band] = {"band": {"type": "clipping", "end": names[-1], "vertexCount": 4, "vertices": [round(float(v), 3) for p in corners for v in p]}}
        for slot, (bone, what) in zip(names, shines.values()):
            slots[slot] = bone
            skin[slot] = {"shine": dict(what) | {"color": "ffffff%02x" % round(opaque * 255)}}
        band_slots += [band, *names]

    # ------------------------------------------------ what flies about: a slot and a bone each, the idle's apart
    def gap(run, card):
        """In front of how many of the pieces it is, most of the time it shows"""
        ahead = np.array([[run["cards"][p]["depth"][i] > card["depth"][i] for p in pieces] for i in np.nonzero(card["seen"])[0]]).sum(1)
        return int(np.median(ahead))

    flying, gaps = {}, {}                                                   # (animation -> card -> its slot; slot -> its place in the setup)
    for name in ("hit", "land", "idle"):
        run, prefix = runs[name], "idle" if name == "idle" else "fx"
        cards = sorted((gap(run, c), -c["depth"][0], n) for n, c in run["cards"].items() if c["flying"] and c["seen"].any())
        free = [] if name != "land" else sorted(gaps, key=lambda s: (gaps[s], s))
        flying[name] = {}
        for g, _, n in cards:                                               # (the land's: the hit's slot nearest to its place)
            if free:
                slot = min(free, key=lambda s: abs(gaps[s] - g))
                free.remove(slot)
            else:
                slot = "%s%02d" % (prefix, sum(s.startswith(prefix) for s in gaps))
                gaps[slot] = g
            flying[name][n] = slot
    for slot in gaps:
        bones.append({"name": slot, "parent": "root"})
        slots[slot] = slot
        skin.setdefault(slot, {})
    # the order they are drawn in when nothing is keyed: units that stay together, a piece with its light and the whole shine
    units = {n: [n] + ["lit_" + n] * (n in flashing) for n in pieces} | {"band0": band_slots} | {s: [s] for s in gaps}
    setup = [s for s in gaps if gaps[s] == 0]
    for i, n in enumerate(pieces):
        setup += [n] + ["band0"] * (n == letters[-1]) + [s for s in gaps if gaps[s] == i + 1]
    assert sorted(setup) == sorted(units)
    slots = {s: slots[s] for unit in setup for s in units[unit]}

    # ------------------------------------------------ the animations
    index = {s: i for i, s in enumerate(slots)}
    rank = {u: i for i, u in enumerate(setup)}
    bone_at = {b["name"]: (b.get("x", 0), b.get("y", 0)) for b in bones}
    animations, notes = {}, []
    check[symbol] = {}
    for name, run in runs.items():
        times, cards = run["times"], run["cards"]
        bone_keys, slot_keys, notes_keys = {}, {}, 0

        def pose(bone, matrices, far, tolerance):
            poses = pose_of(matrices) - [*bone_at[bone], 0, 0, 0, 0]
            keys = pose_timelines(times, poses, far, tolerance)
            if keys:
                bone_keys[bone] = keys

        pose("symbol", run["carried"], reach["symbol"], KEY_TOL)
        back = undone(run["carried"])
        for bone, n in movers.items():
            pose(bone, times_(back, cards[n]["at"]), reach[bone], KEY_TOL)
        for n in pieces:
            seen, alpha = cards[n]["seen"], cards[n]["alpha"]
            if not seen.all():                                              # (a letter's dent in the chest, while it is off it)
                slot_keys[n] = {"attachment": shown(times, [cards[n]["picture"] if s else None for s in seen])}
                assert n.startswith("socket"), "%s: %s goes out of sight" % (name, n)
            if (np.abs(alpha[seen] - 1) > ALPHA_TOL).any():
                slot_keys.setdefault(n, {})["alpha"] = timeline(times, held(alpha, seen)[:, None], 2 * ALPHA_TOL, ["value"])
            flash = np.clip(cards[n]["flash"], 0, 1)
            if (flash > UNSEEN).any():
                slot, label = "lit_" + n, cards[n]["picture"] + "_lit"
                on = flash > UNSEEN
                near = on | np.append(on[1:], False) | np.append(False, on[:-1])                   # (it fades in and out from nothing)
                slot_keys[slot] = {"attachment": shown(times, [label if o else None for o in near]),
                                   "alpha": timeline(times, np.where(near, flash, 0)[:, None], ALPHA_TOL, ["value"])}

        # the shine, the same on every piece
        shine = cards[shining[0]]["shine"]
        runs_over = (shine > -LIGHT["half"]) & (shine < 1.5 * CELL + LIGHT["half"])
        for n in shining:
            assert np.abs(cards[n]["shine"] - shine)[runs_over].max(initial=0) < 1e-3, "%s: the shine is elsewhere on %s" % (name, n)
        if runs_over.any():
            a, b = np.nonzero(runs_over)[0][[0, -1]]
            assert runs_over[a : b + 1].all()
            step = shine[a + 1] - shine[a]
            path = np.concatenate([[shine[a] - step], shine[a : b + 1], [shine[b] + shine[b] - shine[b - 1]]])       # (on from before to after)
            bone_keys["shine"] = {"translate": timeline(times[a - 1 : b + 2], np.column_stack([path, 0 * path]), KEY_TOL, ["x", "y"], 2)}
            for slot in band_slots:
                label = "band" if slot.startswith("band") else "shine"
                slot_keys[slot] = {"attachment": [at(times[a - 1], name=label), at(times[b + 1], name=None)]}

        for n, slot in flying[name].items():
            card = cards[n]
            seen = card["seen"]
            lasts = seen | np.append(False, seen[:-1])                      # (a frame more, going out)
            lasts &= seen | (card["size"] > 2 * UNSEEN)                     # (but not where it has gone elsewhere)
            labels = []
            for i in range(len(times)):
                if not lasts[i]:
                    labels.append(None)
                    continue
                key, what = picture(card, int(card["cell"][i]) % card["cells"])
                labels.append(put(slot, key, what))
            matrices = held(card["at"], seen)
            x0, y0, x1, y1 = card["box"]
            far = max(1.0, np.hypot(max(abs(x0), abs(x1)), max(abs(y0), abs(y1))) * card["size"].max())
            pose(slot, matrices, far, KEY_TOL_FLYING)
            slot_keys[slot] = {"attachment": shown(times, labels)}
            alpha = np.where(lasts, np.where(seen, card["alpha"], 0), held(card["alpha"], seen))
            if (np.abs(alpha - 1) > ALPHA_TOL).any():
                slot_keys[slot]["alpha"] = timeline(times, alpha[:, None], 2 * ALPHA_TOL, ["value"])

        # the order: changed where two that show swap, as few of them moved out of the setup's as will do
        depths = {n: cards[n] for n in pieces} | {s: cards[n] for n, s in flying[name].items()}
        order_keys, now = [], None
        for i in range(len(times)):
            want = sorted((u for u, card in depths.items() if card["seen"][i]), key=lambda u: -depths[u]["depth"][i])
            if [u for u in now or setup if u in set(want)] == want:
                if now is None:
                    now = list(setup)
                    order_keys.append(at(times[i]))
                continue
            stay = {want[j] for j in longest_rising([rank[u] for u in want])}
            moved = set(want) - stay
            now = [u for u in setup if u not in moved]
            for before, u in zip([None, *want], want):
                if u in moved:
                    now.insert(now.index(before) + 1 if before else 0, u)
            # Spine's offsets: how far a slot moves from its place in the setup; the others fill what is left, in order
            where = {s: j for j, s in enumerate(s for u in now for s in units[u])}
            order_keys.append(at(times[i], offsets=[{"slot": s, "offset": where[s] - index[s]} for u in setup if u in moved for s in units[u]]))
        animations[name] = {"slots": slot_keys, "bones": bone_keys, "drawOrder": order_keys}

        keys = sum(len(t) for b in (*bone_keys.values(), *slot_keys.values()) for t in b.values())
        most = max(sum(c["seen"][i] for c in cards.values()) for i in range(len(times)))
        notes.append("%s %.3f s, %d keys, %d orders, %d cards at most" % (name, times[-1], keys, len(order_keys), most))

        # what to compare Spine's with
        told = check[symbol][name] = {}
        for i in range(0, len(times), 3):
            rows = []
            for n in sorted(cards, key=lambda n: -cards[n]["depth"][i]):
                card = cards[n]
                if not card["seen"][i]:
                    continue
                x0, y0, x1, y1 = card["box"]
                what = picture(card, int(card["cell"][i]) % card["cells"])[1]
                x, y, w, h = what["x"], what["y"], what["width"] / 2, what["height"] / 2
                points = card["at"][i] @ np.array([[x - w, x - w, x + w, x + w], [y - h, y + h, y + h, y - h], [1, 1, 1, 1]])
                rows.append([flying[name].get(n, n), what["path"], round(float(card["alpha"][i]), 4), np.round(points.T, 3).tolist(),
                             round(float(np.clip(card["flash"][i], 0, 1)), 4) if n in flashing else 0])
            told["%.4f" % times[i]] = {"rows": rows, "shine": round(float(shine[i]), 3) if runs_over[i] else None}

    skeleton = {
        "skeleton": {"spine": "4.2.40", "x": -CELL / 2, "y": -CELL / 2, "width": CELL, "height": CELL, "fps": 60},
        "bones": bones,
        "slots": [{"name": s, "bone": b} | ({"attachment": rest["cards"][s]["picture"]} if s in pieces else {}) for s, b in slots.items()],
        "skins": [{"name": "default", "attachments": skin}],
        "animations": animations,
    }
    with open(os.path.join(OUT, symbol + ".json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(skeleton, f, separators=(",", ":"))
    print("SYMBOL %-2s = %-11s %d bones, %d slots, %.0f KB; %s" % (
        symbol, chest, len(bones), len(slots), os.path.getsize(os.path.join(OUT, symbol + ".json")) / 1024, "; ".join(notes)))

    # the still: the user's
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    stills = []
    for theirs in ANIMATIONS.values():
        source = oiio.ImageInput.open(os.path.join(BLENDER_STUFF, "folders", "%s_%s" % (chest, theirs), "layers", "still.png"), config)
        stills.append(source.read_image(format="uint8"))
        source.close()
    assert stills[0].shape == (CELL, CELL, 4) and all(np.array_equal(stills[0], s) for s in stills), "%s: another still" % chest
    write_webp(os.path.join(ASSETS, "symbols", symbol + ".webp"), stills[0])


os.makedirs(OUT, exist_ok=True)
checks = {}
for symbol, chest in SYMBOLS.items():
    export(symbol, chest, checks)

placed, height = skyline_pack(sorted(regions.items(), key=lambda item: (-item[1].shape[0], item[0])), PAGE_W)
assert height <= PAGE_MOST, "the pictures don't fit: %d px high" % height
height += -height % 4
page = np.zeros((height, PAGE_W, 4), np.uint8)
for name, (x, y, w, h) in placed.items():
    page[y : y + h, x : x + w] = np.clip(np.round(regions[name] * 255), 0, 255)
write_webp(os.path.join(OUT, "fs.webp"), page)
with open(os.path.join(OUT, "fs.atlas"), "w", encoding="utf-8", newline="\n") as f:
    f.write("fs.webp\n\tsize: %d, %d\n\tfilter: Linear, Linear\n" % (PAGE_W, height))
    for name, spot in placed.items():
        f.write("%s\n\tbounds: %d, %d, %d, %d\n" % ((name,) + tuple(int(v) for v in spot)))
print("PAGE %d x %d, %d pictures, %.2f of it used" % (PAGE_W, height, len(regions), sum(p.shape[0] * p.shape[1] for p in regions.values()) / PAGE_W / height))
print("WROTE " + ", ".join("%s %.0f KB" % (name, os.path.getsize(os.path.join(OUT, name)) / 1024) for name in sorted(os.listdir(OUT))))

if args:
    with open(args[0], "w", encoding="utf-8") as f:
        json.dump(checks, f)
