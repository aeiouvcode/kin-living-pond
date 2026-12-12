"""Fin-only mask for a fish, built from the mesh's own vertex ids, not from a bounding box.

Why this exists: a mask defined as "interior pixels in the lower 55 per cent of the blob's bounding box"
contains the belly and the peduncle as well as the fan, so cutting the fan's albedo and its emission moved
the "fin" value by nothing. An instrument that does not move when its object moves is pointed at the wrong
object. This one is built from vFid.

HOW TO RUN IT
  1. render the frame you want to measure, normally (FT_SEED/FT_MODE/FT_WARP as usual);
  2. render the SAME frame with FT_FIDDBG=1, which paints each fin id a flat colour (vFid 1.0 is every fin
     on every fish; vFid 0 is the body, so this separates fin from body but NOT one fin from another);
  3. call build(fid_png, normal_png) to get the mask, then measure(frames, mask).

TWO TRAPS, both hit on Dec 12 and both caught by a null test:
  - the FID dump paints the full fin silhouette at alpha 1 while the normal render cuts the outer fan with
    the alpha test, so the raw mask includes bright WATER where the fan is cut away: mean 0.223, sd 0.286,
    visibly bimodal. The mask must be trimmed to pixels that are actually fin in the render under test.
  - the FID dump covers every fish, so the mask must be reduced to the components touching the fish you
    mean, or it will average a dark fish's fins with a pale fish's.
"""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def lum(p):
    a = np.asarray(Image.open(p).convert('RGB'), dtype=np.float32) / 255.0
    return 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]


def build(fid_png, normal_png, dark_lim=0.30, erode=2):
    """Fin mask for the darkest fish in the frame. Returns (mask, report)."""
    fid = np.asarray(Image.open(fid_png).convert('RGB'), dtype=np.float32) / 255.0
    fin_all = (np.abs(fid[:, :, 0] - 1.0) < 0.18) & (fid[:, :, 1] < 0.18) & (fid[:, :, 2] < 0.18)
    L = lum(normal_png)
    dark = ndi.binary_opening(L < 0.45, np.ones((3, 3)))
    lab, n = ndi.label(dark)
    sizes = ndi.sum(dark, lab, range(1, n + 1))
    fish = lab == (int(np.argmax(sizes)) + 1)
    lr, nr = ndi.label(fin_all, np.ones((3, 3)))
    keep = [i for i in range(1, nr + 1)
            if (ndi.binary_dilation(lr == i, np.ones((3, 3)), iterations=4) & fish).any()]
    fin = np.isin(lr, keep)
    core = ndi.binary_erosion(fin & (L < dark_lim), np.ones((3, 3)), iterations=erode)
    ys, xs = np.where(core)
    rep = dict(fish_px=int(fish.sum()), silhouette_px=int(fin.sum()), core_px=int(core.sum()),
               bbox=(int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())) if core.any() else None)
    return core, rep


def measure(frame_paths, mask):
    """mean / sd / local 5x5 sd on a FIXED mask across several builds. The fixed mask is the point: the
    same pixels are measured in every build, so a null cannot move the sample."""
    out = {}
    for p in frame_paths:
        Lb = lum(p)
        m = mask.astype(np.float64)
        c = ndi.uniform_filter(m, 5) * 25
        s1 = ndi.uniform_filter(Lb * m, 5) * 25
        s2 = ndi.uniform_filter(Lb * Lb * m, 5) * 25
        var = np.maximum(s2 / np.maximum(c, 1) - (s1 / np.maximum(c, 1)) ** 2, 0)
        v = Lb[mask]
        out[p] = dict(n=int(mask.sum()), mean=float(v.mean()), sd=float(v.std()),
                      local5sd=float(np.median(np.sqrt(var)[mask])))
    return out


if __name__ == '__main__':
    import sys, json
    fid_png, normal_png = sys.argv[1], sys.argv[2]
    mask, rep = build(fid_png, normal_png)
    print(json.dumps(rep))
    for p, r in measure(sys.argv[3:], mask).items():
        print(f'  {p:36s} n={r["n"]:5d} mean {r["mean"]:.3f} sd {r["sd"]:.3f} local5sd {r["local5sd"]:.4f}')
