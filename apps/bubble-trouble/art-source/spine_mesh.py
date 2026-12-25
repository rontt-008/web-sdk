"""What premiums-spine.py and wild-spine.py turn the user's bending pictures into Spine meshes and an atlas page with (Swamp Fever's
art-source/spine_mesh.py, as it is there):

- the adaptive mesh: a quadtree over Blender's fine grid of a picture, cells up to ROOT points across, split until every
  point in them that shows (a corner of a cell with any picture in it) stays within `tol` px of where Blender puts it, at
  every frame given; cells with nothing in them are left out. Where a cell meets smaller ones, the smaller ones' corners
  on its edges join its own triangles (a fan), so nothing cracks open.
- a picture's moves: all the ways its points go boiled down to a few they share (moves_of).
- skyline packing.
"""
import math

import numpy as np

ROOT = 16            # the quadtree's biggest cells, in Blender's grid steps
PAD = 4              # px between the atlas's pictures


def crop_of(alpha, X, Y, margin):
    """The grid lines round the picture (alpha > 0) plus margin px: (first row, last row, first column, last column)."""
    ys, xs = np.where(alpha > 0)
    j0 = max(0, int(np.searchsorted(Y, ys.min() - margin, side="right")) - 1)
    j1 = min(len(Y) - 1, int(np.searchsorted(Y, ys.max() + 1 + margin, side="left")))
    i0 = max(0, int(np.searchsorted(X, xs.min() - margin, side="right")) - 1)
    i1 = min(len(X) - 1, int(np.searchsorted(X, xs.max() + 1 + margin, side="left")))
    return j0, j1, i0, i1


def showing_cells(alpha, X, Y, box, reach):
    """Which grid cells (rows x columns of the crop) have any picture within reach px of them."""
    j0, j1, i0, i1 = box
    h, w = alpha.shape
    seen = np.zeros((h + 1, w + 1), np.int64)
    seen[1:, 1:] = np.cumsum(np.cumsum(alpha > 0.5 / 255, axis=0), axis=1)
    out = np.zeros((j1 - j0, i1 - i0), bool)
    for j in range(j0, j1):
        ya, yb = max(0, math.floor(Y[j] - reach)), min(h, math.ceil(Y[j + 1] + reach))
        for i in range(i0, i1):
            xa, xb = max(0, math.floor(X[i] - reach)), min(w, math.ceil(X[i + 1] + reach))
            out[j - j0, i - i0] = seen[yb, xb] - seen[ya, xb] - seen[yb, xa] + seen[ya, xa] > 0
    return out


def quadtree_mesh(P, box, show, tol, apart=None):
    """The adaptive mesh over the crop's grid (see the top): its points as (row, column) grid places, its triangles
    as indices into them, and the worst error (px) of a showing point at any frame, and its cell count. No cell lies across
    the edge of the box `apart` (first row, last row, first column, last column of the grid), so what is inside it can be a
    mesh of its own that fits the rest."""
    j0, j1, i0, i1 = box
    ny, nx = j1 - j0 + 1, i1 - i0 + 1
    Pc = P[:, j0:j1 + 1, i0:i1 + 1]                                         # (frames, rows, columns, 2)
    rel = np.zeros((ny, nx), bool)                                           # showing points: corners of showing cells
    for dj in (0, 1):
        for di in (0, 1):
            rel[dj:ny - 1 + dj, di:nx - 1 + di] |= show
    sat = np.zeros((ny, nx), np.int64)
    sat[1:, 1:] = np.cumsum(np.cumsum(show, axis=0), axis=1)
    shows = lambda c: sat[c[1], c[3]] - sat[c[0], c[3]] - sat[c[1], c[2]] + sat[c[0], c[2]] > 0

    def two_triangle_error(c):
        a0, a1, b0, b1 = c
        js, is_ = np.mgrid[a0:a1 + 1, b0:b1 + 1]
        m = rel[a0:a1 + 1, b0:b1 + 1]
        if not m.any():
            return 0.0
        fu = ((is_ - b0) / (b1 - b0))[m]
        fv = ((js - a0) / (a1 - a0))[m]
        A, B, C, D = Pc[:, a0, b0], Pc[:, a0, b1], Pc[:, a1, b1], Pc[:, a1, b0]
        up = (fu >= fv)[None, :, None]
        fu, fv = fu[None, :, None], fv[None, :, None]
        q = np.where(up, A[:, None] + (B - A)[:, None] * fu + (C - B)[:, None] * fv,
                     A[:, None] + (C - D)[:, None] * fu + (D - A)[:, None] * fv)
        return float(np.hypot(*(q - Pc[:, a0:a1 + 1, b0:b1 + 1][:, m]).transpose(2, 0, 1)).max())

    def children(c):
        a0, a1, b0, b1 = c
        rows = [(a0, (a0 + a1) // 2), ((a0 + a1) // 2, a1)] if a1 - a0 >= 2 else [(a0, a1)]
        cols = [(b0, (b0 + b1) // 2), ((b0 + b1) // 2, b1)] if b1 - b0 >= 2 else [(b0, b1)]
        return [(r0, r1, c0, c1) for r0, r1 in rows for c0, c1 in cols]

    unit = lambda c: c[1] - c[0] <= 1 and c[3] - c[2] <= 1

    def across(c):
        if apart is None:
            return False
        r0, r1, k0, k1 = apart[0] - j0, apart[1] - j0, apart[2] - i0, apart[3] - i0
        inside = c[0] >= r0 and c[1] <= r1 and c[2] >= k0 and c[3] <= k1
        return not inside and c[0] < r1 and c[1] > r0 and c[2] < k1 and c[3] > k0

    todo = [(a, min(a + ROOT, ny - 1), b, min(b + ROOT, nx - 1)) for a in range(0, ny - 1, ROOT) for b in range(0, nx - 1, ROOT)]
    leaves = []
    while True:
        while todo:
            c = todo.pop()
            if not shows(c):
                continue
            if unit(c) or not across(c) and two_triangle_error(c) <= tol:
                leaves.append(c)
            else:
                todo += children(c)
        # triangulate: each leaf is a fan over its corners and the smaller neighbours' corners on its edges
        corners = {(a, b) for c in leaves for a in c[:2] for b in c[2:]}
        points, tris, too_far, worst = set(), [], [], 0.0
        fans = []
        for c in leaves:
            a0, a1, b0, b1 = c
            edges = [[(a0, b) for b in range(b0, b1)], [(a, b1) for a in range(a0, a1)],
                     [(a1, b) for b in range(b1, b0, -1)], [(a, b0) for a in range(a1, a0, -1)]]
            edges = [[p for p in e if p in corners] for e in edges]           # each starts at a corner: a, b, c, d
            hanging = [len(e) > 1 for e in edges]
            ring = [p for e in edges for p in e]
            # the apex: a corner neither of whose edges has extra points (no sliver triangles), else the middle
            # point if it is one of Blender's, else the first corner
            k = next((k for k in range(4) if not hanging[k] and not hanging[k - 1]), None)
            if k is not None:
                start = ring.index(edges[k][0])
                ring = ring[start:] + ring[:start]
                fan = [(ring[0], ring[n], ring[n + 1]) for n in range(1, len(ring) - 1)]
            elif (a1 - a0) % 2 == 0 and (b1 - b0) % 2 == 0:
                mid = ((a0 + a1) // 2, (b0 + b1) // 2)
                fan = [(mid, ring[n], ring[(n + 1) % len(ring)]) for n in range(len(ring))]
            else:
                fan = [(ring[0], ring[n], ring[n + 1]) for n in range(1, len(ring) - 1)]
            # check it: every showing point in the leaf, from the fan triangle it lies in
            js, is_ = np.mgrid[a0:a1 + 1, b0:b1 + 1]
            m = rel[a0:a1 + 1, b0:b1 + 1]
            err = 0.0
            if m.any():
                pts = np.column_stack([js[m], is_[m]]).astype(float)
                got = np.zeros((P.shape[0], len(pts), 2)); done = np.zeros(len(pts), bool)
                for t in fan:
                    T = np.array(t, float)
                    M = np.array([T[1] - T[0], T[2] - T[0]]).T
                    if abs(np.linalg.det(M)) < 1e-9:
                        continue
                    l1, l2 = np.linalg.solve(M, (pts - T[0]).T)
                    inside = (l1 >= -1e-9) & (l2 >= -1e-9) & (l1 + l2 <= 1 + 1e-9) & ~done
                    if inside.any():
                        V = [Pc[:, p[0], p[1]] for p in t]
                        got[:, inside] = V[0][:, None] + (V[1] - V[0])[:, None] * l1[inside][None, :, None] \
                            + (V[2] - V[0])[:, None] * l2[inside][None, :, None]
                        done |= inside
                assert done.all(), "a point outside its cell's fan"
                err = float(np.hypot(*(got - Pc[:, js[m], is_[m]]).transpose(2, 0, 1)).max())
            worst = max(worst, err)
            if err > tol and not unit(c):
                too_far.append(c)
            fans.append(fan)
        if not too_far:
            break
        bad = set(too_far)                                                  # split those and triangulate again
        leaves = [c for c in leaves if c not in bad]
        todo = [ch for c in too_far for ch in children(c)]
    for fan in fans:
        for t in fan:
            points.update(t)
    order = sorted(points)
    idx = {p: n for n, p in enumerate(order)}
    tris = [idx[p] for fan in fans for t in fan for p in t]
    return [(a + j0, b + i0) for a, b in order], tris, worst, len(leaves)


def moves_of(moved, tolerance, point_tolerance):
    """moved: (frames, points, 2). The fewest moves that put the points within tolerance: how far each is out at every frame,
    across and up (frames, moves, 2), within +-0.5, and how far each takes each point (moves, points, 2), 0 for those the point
    does without."""
    shares, reaches = [], []
    for axis in (0, 1):
        u, s, v = np.linalg.svd(moved[..., axis], full_matrices=False)
        for count in range(len(s) + 1):
            if np.abs((u[:, :count] * s[:count]) @ v[:count] - moved[..., axis]).max() <= tolerance:
                break
        shares.append(u[:, :count])
        reaches.append(v[:count] * s[:count, None])
    count = max(len(r) for r in reaches)
    share, reach = np.zeros((len(moved), count, 2)), np.zeros((count, moved.shape[1], 2))
    for axis in (0, 1):
        share[:, : len(reaches[axis]), axis], reach[: len(reaches[axis]), :, axis] = shares[axis], reaches[axis]
    for p in range(moved.shape[1]):                                         # (the moves that take it furthest first)
        off, on = moved[:, p].copy(), np.zeros(count, bool)
        for k in np.argsort(-(reach[:, p] ** 2).sum(1)):
            if np.abs(off).max() <= point_tolerance:
                break
            off -= share[:, k] * reach[k, p]
            on[k] = True
        reach[~on, p] = 0
    size = np.maximum(2 * np.abs(share).max(0), 1e-9)
    return share / size, reach * size[:, None]


def skyline_pack(items, page_w):
    """Places [(name, picture)] in that order on a page page_w wide (skyline packing): {name: (x, y, w, h)}, page
    height, as low as it gets."""
    skyline, placed = [[0, 0, page_w]], {}
    for rname, im in items:
        h, w = im.shape[:2]
        W_, H_ = w + PAD, h + PAD
        best = None
        for sx, _, _ in skyline:
            if sx + W_ > page_w:
                continue
            top = max(sy for (x0, sy, sw) in skyline if x0 < sx + W_ and x0 + sw > sx)
            if best is None or (top, sx) < best:
                best = (top, sx)
        top, sx = best
        placed[rname] = (sx + PAD, top + PAD, w, h)
        new = []
        for x0, sy, sw in skyline:
            if x0 + sw <= sx or x0 >= sx + W_:
                new.append([x0, sy, sw])
                continue
            if x0 < sx:
                new.append([x0, sy, sx - x0])
            if x0 + sw > sx + W_:
                new.append([sx + W_, sy, x0 + sw - (sx + W_)])
        new.append([sx, top + H_, W_])
        skyline = sorted(new)
    return placed, max(y + h + PAD for (x, y, w, h) in placed.values())
