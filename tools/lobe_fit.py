"""PETAL-COUNT BY ANGULAR HARMONICS OF THE BRIGHT MASS, NOT OF THE BOUNDARY.

WHY THIS REPLACES THE RADIAL-BOUNDARY METRIC. The boundary metric walked outward from the centre to the first
dark pixel and took the harmonic content of that radius curve. It works on our render, which has a solid alpha
disc with lobes cut into its edge - a CLOSED lobed silhouette. It failed completely on the reference photograph
(Dec 12 19:03) because a photographed blossom is five separate semi-transparent petals joined at a small centre:
the mask breaks into pieces, most rays never find a boundary, coverage fell to 15 per cent and the normalised
amplitudes blew past 1.0, which no shape can produce. It was measuring the property our render happens to have.

This metric needs no closed silhouette. It samples the bright mass in an annulus and asks how its brightness
varies with ANGLE. Petal seams are darker than petal bodies, so a five-petal flower has five dips per turn: a
strong 5th harmonic and little else. A specular highlight is smooth and radially symmetric, so it has no angular
structure at any harmonic - which is exactly the false positive the old metric could not reject.

WHAT WOULD MAKE IT FAIL, stated before use: petals that do not reach the annulus, a centre offset from the
blossom's true centre (which spreads the harmonic energy into neighbouring orders), a blossom seen obliquely
(the projected seams are not equally spaced), heavy motion blur, and a background brighter than the seams.
"""
import numpy as np

HARMONICS = (2, 3, 4, 5, 6, 7, 8)


def angular_profile(L, cx, cy, r, r_in=0.35, r_out=0.90, bins=180):
    """Mean luminance per angular bin over an annulus. Returns (profile, valid_fraction)."""
    H, W = L.shape
    yy, xx = np.mgrid[0:H, 0:W]
    dy = yy - cy; dx = xx - cx
    rad = np.hypot(dy, dx)
    ann = (rad >= r_in * r) & (rad <= r_out * r)
    if ann.sum() < 40:
        return None, 0.0
    th = np.arctan2(dy[ann], dx[ann])
    v = L[ann]
    idx = ((th + np.pi) / (2 * np.pi) * bins).astype(int) % bins
    prof = np.full(bins, np.nan)
    for b in range(bins):
        sel = idx == b
        if sel.any():
            prof[b] = v[sel].mean()
    valid = 1.0 - np.isnan(prof).mean()
    if valid < 0.9:
        return None, valid
    prof = np.where(np.isnan(prof), np.nanmean(prof), prof)
    return prof, valid


def fit_lobes(L, cx, cy, r, min_amp=0.012, dominance=1.15):
    """Estimate the lobe count as the dominant angular harmonic of the bright mass.

    Returns dict with per-harmonic amplitude (relative to the mean), the best lobe count, whether it is
    confident (dominant AND above the floor), and the residual: how much angular energy the chosen order
    leaves behind. A confident five-lobe fit on a five-petal flower; no confident fit on a smooth highlight.
    """
    prof, valid = angular_profile(L, cx, cy, r)
    if prof is None:
        return {"ok": False, "reason": f"annulus too broken (valid {valid:.2f})"}
    m = prof.mean()
    if m <= 0:
        return {"ok": False, "reason": "zero mean"}
    rel = (prof - m) / m
    F = np.abs(np.fft.rfft(rel)) / len(rel) * 2.0
    amps = {k: float(F[k]) for k in HARMONICS}
    order = sorted(amps, key=amps.get, reverse=True)
    best = order[0]; second = amps[order[1]]
    conf = amps[best] >= min_amp and amps[best] >= dominance * second
    total = sum(amps.values()) or 1e-9
    return {"ok": True, "lobes": best if conf else None, "amp": amps[best],
            "amps": amps, "second": second, "confident": conf,
            "residual": 1.0 - amps[best] / total, "valid": valid}
