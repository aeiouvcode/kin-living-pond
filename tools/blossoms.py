"""BLOSSOM SIZE AGAINST BLOSSOM EDGE WIDTH: A JOINT PROPERTY, WHICH IS WHAT A MARGINAL INSTRUMENT CANNOT SEE.

WHY. Every quantity measured on the fan today came back inside the reference's own frame-to-frame spread, on a frame that is visibly wrong. Main's explanation
is that all of them were MARGINALS - a mean, a span, a correlation along one axis - and that what differs is the relationship BETWEEN two properties of the
same object: the reference's blossoms exist at many depths, so their apparent size and their blur vary together, while ours are one population of
identically sized, identically sharp sprites at a single depth. The marginals really are similar; the joint distribution is not.

WHAT IT MEASURES, one row per blossom:
  apparent radius      sqrt(area / pi) of the blob, in px
  edge transition      (blob peak luma - water luma) / (mean |gradient| on the blob's boundary), in px: the distance the luma takes to climb from the
                       background to the blossom's own brightness, which is blur where the blossom is out of focus and the edge's own softness where it is in
  then the Spearman correlation between the two, and the radius histogram.

THE SEGMENTATION, and why it is a construction. A blossom is pinker than water: R - B is positive on a petal and strongly negative on blue water, so the mask
is (R - B > 0.02) AND (luma > 0.45), opened once to drop specks. That cannot select water, and it does not depend on any threshold the measurement uses, so the
class is not defined by the quantity being measured.

MERGING, AND WHY EVERY SPAN BELOW IS NOW REPORTED TWICE (Main, Dec 14 23:3x). A wider size draw does not change how many blossoms are DRAWN, only how big
they are - so the total detected count falling from 151 to 100 at bspread 2.00 seed 7 is not the knob changing the population. It is blossoms touching and
reading as ONE blob. And p90 is exactly the statistic a merge inflates: two touching blossoms become one larger one in the tail where the span is computed.
So every component is now split into lobes by the peaks of its own distance transform before anything is measured - a single disc has one interior maximum,
a dumbbell of two has two - and each lobe is measured separately. The SPAN is printed on raw components (the old number, so the change is attributable) and
on lobes (the per-blossom number, which is the one that can be compared to the reference). The lobe count is the merge count.

WHAT IT WILL NOT DO: it does not separate a blossom from the fish's pale body where they overlap, and it makes no attempt to. Blobs whose radius exceeds a
stated limit are reported and excluded, because the body is the largest pink object in the frame. It also does not split a blossom that is almost entirely
hidden behind another: that union has one interior maximum, so it reads as one lobe. The lobe count is therefore a LOWER bound on merging.

USAGE
  python3 tools/blossoms.py --image /tmp/ref/f_004.png --label ref-f004
  python3 tools/blossoms.py --image /tmp/ZBASE/f_23.50.png --label ours
"""

import argparse

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.stats import spearmanr

PINK = 0.02
MIN_L = 0.45
MIN_AREA = 40
MAX_R = 90.0


def _split(comp):
    """Split one connected pink blob into lobes at the peaks of its own distance transform.

    A single blossom, however scalloped its rim, has one interior maximum. Two blossoms that touch have two, one inside each. Peaks closer together than
    0.8 of the largest are the same peak found twice on a plateau and are collapsed. Every pixel of the blob is then given to its nearest peak.
    """
    dt = ndi.distance_transform_edt(comp)
    maxd = float(dt.max())
    if maxd < 4.0:
        return [comp]
    size = int(round(maxd))
    if size % 2 == 0:
        size += 1
    size = max(3, size)
    pk = (dt >= ndi.maximum_filter(dt, size=size) - 1e-9) & (dt >= 0.55 * maxd) & comp
    py, px = np.nonzero(pk)
    if len(py) < 2:
        return [comp]
    order = np.argsort(-dt[py, px])
    keep = []
    for o in order:
        if all((py[o] - py[k]) ** 2 + (px[o] - px[k]) ** 2 > (0.8 * maxd) ** 2 for k in keep):
            keep.append(o)
    if len(keep) < 2:
        return [comp]
    ys, xs = np.nonzero(comp)
    d = np.stack([(ys - py[k]) ** 2 + (xs - px[k]) ** 2 for k in keep], axis=1)
    who = np.argmin(d, axis=1)
    out = []
    for j in range(len(keep)):
        lobe = np.zeros_like(comp)
        sel = who == j
        lobe[ys[sel], xs[sel]] = True
        if int(lobe.sum()) >= MIN_AREA:
            out.append(lobe)
    return out if len(out) > 1 else [comp]


def run(path, label, width=None):
    # THE AREA FLOOR MUST BE THE SAME PHYSICAL SIZE ON BOTH SIDES (Main, Dec 14 23:1x). A 40 px area floor is identical in pixels but not in RELATIVE
    # size when one frame is 412 wide and the other 960: it removes blossoms 2.3 times larger on the small frame, which biases the low end of the size
    # distribution in exactly the direction that shrinks the measured span. So both frames are resampled to the same width before anything is measured.
    im = Image.open(path).convert("RGB")
    if width and im.width != width:
        im = im.resize((width, max(1, int(round(im.height * width / im.width)))), Image.LANCZOS)
    a = np.asarray(im, dtype=np.float64) / 255.0
    L = 0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]
    blue = (a[:, :, 2] - a[:, :, 0]) > 0.06
    water = float(np.median(L[blue])) if blue.sum() > 500 else float(np.percentile(L, 20))
    m = ((a[:, :, 0] - a[:, :, 2]) > PINK) & (L > MIN_L)
    m = ndi.binary_opening(m, np.ones((3, 3)))
    lab, n = ndi.label(m)
    if n == 0:
        print("%-10s no pink blobs" % label)
        return
    # gradient magnitude on a lightly smoothed luma, used for the transition width
    Ls = ndi.gaussian_filter(L, 1.0)
    gy, gx = np.gradient(Ls)
    G = np.hypot(gx, gy)
    bnd = m & ~ndi.binary_erosion(m, np.ones((3, 3)))

    radii, widths, excl = [], [], 0
    raw_radii = []
    cents = []
    big_area = 0
    big_box = None
    small = 0
    comps = 0
    merged = 0
    for i in range(1, n + 1):
        comp = lab == i
        area = int(comp.sum())
        if area > big_area:
            # THE FISH IS THE LARGEST WARM COMPONENT. Its area and box are what the coverage statistic is measured against, recorded before
            # the radius limit excludes it from the size list so the two measurements cannot interfere.
            big_area = area
            ys_, xs_ = np.nonzero(comp)
            big_box = (int(ys_.min()), int(ys_.max()), int(xs_.min()), int(xs_.max()))
        if area < MIN_AREA:
            small += 1
            continue
        r = float(np.sqrt(area / np.pi))
        if r > MAX_R:
            excl += 1
            continue
        comps += 1
        raw_radii.append(r)
        lobes = _split(comp)
        if len(lobes) > 1:
            merged += 1
        for lobe in lobes:
            la = int(lobe.sum())
            if la < MIN_AREA:
                continue
            rl = float(np.sqrt(la / np.pi))
            edge = bnd & lobe
            if edge.sum() < 6:
                continue
            g = float(np.mean(G[edge]))
            peak = float(np.percentile(L[lobe], 95))
            if g <= 1e-6:
                continue
            w = (peak - water) / g
            radii.append(rl)
            widths.append(w)
            ys2, xs2 = np.nonzero(lobe)
            if len(lobes) == 1:
                # SPACING IS MEASURED ON UNMERGED COMPONENTS ONLY. A lobe created by splitting a merged blob sits closer than one radius
                # from its partner BY CONSTRUCTION, so including split lobes pulls the spacing of whichever side merges more toward zero -
                # the same confound that inflated the span, in a different statistic. Only components that came out as ONE lobe are used.
                cents.append((float(xs2.mean()), float(ys2.mean()), rl))
    if len(radii) < 8:
        print("%-10s only %d blossoms measured - no number" % (label, len(radii)))
        return
    radii = np.array(radii)
    widths = np.array(widths)
    raw = np.array(raw_radii)
    rho, p = spearmanr(radii, widths)
    print("%-10s components %3d (excluded %d over %.0f px radius, %d below the %d px area floor)  ->  %d merged, %d lobes   raw span p90-p10 %.1f   LOBE span p90-p10 %.1f"
          % (label, comps, excl, MAX_R, small, MIN_AREA, merged, len(radii), np.percentile(raw, 90) - np.percentile(raw, 10),
             np.percentile(radii, 90) - np.percentile(radii, 10)))
    print("           lobes %3d  radius p10 %.1f  median %.1f  p90 %.1f"
          % (len(radii), np.percentile(radii, 10), np.median(radii), np.percentile(radii, 90)))
    print("           edge width p10 %.2f  median %.2f  p90 %.2f   Spearman(size, width) rho %+.3f  p %.4f"
          % (np.percentile(widths, 10), np.median(widths), np.percentile(widths, 90), rho, p))
    # SPACING AND COVERAGE, the two statistics the spacing arm is judged on, both defined identically on both sides.
    #   spacing-to-size  median over UNMERGED blossoms of the nearest-neighbour centre distance divided by the two radii summed. This is the quantity
    #                    the code has recorded since Dec 12 as 0.60 against the reference's 1.70 to 2.40, now measured rather than quoted; it
    #                    does not depend on the frame's scale because both terms are in the same pixels.
    #   coverage         blossom area whose centre falls inside the FISH's box, over the fish's own footprint area. A LOWER BOUND on our side:
    #                    a blossom drawn in front of the fish merges into the fish's component and is not counted as a blossom at all, which is
    #                    exactly where coverage matters most. Stated here so the number is never read as exact.
    if len(cents) >= 8:
        P = np.array([(c[0], c[1], c[2]) for c in cents])
        d = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1])
        np.fill_diagonal(d, np.inf)
        j = np.argmin(d, axis=1)
        ratio = d[np.arange(len(P)), j] / (P[:, 2] + P[j, 2])
        print("           spacing-to-size median %.2f (p25 %.2f p75 %.2f)   nearest-neighbour px median %.1f"
              % (float(np.median(ratio)), float(np.percentile(ratio, 25)), float(np.percentile(ratio, 75)),
                 float(np.median(d[np.arange(len(P)), j]))))
        if big_box is not None and big_area > 0:
            y0, y1, x0, x1 = big_box
            inside = sum(np.pi * c[2] ** 2 for c in cents if y0 <= c[1] <= y1 and x0 <= c[0] <= x1)
            print("           coverage of the fish %.4f (blossom area over the fish footprint, LOWER BOUND)   fish footprint %d px"
                  % (inside / float(big_area), big_area))
    # the size histogram, five bins over the pooled range
    edges = np.linspace(radii.min(), radii.max(), 6)
    hist, _ = np.histogram(radii, bins=edges)
    print("           radius histogram over %.0f-%.0f px: %s" % (edges[0], edges[-1], " ".join("%d" % h for h in hist)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--label", default="image")
    ap.add_argument("--width", type=int, default=None, help="resample to this width first, so the area floor is the same relative size on both sides")
    a = ap.parse_args()
    run(a.image, a.label, a.width)


if __name__ == "__main__":
    main()
