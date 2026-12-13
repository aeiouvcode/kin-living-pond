"""RIB AND GAP SPLIT READ FROM THE SHADER'S OWN ray2, per fin AND per fish, with a mask hash that must not move.

WHAT IT REPLACES, TWICE OVER.
1. The p85 probe called the "membrane" the 85th percentile of the same luma field the term under test was adding to.
   A term that lifts the ribs lifts that percentile too, so two dorsal attempts were judged by a statistic that could
   not see them.
2. A Python replica of the shader's ray2, fed from a dump of the mesh UV. That replica is retired: vertex() sets
   vA = COLOR.g and vB = COLOR.r while vUV = UV is a different parametrisation, so the replica was computing a pattern
   from the wrong pair of numbers, and once the dump was corrected to vA, vB the replica still could not be validated
   - vA is dumped as an 8-bit channel, and rf = 70 means 256 levels over 70 ray cycles is 3.7 samples per cycle. Its
   mean error against the shader's own ray2 was 0.36 out of 1.00 with correlation 0.16, which is what under-sampling
   looks like. The formula is not needed: the shader can just be asked.

WHAT THE MASKS ARE NOW. FT_RAYDBG renders, per pixel, red = ray2 (the shader's own, the same variable that shades the
fin) and green = uDark (1.0 for the moor, 0.0 for the pale fish, set per instance in main.gd). FT_FIDDBG gives the fin
id. So RIB is ray2 >= 0.5 and GAP is ray2 < 0.5, and the two populations are named by quantities the renderer itself
computed. No lighting uniform enters either mask, which is why the masks cannot move when a shading term changes.

THE HASH. The pixel sets are hashed and printed per fin and per fish. Run it on a before and an after frame: identical
hashes mean the populations did not move. WHAT THE HASH DOES NOT PROVE is that the populations are the RIGHT ones. A
wrong mask hashes identically twice; this lane has already done that once, and the independent check that settles it is
the alpha dump (mean alpha 0.546 where ray2 > 0.75 against 0.468 where ray2 < 0.25 on the caudal, 0.828 against 0.767
on the dorsal: higher alpha where ray2 is high, so ray2 near 1 is the rib).

TWO SPLITS, REPORTED SIDE BY SIDE, because they answer different questions and may disagree. HARD puts every pixel in
one population at 0.5. SOFT weights each pixel by ray2 and by 1 - ray2, so the intermediate pixels contribute to both
instead of being dropped. A disagreement between them is the finding: it means the contrast lives in the intermediate
pixels, which is a different statement about the fin than either number alone.

BANDING is by vB, the fin's own length coordinate, from the FT_UVDBG dump (red = vA, green = vB, blue = uDark).
WHAT WOULD MAKE IT FAIL. A dump whose channels are not what they claim: the first ray dump was byte-identical to the
fid dump because the fid branch's condition (uDbg > 5.5) swallowed the new value, so the ray branch is first in the
chain and this file prints the mean of ray2 and its spread, which collapse if the dump is not a ray pattern. Declines
rather than reporting when a fin or fish has too few pixels.
"""
import hashlib
import sys

import numpy as np
from PIL import Image

RF = {1: 70.0, 2: 36.0, 3: 36.0, 4: 36.0, 5: 36.0}
CODES = {1: (1.0, 0.0, 0.0), 2: (0.0, 1.0, 0.0), 3: (0.0, 0.0, 1.0), 4: (1.0, 1.0, 0.0), 5: (1.0, 0.0, 1.0)}


def load(p):
    return np.asarray(Image.open(p).convert('RGB'), dtype=np.float32) / 255.


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def ray2_of(vA, vB, fid):
    """The shader's ray2 in Python. KEPT ONLY AS A CROSS-CHECK, and not usable from an 8-bit vA dump: rf = 70 over 256
    levels is 3.7 samples per ray cycle. Prefer the FT_RAYDBG dump, which is the shader's own value."""
    rf = RF.get(int(round(fid)), 36.0)
    warp = 0.22 * rf * (0.6 * np.sin(vA * 2.0 + fid * 1.7) + 0.4 * np.sin(vA * 4.7 + fid * 2.9))
    rayA = 0.5 + 0.5 * np.sin(vA * rf + warp + 2.2 * np.sin(vA * 9.0 + fid * 3.0) + fid) * (0.75 + 0.25 * np.sin(vA * 23.0 + vB * 2.0))
    rayB = 0.5 + 0.5 * np.sin(vA * rf * 2.0 + warp * 2.0 + 1.9 * np.sin(vA * 13.0 + fid) + fid * 1.3)
    ray = rayA + (0.55 * rayA + 0.45 * rayB - rayA) * smoothstep(0.60, 1.0, vB)
    return smoothstep(0.35, 0.9, ray)


def masks(fidp, rayp, uvp, fin_id):
    fid = load(fidp)
    ray = load(rayp)
    uv = load(uvp)
    code = np.array(CODES[fin_id])
    m = np.all((fid > 0.5) == (code > 0.5), axis=2)
    if m.sum() < 400:
        return None
    ys, xs = np.nonzero(m)
    v = ray[:, :, 0][ys, xs]
    if v.std() < 0.05:
        print(f"fid {fin_id}: ray2 has almost no spread (sd {v.std():.3f}) - the dump is probably not a ray pattern")
        return None
    return dict(ys=ys, xs=xs, ray2=v, vB=uv[:, :, 1][ys, xs], fish=ray[:, :, 1][ys, xs] > 0.5)


def _h(ys, xs, sel):
    return hashlib.sha256(np.sort(ys[sel] * 4096 + xs[sel]).astype(np.int64).tobytes()).hexdigest()[:12]


def _ratio(l, v, hard):
    """l and v are already restricted to the population under test."""
    if hard:
        rib = v >= 0.5
        if rib.sum() < 10 or (~rib).sum() < 10:
            return float('nan')
        return float(l[rib].mean() / l[~rib].mean())
    return float((l * v).sum() / v.sum() / ((l * (1.0 - v)).sum() / (1.0 - v).sum()))


def report(fidp, rayp, uvp, beauty, fin_id, nbins=6):
    k = masks(fidp, rayp, uvp, fin_id)
    if k is None:
        print(f"fid {fin_id}: declined")
        return None
    a = load(beauty)
    lum_all = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
    lum = lum_all[k['ys'], k['xs']]
    v, vB, fish = k['ray2'], k['vB'], k['fish']
    print(f"fid {fin_id}: {len(v)} px, shader ray2 mean {v.mean():.3f} sd {v.std():.3f}")
    for name, sel in (("pale", ~fish), ("moor", fish)):
        if sel.sum() < 50:
            print(f"   {name}: only {int(sel.sum())} px, declined")
            continue
        rib = sel & (v >= 0.5)
        print(f"   {name}: {int(sel.sum())} px  rib {int(rib.sum())} ({100.0*rib.sum()/sel.sum():.0f}%)  "
              f"HARD {_ratio(lum[sel], v[sel], True):.3f}  SOFT {_ratio(lum[sel], v[sel], False):.3f}  "
              f"hash rib {_h(k['ys'], k['xs'], rib)} gap {_h(k['ys'], k['xs'], sel & (v < 0.5))}")
    edges = np.linspace(0.0, 1.0, nbins + 1)
    print("   vB band      n    HARD   SOFT   rib%")
    for i in range(nbins):
        sel = (vB >= edges[i]) & (vB < edges[i + 1])
        if sel.sum() < 50:
            continue
        print(f"   {edges[i]:.2f}-{edges[i+1]:.2f} {sel.sum():6d}   {_ratio(lum[sel], v[sel], True):.3f}  "
              f"{_ratio(lum[sel], v[sel], False):.3f}   {100.0*(v[sel]>=0.5).mean():.0f}")
    return k


if __name__ == "__main__":
    fidp, rayp, uvp = sys.argv[1], sys.argv[2], sys.argv[3]
    fins = [int(x) for x in sys.argv[4].split(',')]
    for beauty in sys.argv[5:]:
        print(f"== {beauty}")
        for f in fins:
            report(fidp, rayp, uvp, beauty, f)
        print()
