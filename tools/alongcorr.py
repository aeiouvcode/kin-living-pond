"""IS THE FAN INTERIOR'S HIGH-FREQUENCY ENERGY GRAIN OR STRUCTURE? One number: the correlation length, in pixels.

WHY. The depth sweep (LANE-RECORD Dec 14 18:1x) found the reference's fine amplitude PEAKS in the fan's interior at 0.20-0.30 of the
fin's radial extent, at 42.65 against our 18.60, while the image of that same interior shows a soft mottled veil with no ribs in it and
ours shows a hard pleated surface. More high-frequency energy where there is visibly LESS structure is the signature of grain rather
than structure: a compressed video frame carries block noise, ringing and sensor grain, and every one of those is high-frequency energy
to an instrument that cannot tell texture from noise. Main's test decides which it is, and it is the same along-width autocorrelation
already run on the bottom row, applied to the interior.

THE TEST. Take the fin's own margin geometry (scallop.py's gradient ridge, the same detector as every other number in this lane), keep
the rays whose far side is WATER, and sample the image on a uniform angular grid over that arc at depths 0.18 to 0.32 of R. Each row of
that unrolled patch is a cut ACROSS the fin at one depth. High-pass each row by removing a moving average wider than any fold (default
6 degrees), then autocorrelate along the row and convert lag to pixels with px = lag_rad * r.

  a correlation length of 1 to 2 px is NOISE - compression, grain, ringing - and the fix is a mottle or noise term on the surface;
  a correlation length of several px is STRUCTURE, and geometry-versus-shading is the right question.

WHAT IT DOES NOT DO. It does not say whether the structure, if there is any, is ribs or mottle: a correlation length of 3 px is
consistent with both. It reports the length and the autocorrelation at lags 1, 2, 3 and 8 px, and lag 8 is there because an H.264
block grid would show a bump there and would otherwise be read as a 8 px fold.

USAGE
  python3 tools/alongcorr.py --image /tmp/ref/f_004.png --box 330 530 110 350 --root 505 235 --bgbox 370 395 140 165 --label ref
  python3 tools/alongcorr.py --image /tmp/ZBASE/f_23.50.png --box 110 305 160 440 --root 250.7 287.8 --bgbox 140 165 190 215 --label ours
"""

import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scallop import luma, mask_and_root, margin_gradient  # noqa: E402

DEPTHS = (0.18, 0.32)     # fraction of R inside the margin, the band the reference peaks in
GRID_DEG = 0.25           # angular sampling of the unrolled patch
HIGHPASS_DEG = 6.0        # the moving average removed from each row
WATER_TOL = 0.12
DARK_DROP = 0.25


def bilinear(L, x, y):
    x0, y0 = int(np.floor(x)), int(np.floor(y))
    fx, fy = x - x0, y - y0
    if x0 < 0 or y0 < 0 or x0 + 1 >= L.shape[1] or y0 + 1 >= L.shape[0]:
        return np.nan
    return (L[y0, x0] * (1 - fx) * (1 - fy) + L[y0, x0 + 1] * fx * (1 - fy)
            + L[y0 + 1, x0] * (1 - fx) * fy + L[y0 + 1, x0 + 1] * fx * fy)


def run(path, box, root_arg, bgbox, label):
    A, L = luma(path)
    x0, x1, y0, y1 = [int(round(v)) for v in box]
    box = (x0, x1, y0, y1)
    sub = L[y0:y1, x0:x1]
    if bgbox:
        bx0, bx1, by0, by1 = [int(round(v)) for v in bgbox]
        bg = float(np.median(L[by0:by1, bx0:bx1]))
    else:
        bg = float(np.percentile(sub, 5))
    peak = float(np.percentile(sub, 99))
    thr = bg + 0.5 * (peak - bg)

    rt, span, m = mask_and_root(L, box, thr, root_arg)
    R = span[2]
    angs, rad, grad = margin_gradient(L, rt, R, thr)
    ok = np.isfinite(rad) & (rad > 0)
    angs, rad = angs[ok], rad[ok]
    # the class is decided at the same relative depth beyond the fall, exactly as fineamp.py does it
    out_r = rad + 0.04 * R
    outs = np.array([bilinear(L, rt[0] + r * np.cos(a), rt[1] + r * np.sin(a)) for a, r in zip(angs, out_r)])
    keep = np.isfinite(outs) & (np.abs(outs - bg) <= WATER_TOL)
    angs, rad = angs[keep], rad[keep]
    if len(angs) < 60:
        print("%-8s only %d water-class rays - no number" % (label, len(angs)))
        return
    # a uniform angular grid over the arc, nearest accepted ray at each grid angle
    order = np.argsort(angs)
    angs, rad = angs[order], rad[order]
    a_lo, a_hi = angs[0], angs[-1]
    grid = np.arange(a_lo, a_hi, np.radians(GRID_DEG))
    radg = np.interp(grid, angs, rad)

    nd = 15
    depths = np.linspace(DEPTHS[0], DEPTHS[1], nd)
    patch = np.full((nd, len(grid)), np.nan)
    for i, d in enumerate(depths):
        for j, (a, r) in enumerate(zip(grid, radg)):
            rr = r * (1.0 - d)
            patch[i, j] = bilinear(L, rt[0] + rr * np.cos(a), rt[1] + rr * np.sin(a))

    step_deg = GRID_DEG
    k = max(3, int(round(HIGHPASS_DEG / step_deg)))
    if k % 2 == 0:
        k += 1
    ker = np.ones(k) / k
    rows, px_per_lag = [], []
    for i in range(nd):
        row = patch[i]
        if not np.isfinite(row).all():
            continue
        smooth = np.convolve(np.pad(row, k // 2, mode="reflect"), ker, mode="valid")
        res = row - smooth
        rows.append(res)
        px_per_lag.append(np.radians(step_deg) * radg.mean() * (1.0 - depths[i]))
    rows = np.array(rows)
    px_per_lag = float(np.mean(px_per_lag))

    maxlag = 20
    ac = np.zeros(maxlag)
    for res in rows:
        res = res - res.mean()
        den = float(np.dot(res, res))
        if den <= 0:
            continue
        for lag in range(maxlag):
            ac[lag] += float(np.dot(res[:-lag or None], res[lag:])) / den
    ac /= len(rows)

    # the correlation length is the first zero crossing, linearly interpolated, in pixels
    zero = np.nan
    for lag in range(1, maxlag):
        if ac[lag] <= 0:
            f = ac[lag - 1] / (ac[lag - 1] - ac[lag])
            zero = (lag - 1 + f) * px_per_lag
            break
    at = lambda n: ac[int(round(n / px_per_lag))] if int(round(n / px_per_lag)) < maxlag else np.nan
    print("%-8s water rays %3d  R %.1f px  %.3f px per lag  rows %d" % (label, len(angs), R, px_per_lag, len(rows)))
    print("  rms residual %.4f   corr length (first zero) %5.2f px   at 1/e: %s"
          % (rows.std(), zero, "%.2f px" % (np.interp(1 / np.e, ac[::-1], np.arange(maxlag)[::-1] * px_per_lag)) if ac.max() > 0 else "n/a"))
    print("  autocorr at lag 1 px %+.3f   2 px %+.3f   3 px %+.3f   8 px %+.3f   (lag 8 tests an H.264 block grid)"
          % (at(1), at(2), at(3), at(8)))
    print("  verdict: %s" % ("NOISE - decorrelates inside two pixels" if zero < 2.0 else
                             "STRUCTURE - correlation survives past two pixels" if zero < 6.0 else
                             "LONG-RANGE - longer than any fold at this scale"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--box", type=float, nargs=4, required=True, metavar=("X0", "X1", "Y0", "Y1"))
    ap.add_argument("--root", type=float, nargs=2, default=None)
    ap.add_argument("--bgbox", type=float, nargs=4, default=None, metavar=("X0", "X1", "Y0", "Y1"))
    ap.add_argument("--label", default="image")
    a = ap.parse_args()
    run(a.image, a.box, a.root, a.bgbox, a.label)


if __name__ == "__main__":
    main()
