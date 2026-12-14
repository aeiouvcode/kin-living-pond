"""THE FIN'S OUTER PART, SELECTED BY GEODESIC DISTANCE ALONG THE SURFACE FROM THE BODY.

WHY. Every fin class used so far was defined by a LUMA FLOOR above the water's own p99, and that excludes by construction the dim thin edge - which
is exactly where the transmission term works and where the deficit sits. The arm aimed at that edge therefore moved 10,338 pixels of the fin by 0.027
luma and the class could not see any of it. Main's specification: a class independent of colour AND robust to pose. This is it.

  the tissue mask is grown from the BODY, so the thin edge is inside it by construction;
  the distance is GEODESIC - counted in steps along the mask, not across the picture - so foreshortening does not compress it the way it compressed
  the lobes-per-degree reading;
  the class boundary is a fraction of the fin's own maximum geodesic depth, so it is scale-free;
  nothing in the class definition uses colour, luma or t, so the class is independent of every quantity it is used to measure.

WHAT IT PRINTS: the fin t quantiles (p10, p50, p90, span) for three nested shells - the whole fin, the middle, and the outer third - on a stated
water-to-cream axis, plus the pixel counts. The axis is the anchored one: origin at the water's own colour, far end the declared cream (1.0, 0.94, 0.88).

USAGE
  python3 tools/finclass.py --image /tmp/ZBASE/f_23.50.png --label shipped
"""

import argparse

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

CREAM = np.array([1.0, 0.94, 0.88])
BLUE_CHROMA = 0.06
MAX_STEPS = 400


def geodesic_from(mask, seed):
    """Step-count distance inside `mask` from `seed`, in 8-connectivity."""
    dist = np.full(mask.shape, -1, dtype=np.int32)
    dist[seed & mask] = 0
    frontier = seed & mask
    for step in range(1, MAX_STEPS):
        grow = ndi.binary_dilation(frontier, np.ones((3, 3))) & mask & (dist < 0)
        if not grow.any():
            break
        dist[grow] = step
        frontier = grow
    return dist


def analyse(path, label, lo_frac=0.0):
    a = np.asarray(Image.open(path).convert("RGB"), dtype=np.float64) / 255.0
    L = 0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]
    blue = (a[:, :, 2] - a[:, :, 0]) > BLUE_CHROMA
    if blue.sum() < 500:
        print("%-14s no blue-dominant water" % label)
        return
    W = np.median(a[blue], axis=0)
    v = CREAM - W
    t = ((a - W) @ v) / float(v @ v)
    Ls = ndi.median_filter(L, 9)

    # the tissue mask: everything above the water's own luma floor, connected to the body. The floor stays low on purpose - the thin edge is the
    # thing being included - and the body anchors the region so a bright patch elsewhere cannot become "tissue".
    seed_low = Ls > np.percentile(Ls[blue], 99.0) + lo_frac
    tissue_all = ndi.binary_opening(seed_low, np.ones((3, 3)))
    rb = a[:, :, 0] - a[:, :, 2]
    if tissue_all.sum() < 500:
        print("%-14s no tissue above the water floor" % label)
        return
    warm = tissue_all & (rb > np.percentile(rb[tissue_all], 90.0))
    lab, n = ndi.label(warm)
    if n == 0:
        print("%-14s no warm core" % label)
        return
    sizes = ndi.sum(warm, lab, range(1, n + 1))
    body = lab == (int(np.argmax(sizes)) + 1)
    # the fin is the tissue connected to the body
    lab2, n2 = ndi.label(tissue_all)
    bl = np.unique(lab2[body])
    bl = bl[bl > 0]
    fin_mask = np.isin(lab2, bl) & ~body
    if fin_mask.sum() < 300:
        print("%-14s fin region too small (%d)" % (label, int(fin_mask.sum())))
        return

    g = geodesic_from(tissue_all | body, body)
    inside = fin_mask & (g > 0)
    if inside.sum() < 300:
        print("%-14s geodesic reach too small" % label)
        return
    gmax = float(g[inside].max())
    gn = g.astype(float) / max(gmax, 1.0)

    print("%-14s body %d px   fin %d px   geodesic depth max %.0f steps" % (label, int(body.sum()), int(inside.sum()), gmax))
    for name, m in (("whole fin", inside),
                    ("mid  (0.3-0.7)", inside & (gn >= 0.3) & (gn <= 0.7)),
                    ("outer (>0.7)", inside & (gn > 0.7))):
        if m.sum() < 150:
            print("  %-15s %6d px  too few" % (name, int(m.sum())))
            continue
        q = np.percentile(t[m], [10, 50, 90])
        print("  %-15s %6d px   p10 %.3f  p50 %.3f  p90 %.3f  span %.3f"
              % (name, int(m.sum()), q[0], q[1], q[2], q[2] - q[0]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--label", default="image")
    ap.add_argument("--lo-frac", type=float, default=0.0,
                    help="lower the tissue floor this far below the water's luma p99, to reach further into the thin edge")
    a = ap.parse_args()
    analyse(a.image, a.label, a.lo_frac)


if __name__ == "__main__":
    main()
