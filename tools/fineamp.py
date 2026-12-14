"""FINE AMPLITUDE AT THE FALL, PER CLASS. The number the gain is aimed at, and the dose-response that tests whether the gain
moves it.

WHY IT EXISTS. The lane's one established finding is a ratio: on a pale fin's margin against WATER, the reference's fine contrast
runs 8.10 to 15.84 by quintile against our 2.62 to 3.87, about 3.3 times, consistent across five bins and across the earlier scale
sweep. That ratio came from an instrument rebuilt twice since, so this file re-establishes it with ONE rule and, more usefully,
measures the DOSE-RESPONSE of a gain - a within-our-renders question that needs no cross-image calibration at all.

THE RULE, stated once and used on every image.
  (1) The margin is scallop.py's GRADIENT RIDGE, imported rather than re-implemented because it is the detector that survived its
      own checks: the steepest falling gradient along each ray from the root, the threshold only gating that the fall ends below it.
  (2) INSIDE the margin, at radii margin-10 to margin-3 px, the luma is sampled per ray.
  (3) FINE AMPLITUDE is that per-ray series minus its own 12 degree moving average, averaged over the rays of a class. Twelve
      degrees is the envelope the lane fixed when it established the fold scale at about nine degrees, so this is the fine band and
      it is the same band on both images. Reported as a per-ray mean with a bootstrap interval, so it is intensive and does not
      scale with the arc.
  (4) THE CLASS is decided by what lies BEYOND the fall, at radii margin+3 to margin+10, because that is what made the first version
      of this measurement meaningless: a margin against blue water, against the black moor and against a blossom petal are three
      different edges, and averaging them is not a comparison between two renders. Water is within 0.12 of the image's own water
      level, dark fish is more than 0.25 below it, anything else is OTHER, which is reported and never folded into the water class.

WHAT IT WILL NOT DO. It does not decide whether a difference is real, and a class with fewer than 20 rays is printed as too few to
quote rather than given a number. The covered fraction of the fin's boundary is NOT measured here, and the water class is biased
toward the calmest arc because the detector only finds a margin where nothing more contrasty is nearby - so every number out of
this file is a claim about that arc, not about the fin.

USAGE
  python3 tools/fineamp.py --image /tmp/ref/f_004.png --box 330 530 110 350 --root 505 235 --label reference
  python3 tools/fineamp.py --image /tmp/ZBASE/f_23.50.png --box 110 305 160 440 --root 250.7 287.8 --label ours
"""

import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scallop import luma, mask_and_root, margin_gradient  # noqa: E402

ENV_DEG = 12.0
# THE BAND IS A FRACTION OF THE FIN'S OWN RADIAL EXTENT, NOT A NUMBER OF PIXELS (Dec 14 18:1x). The first version sampled 3 to 10
# px inside the margin on both images, and that is not the same place inside the thing measured: the reference's fan is about twice
# as many pixels across as ours, so an absolute band sits proportionally deeper on our frame, in the middle of the free-edge alpha
# fade, and reads a gradient the reference's band never sees. A measurement compared between two images must be taken at the same
# RELATIVE place inside the thing measured. These fractions are of the fin's radial extent R.
IN_LO, IN_HI = -0.060, -0.020   # inside the margin, as a fraction of R
OUT_LO, OUT_HI = 0.020, 0.060   # beyond the fall, as a fraction of R
WATER_TOL = 0.12
DARK_DROP = 0.25
MIN_RAYS = 20
FRAC = 0.50                   # the threshold fraction scallop.py's quotable number uses


def band_mean(L, root, ang, r0, r1):
    """Mean luma on the segment of one ray between radii r0 and r1."""
    vals = []
    n = max(2, int(abs(r1 - r0)) + 1)
    for i in range(n):
        r = r0 + (r1 - r0) * (i / (n - 1))
        x = root[0] + r * np.cos(ang)
        y = root[1] + r * np.sin(ang)
        xi, yi = int(round(x)), int(round(y))
        if 1 <= yi < L.shape[0] - 1 and 1 <= xi < L.shape[1] - 1:
            vals.append(float(L[yi - 1:yi + 2, xi - 1:xi + 2].mean()))
    return float(np.mean(vals)) if vals else np.nan


def smooth_series(v, deg, step):
    """Moving average over a fixed angular window, edges reflected."""
    k = max(1, int(round(deg / step)))
    if k % 2 == 0:
        k += 1
    vv = np.pad(v, k // 2, mode="reflect")
    return np.convolve(vv, np.ones(k) / k, mode="valid")


def measure(path, box, root_arg, bgbox, label, depth=None):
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
    thr = bg + FRAC * (peak - bg)

    rt, span, m = mask_and_root(L, box, thr, root_arg)
    if rt is None:
        print("%-12s no mask above threshold - no number" % label)
        return None
    angs, rad, grad = margin_gradient(L, rt, span[2], thr)
    keep = np.isfinite(rad) & (rad > 0)
    angs, rad = angs[keep], rad[keep]
    if len(angs) < MIN_RAYS:
        print("%-12s TOO FEW RAYS (%d) - no number" % (label, len(angs)))
        return None
    step = float(np.degrees(np.median(np.diff(np.sort(angs)))))
    step = max(step, 0.25)

    R = span[2]
    ilo, ihi = (IN_LO, IN_HI) if depth is None else (-depth[1], -depth[0])
    inside = np.array([band_mean(L, rt, a, r + ilo * R, r + ihi * R) for a, r in zip(angs, rad)])
    outside = np.array([band_mean(L, rt, a, r + OUT_LO * R, r + OUT_HI * R) for a, r in zip(angs, rad)])
    ok = np.isfinite(inside) & np.isfinite(outside)
    angs, inside, outside = angs[ok], inside[ok], outside[ok]

    # the envelope is built on the whole accepted series and only then split by class: splitting first would put a seam at every
    # class boundary straight into the amplitude being measured
    order = np.argsort(angs)
    angs, inside, outside = angs[order], inside[order], outside[order]
    fine = np.abs(inside - smooth_series(inside, ENV_DEG, step))

    cls = np.where(np.abs(outside - bg) <= WATER_TOL, "water",
                   np.where(outside < bg - DARK_DROP, "darkfish", "other"))

    rng = np.random.default_rng(7)
    print("%-12s rays %3d  step %.2f deg  bg %.3f  peak %.3f  thr %.3f  R %.1f  band %.1f-%.1f px inside"
          % (label, len(angs), step, bg, peak, thr, R, -ihi * R, -ilo * R))
    out = {"label": label, "n_total": int(len(angs))}
    for c in ("water", "darkfish", "other"):
        mm = cls == c
        n = int(mm.sum())
        share = 100.0 * n / len(angs)
        if n < MIN_RAYS:
            print("  %-9s n=%3d  share %5.1f%%  TOO FEW TO QUOTE" % (c, n, share))
            out[c] = None
            continue
        vals = fine[mm]
        boots = [rng.choice(vals, size=n, replace=True).mean() for _ in range(2000)]
        lo, hi = np.percentile(boots, [2.5, 97.5])
        print("  %-9s n=%3d  share %5.1f%%  fine amplitude %6.2f  [%5.2f-%5.2f]   (x1000 luma)"
              % (c, n, share, 1000 * vals.mean(), 1000 * lo, 1000 * hi))
        out[c] = dict(n=n, share=share, amp=1000 * float(vals.mean()), lo=1000 * float(lo), hi=1000 * float(hi))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--box", type=float, nargs=4, required=True, metavar=("X0", "X1", "Y0", "Y1"))
    ap.add_argument("--root", type=float, nargs=2, default=None)
    ap.add_argument("--bgbox", type=float, nargs=4, default=None, metavar=("X0", "X1", "Y0", "Y1"),
                    help="water patch: rows y0..y1, cols x0..x1, in that flag order x0 x1 y0 y1")
    ap.add_argument("--label", default="image")
    ap.add_argument("--depth", type=float, nargs=2, default=None, metavar=("NEAR", "FAR"),
                    help="sampling band as fractions of R inside the margin, e.g. 0.02 0.06")
    a = ap.parse_args()
    measure(a.image, a.box, a.root, a.bgbox, a.label, a.depth)


if __name__ == "__main__":
    main()
