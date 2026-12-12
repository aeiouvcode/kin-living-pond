"""TRANSMISSION OF THE REFERENCE'S TAIL FIN, one frame, one hand-placed polygon, no registration.

THE TEST. If the membrane transmits, its luma tracks the luma of what is behind it. In f_004 the background behind
the tail varies - blossoms behind part of the fan, open water behind another part - so one frame is enough. Regress
fin luma on a background estimate across the polygon's pixels: a positive slope is transmission and the slope is the
transmission; zero slope is an opaque membrane.

THE POLYGON is hand-placed on the fan, read off a 50 px grid drawn over the frame, and it deliberately EXCLUDES the
compact body, which is what made the earlier attempt measure the body instead of the fin.

TWO BACKGROUND ESTIMATES, because either one alone has a known bias and the answer is only credible if both agree:
  NEAREST  each fin pixel takes the luma of the nearest pixel outside the polygon. Preserves the local background
           texture (a blossom edge just outside is carried in) but smears it along the nearest-neighbour direction.
  DIFFUSE  200 iterations of a 3x3 mean inside the polygon, seeded from its boundary. Geometrically plausible but it
           SMOOTHS AWAY the blossom variation that the test depends on, so it is the conservative estimate.

WHAT WOULD MAKE IT FAIL. A background that does not vary behind the fan gives a weak signal whatever the membrane
does; the report therefore includes the background's own spread inside the polygon. A fin whose pixels are mostly
opaque body or blossom gives a bimodal histogram for reasons that are not rays; the histogram is reported so the two
can be told apart. Both estimates disagreeing means neither is quoted.
"""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from matplotlib.path import Path as MPath

POLY = [(130, 440), (230, 400), (300, 430), (350, 470), (430, 480), (440, 560),
        (360, 590), (300, 660), (250, 650), (190, 560), (140, 510)]


def luma(p):
    a = np.asarray(Image.open(p).convert('RGB'), dtype=np.float32) / 255.
    return 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]


def poly_mask(shape, poly):
    H, W = shape
    yy, xx = np.mgrid[0:H, 0:W]
    pts = np.vstack([xx.ravel(), yy.ravel()]).T
    return MPath(poly).contains_points(pts).reshape(H, W)


def bg_nearest(L, mask):
    out = ~mask
    idx = ndi.distance_transform_edt(~out, return_distances=False, return_indices=True)
    return L[idx[0], idx[1]]


def bg_diffuse(L, mask, iters=200):
    B = L.copy()
    B[mask] = np.nan
    # seed from the boundary mean
    edge = ndi.binary_dilation(mask, iterations=1) & ~mask
    B[mask] = L[edge].mean() if edge.sum() else np.nanmean(L)
    for _ in range(iters):
        Bl = ndi.uniform_filter(B, 3)
        B[mask] = Bl[mask]
    return B


def regress(x, y):
    x = x - x.mean()
    slope = float((x * y).sum() / (x * x).sum())
    resid = y - slope * x
    n = len(x)
    se = float(np.sqrt((resid ** 2).sum() / (n - 2) / (x * x).sum()))
    return slope, se, slope - 1.96 * se, slope + 1.96 * se


def run(p, poly=POLY, label="f_004"):
    L = luma(p)
    m = poly_mask(L.shape, poly)
    fin = L[m]
    print(f"{label}: polygon {int(m.sum())} px")
    for name, B in (("NEAREST", bg_nearest(L, m)), ("DIFFUSE", bg_diffuse(L, m))):
        bg = B[m]
        if bg.std() < 1e-4:
            print(f"   {name}: background has no spread, declined")
            continue
        slope, se, lo, hi = regress(bg, fin)
        print(f"   {name:8s} background p5 {np.percentile(bg,5):.3f} median {np.median(bg):.3f} p95 {np.percentile(bg,95):.3f} spread {bg.std():.3f}")
        print(f"            transmission slope {slope:+.3f}  se {se:.3f}  95% CI [{lo:+.3f}, {hi:+.3f}]  corr {np.corrcoef(bg,fin)[0,1]:+.3f}")
    h, edges = np.histogram(fin, bins=12, range=(0.0, 1.0))
    print("   fin luma histogram: " + " ".join(f"{c:5d}" for c in h))
    print("     bins:            " + " ".join(f"{edges[i]:.2f}" for i in range(len(h))))
    print(f"   fin luma p5 {np.percentile(fin,5):.3f} p25 {np.percentile(fin,25):.3f} median {np.median(fin):.3f} p75 {np.percentile(fin,75):.3f} p95 {np.percentile(fin,95):.3f}")


if __name__ == "__main__":
    run('/tmp/ref/f_004.png', label="REF f_004 tail polygon")
