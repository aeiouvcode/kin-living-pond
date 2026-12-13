"""RAY WIDTH AND RAY-TO-MEMBRANE CONTRAST as a function of distance from the fin's base.

WHY THIS DOMAIN AND NOT A THRESHOLD. The last two ray instruments failed because their domain was the frame: an arc
crossed fan and water, and the profile was dominated by the fan's boundary rather than its rays. This one takes its
domain from the GEOMETRY, using the render's own debug outputs:
  FT_FIDDBG  paints each fin with its own colour, so a pixel belongs to the caudal (red), dorsal (green), pectoral
             (blue), pelvic (yellow) or anal (cyan) fin by construction and alpha is forced to 1.
  FT_UVDBG   writes (vA, vB) to red and green, so every fin pixel carries its own position along the fin (vA, the
             angle around the fan) and out from the base (vB).
So the measurement is: inside one fin, bin the pixels by vB, and within each bin read the luma as a function of vA.

WHAT IT REPORTS, per fin and per vB decile:
  RAY WIDTH      the mean full width at half prominence of the dark minima along vA, in vA units and in degrees.
  CONTRAST       membrane luma minus ray luma, in display luma. This is the number that decides whether the fin
                 reads as a sheet with ribs or as black blades on a pale ground.
  The two together over vB are what the build has to match: a real betta's contrast FALLS with distance from the
  base while the membrane brightens, so the outer third is mostly membrane with faint ribs.

WHAT WOULD MAKE IT FAIL. A vB bin with too few pixels to sample along vA declines rather than reporting a width. The
fid mask is the largest fin of that colour, so two fins of the same id on the same fish (there are two pectorals, two
pelvics) are counted as one, which is why those are not reported. If the UV dump's alpha leaves a pixel blended with
the background its vA and vB are still exact - the debug writes them before any alpha - so the sampling is unaffected.
"""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.signal import find_peaks

FINS = {"caudal": (1.0, 0.0, 0.0), "dorsal": (0.0, 1.0, 0.0), "pectoral": (0.0, 0.0, 1.0)}


def load(p):
    return np.asarray(Image.open(p).convert('RGB'), dtype=np.float32) / 255.


def fin_mask(fid, name):
    r, g, b = FINS[name]
    m = (fid[:, :, 0] > 0.5) if r else ((fid[:, :, 1] > 0.5) if g else (fid[:, :, 2] > 0.5))
    # exclude anything that is also another channel's colour
    if r:
        m &= (fid[:, :, 1] < 0.4) & (fid[:, :, 2] < 0.4)
    elif g:
        m &= (fid[:, :, 0] < 0.4) & (fid[:, :, 2] < 0.4)
    lab, n = ndi.label(m)
    if n == 0:
        return None
    sizes = ndi.sum(m, lab, range(1, n + 1))
    return lab == (int(np.argmax(sizes)) + 1)


def analyse(fidp, uvp, beauty, name, nbins=8, minpx=120):
    fid = load(fidp)
    uv = load(uvp)
    a = load(beauty)
    L = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
    m = fin_mask(fid, name)
    if m is None or m.sum() < 400:
        print(f"{name}: no mask ({0 if m is None else int(m.sum())} px), declined")
        return
    vA = uv[:, :, 0]
    vB = uv[:, :, 1]
    ys, xs = np.nonzero(m)
    va = vA[ys, xs]
    vb = vB[ys, xs]
    lv = L[ys, xs]
    print(f"{name}: {len(ys)} px, vA {va.min():.2f}-{va.max():.2f}, vB {vb.min():.2f}-{vb.max():.2f}")
    print("   vB bin |  px  | vA steps | rays | ray width (vA units) | ray luma | membrane luma | contrast")
    edges = np.linspace(0.0, 1.0, nbins + 1)
    rows = []
    for i in range(nbins):
        sel = (vb >= edges[i]) & (vb < edges[i + 1])
        n = int(sel.sum())
        if n < minpx:
            print(f"   {edges[i]:.2f}-{edges[i+1]:.2f} | {n:4d} | too few pixels, declined")
            continue
        order = np.argsort(va[sel])
        prof = lv[sel][order]
        vv = va[sel][order]
        # resample onto a uniform vA grid so the peak finder sees equal steps
        g = np.linspace(vv.min(), vv.max(), 400)
        pr = np.interp(g, vv, prof)
        pr = ndi.gaussian_filter1d(pr, 1.5)
        mid = np.median(pr)
        pk, props = find_peaks(-pr, prominence=0.02 * max(mid, 1e-3), distance=6, width=1)
        if len(pk) < 2:
            print(f"   {edges[i]:.2f}-{edges[i+1]:.2f} | {n:4d} | {len(g):4d} | {len(pk):4d} | fewer than two rays, declined")
            continue
        w = float(np.mean(props["widths"])) * (g[1] - g[0])
        rayL = float(np.mean(pr[pk]))
        memL = float(np.percentile(pr, 85))
        rows.append((edges[i], edges[i + 1], n, len(pk), w, rayL, memL, memL - rayL))
        print(f"   {edges[i]:.2f}-{edges[i+1]:.2f} | {n:4d} | {len(g):4d} | {len(pk):4d} | {w:21.4f} | {rayL:8.3f} | {memL:13.3f} | {memL-rayL:8.3f}")
    if len(rows) >= 2:
        r = np.array(rows)
        inner = r[r[:, 0] < 0.5]
        outer = r[r[:, 0] >= 0.6]
        if len(inner) and len(outer):
            print(f"   CONTRAST inner (vB<0.5) {inner[:,7].mean():.3f}   outer (vB>=0.6) {outer[:,7].mean():.3f}   ratio {outer[:,7].mean()/max(inner[:,7].mean(),1e-6):.2f}")
            print(f"   RAY WIDTH inner {inner[:,4].mean():.4f}   outer {outer[:,4].mean():.4f}")


if __name__ == "__main__":
    import sys
    fidp, uvp, beauty = sys.argv[1], sys.argv[2], sys.argv[3]
    for nm in sys.argv[4:] or ["caudal", "dorsal"]:
        analyse(fidp, uvp, beauty, nm)
        print()
