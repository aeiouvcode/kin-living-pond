import os, sys, glob
sys.path.insert(0, os.path.expanduser('~/ryukin'))
import masklib as M
import numpy as np
from PIL import Image
from scipy import ndimage

H, W = 760, 390
MIN_AREA = 300

print('frame    t     comps  subjArea  headReach  tailReach  ratio  cx     cy     edge')
for w in M.WARPS:
    f = sorted(glob.glob('/tmp/mask_M7/w%d/*.png' % w))
    r = sorted(glob.glob('/tmp/mask_ref/w%d/*.png' % w))
    if not f or not r:
        continue
    t = float(os.path.basename(f[-1])[2:-4])
    img = np.asarray(Image.open(f[-1]).convert('RGB'), np.int16)
    ref = np.asarray(Image.open(r[-1]).convert('RGB'), np.int16)
    mask = np.abs(img - ref).max(axis=2) > M.THRESH
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    keep = [i + 1 for i, s in enumerate(sizes) if s > MIN_AREA]
    comps = []
    for k in keep:
        ys, xs = np.where(lab == k)
        comps.append((float(img[ys, xs].mean()), k, xs, ys))
    if not comps:
        continue
    comps.sort()
    _, k, xs, ys = comps[0]
    cx, cy = xs.mean(), ys.mean()
    # principal axis of the mask
    X = np.stack([xs - cx, ys - cy]).astype(np.float64)
    cov = X @ X.T / max(len(xs), 1)
    evals, evecs = np.linalg.eigh(cov)
    ax = evecs[:, np.argmax(evals)]
    proj = X.T @ ax
    fore = float(proj.max())
    aft = float(-proj.min())
    head, tail = min(fore, aft), max(fore, aft)
    edge = bool(xs.min() == 0 or xs.max() == W - 1 or ys.min() == 0 or ys.max() == H - 1)
    print('%5.2f  %3d   %d   %7d   %8.1f  %9.1f  %5.2f  %5.1f  %5.1f  %s'
          % (t, w, len(keep), sizes[k - 1], head, tail, tail / max(head, 1e-6), cx, cy, 'EDGE' if edge else '-'))
