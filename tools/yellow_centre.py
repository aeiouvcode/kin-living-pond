"""CENTRE FROM THE YELLOW CENTRE - a cue that is NOT radial structure.

Why this cue. A centre taken from the blob centroid drifts toward any bright neighbour, and a centre chosen to
maximise the five-fold amplitude is self-fulfilling (it invented 5f = 0.201 on a fish's body). The yellow centre
is a COLOUR cue: no radial symmetry to fit, so it cannot be accused of tuning the petal count, and it is what a
person uses to find the middle of a cherry blossom. The five-fold fit then becomes a CHECK on a centre that came
from somewhere else, which is what makes it evidence.

The colour criterion is the one already used in this lane to count yellow centres in the reference video:
R > 0.75, G between 0.55 and 0.92, B < 0.55, R - B > 0.25, which found 379 to 508 px per reference frame at a
mean RGB of (0.84 0.61 0.43).

WHAT WOULD MAKE IT FAIL: a blossom whose centre is not visible (edge-on, occluded, out of focus); a warm object
that is not a centre; a centre small enough to be lost to compression; a blossom whose centre is off-pixel. Each
of those declines rather than guessing.
"""
import numpy as np


def find_yellow_centre(a, near_xy=None, radius=70):
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    m = (R > 0.75) & (G > 0.55) & (G < 0.92) & (B < 0.55) & ((R - B) > 0.25)
    if not m.any():
        return None
    if near_xy is not None:
        x0, y0 = near_xy
        H, W = m.shape
        yy, xx = np.mgrid[0:H, 0:W]
        m = m & (np.hypot(xx - x0, yy - y0) <= radius)
        if not m.any():
            return None
    ys, xs = np.nonzero(m)
    return float(xs.mean()), float(ys.mean()), int(m.sum())
