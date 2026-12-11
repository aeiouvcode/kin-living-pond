import os, sys, glob
sys.path.insert(0, os.path.expanduser('~/ryukin'))
import masklib as M
import numpy as np
from PIL import Image
from scipy import ndimage

H, W = 760, 390
MIN_AREA = 300
WARPS = M.WARPS


def frame_report(cfg, w):
    f = sorted(glob.glob('/tmp/mask_%s/w%d/*.png' % (cfg, w)))
    r = sorted(glob.glob('/tmp/mask_ref/w%d/*.png' % w))
    if not f or not r:
        return None
    img = np.asarray(Image.open(f[-1]).convert('RGB'), np.int16)
    ref = np.asarray(Image.open(r[-1]).convert('RGB'), np.int16)
    mask = np.abs(img - ref).max(axis=2) > M.THRESH
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    keep = [i + 1 for i, s in enumerate(sizes) if s > MIN_AREA]
    comps = []
    for k in keep:
        ys, xs = np.where(lab == k)
        lum = float(img[ys, xs].mean())
        comps.append(dict(k=k, lum=lum, area=int(sizes[k - 1]),
                          edge=bool(xs.min() == 0 or xs.max() == W - 1 or ys.min() == 0 or ys.max() == H - 1),
                          x0=int(xs.min()), x1=int(xs.max())))
    # subject = the dark animal (the moor), by mean luminance of the pixels it covers
    comps.sort(key=lambda c: c['lum'])
    subj = comps[0] if comps else None
    back = [c for c in comps[1:]]
    gap = -1.0
    if subj is not None and back:
        m1 = lab == subj['k']
        d = ndimage.distance_transform_edt(~m1)
        gap = min(float(d[lab == b['k']].min()) for b in back)
    elif subj is not None and len(keep) == 1:
        gap = 0.0
    return dict(comps=len(keep), subj=subj, back=back, gap=round(gap, 1))


for cfg in ('M7',):
    rows = []
    for w in WARPS:
        rr = frame_report(cfg, w)
        if rr:
            rows.append(rr)
    n = len(rows)
    subj_edge = sum(1 for r in rows if r['subj'] and r['subj']['edge'])
    back_edge = sum(1 for r in rows if any(b['edge'] for b in r['back']))
    contact = sum(1 for r in rows if r['gap'] is not None and 0 <= r['gap'] <= 0)
    gaps = sorted(r['gap'] for r in rows if r['gap'] is not None and r['gap'] >= 0)
    lum_subj = sorted(round(r['subj']['lum'], 1) for r in rows if r['subj'])
    print('%s  frames %d' % (cfg, n))
    print('  subject (darkest component = moor): edge-clipped %d/%d, mean luminance %s' % (subj_edge, n, lum_subj))
    print('  background animal (pearl): edge-clipped %d/%d (reported, not a failure)' % (back_edge, n))
    print('  subject-in-contact-with-background: %d/%d, min gap %s px' % (contact, n, gaps[0] if gaps else 'n/a'))
