"""WHERE THE FIVE-FOLD CONTENT LIVES, BY RADIUS.

For each annulus at r/R the luma is sampled around the circle and its 5th harmonic amplitude is divided by that
annulus's own mean. Brightness cancels, so a build twice as bright as the photograph is still comparable with it.

WHY THIS EXISTS. Ours reads a5 0.098 to 0.112 on the outline while the reference's two measurable blossoms read
0.058 and 0.051, yet the outline notch depth (scallop) matches at 0.41 against 0.40. A single a5 number cannot say
why, because it is one amplitude over the whole object. This says WHERE the five-fold energy sits, which decides
which lever is the right one: flattening the lobes would fix a5 and break scallop in the same motion.

WHAT COULD MAKE THE COMPARISON FAIL, stated because it partly does: the reference's petals are translucent and
fade into the water at the rim, so its outermost annulus is low-contrast by construction (mean luma 0.709 against
0.85 in the body). Some of the reference's low rim a5 is EDGE SOFTNESS rather than shape, and that biases this
comparison in the direction that flatters "move the energy inward". The interior annuli, 0.6 to 0.8, are the ones
the argument should rest on.
"""
import sys
import numpy as np
sys.path.insert(0, '/home/sandbox/godot/fishp/tools')
from petal_count import water_cut
from bake_lobes import place_centred
from petal_width import luma, measure


def profile(L, cx, cy, R, nang=720, lo=0.20, hi=1.00, step=0.10):
    out = []
    for f in np.arange(lo, hi + 1e-9, step):
        th = np.linspace(0, 2 * np.pi, nang, endpoint=False)
        rr = f * R
        xs = (cx + rr * np.cos(th)).astype(int); ys = (cy + rr * np.sin(th)).astype(int)
        ok = (xs >= 0) & (xs < L.shape[1]) & (ys >= 0) & (ys < L.shape[0])
        if ok.sum() < nang * 0.9:
            out.append((float(f), float('nan'), float('nan')))
            continue
        v = L[ys[ok], xs[ok]]; m = float(v.mean())
        c5 = float(np.abs(np.sum((v - m) * np.exp(-5j * th[ok]))) * 2.0 / len(v))
        out.append((float(f), c5 / m if m else float('nan'), m))
    return out


def show(rows, keys):
    print("  r/R  " + ''.join(f'{k:>11}' for k in keys))
    for i in range(len(rows[keys[0]])):
        print(f'  {rows[keys[0]][i][0]:.2f}  ' + ''.join(f'{rows[k][i][1]:11.3f}' for k in keys))


def phase_profile(L, cx, cy, R, nang=720, lo=0.30, hi=0.95, step=0.05):
    """WHERE THE FIVE-FOLD PATTERN SITS ANGULARLY, AS A FUNCTION OF RADIUS.

    Main's test (Dec 13 05:1x): a groove at a FIXED angular position and running radially shows the same angular
    phase at every radius, so the phase is flat in r. A separation that follows petal BOUNDARIES - petals as
    separate shapes whose edges cross - has an angular position that DRIFTS with radius, because the boundary is a
    slanted curve in polar coordinates. Flat phase means a painted spoke; drifting phase means geometry.

    The phase is the argument of the 5th harmonic, reported in degrees within one 72 degree period. It is only
    meaningful where the amplitude is not noise, so each annulus also carries its a5 and the caller is expected to
    weight or threshold by it.
    """
    out = []
    for f in np.arange(lo, hi + 1e-9, step):
        th = np.linspace(0, 2 * np.pi, nang, endpoint=False)
        rr = f * R
        xs = (cx + rr * np.cos(th)).astype(int); ys = (cy + rr * np.sin(th)).astype(int)
        ok = (xs >= 0) & (xs < L.shape[1]) & (ys >= 0) & (ys < L.shape[0])
        if ok.sum() < nang * 0.9:
            out.append((float(f), float('nan'), float('nan')))
            continue
        v = L[ys[ok], xs[ok]]; m = float(v.mean())
        c5 = np.sum((v - m) * np.exp(-5j * th[ok])) * 2.0 / len(v)
        amp = float(abs(c5) / m) if m else float('nan')
        ph = float((np.degrees(-np.angle(c5)) / 5.0) % 72.0)     # petal-tip phase inside one period
        out.append((float(f), amp, ph))
    return out


def phase_drift(rows, frac=0.5):
    """Peak-to-peak angular drift over the annuli whose amplitude is at least frac of the largest, in degrees.

    Unwrapped modulo the 72 degree period, taking the shortest arc, so a drift that crosses the wrap point is not
    reported as 71 degrees.
    """
    amps = [r[1] for r in rows if np.isfinite(r[1])]
    if not amps:
        return float('nan'), 0
    thr = frac * max(amps)
    ph = np.array([r[2] for r in rows if np.isfinite(r[1]) and r[1] >= thr])
    if len(ph) < 2:
        return float('nan'), len(ph)
    ref = ph[0]
    d = (ph - ref + 36.0) % 72.0 - 36.0
    return float(d.max() - d.min()), len(ph)


def edge_sharpness(L, cx, cy, R, nang=72, lo=0.5, hi=1.15):
    """SHAPE-INDEPENDENT EDGE SHARPNESS: the maximum radial luma gradient along each ray, divided by that ray's own
    peak luma, median across rays.

    WHY NOT A 10-90 PER CENT CROSSING. That reads 25.5 px on ours against 3.9 on the reference, which is nonsense
    for an edge: ours is a scalloped outline whose luma falls away gradually from the petal body, so the crossing
    measures the SCALLOP, not the blur. A normalised maximum gradient does not care where along the ray the edge
    falls or how the outline is shaped - a sharp edge gives a large gradient wherever it sits, a soft edge a small
    one - which is exactly the property the comparison needs.
    """
    th = np.linspace(0, 2 * np.pi, nang, endpoint=False)
    vals = []
    from scipy import ndimage as _ndi
    for t in th:
        rr = np.arange(lo * R, hi * R, 0.25)
        ys = cy + rr * np.sin(t); xs = cx + rr * np.cos(t)
        v = _ndi.map_coordinates(L, np.vstack([ys, xs]), order=1, mode='nearest')
        peak = float(v[:max(2, int(0.4 * len(v)))].max())
        if peak <= 0:
            continue
        g = np.abs(np.gradient(v, rr))
        vals.append(float(g.max()) / peak)
    return float(np.median(vals)) if vals else float('nan')


def drift_guarded(L, cx, cy, R, intrusion, frac=0.5, abs_floor=0.03, lo=0.85, hi=1.00, step=0.03):
    """Drift with the two guards the lane learned the hard way.

    CONTAMINATION: the drift number is meaningless on an object whose boundary is a neighbour's. Measured on the
    reference's two blossoms, 9 to 32 per cent shared perimeter drifts 1.1 degrees while 71 to 84 per cent shared
    drifts 14.5 - a monotone relationship with the neighbour, not with the flower. Above 0.50 the instrument
    refuses, the same majority rule petal_count.py uses for the same reason.

    NEAR-ZERO AMPLITUDE: a relative threshold alone cannot exclude annuli where a5 is 0.001, because the maximum
    can sit in the same window. The absolute floor is required as well as the fraction of max, and both are
    returned with the answer so no reader has to guess which was in force.
    """
    if intrusion is None or not np.isfinite(intrusion):
        return {"declined": True, "reason": "shared perimeter unknown: drift is meaningless without it"}
    if intrusion > 0.50:
        return {"declined": True, "reason": f"shared perimeter {intrusion*100:.0f}%: this boundary is a neighbour's"}
    rows = phase_profile(L, cx, cy, R, lo=lo, hi=hi, step=step)
    amps = [r[1] for r in rows if np.isfinite(r[1])]
    if not amps:
        return {"declined": True, "reason": "no finite amplitudes in the band"}
    thr = max(abs_floor, frac * max(amps))
    ph = np.array([r[2] for r in rows if np.isfinite(r[1]) and r[1] >= thr])
    if len(ph) < 2:
        return {"declined": True, "reason": f"only {len(ph)} annuli above the threshold {thr:.3f}"}
    ref = ph[0]
    d = (ph - ref + 36.0) % 72.0 - 36.0
    return {"declined": False, "drift": float(d.max() - d.min()), "n": int(len(ph)),
            "threshold": float(thr), "abs_floor": abs_floor, "frac_of_max": frac,
            "shared_perimeter": float(intrusion)}
