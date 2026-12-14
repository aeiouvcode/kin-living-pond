"""THE FIN'S FREE-EDGE MARGIN: SCALLOP DEPTH AND FOLD COUNT, ON ONE RULE FOR BOTH IMAGES.

THIS FILE PRODUCES ONE COMPARABLE NUMBER AND ONLY ONE, the normalised edge steepness, and nothing else in its output may be quoted. Three cuts are recorded in LANE-RECORD (Dec 14
13:4x) and all three failed: the margin traced the search box and the body before a fin-to-water transition was required; the
envelope was wrong twice, a 25 degree average leaving the fan's own lobes in and a fourth-order polynomial unable to follow a
margin that swings from 55 to 155 px; and with the threshold made comparable between the two images the depth still reads 30 to
46 px on ours against 74 to 102 px on the reference, a reference fin that reads as a soft sheet coming out with twice the edge
wander of a hard pleated fan, which means the margin is latching onto water, another fin or the far bank rather than the fin's
edge. The next design is stated and not yet built: grow a connected region from the root at the stated threshold and take its
boundary as the free edge, so a ray only has to find where that boundary lies. The level detector is now RETIRED by Main's stability check, measured on both images: its lobe count moves 31/39/58 on ours and
21/32/26 on the reference across f 0.25/0.50/0.75, so it was never measuring the fin's edge. The margin is now a GRADIENT RIDGE,
the steepest falling gradient along each ray with the threshold only gating that the fall ends below it. It runs, and it gives 13
lobes over 272 deg on ours against 7 over 60 deg on the reference - arcs and pixel scales unmatched, so that pair is not a
comparison and must not be read as one. Matching the angular window and normalising the edge gradient by each fin's radial extent
are the two steps that would make the pair comparable. What the file DOES produce is the steepness: gradient per pixel times the fin's radial extent divided by the image's own luma
range, a per-ray mean with a bootstrap interval, which is intensive and so does not scale with the arc. THE NUMBER TO QUOTE is the
threshold-free one, with the geometry frozen and the gate off, where the three thresholds return identical values because neither
channel can act: ours 22.0 [21.5-22.6] against the reference 57.1 [53.6-60.8], a ratio of 2.6 with non-overlapping per-ray
intervals. The gate-on values are higher for the reference (96.9, 69.8, 57.9 at f 0.25/0.50/0.75) because a higher threshold admits
rays whose fall bottoms out higher, which are the margin's softer parts, so those figures describe the sharp part of its own
distribution rather than a different margin. The two channels are separable with --fixgeom (freeze root, R and mean direction at
their f 0.50 values) and --nogate (drop the gate); with both applied the three thresholds agree exactly, which is the instrument's
null check. The LOBE COUNT is stable at all three thresholds once the detector is threshold-free but is extensive and scales with
the arc, so it is not quotable until the two arcs are anatomically matched.

WHY THIS EXISTS. The spectrum criterion was withdrawn on Dec 14 13:3x because the pale caudal's interior luma carries no stable
periodic structure (1 to 2 per cent amplitude, dominant period wandering 6.5 to 16.9 px with no trend in luma, G or R-B). What
the eye reads as folds must therefore be the fin's SHAPE - the scalloping of its free edge and the hard outer arc - and shape is
what this measures.

THE ONE RULE, and why it is a luma threshold rather than an alpha threshold. Main's point on Dec 14 13:3x is right that scallop
depth on a translucent fin depends on the cut you define the silhouette at: the same margin reads as 4 px at alpha 0.5 and 9 px
at alpha 0.1. His requirement is that the reference and our build be measured at the SAME value. The reference is a video frame
and has no alpha channel, so the only common currency is the composite's own luminance relative to the water behind it:

    threshold = background + f * (fin peak - background)

with background and peak taken from the image itself, and f reported in the output beside every number. The table is printed at
three values of f, because a single f would hide exactly the sensitivity Main named.

HOW THE MARGIN IS FOUND. For each angle in the fan's span, a ray is walked outward from the root and the margin is the LARGEST
radius at which the pixel is still above the threshold, taken on a 3-sample median along the ray so a single hot pixel cannot
define an edge. The largest radius rather than the first crossing, because a translucent fin has bright ribs and dim membrane and
a first crossing would stop inside the fin.

THE TWO NUMBERS. SCALLOP DEPTH is the 5th to 95th percentile spread of the margin radius after a 25 degree moving average is
removed, in pixels: how far the free edge wanders about its own smooth envelope. FOLD COUNT is the number of local maxima in that
residual that clear a 0.5 px prominence: how many lobes the edge is cut into. Both are reported with the count of angles that
produced a margin at all, because an angle that never leaves the body or never finds the fin is not a sample.

THE ROOT AND THE SPAN come from the mask the threshold itself defines: the root is the centroid of the mask's pixels on the
attachment side (the right, for a fish facing right), and the span is the 2nd to 98th percentile of the angles from that root,
taken on angles relative to their circular mean so the -180/180 seam cannot inflate the span.

USAGE
  python3 tools/scallop.py --image F.png --box 380 515 155 310 --label reference
  python3 tools/scallop.py --image F.png --box 120 290 175 425 --label ours --root 250.7 287.8
"""

import argparse

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

NANG = 720          # angles across the span
RSTEP = 0.5         # px per step along a ray
SMOOTH_DEG = 60.0   # envelope smoothing for the detrend, in degrees, stated in the output
PROM = 0.5          # px a local maximum must clear to count as a lobe
FRACS = (0.25, 0.50, 0.75)
HALF = np.radians(60.0)   # the matched angular window, symmetric about the fan's mean direction


def luma(p):
    a = np.asarray(Image.open(p).convert('RGB'), dtype=np.float32) / 255.0
    return a, 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]


def sample(L, x, y):
    H, W = L.shape
    x = np.clip(x, 0, W - 1.001)
    y = np.clip(y, 0, H - 1.001)
    x0 = np.floor(x).astype(int)
    y0 = np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    return (L[y0, x0] * (1 - fx) * (1 - fy) + L[y0, x0 + 1] * fx * (1 - fy)
            + L[y0 + 1, x0] * (1 - fx) * fy + L[y0 + 1, x0 + 1] * fx * fy)


def mask_and_root(L, box, thr, root=None):
    x0, x1, y0, y1 = box
    sub = L[y0:y1, x0:x1]
    m = sub > thr
    m = ndi.binary_opening(m, np.ones((3, 3)))
    lab, n = ndi.label(m)
    if n == 0:
        return None, None, None
    sizes = ndi.sum(m, lab, range(1, n + 1))
    m = lab == (int(np.argmax(sizes)) + 1)
    ys, xs = np.nonzero(m)
    xs = xs + x0
    ys = ys + y0
    if root is None:
        edge = xs >= xs.max() - 4
        root = np.array([xs[edge].mean(), ys[edge].mean()])
    else:
        root = np.array(root, dtype=float)
    ang = np.arctan2(ys - root[1], xs - root[0])
    mean = float(np.arctan2(np.sin(ang).mean(), np.cos(ang).mean()))
    rel = np.angle(np.exp(1j * (ang - mean)))
    lo, hi = float(np.percentile(rel, 2)), float(np.percentile(rel, 98))
    R = float(np.hypot(xs - root[0], ys - root[1]).max())
    return root, (mean + lo, mean + hi, R), m


def margin(L, root, R, thr, fall=4):
    """The free edge only: a margin counts where the ray goes from fin to water and STAYS in water for `fall` samples.

    THE FIRST VERSION OF THIS FUNCTION WAS WRONG AND THE OVERLAY SHOWED IT: taking the largest radius above the threshold
    traced the search box's own boundary wherever the fin ran past the box, and it ran along the body on the attachment side
    instead of stopping at the free edge. Requiring a real transition into water, and requiring the water to persist, makes the
    body side return nothing and leaves only the free edge - which is the thing whose scalloping is being measured.
    """
    angs = np.linspace(-np.pi, np.pi, NANG, endpoint=False)
    rs = np.arange(3.0, R + 1.0, RSTEP)
    out = np.full(NANG, np.nan)
    for i, a in enumerate(angs):
        x = root[0] + rs * np.cos(a)
        y = root[1] + rs * np.sin(a)
        v = ndi.median_filter(sample(L, x, y), size=3)
        on = v > thr
        if not on.any():
            continue
        last = None
        for j in np.nonzero(on)[0]:
            if j + fall < len(on) and not on[j + 1:j + 1 + fall].any():
                last = j
        if last is not None and last > 2:
            out[i] = rs[last]
    return angs, out


def margin_gradient(L, root, R, thr, fall=4, gmin=-0.008, half=None, mean=None):
    """THE MARGIN AS A GRADIENT RIDGE, not a level set (Main, Dec 14 13:4x).

    A translucent fin's free edge is where its luma APPROACHES the water's, so an iso-luma contour near the tip follows the
    shading rather than the edge: the region either stops short of the true extent or leaks into the water depending on which
    side of the fade the threshold falls. All three earlier failures were that one failure, a level set standing in for a
    boundary. The edge that exists is a steep fall in luma across a short distance, so the margin here is the radius of the
    steepest falling gradient along the ray, and the threshold survives only as a gate - the fall has to end below it - rather
    than as the boundary itself.
    """
    if half is None:
        angs = np.linspace(-np.pi, np.pi, NANG, endpoint=False)
    else:
        # THE SAME ANGULAR WINDOW ON BOTH IMAGES. Two fans' free edges only compare over a matched arc, so the window is
        # symmetric about the fan's own mean direction and its half-width is stated with the number.
        angs = np.linspace(mean - half, mean + half, NANG)
    rs = np.arange(3.0, R + 1.0, RSTEP)
    out = np.full(NANG, np.nan)
    grad = np.full(NANG, np.nan)
    for i, a in enumerate(angs):
        x = root[0] + rs * np.cos(a)
        y = root[1] + rs * np.sin(a)
        v = ndi.median_filter(sample(L, x, y), size=3)
        v = ndi.uniform_filter1d(v, size=5, mode='nearest')
        g = np.gradient(v, RSTEP)
        j = int(np.argmin(g))
        if g[j] > gmin or j < 4 or j + fall >= len(v):
            continue
        if thr is not None and not (v[j + 1:j + 1 + fall] < thr).all():
            continue
        out[i] = rs[j]
        grad[i] = g[j]
    return angs, out, grad


def longest_run(r):
    ok = ~np.isnan(r)
    if not ok.any():
        return None
    n = len(r)
    rr = np.concatenate([ok, ok])
    best = (0, 0)
    cur = 0
    for i in range(2 * n):
        if rr[i]:
            cur += 1
            if cur > best[1] - best[0]:
                best = (i - cur + 1, i + 1)
        else:
            cur = 0
    a, b = best
    if b - a > n:
        a, b = a, a + n
    return a % n, b - a


def series_spectrum(angs, gmag, R, rng, smooth_deg=30.0, nb=40):
    """THE STEEPNESS-VERSUS-ANGLE SERIES AND ITS SPECTRUM (Main, Dec 14 14:1x).

    A pleated fin's margin varies in sharpness along its arc: where a pleat faces the viewer the edge is thin and sharp, where it
    is edge-on the edge is thicker and softer. If that is what the reference's steepness distribution is, the steepness-versus-angle
    series carries the fold structure directly - measured on the margin, threshold-free, with no period search in the radius at all.

    The series is the per-ray steepness, normalised the same way as the mean (by the fin's radial extent and the image's luma
    range), with a smooth envelope removed at a STATED angular scale, and the same power spectrum applied to it that was applied to
    the radial profiles. The bins are periods in DEGREES: bin k is (arc span / k) degrees.
    """
    ok = ~np.isnan(gmag)
    if ok.sum() < 60:
        return None
    s = np.abs(gmag[ok]) * R / rng
    a = angs[ok]
    deg_per = abs(np.degrees(a[1] - a[0]))
    win = max(5, int(round(smooth_deg / deg_per)))
    if win % 2 == 0:
        win += 1
    env = ndi.uniform_filter1d(s, size=win, mode='nearest')
    res = s - env
    core = res[win:-win]
    if core.size < 40:
        return None
    mag = np.abs(np.fft.rfft(core))
    if mag[1] <= 0:
        return None
    span_deg = np.degrees(abs(a[-1] - a[0]))
    bins = mag[1:nb + 1] / mag[1]
    top = int(np.argmax(bins[1:20])) + 2      # ignore bin 1, the envelope's own residue
    return dict(n=int(ok.sum()), spread=round(float(np.percentile(res, 95) - np.percentile(res, 5)), 2),
                cv=round(float(res.std() / max(1e-9, s.mean())), 4),
                bins=[round(float(v), 3) for v in bins[:12]],
                top_bin=top, top_period_deg=round(span_deg / top, 2),
                contrast=round(float(bins[top - 1] / max(1e-9, float(np.median(bins[1:20])))), 2),
                span_deg=round(span_deg, 1), mean=round(float(s.mean()), 2))


def count_lobes(rr, prom=PROM):
    mx = ndi.maximum_filter1d(rr, size=5)
    peaks = (rr == mx)
    n = 0
    for i in np.nonzero(peaks)[0]:
        if rr[i] <= 0:
            continue
        lo = max(0, i - 12)
        hi = min(len(rr), i + 13)
        if rr[i] - np.min(rr[lo:hi]) >= prom:
            n += 1
    return n


def scallop(angs, r, smooth_deg=None):
    """The envelope is a moving average over a STATED angular scale, and the scale is part of the number.

    Two earlier envelopes failed and both failures are worth keeping. A 25 degree average left the fan's own lobes in the
    residual, 24 to 38 px of "depth" on a fin whose radial extent is 133 px. A fourth-order polynomial in angle was worse,
    because a fan's margin is not polynomial: it swings from 55 to 155 px across the free edge and the fit could not follow it.
    What is left is a scale choice that has to be stated rather than hidden, so the scale is a parameter and the output says
    which one produced the number.
    """
    ok = ~np.isnan(r)
    if ok.sum() < 40:
        return None
    idx = np.nonzero(ok)[0]
    filled = np.interp(np.arange(len(r)), idx, r[ok])
    deg_per = abs(np.degrees(angs[1] - angs[0]))
    win = max(5, int(round((smooth_deg or SMOOTH_DEG) / deg_per)))
    if win % 2 == 0:
        win += 1
    env = ndi.uniform_filter1d(filled, size=win, mode='nearest')
    rr = filled - env
    depth = float(np.percentile(rr, 95) - np.percentile(rr, 5))
    # lobes: local maxima clearing the prominence, on a 3-sample maximum filter so a flat top counts once
    mx = ndi.maximum_filter1d(rr, size=5)
    peaks = (rr == mx)
    idx = np.nonzero(peaks)[0]
    lobes = 0
    for i in idx:
        if rr[i] <= 0:
            continue
        lo = max(0, i - 12)
        hi = min(len(rr), i + 13)
        if rr[i] - np.min(rr[lo:hi]) >= PROM:
            lobes += 1
    return dict(depth=round(depth, 2), lobes=int(lobes), rms=round(float(rr.std()), 2),
                r_med=round(float(np.median(filled)), 1), n=int(ok.sum()))


def run(path, box, label, root=None, dump=None, bgbox=None, smooth=None, fixgeom=False, nogate=False,
        half=None, meanoff=0.0):
    A, L = luma(path)
    x0, x1, y0, y1 = box
    sub = L[y0:y1, x0:x1]
    if bgbox:
        b0, b1, c0, c1 = bgbox
        bg = float(np.median(L[c0:c1, b0:b1]))
    else:
        bg = float(np.percentile(sub, 5))
    peak = float(np.percentile(sub, 99))
    print('%s   %s   box %s' % (label, path, box))
    print('  background p5 %.3f   fin peak p99 %.3f' % (bg, peak))
    print('  envelope %.0f deg, lobe prominence %.1f px, depth is p95-p5 of the detrended margin' % (smooth or SMOOTH_DEG, PROM))
    print('  %-6s %-8s %-6s %-7s %-6s %-6s %-7s %s' % ('f', 'threshold', 'root', 'span deg', 'angles', 'depth', 'lobes', 'margin r'))
    rows = {}
    counts = {}
    for f in FRACS:
        thr = bg + f * (peak - bg)
        rt, span, m = mask_and_root(L, box, thr, root)
        if rt is None:
            print('  %.2f    no mask above threshold' % f)
            continue
        angs, r = margin(L, rt, span[2], thr)
        run = longest_run(r)
        if run is None:
            print('  %.2f    %.3f    %s   no free edge found' % (f, thr, np.round(rt, 1)))
            continue
        a0, ln = run
        idx = (np.arange(a0, a0 + ln)) % NANG
        angs, r = angs[idx], r[idx]
        span = (angs[0], angs[-1], span[2])
        s = scallop(angs, r, smooth)
        if s is None:
            print('  %.2f    %.3f    %s   %s   no margin found' % (f, thr, np.round(rt, 1), np.round(np.degrees(span[:2]), 1)))
            continue
        print('  %-6.2f %-8.3f %-6s %-7s %-6d %-6.2f %-7d %.1f' % (
            f, thr, str(np.round(rt, 1)), str(np.round(np.degrees(span[:2]), 1)), s['n'], s['depth'], s['lobes'], s['r_med']))
        rows[f] = (thr, rt, span, angs, r, s)
        counts[f] = s['lobes']
        if dump and f == 0.50:
            im = Image.open(path).convert('RGB')
            d = ImageDraw.Draw(im)
            for a, rr in zip(angs, r):
                if np.isnan(rr):
                    continue
                d.point((int(rt[0] + rr * np.cos(a)), int(rt[1] + rr * np.sin(a))), fill=(0, 255, 255))
            d.ellipse([rt[0] - 3, rt[1] - 3, rt[0] + 3, rt[1] + 3], outline=(0, 255, 0), width=1)
            im.save(dump)
            print('  margin overlay written to %s' % dump)
    # THE GRADIENT DETECTOR: the count that does not depend on the threshold at all, reported beside the level counts so the
    # two can be compared. The level counts are the stability check; this is the primary number.
    print()
    print('  GRADIENT RIDGE, window +/-%.0f deg about the fan mean direction:' % np.degrees(HALF))
    # THE FIRST CROSS-IMAGE FIGURE (Main, Dec 14 13:5x): the edge gradient normalised twice, by the fin's own radial extent
    # so pixel scale drops out, and by the image's own luma range so contrast drops out. What is left is how sharp the margin
    # is relative to its own size and its own contrast, which is the only form in which a 412-wide frame and a 960-wide frame
    # can be compared at all.
    rng = peak - bg
    print('  steepness is a PER-RAY MEAN of a local property, so it does not scale with the arc; its interval is the bootstrap')
    print('  95 per cent interval over the rays, which widens as the sample narrows. lobes are extensive and do scale with the arc.')
    print('  %-6s %-6s %-6s %-8s %-9s %s' % ('f', 'lobes', 'depth', 'arc deg', 'angles', 'steepness [95% interval]'))
    gcounts = {}
    # THE TWO CHANNELS THE THRESHOLD CAN ACT THROUGH, separated on Main's reading of Dec 14 13:5x: it can change WHICH RAYS ARE
    # ADMITTED (the gate "the fall must end below the threshold"), and it can change THE ROOT AND R, which are taken from a mask
    # built at that threshold, so the normalisation itself moves. --fixgeom freezes the root, R and mean direction at their f 0.50
    # values, which leaves the gate as the only channel; --nogate then removes that too, and the three thresholds must return
    # identical numbers or something else depends on the threshold that nobody has accounted for.
    geom0 = mask_and_root(L, box, bg + 0.5 * (peak - bg), root)
    for f in FRACS:
        thr = bg + f * (peak - bg)
        if fixgeom:
            rt, span, m = geom0
        else:
            rt, span, m = mask_and_root(L, box, thr, root)
        if rt is None:
            continue
        mean = 0.5 * (span[0] + span[1]) + np.radians(meanoff)
        angs, r, gmag = margin_gradient(L, rt, span[2], (None if nogate else thr), half=(half if half else HALF), mean=mean)
        sc = scallop(angs, r, smooth)
        if sc is None:
            print('  %-6.2f no ridge found over the window' % f)
            continue
        gcounts[f] = sc['lobes']
        per_ray = np.abs(gmag[~np.isnan(gmag)]) * span[2] / rng
        n = len(per_ray)
        if n >= 5:
            rng_ = np.random.default_rng(12345)
            idx = rng_.integers(0, n, size=(2000, n))
            bm = per_ray[idx].mean(1)
            lo_, hi_ = np.percentile(bm, 2.5), np.percentile(bm, 97.5)
        else:
            lo_ = hi_ = float('nan')
        print('  %-6.2f %-6d %-6.2f %-8.0f %-9d %.1f [%.1f-%.1f]' % (
            f, sc['lobes'], sc['depth'], np.degrees(abs(angs[-1] - angs[0])), sc['n'], float(per_ray.mean()), lo_, hi_))
    # THE STEEPNESS SERIES, threshold-free, geometry frozen: Main's test of whether the folds are in the margin's sharpness.
    rt0, span0, _ = geom0
    mean0 = 0.5 * (span0[0] + span0[1]) + np.radians(meanoff)
    angs0, r0, g0 = margin_gradient(L, rt0, span0[2], None, half=(half if half else HALF), mean=mean0)
    ss = series_spectrum(angs0, g0, span0[2], rng, smooth_deg=(smooth or 30.0))
    if ss:
        print()
        print('  STEEPNESS SERIES along the arc, geometry frozen and gate off:')
        print('    mean %.2f   spread p95-p5 %.2f   coefficient of variation %.3f   %d rays over %.0f deg'
              % (ss['mean'], ss['spread'], ss['cv'], ss['n'], ss['span_deg']))
        print('    spectrum bins 1-12: %s' % ' '.join('%.2f' % v for v in ss['bins']))
        print('    top bin %d = period %.2f deg, contrast %.2f against the median bin'
              % (ss['top_bin'], ss['top_period_deg'], ss['contrast']))
    if gcounts:
        vals = sorted(set(gcounts.values()))
        print('  STABILITY: gradient counts %s at f 0.25/0.50/0.75 -> %s' % (
            '/'.join(str(gcounts[f]) for f in sorted(gcounts)),
            'STABLE' if len(vals) <= 1 or (max(vals) - min(vals)) <= 0.25 * max(vals) else 'MOVES WITH THE THRESHOLD'))
    if counts:
        vals = sorted(set(counts.values()))
        print('  (retired) level counts %s -> %s' % (
            '/'.join(str(counts[f]) for f in sorted(counts)),
            'stable' if len(vals) <= 1 else 'moves'))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--image', required=True)
    ap.add_argument('--box', nargs=4, type=int, required=True, metavar=('X0', 'X1', 'Y0', 'Y1'))
    ap.add_argument('--label', default='image')
    ap.add_argument('--root', nargs=2, type=float, default=None)
    ap.add_argument('--dump', default=None)
    ap.add_argument('--smooth', type=float, default=None, help='envelope scale in degrees')
    ap.add_argument('--fixgeom', action='store_true', help='freeze root, R and mean direction at their f 0.50 values')
    ap.add_argument('--nogate', action='store_true', help='drop the threshold gate entirely, so the margin is threshold-free')
    ap.add_argument('--bgbox', nargs=4, type=int, default=None, metavar=('X0', 'X1', 'Y0', 'Y1'),
                    help='a patch of open water, used for the background instead of the box percentile')
    ap.add_argument('--half', type=float, default=None, help='half-width of the angular window, in DEGREES (default: HALF)')
    ap.add_argument('--meanoff', type=float, default=0.0,
                    help='shift the window centre this many DEGREES from the fan mean direction, for the two-window radiality test')
    a = ap.parse_args()
    run(a.image, a.box, a.label, a.root, a.dump, a.bgbox, a.smooth, a.fixgeom, a.nogate,
        np.radians(a.half) if a.half else None, a.meanoff)


if __name__ == '__main__':
    main()
