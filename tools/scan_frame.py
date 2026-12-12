"""SCAN A REFERENCE FRAME FOR SCOREABLE BLOSSOMS.

Candidate = a connected component of the water-derived 'not water' mask that is fully inside the frame, is
roughly round, and is ISOLATED under petal_count.py's shared-perimeter rule. Anything else is reported with the
reason it was declined, so a frame that contains no scoreable blossom says so instead of returning an empty list
that looks like a result.
"""
import sys, numpy as np
sys.path.insert(0, '/home/sandbox/godot/fishp/tools')
from PIL import Image
from scipy import ndimage as ndi
from petal_count import water_cut, score


def scan(path, mult=1.0, min_px=250, max_px=9000):
    a = np.asarray(Image.open(path).convert('RGB'), dtype=np.float32) / 255.0
    L = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
    H, W = L.shape
    cut, med, spread = water_cut(L, mult)
    M = L > cut
    lab, n = ndi.label(M)
    rows = []
    for k in range(1, n + 1):
        mm = lab == k
        sz = int(mm.sum())
        if sz < min_px or sz > max_px:
            continue
        ys, xs = np.nonzero(mm)
        w = xs.max() - xs.min() + 1; h = ys.max() - ys.min() + 1
        if not (0.55 <= w / h <= 1.8):
            continue
        clipped = xs.min() <= 1 or ys.min() <= 1 or xs.max() >= W - 2 or ys.max() >= H - 2
        cy, cx = ndi.center_of_mass(mm)
        r = 0.5 * (w + h) / 2.0
        res = score(L, cx, cy, r, mult=mult)
        rows.append({"cx": cx, "cy": cy, "w": w, "h": h, "px": sz, "clipped": clipped,
                     "verdict": res["verdict"], "lobes": res.get("lobes"),
                     "intrusion": res.get("intrusion", 1.0), "cov": res.get("cov", 0.0),
                     "reason": res.get("reason", "")})
    return rows, (cut, med, spread)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        rows, (cut, med, spread) = scan(p)
        scored = [r for r in rows if r["verdict"] == "SCORED"]
        print(f'{p}: water {med:.3f} spread {spread:.3f} cut {cut:.3f} | {len(rows)} candidates, {len(scored)} SCORED')
        for r in sorted(rows, key=lambda t: -t["px"])[:8]:
            print(f'   ({r["cx"]:4.0f},{r["cy"]:4.0f}) {r["w"]:3d}x{r["h"]:3d} {r["px"]:5d}px '
                  f'{"CLIP " if r["clipped"] else "     "}{r["verdict"]:9} lobes {str(r["lobes"]):>4} '
                  f'intr {r["intrusion"]*100:3.0f}% cov {r["cov"]*100:3.0f}%  {r["reason"][:46]}')
