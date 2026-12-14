"""THE FIN'S FREE EDGE AS THE BOUNDARY OF A CONNECTED REGION. Replaces the gradient-ridge margin, which was not on the fin.

WHY THIS EXISTS. scallop.py's margin was the steepest falling gradient along each ray, and its own --dump showed where that lands: on ours
the accepted points run along blossom outlines, the body's flank and the caption, and on the reference they sit almost entirely on blossom
petals with barely any on the fin. So the scallop depth and the steepness measured there were a mixture of edges, differently composed on
each image. This file's own header has named the cure since it was written and never built it: GROW A CONNECTED REGION FROM THE ROOT and
take its boundary as the free edge. A region grown inside the fin cannot leave through water, and every blossom is a separate region, so
the failure mode is excluded by construction rather than filtered afterwards. That is the third time this lane has been rescued by
exclusion-by-construction (the water class, the class map) and it is the pattern worth keeping.

THE THREE THINGS THAT BREAK A REGION GROW, handled here:

  (1) THIN HIGH-CONTRAST MARKS OVER THE SUBJECT - the caption. A threshold grow either swallows the letters or is cut in two by their dark
      outline, and it does so differently on each image. So the image is passed through a 9 px median filter before growing: text strokes and
      the fin's own ribs are 2 to 4 px and vanish, the fin's body survives. The grow then works on a smooth blob whose boundary is the
      fin's outline. The UNFILTERED image is still used for every luma sample, so nothing downstream is measured on the filtered version.
      --dumptext writes the mask out so it can be checked before anything else is.

  (2) THE BOUNDARY IS THE WHOLE OUTLINE, not the free edge. A region grown from the root inside the fin stops at the seam where the fin
      meets the body and at the base where the ribs converge, and those are not the free edge. So every boundary segment is classified by
      what lies just OUTSIDE it - water-like, dark fish, or not-water - and only the WATER-FACING RUN is kept. Same three-way split that
      rescued the margin work earlier.

  (3) THE ROOT MUST BE INSIDE THE REGION. If the root lands on a rib, a blossom or the body the grow starts outside the fin and the region
      is the wrong object. The root is therefore snapped to the brightest pixel of the median-filtered image within 12 px of where it was
      asked to be, and the snap is printed.

WHAT IT REPORTS, and nothing else: the water-facing arc in degrees, the scallop depth as p95-p5 of the margin radius after a stated moving
average is removed (also as a fraction of the fin's radial extent R, because that is the scale-free form), the lobe count, and the margin
steepness as a per-ray mean of |gradient| times R divided by the image's own luma range. The lobe count is reported and NOT to be quoted
across images: it moved by half again between two windows of the same frame.

VERIFY BEFORE QUOTING: run with --dump and LOOK at it. That is not a formality; the instrument this replaces passed its threshold-stability
check while measuring petals.

USAGE
  python3 tools/margin2.py --image /tmp/ref/f_004.png --box 330 530 110 350 --root 505 235 --bgbox 370 395 140 165 --label ref --dump /tmp/m2r.png
  python3 tools/margin2.py --image /tmp/ZBASE/f_23.50.png --box 110 305 160 440 --root 250.7 287.8 --bgbox 140 165 190 215 --label ours --dump /tmp/m2o.png
"""

import argparse

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

DENOISE_PX = 9          # median window that removes text strokes and ribs before the grow
WATER_TOL = 0.10        # |luma - water level| inside this is water beyond the fall
DARK_DROP = 0.20        # this far below the water level is the dark fish
ENV_DEG = 30.0          # envelope removed before the scallop depth is taken
MIN_RUN_DEG = 20.0      # a water-facing run shorter than this is not a free edge


def luma(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im, dtype=np.float64) / 255.0
    return im, a, 0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--box", type=int, nargs=4, required=True, metavar=("X0", "X1", "Y0", "Y1"))
    ap.add_argument("--root", type=float, nargs=2, required=True)
    ap.add_argument("--bgbox", type=int, nargs=4, required=True, metavar=("X0", "X1", "Y0", "Y1"))
    ap.add_argument("--label", default="image")
    ap.add_argument("--frac", type=float, default=0.50, help="threshold fraction between water level and fin peak")
    ap.add_argument("--dump", default=None)
    ap.add_argument("--dumptext", default=None)
    ap.add_argument("--chroma", type=float, default=None,
                    help="keep only pixels whose R-B exceeds this, to drop the bluish blossoms that fuse to the fan")
    a = ap.parse_args()

    im, rgb, L = luma(a.image)
    x0, x1, y0, y1 = a.box
    sub = L[y0:y1, x0:x1]
    bg = float(np.median(L[a.bgbox[2]:a.bgbox[3], a.bgbox[0]:a.bgbox[1]]))
    peak = float(np.percentile(sub, 99))
    rng = peak - bg
    thr = bg + a.frac * rng

    # (1) the denoised image the grow works on; every luma sample below uses the unfiltered L
    Ls = ndi.median_filter(L, size=DENOISE_PX)
    if a.dumptext:
        diff = np.abs(L - Ls)
        tm = (diff > 0.06).astype(np.uint8) * 255
        Image.fromarray(tm).save(a.dumptext)
        print("%-8s text/mark mask written to %s  (%.1f%% of the frame)" % (a.label, a.dumptext, 100.0 * (tm > 0).mean()))

    # (3) snap the root to a bright pixel of the denoised image near where it was asked to be
    rx, ry = a.root
    yy, xx = np.mgrid[max(0, int(ry) - 12):int(ry) + 13, max(0, int(rx) - 12):int(rx) + 13]
    win = Ls[yy, xx]
    j = int(np.argmax(win))
    root = np.array([float(xx.ravel()[j]), float(yy.ravel()[j])])
    if np.hypot(*(root - a.root)) > 0.5:
        print("%-8s root snapped %.1f px to %s (asked %s)" % (a.label, np.hypot(*(root - a.root)),
                                                             np.round(root, 1), np.round(a.root, 1)))

    # the grow: the connected bright region containing the root, inside the search box
    # THE REGION IS GROWN OVER THE WHOLE FRAME, not inside the search box. The box is where the fin is expected, and clipping the mask
    # to it put the box's own straight edges into the boundary - the reference's overlay showed exactly that, a vertical amber run down
    # the left where the region met the crop. The box now only supplies the peak for the threshold.
    m = (Ls > thr)
    if a.chroma is not None:
        # BLOSSOM SEPARATION (Dec 14 18:5x). On ours the blossoms that overlap the fan are measurably bluer than the fan itself -
        # R-B -0.155 against -0.016 - so a floor on R-B drops them out of the region while the fan stays. Without it the fan and the
        # blossom cluster beside it fuse into one region and the boundary runs around the flowers.
        m &= (rgb[:, :, 0] - rgb[:, :, 2]) > a.chroma
    lab, n = ndi.label(m)
    rid = lab[int(round(root[1])), int(round(root[0]))]
    if rid == 0:
        print("%-8s the root is not on a bright region - no number" % a.label)
        return
    region = lab == rid
    area = int(region.sum())
    ys, xs = np.nonzero(region)
    R = float(np.hypot(xs - root[0], ys - root[1]).max())
    print("%-8s region %d px  R %.1f px  bg %.3f  peak %.3f  thr %.3f" % (a.label, area, R, bg, peak, thr))

    # (2) the boundary, classified by what lies just OUTSIDE it, then the longest WATER-facing run
    bnd = region & ~ndi.binary_erosion(region, np.ones((3, 3)))
    bys, bxs = np.nonzero(bnd)
    ang = np.arctan2(bys - root[1], bxs - root[0])
    rad = np.hypot(bxs - root[0], bys - root[1])
    # WHAT LIES BEYOND THE FALL, WALKED OUTWARD RATHER THAN SAMPLED AT A FIXED OFFSET. A translucent fin's fade is long - on these images
    # it runs tens of pixels - so a sample six pixels outside the threshold crossing is still on the fin and reads as "not water", which
    # is what the first version did: it kept only the outermost 18 degrees of tip and threw away the whole free edge. So each boundary
    # point is walked outward along its own ray until the luma SETTLES at the water level for four consecutive samples, and the class is
    # decided by that settled value: water if it settles on the water level, dark fish if the walk dips far below it, not-water otherwise.
    cls = np.zeros(len(bys), dtype=np.int8)      # 1 water, 2 dark, 3 not-water
    WALK = 0.30 * R
    for i in range(len(bys)):
        c, s_ = np.cos(ang[i]), np.sin(ang[i])
        settled = None
        lowest = 1.0
        run_ok = 0
        rr = 1.0
        while rr < WALK:
            x = bxs[i] + rr * c
            y = bys[i] + rr * s_
            xi, yi = int(round(x)), int(round(y))
            if not (0 <= yi < L.shape[0] and 0 <= xi < L.shape[1]):
                break
            v = float(L[yi, xi])
            lowest = min(lowest, v)
            if abs(v - bg) <= WATER_TOL:
                run_ok += 1
                if run_ok >= 4 and settled is None:
                    settled = v
                    break
            else:
                run_ok = 0
            rr += 1.0
        if settled is not None:
            cls[i] = 1
        elif lowest < bg - DARK_DROP:
            cls[i] = 2
        else:
            cls[i] = 3

    # the margin as a per-angle maximum radius over WATER-facing boundary points
    nb = 720
    grid = np.linspace(-np.pi, np.pi, nb, endpoint=False)
    marg = np.full(nb, np.nan)
    idx = np.digitize(ang, grid)
    for i, c in enumerate(cls):
        if c != 1:
            continue
        k = idx[i] % nb
        if np.isnan(marg[k]) or rad[i] > marg[k]:
            marg[k] = rad[i]
    ok = np.isfinite(marg)
    if ok.sum() < 20:
        print("%-8s only %d water-facing angles - no free edge found" % (a.label, int(ok.sum())))
        return
    # longest contiguous run of water-facing angles, so a stray patch cannot define the arc
    best, run, start, bs, bstart = 0, 0, 0, 0, 0
    for k in range(2 * nb):
        if ok[k % nb]:
            if run == 0:
                start = k
            run += 1
            if run > best and run <= nb:
                best, bs, bstart = run, start, start
        else:
            run = 0
    sel = np.array([(bstart + j) % nb for j in range(best)])
    gsel = grid[sel]
    msel = marg[sel]
    span_deg = float(np.degrees(best * 2 * np.pi / nb))

    # the scallop depth: p95-p5 of the radius after the stated envelope is removed, plus its fraction of R
    step = 2 * np.pi / nb
    k = max(3, int(round(np.radians(ENV_DEG) / step)))
    if k % 2 == 0:
        k += 1
    env = np.convolve(np.pad(msel, k // 2, mode="reflect"), np.ones(k) / k, mode="valid")
    res = msel - env
    depth = float(np.percentile(res, 95) - np.percentile(res, 5))
    # lobes on the same 0.5 px prominence rule scallop.py uses
    prom = 0.5
    lobes = 0
    for j in range(1, len(res) - 1):
        if res[j] > res[j - 1] and res[j] >= res[j + 1] and res[j] - min(res[j - 1], res[j + 1]) > prom:
            lobes += 1

    # the steepness: per-ray |gradient| just inside the margin, times R over the image's own luma range
    gs = []
    for j in range(len(sel)):
        rr = msel[j]
        vals = []
        for d in (-6.0, -4.0, -2.0):
            x = root[0] + (rr + d) * np.cos(gsel[j])
            y = root[1] + (rr + d) * np.sin(gsel[j])
            if 0 <= int(y) < L.shape[0] and 0 <= int(x) < L.shape[1]:
                vals.append(float(L[int(y), int(x)]))
        if len(vals) == 3:
            gs.append(abs(vals[2] - vals[0]) / 4.0)
    gs = np.asarray(gs)
    rng2 = np.random.default_rng(7)
    boots = [rng2.choice(gs, size=len(gs), replace=True).mean() for _ in range(2000)] if len(gs) > 5 else [np.nan]
    lo, hi = np.percentile(boots, [2.5, 97.5])

    print("  free edge: %.0f deg of water-facing arc, %d angles, radius %.1f to %.1f px"
          % (span_deg, int(ok.sum()), float(np.nanmin(msel)), float(np.nanmax(msel))))
    print("  scallop depth %.2f px = %.3f of R   lobes %d   steepness %.1f [%.1f-%.1f]"
          % (depth, depth / R, lobes, float(gs.mean()) * R / rng, float(lo) * R / rng, float(hi) * R / rng))

    if a.dump:
        d = ImageDraw.Draw(im)
        for i in range(len(bys)):
            col = (0, 255, 255) if cls[i] == 1 else ((255, 60, 60) if cls[i] == 2 else (255, 200, 0))
            d.point((int(bxs[i]), int(bys[i])), fill=col)
        d.ellipse([root[0] - 3, root[1] - 3, root[0] + 3, root[1] + 3], outline=(0, 255, 0))
        im.save(a.dump)
        print("  overlay written to %s   cyan = water-facing, red = dark fish, amber = not water" % a.dump)


if __name__ == "__main__":
    main()
