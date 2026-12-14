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

WHAT IT WILL NOT DO: it does not separate a blossom from the fish's pale body where they overlap, and it makes no attempt to. Blobs whose radius exceeds a
stated limit are reported and excluded, because the body is the largest pink object in the frame.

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
    small = 0
    for i in range(1, n + 1):
        comp = lab == i
        area = int(comp.sum())
        if area < MIN_AREA:
            small += 1
            continue
        r = float(np.sqrt(area / np.pi))
        if r > MAX_R:
            excl += 1
            continue
        edge = bnd & comp
        if edge.sum() < 6:
            continue
        g = float(np.mean(G[edge]))
        peak = float(np.percentile(L[comp], 95))
        if g <= 1e-6:
            continue
        w = (peak - water) / g
        radii.append(r)
        widths.append(w)
    if len(radii) < 8:
        print("%-10s only %d blossoms measured - no number" % (label, len(radii)))
        return
    radii = np.array(radii)
    widths = np.array(widths)
    rho, p = spearmanr(radii, widths)
    print("%-10s blossoms %3d (excluded %d over %.0f px radius, %d below the %d px area floor)   radius p10 %.1f  median %.1f  p90 %.1f   span p90-p10 %.1f"
          % (label, len(radii), excl, MAX_R, small, MIN_AREA, np.percentile(radii, 10), np.median(radii), np.percentile(radii, 90),
             np.percentile(radii, 90) - np.percentile(radii, 10)))
    print("           edge width p10 %.2f  median %.2f  p90 %.2f   Spearman(size, width) rho %+.3f  p %.4f"
          % (np.percentile(widths, 10), np.median(widths), np.percentile(widths, 90), rho, p))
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
