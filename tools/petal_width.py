"""PETAL WIDTH AGAINST ITS OWN SECTOR, AND SEAM CONTRAST INSIDE THE OBJECT.

Two numbers on one blossom, both with the same definition in both domains so the comparison is not two rulers:

  petal width    the angular width of the outline above the MID-LEVEL between the object's own tip radius and its
                 own seam radius, as a fraction of its own sector (360/n degrees). Derived from the object's own
                 extremes, so there is no fixed radius and no luma threshold in it.
  seam contrast  at a stated fraction of the tip radius, the mean luma over +-20 degrees around each petal tip
                 minus the mean luma over +-20 degrees around each seam. INSIDE the object in both domains.

WHY THE MID-LEVEL AND NOT A FIXED RADIUS: a fixed radius measures a different place on a small blossom than on a
large one, and the reference and the build differ in size. The object's own tip and seam radii are available
without a threshold, so the level between them is the only place the two can be compared fairly.

WHAT COULD MAKE THIS FAIL, stated before the numbers: the reference's petals are translucent and their tips fade
into the water, so its outline at the water cut may sit INSIDE the true tip. That biases the reference's outline
rounder and its petal width WIDER than the truth, i.e. against the prediction being tested. And if a seam's own
radius at the sampled level falls below the sampling radius, the sample is water rather than a groove, so the
per-case check is printed rather than assumed.
"""
import sys
import numpy as np
sys.path.insert(0, '/home/sandbox/godot/fishp/tools')
from petal_count import water_cut
from bake_lobes import place

NANG = 720


def luma(a):
    return 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]


def outer_radius(L, cx, cy, cut, rmax, nang=NANG):
    """Outermost radius above the cut along each ray, sampled at 1 px. NaN where the ray never crosses."""
    ths = np.linspace(0.0, 2.0 * np.pi, nang, endpoint=False)
    H, W = L.shape
    r = np.full(nang, np.nan)
    for i, t in enumerate(ths):
        ct, st = np.cos(t), np.sin(t)
        rs = np.arange(2.0, rmax, 1.0)
        xs = (cx + rs * ct).astype(int); ys = (cy + rs * st).astype(int)
        ok = (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
        if not ok.any():
            continue
        hit = ok & (L[ys.clip(0, H - 1), xs.clip(0, W - 1)] > cut)
        if hit.any():
            r[i] = rs[np.nonzero(hit)[0].max()]
    return ths, r


def smooth_circ(r, k=15):
    """Circular boxcar over the radius curve, to keep pixel noise out of the extremes. k is in samples."""
    if not np.isfinite(r).all():
        r = np.where(np.isfinite(r), r, np.nanmedian(r))
    w = np.ones(k) / k
    return np.convolve(np.r_[r[-k:], r, r[:k]], w, mode='same')[k:-k]


def measure(L, cx, cy, mult=1.0, rmax_mult=1.8, name="", cut_override=None):
    cut, med, spread = water_cut(L, mult)
    if cut_override is not None:
        cut = float(cut_override)
    rmax = rmax_mult * 0.5 * min(L.shape)
    ths, r = outer_radius(L, cx, cy, cut, rmax)
    # TWO-PASS EXTENT, because a ray can stay above the cut into a neighbour. On the reference's blossom 2 the
    # first pass ran to r 89 along three rays that were still bright - the blossom is about 45 - which moved the
    # tip radius, the mid-level and therefore the width. The second pass bounds every ray at 1.5x the FIRST pass's
    # median, which is the object's own scale rather than a number from outside it, and the count of rays that
    # needed clamping is printed so a contaminated case cannot pass silently.
    med_r = float(np.nanmedian(r))
    rmax2 = min(rmax, 1.5 * med_r)
    ths, r2 = outer_radius(L, cx, cy, cut, rmax2)
    clamped = int(np.sum(np.nan_to_num(r, nan=0.0) > rmax2))
    r = r2
    cov = float(np.isfinite(r).mean())
    if cov < 0.95:
        return {"name": name, "verdict": "DECLINE", "reason": f"outline not closed (coverage {cov*100:.0f}%)", "cov": cov}
    rs = smooth_circ(r)
    Rmax, Rmin = float(rs.max()), float(rs.min())
    # NO SCALLOP, NO PETAL WIDTH. A perfect circle reads a scallop depth of 0.030 on this instrument, and at a
    # mid-level that sits inside that noise band exactly half the angles come out above it by construction, so the
    # width would report 0.47 for an object that has no seams at all. The floor is twice the measured noise on a
    # smooth synthetic (tools/test_petal_width.py), and below it the instrument declines rather than answering.
    SCALLOP_FLOOR = 0.06
    if 1.0 - Rmin / Rmax < SCALLOP_FLOOR:
        return {"name": name, "verdict": "DECLINE", "cov": cov,
                "reason": f"no resolvable scallop (depth {1.0 - Rmin / Rmax:.3f} is at the instrument's 0.030 noise floor)"}
    # petal tips and seams from the phase of the 5th harmonic of the outline, not from peak picking
    th = np.linspace(0, 2 * np.pi, len(rs), endpoint=False)
    c5 = np.sum(rs * np.exp(-5j * th)); a5 = np.abs(c5) * 2 / len(rs); ph5 = np.angle(c5)
    tips = (np.arange(5) * 2 * np.pi / 5) - ph5 / 5
    seams = tips + np.pi / 5
    mid = 0.5 * (Rmax + Rmin)
    # ARITHMETIC FIXED BEFORE ANY NUMBER WAS QUOTED (Dec 13 03:1x): the first version divided the fraction of
    # angles above the mid-level by 5 as well, and since the sectors are equal the fraction of angles IS the
    # fraction of the sector - so it under-reported the width by a factor of five and would have "confirmed" a
    # petal far narrower than the object. A perfect circle must read 1.00 and a synthetic 5-lobe with a 0.15
    # cosine scallop must read 0.50; both are asserted in tools/test_petal_width.py.
    width_frac = float((rs > mid).mean())          # equal sectors, so this is the fraction of the sector
    width_deg = width_frac * (360.0 / 5.0)
    out = {"name": name, "verdict": "SCORED", "cov": cov, "cut": float(cut), "water_med": float(med),
           "clamped_rays": clamped, "median_r": med_r,
           "Rmax": Rmax, "Rmin": Rmin, "scallop_depth": 1.0 - Rmin / Rmax, "a5": float(a5),
           "width_deg": width_deg, "width_frac": width_deg / (360.0 / 5.0)}
    # OUTLINE HARMONICS, because the scallop depth alone conflates two different things: how deep the notches are,
    # and how UNEVEN the petals are. The reference's blossom 2 has one petal reaching 60 while its median radius is
    # 47, and the eye reads that as an irregular flower rather than a deep notch. a1 relative to the mean radius is
    # the unevenness; a5 is the scallop. Reported together so neither is mistaken for the other.
    c = np.sum(rs * np.exp(-1j * np.arange(1, 7)[:, None] * th[None, :]), axis=1) * 2.0 / len(rs)
    rel = np.abs(c) / float(rs.mean())
    out["a_rel"] = {k + 1: float(rel[k]) for k in range(6)}
    out["unevenness_a1_over_a5"] = float(rel[0] / rel[4]) if rel[4] > 0 else float('inf')
    # ONE LEVEL THAT IS INSIDE BOTH OBJECTS. Sampling at a fraction of the TIP radius puts the reference's seam
    # samples outside its own groove (only 32 per cent inside at 0.75R), so the only fair level is a fraction of
    # the object's own SEAM radius: 0.85 of Rmin is inside every petal and every groove in both domains, and it is
    # far enough from the centre that our per-variant centre colour is not in the sample.
    rr = 0.85 * Rmin
    xs = (cx + rr * np.cos(ths)).astype(int); ys = (cy + rr * np.sin(ths)).astype(int)
    ok = (xs >= 0) & (xs < L.shape[1]) & (ys >= 0) & (ys < L.shape[0])
    lv = L[ys.clip(0, L.shape[0] - 1), xs.clip(0, L.shape[1] - 1)]
    tip_m = np.zeros(len(ths), bool); seam_m = np.zeros(len(ths), bool)
    for t0 in tips:
        tip_m |= np.abs(np.angle(np.exp(1j * (ths - t0)))) < np.deg2rad(10)
    for t0 in seams:
        seam_m |= np.abs(np.angle(np.exp(1j * (ths - t0)))) < np.deg2rad(10)
    tip_m &= ok; seam_m &= ok
    out["tip_luma_rel"] = float(lv[tip_m].mean()); out["seam_luma_rel"] = float(lv[seam_m].mean())
    out.update(groove_depth(L, cx, cy, rs, ths, tips, seams))
    out["seam_contrast_rel"] = out["tip_luma_rel"] - out["seam_luma_rel"]
    out["level_rel"] = float(rr)
    for lev in (0.85, 0.75, 0.60):
        rr = lev * Rmax
        xs = (cx + rr * np.cos(ths)).astype(int); ys = (cy + rr * np.sin(ths)).astype(int)
        ok = (xs >= 0) & (xs < L.shape[1]) & (ys >= 0) & (ys < L.shape[0])
        lv = L[ys.clip(0, L.shape[0] - 1), xs.clip(0, L.shape[1] - 1)]
        tip_m = np.zeros(len(ths), bool); seam_m = np.zeros(len(ths), bool)
        for t0 in tips:
            tip_m |= np.abs(np.angle(np.exp(1j * (ths - t0)))) < np.deg2rad(10)
        for t0 in seams:
            seam_m |= np.abs(np.angle(np.exp(1j * (ths - t0)))) < np.deg2rad(10)
        tip_m &= ok; seam_m &= ok
        # is the sampling circle actually inside the object at the seam, or has it left the groove into water?
        seam_inside = float((rs[seam_m] > rr).mean()) if seam_m.any() else 0.0
        out[f"tip_luma_{lev}"] = float(lv[tip_m].mean()) if tip_m.any() else float('nan')
        out[f"seam_luma_{lev}"] = float(lv[seam_m].mean()) if seam_m.any() else float('nan')
        out[f"seam_contrast_{lev}"] = out[f"tip_luma_{lev}"] - out[f"seam_luma_{lev}"]
        out[f"seam_inside_{lev}"] = seam_inside
    return out


def show(o):
    if o["verdict"] != "SCORED":
        print(f'{o["name"]:34} {o["verdict"]}  {o.get("reason","")}')
        return
    print(f'{o["name"]:34} Rmax {o["Rmax"]:5.1f} Rmin {o["Rmin"]:5.1f} scallop {o["scallop_depth"]*100:2.0f}%  '
          f'width {o["width_deg"]:4.1f} deg = {o["width_frac"]*100:3.0f}% of its 72 deg sector  '
          f'medR {o["median_r"]:5.1f} clamp {o["clamped_rays"]:3d}  groove {o.get("groove_depth",float("nan")):+.3f}  dL@0.85Rmin(contaminated) {o["seam_contrast_rel"]:+.3f}  a1/a5 {o["unevenness_a1_over_a5"]:4.2f}  a1 {o["a_rel"][1]:.3f} a5 {o["a_rel"][5]:.3f}  dL 0.85R {o["seam_contrast_0.85"]:+.3f} ({o["seam_inside_0.85"]*100:3.0f}% inside)  '
          f'0.75R {o["seam_contrast_0.75"]:+.3f} ({o["seam_inside_0.75"]*100:3.0f}%)  '
          f'0.60R {o["seam_contrast_0.6"]:+.3f} ({o["seam_inside_0.6"]*100:3.0f}%)')


if __name__ == "__main__":
    from PIL import Image
    for p in sys.argv[1:]:
        a = np.asarray(Image.open(p).convert('RGB'), dtype=np.float32) / 255.0
        L = luma(a)
        cut, med, spread = water_cut(L, 1.0)
        M = L > cut
        ys, xs = np.nonzero(M)
        cy, cx = (ys.mean(), xs.mean()) if len(xs) else (L.shape[0] / 2, L.shape[1] / 2)
        show(measure(L, cx, cy, name=p.split('/')[-1]))

def groove_depth(L, cx, cy, rs, ths, tips, seams, level=0.85, half=20.0, gap=6.0, nang=720):
    """THE GROOVE'S OWN DEPTH, with the broad body trend removed.

    WHY THE OLD SEAM STEP IS CONTAMINATED. seam_contrast_rel samples a point at 0.85 of the seam radius and compares
    it with a point at the same radius at a petal tip. The petal-body modulation darkens the petal's LATERAL EDGES,
    which is exactly where the seam sample sits, so that number reports a groove PLUS a body shading and cannot be
    read as the groove. It moved 0.044 -> 0.064 when the body modulation was added, with no change to the seam.

    WHAT THIS DOES INSTEAD: along the arc at `level` of the median radius, take the luma profile across +-half degrees
    around a seam, fit a straight line to the FLANKS ONLY (|angle| between gap and half, so the dip itself cannot
    pull the fit), and report how far the luma at the seam angle falls BELOW that fit. A broad lateral gradient is
    removed by the fit; a narrow groove is not. Averaged over the five seams, in luma units, and reported relative
    to the annulus mean so brightness cancels.
    """
    # THE SAMPLING ARC MUST BE INSIDE THE OBJECT AT THE SEAM TOO, so the level is a fraction of the SEAM radius and
    # not of the median: at 0.90 of the median the arc leaves the object at every seam (the seam radius is 0.62 of
    # the tip while the median is about 0.80), and the water it lands in reads as a groove of 0.205 on a synthetic
    # with no groove at all. The 5th percentile rather than the minimum, so one stray ray cannot set the level.
    rmin_robust = float(np.percentile(rs, 5))
    rr = level * rmin_robust
    th = np.linspace(0, 2 * np.pi, nang, endpoint=False)
    # BILINEAR, not nearest pixel. A seam at the field's sizes is one to three pixels wide, and a nearest-pixel
    # lookup under-read a narrow synthetic groove by two thirds (0.034 for a 0.10 dip at a 4 degree sigma) purely
    # because the dip fell between samples. Interpolating is the difference between measuring the groove and
    # measuring the pixel grid.
    from scipy import ndimage as _ndi
    ys_f = cy + rr * np.sin(th); xs_f = cx + rr * np.cos(th)
    ok = (xs_f >= 0) & (xs_f < L.shape[1] - 1) & (ys_f >= 0) & (ys_f < L.shape[0] - 1)
    lv = _ndi.map_coordinates(L, np.vstack([ys_f, xs_f]), order=1, mode='nearest')
    mean_l = float(lv[ok].mean()) if ok.any() else float('nan')
    depths = []
    for s0 in seams:
        d = np.angle(np.exp(1j * (th - s0)))
        win = ok & (np.abs(d) <= np.deg2rad(half))
        flank = win & (np.abs(d) >= np.deg2rad(gap))
        if flank.sum() < 20:
            continue
        A = np.vstack([np.ones(flank.sum()), d[flank]]).T
        coef, *_ = np.linalg.lstsq(A, lv[flank], rcond=None)
        fit_at_seam = coef[0]
        # THE GROOVE'S OWN SAMPLES, not a window over it. At the field's sizes a seam is one to two pixels wide, and
        # averaging over +-2 degrees diluted a synthetic 0.10 dip to 0.036 because the dip is narrower than the
        # window. +-0.75 degrees is the three samples nearest the seam at 720 samples over the circle.
        near = ok & (np.abs(d) <= np.deg2rad(0.75))
        if near.sum() == 0:
            continue
        depths.append((fit_at_seam - float(lv[near].mean())) / mean_l)
    return {"groove_depth": float(np.mean(depths)) if depths else float('nan'),
            "groove_n": len(depths), "groove_level_px": rr, "groove_mean_luma": mean_l}
