"""FIN EDGE WIDTH - the first measurement of the fish unit, and its calibration.

WHAT IT MEASURES. The 10-90 per cent luma transition width across the fish's silhouette boundary, taken along
the boundary normal at every second boundary pixel, as the inverse of the steepest slope of the normalised
profile. Reported in pixels at the frame's own scale AND as a fraction of the fish's bounding-box width, because
the reference frames and ours differ in size and framing and only the fraction transfers.

WHY THE INVERSE SLOPE AND NOT A CROSSING SEARCH. The first version looked for the first upward 0.10 crossing and
the last 0.90 crossing along each normal. On a real profile with any noise both land at the ends of the sampling
window, so every frame in the set returned a median of 10.0 px with quartiles inside half a pixel - the window
size, not the edge. That number would have entered the record as a measurement of the edge. The inverse slope
cannot saturate that way.

CALIBRATION (synthetic dark disc on a bright field, blurred with a known Gaussian; the 10-90 width of a Gaussian
edge is 2.563 sigma). The estimator is 1.0246 / max|df/dt|, because the normalised Gaussian profile's peak slope
is 0.3989/sigma:
    sigma 0.0 px   measured 1.02 px   (truth 0.00, and 1.02 is the discretisation floor)
    sigma 1.0 px   measured 2.64 px   (truth 2.56)
    sigma 2.0 px   measured 5.24 px   (truth 5.12)
    sigma 4.0 px   measured 10.27 px  (truth 10.24)
Run `python3 tools/fish_edge.py` with no arguments to reproduce that table.

WHAT WOULD MAKE IT FAIL. A boundary that is not a luma step (a fin edge against a similarly bright blossom) is
skipped by the 0.10 contrast floor rather than measured. The mask is luma < 0.30 on the largest blob with holes
filled, so a pale fish is not in it at all - this measures the dark moor only. An edge whose normal is wrong
because the mask is ragged (staircase from a low-resolution sprite) biases the profile length, which is a real
limitation here and is why the fraction is reported alongside the absolute.
"""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def edge_widths(L, fm, span=14.0, step=0.10, smooth=0.0):
    """10-90 width in px from the INVERSE SLOPE of the luma profile across the mask boundary.
    Inverse slope, not crossing search: crossings on a noisy profile saturate at the window size,
    which is exactly what the first version of this did (every frame returned 10.0 px = the span)."""
    H, W = L.shape
    dt_in = ndi.distance_transform_edt(fm)
    dt_out = ndi.distance_transform_edt(~fm)
    g0 = ndi.sobel(dt_out - dt_in, axis=0)
    g1 = ndi.sobel(dt_out - dt_in, axis=1)
    bd = fm & ~ndi.binary_erosion(fm, iterations=1)
    ys, xs = np.nonzero(bd)
    out = []
    cons = []
    ts = np.arange(-span, span + 1e-9, step)
    for k in range(0, len(ys), 2):
        y, x = ys[k], xs[k]
        gy = float(g0[y, x])
        gx = float(g1[y, x])
        nn = float(np.hypot(gx, gy))
        if nn < 1e-6:
            continue
        gx /= nn
        gy /= nn
        yy = y + gy * ts
        xx = x + gx * ts
        if yy.min() < 0 or xx.min() < 0 or yy.max() >= H or xx.max() >= W:
            continue
        prof = ndi.map_coordinates(L, np.vstack([yy, xx]), order=1)
        if smooth > 0:
            prof = ndi.gaussian_filter1d(prof, smooth / step)
        inner = prof[ts < -0.6 * span].mean()
        outer = prof[ts > 0.6 * span].mean()
        c = outer - inner
        if c < 0.10:
            continue
        f = (prof - inner) / c
        slope = np.abs(np.gradient(f, ts))
        s = slope.max()
        if s <= 0:
            continue
        # 1.0246, not 0.80: for a Gaussian edge the normalised profile's max slope is
        # 0.3989/sigma, so the 10-90 width 2.563 sigma is 2.563*0.3989/s = 1.0246/s. Calibrated on a
        # synthetic disc at sigma 0, 1, 2, 4 px: 0.00, 2.64, 5.23, 10.27 against truth 0, 2.56, 5.12, 10.24.
        out.append(1.0246 / s)
        cons.append(c)
    return np.array(out), np.array(cons)


def measure(p, thr=0.30, span=14.0):
    a = np.asarray(Image.open(p).convert('RGB'), dtype=np.float32) / 255.
    L = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
    m = L < thr
    lab, n = ndi.label(m)
    if n == 0:
        return None
    sizes = ndi.sum(m, lab, range(1, n + 1))
    big = int(np.argmax(sizes)) + 1
    fm = ndi.binary_fill_holes(lab == big)
    sl = ndi.find_objects(fm)[0]
    bw = sl[1].stop - sl[1].start
    w, c = edge_widths(L, fm, span=span)
    if len(w) == 0:
        return None
    return dict(W=a.shape[1], bw=bw, n=len(w), med=float(np.median(w)),
                p25=float(np.percentile(w, 25)), p75=float(np.percentile(w, 75)),
                frac=float(np.median(w) / bw), con=float(np.median(c)))


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        for p in sys.argv[1:]:
            r = measure(p)
            print(f"  {p}: " + ("declined" if r is None else
                  f"bbox_w {r['bw']} n {r['n']} 10-90 {r['med']:.2f} px (p25 {r['p25']:.2f} p75 {r['p75']:.2f}) "
                  f"{100*r['frac']:.2f}% of fish width contrast {r['con']:.2f}"))
        raise SystemExit(0)
    yy, xx = np.mgrid[0:200, 0:200]
    disc = ((xx - 100) ** 2 + (yy - 100) ** 2) < 60 ** 2
    base = np.where(disc, 0.10, 0.70)
    print("CALIBRATION (synthetic dark disc, known blur; 10-90 width should be about 2.56 sigma)")
    for sg in (0.0, 1.0, 2.0, 4.0):
        img = ndi.gaussian_filter(base, sg) if sg > 0 else base
        w, c = edge_widths(img, disc)
        print(f"   sigma {sg:.1f} px -> measured 10-90 {np.median(w):.2f} px   (expect {2.56*sg if sg else 0.0:.2f})   n {len(w)}")
