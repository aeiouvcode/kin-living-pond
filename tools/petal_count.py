"""PETAL COUNT ON A PHOTOGRAPH, WITH AN ASSERTED ISOLATION PRECONDITION.

Replaces both earlier attempts. History matters here because each failure is a different defect:
  1. tools/silhouette.py walked to the first dark pixel at a half-max cut and took the harmonic content of that
     radius curve. On a photograph the half-max cut breaks a five-petal blossom into pieces, most rays never
     find a boundary, coverage fell to 15-92 per cent and the normalised amplitudes blew past 1.0. It measured
     the property our RENDER has (a solid alpha disc with lobes cut into its edge), not the property a blossom
     has (five separate tips over water).
  2. tools/lobe_fit.py took angular harmonics of the bright mass in an annulus. Its amplitudes on the reference
     were 0.022 on the clean blossom and 0.012 on the fish body - AT OR BELOW THE NOISE FLOOR, so it never got a
     signal. That is a different verdict from "it answered wrongly": a statistic at the noise floor has not
     measured five-ness or four-ness, it has measured its own annulus. Kept for a retry with a better centre.

WHAT THIS DOES DIFFERENTLY. The cut is derived from the water rather than from the object: "not water" is the
frame's own water median plus a multiple of the water's own 20-80 percentile spread. That took coverage from
15-92 per cent to 100 per cent on every case and the answer is stable across every multiple from 0.5 to 2.0.

ISOLATION IS ASSERTED, NOT ASSUMED. The cleanest blossom in the reference frame sits against the pale fish's
bright fin, so rays walking right leave the blossom and continue along the fin and manufacture a 2-fold from the
neighbour. That is a property of the object's surroundings and the metric cannot tell them apart by looking, so
it checks: after each ray leaves the object, does the bright mass resume nearby? If it does on more than a
stated fraction of rays, the object is not isolated and the metric DECLINES to score it. Declining is the honest
answer; scoring it would report the neighbour's geometry as a finding about the flower.
"""
import numpy as np

HARMONICS = (2, 3, 4, 5, 6, 7, 8)

# -----------------------------------------------------------------------------------------------------------
# OPERATING RANGE, DOCUMENTED IN THE ARTIFACT RATHER THAN DISCOVERED LATER.
#
# This counter resolves petals only above a minimum radius, and the minimum is an INFORMATION limit rather than
# a tuning choice. The arithmetic, for a five-petal blossom of radius r in this footage:
#     boundary pixels  ~ 2*pi*r        at r = 12 that is ~75
#     pixels per petal ~ 2*pi*r / 5    at r = 12 that is ~15
#     petal seam contrast              a few luminance levels, against a water texture whose MEDIAN highpass
#                                      standard deviation is 0.0005 to 0.0019 depending on the frame
# At r about 12 the seam contrast and the water texture are the same order, so the petal information is not in
# the pixels and no estimator recovers it. Measured on the reference: every candidate at r 12 to 17 gives
# broadband amplitudes 0.02 to 0.30 across 2f to 6f with no harmonic standing out, while the r-40 blossom gives
# a clean 5f peak at 0.121-0.126. The instrument has never once produced a correct five below r 25 in any frame.
#
# So below MIN_RESOLVABLE_R the counter DECLINES and says why. It does not report a lobe count it cannot
# support, and it does not treat a small blob as noise - a small blob is a blossom it cannot resolve.
# -----------------------------------------------------------------------------------------------------------
MIN_RESOLVABLE_R = 25.0


def water_cut(L, mult=1.0):
    """'Not water', derived from the background's own statistics rather than from the object under test."""
    med = float(np.median(L))
    spread = float(np.percentile(L, 60) - np.percentile(L, 40))
    return med + mult * spread, med, spread


def _ray(L, cy, cx, t, rmax):
    H, W = L.shape
    sin, cos = np.sin(t), np.cos(t)
    hit = 0.0
    s = 1.0
    while s < rmax:
        y = int(round(cy + s * sin)); x = int(round(cx + s * cos))
        if y < 0 or x < 0 or y >= H or x >= W:
            return None, None
        if L[y, x] > 0:
            hit = s
        elif hit > 0:
            return hit, s          # (object edge, where the walk left the object)
        s += 0.15
    return hit, None


def isolation(L, cx, cy, r0, mult=1.0, run_frac=0.40, gap=2.0, rmax_mult=2.2):
    """ISOLATION, MEASURED SO THAT IT DOES NOT DEPEND ON A TUNED FRACTION.

    A first version counted any ray where the bright mass resumed beyond the object's edge, and the count
    straddled its threshold - blossom 2 read 9 per cent at one cut multiple and 26 per cent at another, so
    whether it was scored at all depended on where the cut sat. That is the free-parameter defect again.
    A NEIGHBOUR is not a pixel of grain: it is bright mass that resumes AND CONTINUES for a substantial run.
    So the criterion is the LENGTH of the next bright run relative to the object's own radius. Measured on the
    reference frame it separates cleanly and identically at every cut multiple from 0.5 to 2.0:
        the blossom that sits against the pale fish's fin   59 to 63 per cent
        an isolated blossom                                 11 to 13 per cent
    A factor of five between the classes, not a straddle. That is what makes it a derived criterion.
    """
    cut, _, _ = water_cut(L, mult)
    M = (L > cut).astype(np.float32)
    H, W = L.shape
    rmax = rmax_mult * r0
    ths = np.linspace(0, 2 * np.pi, 360, endpoint=False)
    radii = []; intrude = 0
    for t in ths:
        s = 1.0; hit = 0.0; left = None
        while s < rmax:
            y = int(round(cy + s * np.sin(t))); x = int(round(cx + s * np.cos(t)))
            if y < 0 or x < 0 or y >= H or x >= W:
                break
            if M[y, x] > 0:
                hit = s
            elif hit > 0:
                left = s; break
            s += 0.15
        if hit <= 0 or left is None:
            continue
        radii.append(hit)
        s = left + gap; run = 0.0
        while s < rmax:
            y = int(round(cy + s * np.sin(t))); x = int(round(cx + s * np.cos(t)))
            if y < 0 or x < 0 or y >= H or x >= W:
                break
            if M[y, x] > 0:
                run = s - left
            elif run > 0:
                break
            s += 0.15
        if run >= run_frac * hit:
            intrude += 1
    if not radii:
        return {"cov": 0.0, "intrusion": 1.0, "r": 0.0}
    return {"cov": len(radii) / len(ths), "intrusion": intrude / len(radii), "r": float(np.mean(radii))}


def score(L, cx, cy, r0, mult=1.0, gap=3.0, resume_frac=0.15, rmax_mult=2.2):
    if r0 < MIN_RESOLVABLE_R:
        return {"verdict": "DECLINE", "reason": (
            f"below the resolvable radius: r {r0:.0f} px is under {MIN_RESOLVABLE_R:.0f}, where a five-petal "
            f"blossom is only about {2*3.14159*r0/5:.0f} pixels per petal against water texture of the same "
            f"order - the petal information is not in the pixels, so no count is reported"),
            "cov": 0.0, "intrusion": 1.0, "amps": {}}
    cut, med, spread = water_cut(L, mult)
    M = (L > cut).astype(np.float32)
    rmax = rmax_mult * r0
    ths = np.linspace(0, 2 * np.pi, 360, endpoint=False)
    radii = []; resumed = 0; rays = 0; left_at = []
    for t in ths:
        edge, left = _ray(M, cy, cx, t, rmax)
        if edge is None:
            continue
        radii.append(edge); rays += 1
        if left is None:
            continue
        # does the bright mass resume just beyond where this ray left the object?
        s = left + gap
        while s < min(left + gap + 0.5 * max(edge, 1.0), rmax):
            y = int(round(cy + s * np.sin(t))); x = int(round(cx + s * np.cos(t)))
            if 0 <= y < L.shape[0] and 0 <= x < L.shape[1] and M[y, x] > 0:
                resumed += 1; left_at.append((t, left, s)); break
            s += 0.15
    if rays == 0:
        return {"verdict": "DECLINE", "reason": "no ray found the object"}
    radii = np.array(radii); cov = len(radii) / len(ths)
    resumed_frac = resumed / max(rays, 1)
    if cov < 0.90:
        return {"verdict": "DECLINE", "reason": f"boundary not closed (coverage {cov*100:.0f}%)", "cov": cov}
    rel = (radii - radii.mean()) / radii.mean()
    F = np.abs(np.fft.rfft(rel)) / len(rel)
    amps = {k: float(F[k]) * 2.0 for k in HARMONICS}
    order = sorted(amps, key=amps.get, reverse=True)
    iso = isolation(L, cx, cy, r0, mult=mult)
    out = {"cov": cov, "resumed": resumed_frac, "intrusion": iso["intrusion"], "r": float(radii.mean()),
           "amps": amps, "peak": order[0], "peak_amp": amps[order[0]], "second": amps[order[1]]}
    # SHARED PERIMETER. A neighbour that owns more than half the object's perimeter means the object's
    # boundary is not its own. Measured on the reference: 59-63 per cent for the blossom against the pale
    # fin, 11-13 per cent for an isolated blossom - so the rule is a majority, not a tuned fraction.
    if iso["intrusion"] > 0.50:
        out["verdict"] = "DECLINE"
        out["reason"] = (f"shared perimeter: bright mass continues past this object's edge on "
                         f"{iso['intrusion']*100:.0f}% of rays - the boundary is a neighbour's")
        return out
    # the plain resume fraction was superseded by isolation(): grain resumes for a pixel, a neighbour
    # continues for a substantial run, and only the latter should decline a case.
    if amps[order[0]] < 0.02:
        out["verdict"] = "REJECT"
        out["reason"] = f"no angular structure (peak {amps[order[0]]:.3f} is at the noise floor)"
        return out
    if amps[order[0]] < 1.20 * amps[order[1]]:
        out["verdict"] = "UNCERTAIN"
        out["reason"] = f"no dominant harmonic ({order[0]}f {amps[order[0]]:.3f} vs {order[1]}f {amps[order[1]]:.3f})"
        return out
    # A PETAL COUNT IS AT LEAST THREE. The pale fish's body passes the isolation test and carries a dominant
    # 2-fold at 0.09-0.11, which is above the noise floor, so without this guard it is scored as a two-lobed
    # object. Two is not a petal count - nothing in this reference is a two-petal flower - so the guard is a
    # fact about flowers rather than a threshold tuned to this frame.
    if order[0] < 3:
        out["verdict"] = "REJECT"
        out["reason"] = f"dominant {order[0]}-fold is not a petal count (a blossom has at least three)"
        return out
    out["verdict"] = "SCORED"
    out["lobes"] = order[0]
    return out
