"""RIB AND MEMBRANE SPLIT FROM THE FIN'S OWN UV GEOMETRY, with a mask hash that must not move.

WHY THIS EXISTS. The probe this replaces called the "membrane" the 85th percentile of the same luma field the term under
test was adding to. A term that lifts the ribs lifts that percentile too, so on the dorsal the additive light steepened
the very profile the probe reported, and two attempts were judged against a statistic that could not see them.

THE SPLIT. Every fin pixel carries (vA, vB) from the FT_UVDBG render and its fin id from FT_FIDDBG. The ray pattern is
a pure function of (vA, vB, fid) - the shader's own constants, replicated here - so a pixel can be called RIB or
MEMBRANE from geometry alone, before any luma is looked at. Nothing the lighting does can move which pixels are which.

WHICH SIDE IS THE RIB. ray2 near 1 is the RIB, not the gap. Established by an alpha dump, not by assumption: with the
UV dump forced opaque, mean alpha where ray2 > 0.75 is 0.546 against 0.468 where ray2 < 0.25 on the caudal, and 0.828
against 0.767 on the dorsal - higher where ray2 is high, matching the shader's own alpha, mix((0.78 + 0.22*ray2), ...).
THE FIRST RUN OF THIS TOOL SAID THE OPPOSITE, and the reason was the dump rather than the formula: FT_UVDBG wrote
ALPHA = alpha, so wherever the fin was transparent the water showed through and the UV of exactly the membrane pixels
arrived mixed with the backdrop's colour. A UV dump must be opaque to be a UV dump. That is now fixed in the shader.

THE HASH. The two pixel sets are hashed and printed. Run it on a before and an after frame and the hashes MUST be
identical; if they differ the populations moved and the comparison is void, whatever the numbers say.
WHAT THE HASH DOES NOT PROVE: that the populations are the RIGHT ones. The corrupted UV dump above also hashed
identically on both builds, because it was corrupted the same way twice. Invariance is necessary, not sufficient, and a
definition has to be checked against an independent physical quantity (here: alpha) before its numbers count.

WHAT WOULD MAKE IT FAIL. The replicated ray formula drifting from the shader's: if the shader's rf, warp or branch
constants change, this file must change with them, and the guard is that the RIB and MEMBRANE shares stay in a sane
band (roughly 25 to 45 per cent ribs for these fins) rather than collapsing to nothing. A fin whose UVs are degenerate
would also collapse the split, and it declines rather than reporting.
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
    """The shader's ray2, replicated. RIB is ray2 near 1; the gaps between ribs are ray2 near 0."""
    rf = RF.get(int(round(fid)), 36.0)
    warp = 0.22 * rf * (0.6 * np.sin(vA * 2.0 + fid * 1.7) + 0.4 * np.sin(vA * 4.7 + fid * 2.9))
    rayA = 0.5 + 0.5 * np.sin(vA * rf + warp + 2.2 * np.sin(vA * 9.0 + fid * 3.0) + fid) * (0.75 + 0.25 * np.sin(vA * 23.0 + vB * 2.0))
    rayB = 0.5 + 0.5 * np.sin(vA * rf * 2.0 + warp * 2.0 + 1.9 * np.sin(vA * 13.0 + fid) + fid * 1.3)
    ray = rayA + (0.55 * rayA + 0.45 * rayB - rayA) * smoothstep(0.60, 1.0, vB)
    return smoothstep(0.35, 0.9, ray)


def masks(fidp, uvp, fin_id, rib_thr=0.75, mem_thr=0.25):
    fid = load(fidp)
    uv = load(uvp)
    code = np.array(CODES[fin_id])
    m = np.all((fid > 0.5) == (code > 0.5), axis=2)
    if m.sum() < 400:
        return None
    ys, xs = np.nonzero(m)
    vA = uv[:, :, 0][ys, xs]
    vB = uv[:, :, 1][ys, xs]
    r2 = ray2_of(vA, vB, float(fin_id))
    rib = r2 > rib_thr
    mem = r2 < mem_thr
    if rib.sum() < 80 or mem.sum() < 80:
        return None
    hs = lambda s: hashlib.sha256(np.sort(ys[s] * 4096 + xs[s]).astype(np.int64).tobytes()).hexdigest()[:16]
    return dict(ys=ys, xs=xs, vB=vB, rib=rib, mem=mem, hrib=hs(rib), hmem=hs(mem))


def report(fidp, uvp, beauty, fin_id, nbins=6):
    k = masks(fidp, uvp, fin_id)
    if k is None:
        print(f"fid {fin_id}: split collapsed or too few pixels, declined")
        return None
    ys, xs, vB, rib, mem = k['ys'], k['xs'], k['vB'], k['rib'], k['mem']
    a = load(beauty)
    L = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
    print(f"fid {fin_id}: {len(ys)} px, rib {int(rib.sum())} ({100.0*rib.mean():.1f}%), membrane {int(mem.sum())} ({100.0*mem.mean():.1f}%)")
    print(f"   MASK HASH rib {k['hrib']}  membrane {k['hmem']}")
    rl = float(L[ys[rib], xs[rib]].mean()); ml = float(L[ys[mem], xs[mem]].mean())
    print(f"   all bands  rib {rl:.4f}  membrane {ml:.4f}  ratio {rl/ml:.3f}")
    rows = []
    edges = np.linspace(0.0, 1.0, nbins + 1)
    for i in range(nbins):
        sel = (vB >= edges[i]) & (vB < edges[i + 1])
        sr = sel & rib; sm = sel & mem
        if sr.sum() < 20 or sm.sum() < 20:
            continue
        r = float(L[ys[sr], xs[sr]].mean()); m2 = float(L[ys[sm], xs[sm]].mean())
        rows.append((edges[i], r, m2, r / m2))
        print(f"   vB {edges[i]:.2f}-{edges[i+1]:.2f}  rib {r:.4f}  membrane {m2:.4f}  ratio {r/m2:.3f}")
    if rows:
        arr = np.array(rows)
        inner = arr[arr[:, 0] < 0.5]; outer = arr[arr[:, 0] >= 0.6]
        if len(inner) and len(outer):
            print(f"   FLATNESS rib/mem ratio inner {inner[:,3].mean():.3f}  outer {outer[:,3].mean():.3f}  change {outer[:,3].mean()-inner[:,3].mean():+.3f}")
    return k


if __name__ == "__main__":
    fidp, uvp = sys.argv[1], sys.argv[2]
    fins = [int(x) for x in sys.argv[3].split(',')]
    for beauty in sys.argv[4:]:
        print(f"== {beauty}")
        for f in fins:
            report(fidp, uvp, beauty, f)
        print()
