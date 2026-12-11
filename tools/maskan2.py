import os, sys, glob, subprocess
sys.path.insert(0, os.path.expanduser('~/ryukin'))
import masklib as M
import numpy as np
from PIL import Image
from scipy import ndimage

HOME = os.path.expanduser('~')
H, W = 760, 390
MIN_AREA = 300


def measure(frame_path, ref_path):
    a = np.asarray(Image.open(frame_path).convert('RGB'), np.int16)
    b = np.asarray(Image.open(ref_path).convert('RGB'), np.int16)
    mask = np.abs(a - b).max(axis=2) > M.THRESH
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    keep = [i + 1 for i, s in enumerate(sizes) if s > MIN_AREA]
    edge = False
    for k in keep:
        ys, xs = np.where(lab == k)
        if xs.min() == 0 or xs.max() == W - 1 or ys.min() == 0 or ys.max() == H - 1:
            edge = True
    if len(keep) == 1:
        return dict(comps=1, contact=True, gap=0.0, edge=edge, area=int(mask.sum()))
    if len(keep) == 0:
        return dict(comps=0, contact=False, gap=-1.0, edge=False, area=int(mask.sum()))
    masks = [lab == k for k in keep]
    best = 1e9
    for i in range(len(masks)):
        d = ndimage.distance_transform_edt(~masks[i])
        for j in range(len(masks)):
            if i == j:
                continue
            best = min(best, float(d[masks[j]].min()))
    return dict(comps=len(keep), contact=best <= 0.0, gap=round(best, 1), edge=edge,
                area=int(mask.sum()))


# render the 0.6 candidate
subprocess.run([sys.executable, HOME + '/ryukin/ftcand.py', HOME + '/godot/ft_S6', '0.18', '0.6'],
               check=True, stdout=subprocess.DEVNULL)
M.add_nofish(HOME + '/godot/ft_S6')
for w in M.WARPS:
    M.run(HOME + '/godot/ft_S6', w, '/tmp/mask_S6/w%d' % w, {'FT_FS': '0.18', 'FT_SEP': '0.6'})

print('cfg  frames  inContact  edgeFrames  minGap  medGap  comps  medArea')
for c in ('S5', 'S6', 'S7', 'S9', 'C5'):
    n = con = edgef = 0
    gaps = []
    comps = []
    areas = []
    for w in M.WARPS:
        f = sorted(glob.glob('/tmp/mask_%s/w%d/*.png' % (c, w)))
        r = sorted(glob.glob('/tmp/mask_ref/w%d/*.png' % w))
        if not f or not r:
            continue
        m = measure(f[-1], r[-1])
        n += 1
        con += 1 if m['contact'] else 0
        edgef += 1 if m['edge'] else 0
        gaps.append(m['gap'])
        comps.append(m['comps'])
        areas.append(m['area'])
    gaps.sort()
    areas.sort()
    print('%-4s %6d %9s %11d %7.1f %6.1f  %-8s %7d'
          % (c, n, '%d/%d' % (con, n), edgef, gaps[0], gaps[len(gaps) // 2],
             str(sorted(set(comps))), areas[len(areas) // 2]))
