"""THE OUTERMOST BAND OF THE FIN, FROZEN ONCE PER IMAGE, AND ITS CORRELATION LENGTH ALONG BOTH AXES.

WHY THIS FILE EXISTS. The shell correlation table showed a QUALITATIVE difference that the absolute values hide: the reference's correlation length is
flat across depth (3.39, 3.22, 3.22, 2.88 over shells from 0.70 to 0.20) while ours RISES (1.79, 2.67, 2.92, 2.93). So our outermost edge is
finer-grained than our own interior and the reference's edge is the same grain as its interior, and "both decorrelate in about three pixels" is the
average of a flat line and a rising one. The outermost band is the row that matters for the thin edge and it is also the row with the fewest scanlines,
so it needs its own measurement with as many rows as the geometry allows.

WHY IT IS FROZEN. Any class derived from the image moves when an arm changes the image - the body anchor moved under the opacity arm and the geodesic
shell grew from 1,769 to 2,817 px under a luma change. So the band is computed ONCE from the shipped frame, saved to disk, and reused for every arm.
That is the arm-invariant property Main asked for, and it costs one mask per image and nothing per arm.

WHY BOTH AXES. The band is a thin curved strip, so horizontal scanlines through it are few. Vertical runs are counted too and reported separately, so the
sample is not limited by one orientation, and a difference between the two axes would itself be information about whether the grain is isotropic.

WHAT IT PRINTS: for each image, the band's pixel count, the horizontal and vertical run counts, the correlation length on each axis, and the combined
figure. Runs shorter than the high-pass window plus eight pixels are discarded because a short run cannot support the high-pass.

USAGE
  python3 tools/edgeband.py --image /tmp/ZBASE/f_23.50.png --label ours --save /tmp/band_ours.npy
  python3 tools/edgeband.py --image /tmp/ZBASE/f_23.50.png --label ours --load /tmp/band_ours.npy
"""

import argparse
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, "/home/sandbox/godot/fishp/tools")
from finclass import geodesic_from  # noqa: E402

CREAM = np.array([1.0, 0.94, 0.88])
BLUE_CHROMA = 0.06
HP = 15
MAXLAG = 24
DEPTH = 0.70


def build_band(path, depth=DEPTH):
    a = np.asarray(Image.open(path).convert("RGB"), dtype=np.float64) / 255.0
    L = 0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]
    blue = (a[:, :, 2] - a[:, :, 0]) > BLUE_CHROMA
    Ls = ndi.median_filter(L, 9)
    tis = ndi.binary_opening(Ls > np.percentile(Ls[blue], 99.0), np.ones((3, 3)))
    rb = a[:, :, 0] - a[:, :, 2]
    warm = tis & (rb > np.percentile(rb[tis], 90.0))
    lab, n = ndi.label(warm)
    sizes = ndi.sum(warm, lab, range(1, n + 1))
    body = lab == (int(np.argmax(sizes)) + 1)
    lab2, _ = ndi.label(tis)
    bl = np.unique(lab2[body])
    bl = bl[bl > 0]
    fin = np.isin(lab2, bl) & ~body
    g = geodesic_from(tis | body, body)
    ins = fin & (g > 0)
    gn = g / float(max(g[ins].max(), 1))
    return ins & (gn > depth), L


def runs(mask, L, axis):
    """Autocorrelation of the high-passed luma along contiguous runs of `mask` on one axis."""
    m = mask if axis == 0 else mask.T
    LL = L if axis == 0 else L.T
    ac = np.zeros(MAXLAG)
    nrow = 0
    for i in range(m.shape[0]):
        row = m[i]
        if not row.any():
            continue
        d = np.diff(np.concatenate(([0], row.view(np.int8), [0])))
        st = np.nonzero(d == 1)[0]
        en = np.nonzero(d == -1)[0]
        for s, e in zip(st, en):
            if e - s < HP + 8:
                continue
            seg = LL[i, s:e]
            k = HP if HP % 2 else HP + 1
            sm = np.convolve(np.pad(seg, k // 2, mode="reflect"), np.ones(k) / k, mode="valid")
            r = seg - sm
            r = r - r.mean()
            den = float(r @ r)
            if den <= 0:
                continue
            for lag in range(MAXLAG):
                ac[lag] += float(r[:-lag or None] @ r[lag:]) / den
            nrow += 1
    return (ac / nrow if nrow else ac), nrow


def zerocross(ac):
    for lag in range(1, len(ac)):
        if ac[lag] <= 0 and np.isfinite(ac[lag - 1]):
            return lag - 1 + ac[lag - 1] / (ac[lag - 1] - ac[lag])
    return float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--label", default="image")
    ap.add_argument("--save", default=None)
    ap.add_argument("--load", default=None)
    ap.add_argument("--depth", type=float, default=DEPTH, help="geodesic depth above which the band is taken")
    a = ap.parse_args()
    if a.load:
        band = np.load(a.load)
        L = 0.2126 * (np.asarray(Image.open(a.image).convert("RGB"), dtype=np.float64)[:, :, 0] / 255.0)
        arr = np.asarray(Image.open(a.image).convert("RGB"), dtype=np.float64) / 255.0
        L = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
    else:
        band, L = build_band(a.image, a.depth)
    if a.save:
        np.save(a.save, band)
    ach, nh = runs(band, L, 0)
    acv, nv = runs(band, L, 1)
    print("%-14s band %5d px   horizontal %3d runs corr %5.2f px   vertical %3d runs corr %5.2f px"
          % (a.label, int(band.sum()), nh, zerocross(ach), nv, zerocross(acv)))
    if a.save:
        print("  band frozen to %s" % a.save)


if __name__ == "__main__":
    main()
