"""GRAIN / TEXTURE ENERGY ESTIMATOR, with the three tests Main set.

A median absolute SECOND DIFFERENCE returned exactly zero on this footage, which is not a fact about the water -
it is a degenerate estimator. The codec has already smoothed the second derivative, so what survives compression
is blockiness and quantisation, which a second-difference estimator is structurally blind to. The estimator is
the unit, so candidates are compared on three tests and the one that passes is chosen:
  1. non-zero and stable on quiet water,
  2. clearly larger on a NAMED textured region, reported as a RATIO with both numbers,
  3. the same value on repeated measurement of the same frame - which supplies the spread the ratio is read
     against. A ratio of 4 against a spread of 0.2 is a signal; a ratio of 1.5 against the same spread is not.
"""
import numpy as np
from scipy import ndimage as ndi


def est_highpass(L, y0, x0, s=40):
    p = L[y0:y0 + s, x0:x0 + s]
    return float(np.std(p - ndi.median_filter(p, size=3)))


def est_laplacian(L, y0, x0, s=40):
    p = L[y0:y0 + s, x0:x0 + s]
    return float(np.mean(np.abs(ndi.laplace(p))))


def est_blockiness(L, y0, x0, s=40):
    p = L[y0:y0 + s, x0:x0 + s]
    gx = np.abs(np.diff(p, axis=1)); gy = np.abs(np.diff(p, axis=0))
    bx = np.arange(7, gx.shape[1], 8); by = np.arange(7, gy.shape[0], 8)
    across = np.concatenate([gx[:, bx].ravel(), gy[by, :].ravel()])
    mx = np.ones(gx.shape[1], bool); mx[bx] = False
    my = np.ones(gy.shape[0], bool); my[by] = False
    inside = np.concatenate([gx[:, mx].ravel(), gy[my, :].ravel()])
    return float(across.mean() / max(inside.mean(), 1e-9))


def est_plain_sd(L, y0, x0, s=40):
    return float(np.std(L[y0:y0 + s, x0:x0 + s]))


ESTIMATORS = {"highpass sd": est_highpass, "mean |laplacian|": est_laplacian,
              "blockiness ratio": est_blockiness, "plain sd": est_plain_sd}


def patch_series(fn, L, y0, x0, s=40, n=5, step=6):
    vals = [fn(L, y0 + i * step, x0 + i * step, s) for i in range(n)]
    return float(np.mean(vals)), float(np.std(vals)), vals
