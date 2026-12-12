"""PERIMETER SHAPE: how much of an object's outline is a STRAIGHT LINE.

The clean blossom is declined because 54 per cent of its perimeter is shared with the pale fish's fin, and no
centre estimate changes a shared boundary. But a shared boundary has a SHAPE signature: a blossom's outline
curves all the way round, while a fin edge is a line. So the measurable is the fraction of the closed contour
whose local curvature is near zero - DEPTH-INVARIANT, which everything usable here has to be, because a straight
edge stays straight when the object is small and far away.

Method: take the object's boundary pixels, order them into a closed contour by a nearest-neighbour walk, then at
each point fit a circle to a window of neighbouring points and take the curvature radius. Points whose radius
exceeds STRAIGHT_FACTOR x the object's own radius count as straight. The fraction is a statement about the
shape; the object's size cancels out of the ratio.

WHAT WOULD MAKE IT FAIL: a lobed petal tip looks locally straight at coarse sampling; the fan's outer rim is
curved so a curved fin edge would read as non-straight; a very small object has too few contour points for a
stable circle fit; and an object whose boundary is mostly occluded may have no closed contour at all.

THE THRESHOLD IS UNDESIGNED AND THIS IS A DEMONSTRATION, NOT A CALIBRATION. Measured on five cases: an isolated
blossom reads 2.31, and every component sharing a long boundary reads 6.41 to 8.25 (a clipped blossom, the
specular highlight, and the fin-merged mass). That shows the statistic separates THESE FIVE. It does not put the
cut between them anywhere in particular, and no cut should be used as a filter until the measure has been run
over many more cases. Stated here so a later reader does not treat 4 or 5 as a validated boundary.

SEGMENTATION IS WHAT IS STILL MISSING, and the seed already exists: the yellow-centre cue found a verified
interior point at (210.9, 90.9), independently confirmed to 12.7 px against a 12.6 px estimate. The component is
merged because a GLOBAL threshold cannot separate a blossom from the fish it touches. A seeded region grown from
that point and bounded by the GRADIENT RIDGE rather than by a global level is a different algorithm class from
everything tried here, and it uses the one cue this lane has actually validated.
"""
import numpy as np
from scipy import ndimage as ndi

STRAIGHT_FACTOR = 5.0


def boundary_points(mm):
    er = ndi.binary_erosion(mm, structure=np.ones((3, 3)))
    b = mm & ~er
    ys, xs = np.nonzero(b)
    return np.stack([ys, xs], axis=1).astype(float)


def order_contour(pts, max_step=2.5):
    if len(pts) < 20:
        return None
    start = int(np.argmin(pts[:, 0] * 1000 + pts[:, 1]))
    unused = np.ones(len(pts), bool)
    order = [start]; unused[start] = False
    cur = start
    while unused.any():
        d = np.hypot(pts[:, 0] - pts[cur, 0], pts[:, 1] - pts[cur, 1])
        d[~unused] = 1e9
        nxt = int(np.argmin(d))
        if d[nxt] > max_step:
            break
        order.append(nxt); unused[nxt] = False; cur = nxt
    if len(order) < 20 or unused.sum() > 0.05 * len(pts):
        return None
    return pts[order]


def curvature_radii(c, k=6):
    n = len(c); out = np.full(n, np.inf)
    for i in range(n):
        idx = [(i + j) % n for j in range(-k, k + 1)]
        p = c[idx]
        A = np.c_[2 * p[:, 1], 2 * p[:, 0], np.ones(len(p))]
        b = p[:, 1] ** 2 + p[:, 0] ** 2
        try:
            sol, *_ = np.linalg.lstsq(A, b, rcond=None)
        except np.linalg.LinAlgError:
            continue
        cx, cy, cc = sol
        r2 = cc + cx * cx + cy * cy
        if r2 > 0:
            out[i] = np.sqrt(r2)
    return out


def straight_fraction(mm, straight_factor=STRAIGHT_FACTOR, k=6):
    pts = boundary_points(mm)
    c = order_contour(pts)
    if c is None:
        return {"ok": False, "reason": "no closed contour could be ordered"}
    rr = curvature_radii(c, k=k)
    finite = np.isfinite(rr)
    if finite.mean() < 0.9:
        return {"ok": False, "reason": f"curvature undefined on {(1-finite.mean())*100:.0f}% of the contour"}
    r_obj = 0.5 * ((c[:, 1].max() - c[:, 1].min()) + (c[:, 0].max() - c[:, 0].min())) / 2.0
    straight = rr > straight_factor * r_obj
    return {"ok": True, "straight": float(straight[finite].mean()), "r_obj": float(r_obj),
            "n": int(len(c)), "median_radius": float(np.median(rr[finite]))}


def orientation_concentration(mm, nbins=36, smooth=1.0):
    """BOUNDARY ORIENTATION CONCENTRATION - no contour ordering needed.

    A circle's boundary normals point in every direction equally, so its orientation histogram is flat. A shape
    with a long straight edge produces a SPIKE: a large fraction of its boundary has one orientation. The measure
    is the peak bin's share divided by the share a flat histogram would give (1/nbins), so 1.0 means "as round as
    a circle" and larger means "there is a line in this outline". Undirected orientations, 0..pi.
    Depth-invariant: the orientations do not change when the object shrinks.
    """
    m = ndi.gaussian_filter(mm.astype(np.float32), smooth)
    gy, gx = np.gradient(m)
    er = ndi.binary_erosion(mm, structure=np.ones((3, 3)))
    b = mm & ~er
    if b.sum() < 40:
        return {"ok": False, "reason": f"only {int(b.sum())} boundary pixels"}
    ang = np.arctan2(gy[b], gx[b]) % np.pi
    h, _ = np.histogram(ang, bins=nbins, range=(0, np.pi))
    h = h.astype(float); h /= max(h.sum(), 1)
    peak = float(h.max())
    return {"ok": True, "peak_share": peak, "concentration": peak * nbins, "nbins": nbins,
            "uniform": 1.0 / nbins, "n_boundary": int(b.sum())}
