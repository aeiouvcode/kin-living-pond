"""THE SPECTRUM OF THE PALE CAUDAL'S RADIAL PROFILE, WITH THE PALE BODY AS A CONTROL.

WHY THIS FILE EXISTS. The spectrum that retired the ramp hypothesis and set the shape criterion was computed in a throwaway
script that was never saved, so the numbers in the record for Dec 14 13:1x could not be reproduced from the repository. An
instrument that exists only in a transcript is not an instrument. This is that measurement written down, with the two
faults found while rewriting it fixed and stated.

WHAT NAMES THE REGION. The renderer, not a hand-placed polygon and not a brightness rule: FT_FIDDBG paints each fin by its
own id, vFid 1 is the caudal on both fish, so the red class of the fid dump is the caudal fan and the upper of its two
components is the pale fish's. The body comes from the same dump's white class, upper component.

WHAT SETS THE ROOT AND THE EXTENT. The fan is a fan from a known root, so the radial direction at a point is the vector
from the root through that point (Main, Dec 14 13:1x: drop the PCA proxy). The root is the centroid of the fan pixels
that touch the body - the attachment - found by dilating the body mask and intersecting. R is the distance from the root
to the farthest fan pixel, and the profile runs 0.22R to 0.83R, the span measured in the record.

FAULT ONE, FIXED: THE ANGULAR SPAN WAS COMPUTED ON WRAPPED ANGLES. atan2 returns -180..180, and a caudal fan behind a
fish spans that seam, so percentiles taken directly on the raw angles returned a span of -177.8 to +177.9 degrees - the
whole circle - and the rays were sent in every direction including back through the body. The span is now computed on
angles relative to the fan's circular mean direction.

FAULT TWO, FIXED: NO PROFILE WAS CHECKED FOR BEING ON THE FIN. With the wrapped span, the mean coverage of the sampled
points inside the fan's own mask was 0.33, so two thirds of every "profile" was water or body and the spectrum described
the frame rather than the fin. Every ray is now tested and a ray with less than 90 per cent of its samples inside the
fan's mask is dropped, with the count of kept rays reported. Fewer than 8 kept rays is a refusal, not a result.

WHY THE MEDIAN AND NOT THE MEAN. Over the 15 rays that pass, the mean of the normalised bins is 1.00 4.15 5.13 6.03 6.74
and the median is 1.00 0.71 1.81 1.57 1.49: one or two profiles whose residual is dominated by an edge move the mean by a
factor of four. The median is the reported statistic and the mean is printed beside it so the spread stays visible.

WHY 65 SAMPLES AT 1.0 PX, AND WHY 1.5 PX WAS TRIED AND REJECTED. The recorded bins are stated in pixels - "bins 3 to 5,
period 13 to 21 px" - and that is a 65 px window: bin 3 is 21.7 px and bin 5 is 13.0 px, which is the record's own
arithmetic. A 65-sample window at 1.5 px is 97 px long and reaches 0.95R from the root, past the fan's edge: the coverage
floor dropped every ray and the run refused to report, which is the fault it exists to catch.

THE RAMP IS REMOVED BEFORE THE TRANSFORM. The residual is the profile minus its own 10-sample (15 px) moving average, the
filter the record names, so a smooth base-to-tip gradient contributes curvature and not a peak.

USAGE
  python3 tools/spectrum.py --pair FRAME.png FID.png --label name [--pair ...] [--json]
  python3 tools/spectrum.py --pair FRAME.png FID.png --dump      # write an overlay of the root, the rays and the mask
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
R0F, R1F = 0.22, 0.83   # profile start and end as fractions of the fan's radial extent
NRAY = 26           # rays requested across the fan
COV_MIN = 0.90      # a ray must keep this share of its samples inside the fan's mask
RAYS_MIN = 8        # fewer than this and there is no result to report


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


def fin_profiles(L, fm, g):
    radii = R0F * g['R'] + np.arange(NSAMP) * STEP
    kept, bins, covs = [], [], []
    for a in np.linspace(g['mean'] + g['lo'], g['mean'] + g['hi'], NRAY):
        x = g['root'][0] + radii * np.cos(a)
        y = g['root'][1] + radii * np.sin(a)
        cov = float(fm[np.clip(y.astype(int), 0, fm.shape[0] - 1), np.clip(x.astype(int), 0, fm.shape[1] - 1)].mean())
        if cov < COV_MIN:
            continue
        s = spectrum(bilinear(L, x, y))
        if s is None:
            continue
        kept.append((x, y))
        covs.append(cov)
        bins.append(s)
    return np.array(bins), kept, covs


def body_profiles(L, bm):
    by, bx = np.nonzero(bm)
    x0, x1, y0, y1 = bx.min(), bx.max(), by.min(), by.max()
    w = x1 - x0
    win = (NSAMP - 1) * STEP
    rows = np.linspace(y0 + 0.25 * (y1 - y0), y1 - 0.25 * (y1 - y0), NRAY)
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
    # without the water removed has no usable body class (the whole frame comes back one white component), so the body mask
    # is allowed to come from the baseline dump. Stated rather than silent: the body control then cannot move with the flag.
    bm = body_mask(bodyfrom or fidpath)
    res = {'label': label, 'frame': frame, 'fid': fidpath}
    if fm is None or bm is None:
        res['error'] = 'fid dump has no pale caudal or no pale body'
        return res
    g = geometry(fm, bm)
    if g is None:
        res['error'] = 'the fan does not touch the body, so there is no root'
        return res
    bins, kept, covs = fin_profiles(L, fm, g)
    res['fin'] = dict(root=[round(float(g['root'][0]), 1), round(float(g['root'][1]), 1)], R=round(g['R'], 1),
                      span_deg=[round(float(np.degrees(g['lo'])), 1), round(float(np.degrees(g['hi'])), 1)],
                      mask_px=int(fm.sum()), rays_kept=int(len(kept)),
                      coverage=[round(c, 2) for c in covs])
    if len(bins) < RAYS_MIN:
        res['fin']['error'] = 'only %d rays stayed on the fin, below the floor of %d' % (len(bins), RAYS_MIN)
    else:
        res['fin']['median'] = [round(float(v), 3) for v in np.median(bins, 0)]
        res['fin']['mean'] = [round(float(v), 3) for v in bins.mean(0)]
        res['fin']['peak_bin'] = int(np.argmax(np.median(bins, 0))) + 1
        res['fin']['peak_bin_mean'] = int(np.argmax(bins.mean(0))) + 1
    bb, box = body_profiles(L, bm)
    res['body'] = dict(box=[int(v) for v in box], n=int(len(bb)))
    if len(bb):
        res['body']['median'] = [round(float(v), 3) for v in np.median(bb, 0)]
        res['body']['peak_bin'] = int(np.argmax(np.median(bb, 0))) + 1
    if dump:
        im = Image.open(frame).convert('RGB')
        d = ImageDraw.Draw(im)
        for k in kept:
            d.line([(float(k[0][0]), float(k[1][0])), (float(k[0][-1]), float(k[1][-1]))], fill=(0,255,255), width=1)
        d.ellipse([g['root'][0]-4, g['root'][1]-4, g['root'][0]+4, g['root'][1]+4], outline=(0,255,0), width=2)
        im.save(dump)
        res['dump'] = dump
    return res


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
    print('median over the rays that stay on the fin; power spectrum of the 15 px detrended profile, 65 samples at 1.5 px,')
    print('normalised by its own bin 1. peak is the bin with the largest median.')
    print('%-20s %-5s %-30s %-5s | %-30s %-5s' % ('capture', 'rays', 'fin bins 1-5 (median)', 'peak', 'body bins 1-5', 'peak'))
    for r in out:
        if 'error' in r:
            print('%-20s %s' % (r['label'], r['error']))
            continue
        f = r['fin']
        if 'error' in f:
            print('%-20s %s' % (r['label'], f['error']))
            continue
        b = r.get('body', {})
        print('%-20s %-5d %-30s %-5s | %-30s %-5s' % (
            r['label'], f['rays_kept'],
            ' '.join('%5.2f' % v for v in f['median']), f['peak_bin'],
            ' '.join('%5.2f' % v for v in b.get('median', [])) or 'n/a', b.get('peak_bin', '-')))
    print()
    for r in out:
        if 'error' in r or 'error' in r.get('fin', {}):
            continue
        f = r['fin']
        print('%-20s root %s  R %.1f px  span %s deg  fan %d px  mean-peak bin %d  body n %d' % (
            r['label'], f['root'], f['R'], f['span_deg'], f['mask_px'], f['peak_bin_mean'], r['body']['n']))


if __name__ == '__main__':
    main()
