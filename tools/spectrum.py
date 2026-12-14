"""THE SPECTRUM OF THE PALE CAUDAL'S RADIAL PROFILE, WITH THE PALE BODY AS A CONTROL.

WHY THIS FILE EXISTS. The spectrum that retired the ramp hypothesis and set the shape criterion was computed in a throwaway
script that was never saved, so the numbers in the record for Dec 14 13:1x could not be reproduced from the repository. An
instrument that exists only in a transcript is not an instrument. This is that measurement written down, with the faults found
while rewriting it fixed and stated.

WHAT NAMES THE REGION. The renderer, not a hand-placed polygon and not a brightness rule: FT_FIDDBG paints each fin by its own
id, vFid 1 is the caudal on both fish, so the red class of the fid dump is the caudal fan and the upper of its two components is
the pale fish's. The body comes from the same dump's white class, upper component.

WHAT SETS THE ROOT AND THE EXTENT. The fan is a fan from a known root, so the radial direction at a point is the vector from the
root through that point (Main, Dec 14 13:1x: drop the PCA proxy). The root is the centroid of the fan pixels that touch the body
- the attachment - found by dilating the body mask and intersecting. R is the distance from the root to the farthest fan pixel,
and the profile runs 0.22R outward for 65 samples.

FAULT ONE, FIXED: THE ANGULAR SPAN WAS COMPUTED ON WRAPPED ANGLES. atan2 returns -180..180 and a caudal fan behind a fish spans
that seam, so percentiles on the raw angles returned -177.8 to +177.9 degrees - the whole circle - and the rays went in every
direction, including back through the body. The span is now computed on angles relative to the fan's circular mean direction.

FAULT TWO, FIXED: NO PROFILE WAS CHECKED FOR BEING ON THE FIN. With the wrapped span the mean coverage of the sampled points
inside the fan's own mask was 0.33, so two thirds of every "profile" was water or body. Every ray is now tested and a ray whose
samples fall below the coverage floor is dropped, with the count reported.

FAULT THREE, FIXED ON MAIN'S INSTRUCTION (Dec 14 13:2x): FIFTEEN RAYS IS NOT A SAMPLE. With 26 rays requested only 15 cleared the
floor, and one or two edge-dominated profiles move the mean by a factor of four, so a single median per bin was being treated as a
criterion. The ray count is now 400, every ray is kept with its coverage, and each bin is reported as a median with a bootstrap
95 per cent interval over the rays that clear the floor. A criterion quoted without its sample size and its interval in the same
sentence gets quoted later without them. The floor's own effect is shown by reporting the median at three floors, because a floor
that keeps only the rays with the most fin in them is a biased subset rather than a random one.

WHY 65 SAMPLES AT 1.0 PX, AND WHY 1.5 PX WAS TRIED AND REJECTED. The recorded bins are stated in pixels - "bins 3 to 5, period
13 to 21 px" - and that is a 65 px window: bin 3 is 21.7 px and bin 5 is 13.0 px, which is the record's own arithmetic. A
65-sample window at 1.5 px is 97 px long and reaches 0.95R from the root, past the fan's edge: the coverage floor dropped every
ray and the run refused to report, which is the fault it exists to catch.

THE RAMP IS REMOVED BEFORE THE TRANSFORM. The residual is the profile minus its own 10-sample (15 px) moving average, the filter
the record names, so a smooth base-to-tip gradient contributes curvature and not a peak.

USAGE
  python3 tools/spectrum.py --pair FRAME.png FID.png --label name [--pair ...] [--json]
  python3 tools/spectrum.py --pair FRAME.png FID.png --dump out.png     # overlay the root and the kept rays
  python3 tools/spectrum.py --pair FRAME.png FID.png --body OTHERFID.png
"""

import argparse
import json

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

NSAMP = 65          # samples along each profile
STEP = 1.0          # px between samples, so the window is 65 px: bin 3 is 21.7 px and bin 5 is 13.0 px
MAVG = 10           # moving-average window in samples, 15 px
NBIN = 5            # bins reported, all normalised by bin 1
R0F = 0.22          # profile start as a fraction of the fan's radial extent
NRAY = 400          # rays requested across the fan
COV_MIN = 0.90      # the coverage floor a ray must clear to be counted
FLOORS = (0.90, 0.95, 0.99)
RAYS_MIN = 30       # fewer than this and there is no result to report
BOOT = 2000         # bootstrap resamples for the median's interval


def load(p):
    a = np.asarray(Image.open(p).convert('RGB'), dtype=np.float32) / 255.0
    L = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
    return a, L


def biggest(mask, upper, ysplit, minpx):
    lab, n = ndi.label(mask)
    best = None
    for i in range(1, n + 1):
        m = lab == i
        a = int(m.sum())
        if a < minpx:
            continue
        ys, _ = np.nonzero(m)
        if upper and ys.mean() > ysplit:
            continue
        if (not upper) and ys.mean() < ysplit:
            continue
        if best is None or a > best[0]:
            best = (a, m)
    return None if best is None else best[1]


def caudal_mask(fidpath):
    f = np.asarray(Image.open(fidpath).convert('RGB')).astype(int)
    R, G, B = f[:, :, 0], f[:, :, 1], f[:, :, 2]
    return biggest((R > 120) & (G < 90) & (B < 90), True, f.shape[0] * 0.45, 1500)


def body_mask(fidpath):
    f = np.asarray(Image.open(fidpath).convert('RGB')).astype(int)
    R, G, B = f[:, :, 0], f[:, :, 1], f[:, :, 2]
    return biggest((R > 120) & (G > 120) & (B > 120), True, f.shape[0] * 0.45, 3000)


def bilinear(L, x, y):
    H, W = L.shape
    x = np.clip(x, 0, W - 1.001)
    y = np.clip(y, 0, H - 1.001)
    x0 = np.floor(x).astype(int)
    y0 = np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    return (L[y0, x0] * (1 - fx) * (1 - fy) + L[y0, x0 + 1] * fx * (1 - fy)
            + L[y0 + 1, x0] * (1 - fx) * fy + L[y0 + 1, x0 + 1] * fx * fy)


def spectrum(p):
    k = np.ones(MAVG) / MAVG
    r = p - np.convolve(p, k, mode='same')
    core = r[MAVG:-MAVG]          # a padded edge is a step and a step is broadband, so the ends are dropped
    if core.size < 20:
        return None
    mag = np.abs(np.fft.rfft(core))
    if mag[1] <= 0:
        return None
    return mag[1:NBIN + 1] / mag[1]


def geometry(fm, bm):
    bd = ndi.binary_dilation(bm, ndi.generate_binary_structure(2, 1), iterations=6)
    att = fm & bd
    if att.sum() < 20:
        return None
    ys, xs = np.nonzero(att)
    root = np.array([xs.mean(), ys.mean()])
    fy, fx = np.nonzero(fm)
    R = float(np.hypot(fx - root[0], fy - root[1]).max())
    ang = np.arctan2(fy - root[1], fx - root[0])
    mean = float(np.arctan2(np.sin(ang).mean(), np.cos(ang).mean()))
    rel = np.angle(np.exp(1j * (ang - mean)))
    lo, hi = float(np.percentile(rel, 2)), float(np.percentile(rel, 98))
    return dict(root=root, R=R, mean=mean, lo=lo, hi=hi, att=int(att.sum()))


def fin_rays(L, fm, g, nray=NRAY):
    """Every ray, with its coverage. The floor is applied at report time so its effect can be shown."""
    radii = R0F * g['R'] + np.arange(NSAMP) * STEP
    covs, bins, paths = [], [], []
    for a in np.linspace(g['mean'] + g['lo'], g['mean'] + g['hi'], nray):
        x = g['root'][0] + radii * np.cos(a)
        y = g['root'][1] + radii * np.sin(a)
        cov = float(fm[np.clip(y.astype(int), 0, fm.shape[0] - 1), np.clip(x.astype(int), 0, fm.shape[1] - 1)].mean())
        s = spectrum(bilinear(L, x, y))
        if s is None:
            continue
        covs.append(cov)
        bins.append(s)
        paths.append((x, y))
    return np.array(covs), np.array(bins), paths


def med_ci(v, boot=BOOT, rng=None):
    """Median of v per column with a bootstrap 95 per cent interval on the median."""
    v = np.asarray(v, dtype=float)
    if v.ndim == 1:
        v = v[:, None]
    n = v.shape[0]
    med = np.median(v, 0)
    if n < 5:
        return med, np.full_like(med, np.nan), np.full_like(med, np.nan)
    rng = rng or np.random.default_rng(12345)
    idx = rng.integers(0, n, size=(boot, n))
    bm = np.median(v[idx], axis=1)
    return med, np.percentile(bm, 2.5, axis=0), np.percentile(bm, 97.5, axis=0)


def body_rays(L, bm, nray=NRAY):
    by, bx = np.nonzero(bm)
    x0, x1, y0, y1 = bx.min(), bx.max(), by.min(), by.max()
    w = x1 - x0
    rows = np.linspace(y0 + 0.25 * (y1 - y0), y1 - 0.25 * (y1 - y0), nray)
    bins = []
    for y in rows:
        best = None
        for xf in (0.30, 0.22, 0.14, 0.06):
            xs = x0 + xf * w + np.arange(NSAMP) * STEP
            if xs.max() > x1:
                continue
            if bm[int(y), xs.astype(int)].all():
                best = xs
                break
        if best is None:
            continue
        s = spectrum(bilinear(L, best, np.full_like(best, y)))
        if s is not None:
            bins.append(s)
    return np.array(bins), (x0, x1, y0, y1)


def run(frame, fidpath, label, dump=None, bodyfrom=None):
    _, L = load(frame)
    fm = caudal_mask(fidpath)
    # THE BODY MAY COME FROM ANOTHER DUMP. A flag that changes only the fins leaves the body untouched, and a dump rendered
    # without the water removed has no usable body class (the whole frame comes back one white component), so the body mask is
    # allowed to come from the baseline dump. Stated rather than silent: the body control then cannot move with the flag.
    bm = body_mask(bodyfrom or fidpath)
    res = {'label': label, 'frame': frame, 'fid': fidpath}
    if fm is None or bm is None:
        res['error'] = 'fid dump has no pale caudal or no pale body'
        return res
    g = geometry(fm, bm)
    if g is None:
        res['error'] = 'the fan does not touch the body, so there is no root'
        return res
    covs, bins, paths = fin_rays(L, fm, g)
    res['fin'] = dict(root=[round(float(g['root'][0]), 1), round(float(g['root'][1]), 1)], R=round(g['R'], 1),
                      span_deg=[round(float(np.degrees(g['lo'])), 1), round(float(np.degrees(g['hi'])), 1)],
                      mask_px=int(fm.sum()), rays=int(len(covs)),
                      cov_median=round(float(np.median(covs)), 3) if len(covs) else None)
    for fl in FLOORS:
        sel = covs >= fl
        key = 'floor_%d' % round(fl * 100)
        if int(sel.sum()) < RAYS_MIN:
            res['fin'][key] = dict(n=int(sel.sum()), error='below the ray floor')
            continue
        med, lo, hi = med_ci(bins[sel])
        res['fin'][key] = dict(n=int(sel.sum()),
                               median=[round(float(v), 3) for v in med],
                               ci_lo=[round(float(v), 3) for v in lo],
                               ci_hi=[round(float(v), 3) for v in hi],
                               peak_bin=int(np.argmax(med)) + 1)
    bb, box = body_rays(L, bm)
    res['body'] = dict(box=[int(v) for v in box], n=int(len(bb)))
    if len(bb) >= 5:
        med, lo, hi = med_ci(bb)
        res['body'].update(dict(median=[round(float(v), 3) for v in med],
                                ci_lo=[round(float(v), 3) for v in lo],
                                ci_hi=[round(float(v), 3) for v in hi],
                                peak_bin=int(np.argmax(med)) + 1))
    if dump:
        im = Image.open(frame).convert('RGB')
        d = ImageDraw.Draw(im)
        for k in paths:
            d.line([(float(k[0][0]), float(k[1][0])), (float(k[0][-1]), float(k[1][-1]))], fill=(0, 255, 255), width=1)
        d.ellipse([g['root'][0] - 4, g['root'][1] - 4, g['root'][0] + 4, g['root'][1] + 4], outline=(0, 255, 0), width=2)
        im.save(dump)
        res['dump'] = dump
    return res


def fmt_block(b):
    if b is None or 'error' in b:
        return 'n/a'
    return ' '.join('%5.2f' % v for v in b['median'])


def fmt_ci(b):
    if b is None or 'error' in b:
        return 'n/a'
    return ' '.join('%4.2f-%4.2f' % (lo, hi) for lo, hi in zip(b['ci_lo'], b['ci_hi']))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pair', nargs=2, action='append', required=True, metavar=('FRAME', 'FID'))
    ap.add_argument('--label', action='append', default=None)
    ap.add_argument('--dump', default=None)
    ap.add_argument('--body', default=None, help='fid dump to take the body mask from, when this one has no usable body')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    labels = a.label or [str(i) for i in range(len(a.pair))]
    out = []
    for i, (f, d) in enumerate(a.pair):
        out.append(run(f, d, labels[i] if i < len(labels) else str(i), a.dump if len(a.pair) == 1 else None, a.body))
    if a.json:
        print(json.dumps(out, indent=1))
        return
    print('%d rays requested per capture; median of the normalised power spectrum per bin, with the bootstrap 95%% interval' % NRAY)
    print('over the rays that clear the coverage floor. bins 1-5 are periods 65.0 32.5 21.7 16.3 13.0 px.')
    for fl in FLOORS:
        key = 'floor_%d' % round(fl * 100)
        print()
        print('COVERAGE FLOOR %.2f' % fl)
        print('%-18s %-5s %-30s %-5s | %-30s' % ('capture', 'rays', 'fin bins 1-5 (median)', 'peak', 'body bins 1-5 (median)'))
        for r in out:
            if 'error' in r:
                print('%-18s %s' % (r['label'], r['error']))
                continue
            f = r['fin'].get(key, {})
            if 'error' in f:
                print('%-18s %s' % (r['label'], f['error']))
                continue
            b = r.get('body', {})
            print('%-18s %-5d %-30s %-5s | %-30s' % (r['label'], f['n'], fmt_block(f), f['peak_bin'],
                                                     ' '.join('%5.2f' % v for v in b.get('median', [])) or 'n/a'))
        print('%-18s %-5s %-30s %-5s |' % ('  intervals', '', ' '.join('bin%d ' % (i + 1) for i in range(NBIN)), ''))
        for r in out:
            if 'error' in r:
                continue
            f = r['fin'].get(key, {})
            if 'error' in f:
                continue
            print('%-18s %-5s %-30s %-5s |' % (r['label'], '', fmt_ci(f), ''))
    print()
    for r in out:
        if 'error' in r:
            continue
        f = r['fin']
        print('%-18s root %s  R %.1f px  span %s deg  fan %d px  rays %d  median coverage %.3f' % (
            r['label'], f['root'], f['R'], f['span_deg'], f['mask_px'], f['rays'], f['cov_median']))


if __name__ == '__main__':
    main()
