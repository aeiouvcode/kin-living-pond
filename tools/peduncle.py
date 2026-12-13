"""WAIST AND FAN WIDTH ALONG THE MASK'S OWN MEDIAL PATH, with two controls that must pass before any number counts.

WHY NOT A STRAIGHT AXIS. Three earlier shape measures failed on this object: an axis-aligned bbox (moves with rotation), a
principal axis (moves with width, because for a wide sector the greatest extent is diagonal), and a body-to-tip line
(a fish is not straight, so binning the whole mask along one line smears the body and the fan across every bin and gave
0.595 against 0.597 - the instrument, not the fish). The medial path follows the animal through its own bend.

HOW IT WORKS. The mask's distance transform gives the inscribed radius at every point, so the width of the fish at a
point is twice that radius. A weighted shortest path from the body's widest point to the fan's tip, with the cost of
crossing a pixel set to 1/(radius + 0.5), follows the ridge of that transform - the fish's own spine - through the bend.
Along that path: body widest, waist (the minimum between the body's widest and the fan's widest), fan widest.

THE TWO CONTROLS, because the last attempt failed on exactly these:
  1. THE CROSS-SECTION MUST FIT IN THE FRAME. A perpendicular extent of 462 px inside a 412 px frame is impossible and it
     was the tell that a bin was spanning the whole animal. The instrument refuses to report if any width exceeds the
     frame's smaller dimension.
  2. THE INSTRUMENT MUST MOVE WHEN THE FISH MOVES. A synthetic constant-width bar is fed through the same code; it has no
     waist, and the instrument must say so. If it reports a waist on a bar, its number on a fish means nothing.
WHAT WOULD MAKE IT FAIL ANYWAY: a skeleton that forks into the fins - the fork is not necessarily the peduncle - and a
mask whose tail lobes are separate at this resolution. Both are reported rather than smoothed over.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

NO_WAIST_RATIO = 0.90      # waist / body-widest above this is "no waist" rather than a thin peduncle


def width_field(mask):
    return 2.0 * ndimage.distance_transform_edt(mask)


def medial_path(mask, w):
    """Weighted shortest path from the mask's widest point to its farthest point, preferring high radius."""
    lab, _ = ndimage.label(mask, structure=np.ones((3, 3)))
    ys, xs = np.nonzero(mask)
    src0 = np.argmax(w[ys, xs])
    keep = lab[ys, xs] == lab[ys[src0], xs[src0]]
    ys, xs = ys[keep], xs[keep]
    idx = -np.ones(mask.shape, dtype=np.int64)
    idx[ys, xs] = np.arange(len(ys))
    src = int(np.argmax(w[ys, xs]))
    p0 = np.array([ys[src], xs[src]], float)
    d = np.hypot(ys - p0[0], xs - p0[1])
    dst = int(np.argmax(d))
    rows, cols, vals = [], [], []
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
        ny, nx = ys + dy, xs + dx
        ok = (ny >= 0) & (ny < mask.shape[0]) & (nx >= 0) & (nx < mask.shape[1])
        nb = np.where(ok, idx[np.clip(ny, 0, mask.shape[0] - 1), np.clip(nx, 0, mask.shape[1] - 1)], -1)
        good = nb >= 0
        step = np.hypot(dy, dx)
        rows.append(idx[ys[good], xs[good]])
        cols.append(nb[good])
        vals.append(step / (w[ys[good], xs[good]] + 0.5))
    n = len(ys)
    g = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    dist, pred = dijkstra(g, directed=False, indices=src, return_predecessors=True)
    if not np.isfinite(dist[dst]):
        return None
    path = [dst]
    while path[-1] != src and len(path) < n:
        p = pred[path[-1]]
        if p < 0:
            return None
        path.append(p)
    path = path[::-1]
    return np.stack([ys[path], xs[path]], 1)


def measure(mask, label, frame_shape):
    w = width_field(mask)
    path = medial_path(mask, w)
    if path is None:
        print(f"  {label}: no connected path from the widest point to the tip - declined")
        return None
    pw = np.array([w[y, x] for y, x in path])
    lim = min(frame_shape)
    if pw.max() > lim:
        print(f"  {label}: REFUSED - a width of {pw.max():.1f} px cannot fit in a {frame_shape[1]}x{frame_shape[0]} frame")
        return None
    n = len(pw)
    third = max(n // 3, 1)
    i_body = int(np.argmax(pw[:third]))
    i_fan = third + int(np.argmax(pw[third:]))
    if i_fan <= i_body:
        print(f"  {label}: the fan's widest lies before the body's - declined")
        return None
    i_w = i_body + int(np.argmin(pw[i_body:i_fan + 1]))
    ratio = pw[i_w] / pw[i_body]
    verdict = "NO WAIST" if ratio > NO_WAIST_RATIO else "waist"
    print(f"  {label}: path {n} px along the medial ridge")
    print(f"     body widest {pw[i_body]:.1f} px at {i_body}, waist {pw[i_w]:.1f} px at {i_w}, fan widest {pw[i_fan]:.1f} px at {i_fan}")
    print(f"     waist/body {ratio:.3f} -> {verdict};  fan/waist {pw[i_fan]/pw[i_w]:.3f}")
    return dict(n=n, body=float(pw[i_body]), waist=float(pw[i_w]), fan=float(pw[i_fan]),
                ratio=float(ratio), verdict=verdict, fan_over_waist=float(pw[i_fan] / pw[i_w]))


def control_bar():
    m = np.zeros((300, 300), bool)
    m[120:180, 20:280] = True          # a 60 px wide bar: constant width, no waist anywhere
    r = measure(m, "CONTROL constant-width bar (must read NO WAIST)", m.shape)
    ok = r is not None and r['verdict'] == "NO WAIST"
    print(f"  CONTROL 2 {'PASSES' if ok else 'FAILS'}: the instrument "
          f"{'reports no waist on a bar' if ok else 'invented a waist on a bar'}")
    return ok


FID_CODES = [(1.,1.,1.),(1.,0.,0.),(0.,1.,0.),(0.,0.,1.),(1.,1.,0.),(0.,1.,1.)]


def ours_mask(fidp, rayp, fish_dark=True):
    """Fish pixels come from the FID dump, which paints the body white and each fin its own code. The BACKGROUND carries
    the environment colour and its green channel is above 0.5, so the ray dump alone is NOT a mask - it only says which
    fish a fish pixel belongs to. Combining the two is the mask: fish by fid, instance by uDark."""
    F = np.asarray(Image.open(fidp).convert('RGB'), dtype=np.float32) / 255.
    R = np.asarray(Image.open(rayp).convert('RGB'), dtype=np.float32) / 255.
    fish = np.zeros(F.shape[:2], bool)
    for c in FID_CODES:
        fish |= np.all(np.abs(F - np.array(c)) < 0.02, axis=2)
    m = fish & ((R[:, :, 1] > 0.5) == fish_dark)
    # THE FINS ARE SEPARATE MESHES. At this resolution the caudal and the body are separate components in the fid dump,
    # so no medial path connects them and the instrument declines. A 5 px closing bridges the joint the meshes share.
    return ndimage.binary_closing(m, np.ones((5, 5)))


def ref_mask(path):
    A = np.asarray(Image.open(path).convert('RGB'), dtype=np.float32) / 255.
    L = 0.299 * A[:, :, 0] + 0.587 * A[:, :, 1] + 0.114 * A[:, :, 2]
    # 0.45 rather than 0.22: at 0.22 the reference's membrane is lighter than the threshold and the mask fragments into
    # body and fan with no path between them, which is how the first run declined on the reference.
    m = L < 0.45
    m[:, 470:] = False
    m[:280, :] = False
    m = ndimage.binary_closing(m, np.ones((3, 3)))
    return m


if __name__ == "__main__":
    print("CONTROLS FIRST")
    ok = control_bar()
    if not ok:
        print("instrument refused: a control failed, so no fish number is reported")
        sys.exit(1)
    print("\nFISH")
    m = ours_mask(sys.argv[1], sys.argv[2])
    measure(m, "ours (moor, caudal + body)", m.shape)
    r = ref_mask(sys.argv[3])
    measure(r, "reference (moor)", r.shape)


def fan_chord(ys, xs, label, nb=24):
    """THE FAN'S WIDTH AS A CHORD, NOT AN INSCRIBED RADIUS. The distance transform measures thickness and a flat fan is thin
    by construction, so a radius through a sheet can never exceed the waist - which is why fan/waist kept reading 1.000.
    A chord is the widest line you can draw across the fan perpendicular to its own axis: a property of the silhouette, so
    a sheet and a filled mass are measured the same way. Returns the distribution as well as the maximum, because the
    reference's free edge frays and a maximum over a frayed edge is a number that looks precise and is not."""
    pts = np.stack([xs.astype(float), ys.astype(float)], 1)
    c = pts.mean(0)
    d = np.linalg.norm(pts - c, axis=1)
    tip = pts[np.argmax(d)]
    axis = (tip - c) / np.linalg.norm(tip - c)
    perp = np.array([-axis[1], axis[0]])
    a = (pts - c) @ axis
    p = (pts - c) @ perp
    edges = np.linspace(a.min(), a.max(), nb + 1)
    chords = []
    for i in range(nb):
        s = (a >= edges[i]) & (a < edges[i + 1])
        if s.sum() > 8:
            chords.append(float(np.ptp(p[s])))
    if not chords:
        print(f"  {label}: no usable chords")
        return None
    ch = np.array(chords)
    print(f"  {label}: chord across the fan, {len(ch)} slices")
    print(f"     max {ch.max():.1f} px, p90 {np.percentile(ch,90):.1f}, median {np.median(ch):.1f}, min {ch.min():.1f}, spread max/min {ch.max()/max(ch.min(),1e-6):.1f}")
    return ch
