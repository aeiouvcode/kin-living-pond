import os, sys, glob
sys.path.insert(0, os.path.expanduser('~/ryukin'))
import masklib as M
import numpy as np
from PIL import Image

CFGS = ['S5', 'S7', 'S9', 'C5']
WARPS = M.WARPS

# control 1: same-t no-fish render repeated -> is the background exactly reproducible?
M.run(os.path.expanduser('~/godot/ft_S5'), WARPS[0], '/tmp/mask_ctl', {'FT_NOFISH': '1'})
ref0 = Image.open(sorted(glob.glob('/tmp/mask_ref/w%d/*.png' % WARPS[0]))[-1]).convert('RGB')
ctl0 = Image.open(sorted(glob.glob('/tmp/mask_ctl/*.png'))[-1]).convert('RGB')
d = np.abs(np.asarray(ref0, np.int16) - np.asarray(ctl0, np.int16))
print('CONTROL no-fish vs no-fish at same t: max|diff| = %d, pixels over %d = %d'
      % (d.max(), M.THRESH, int((d.max(axis=2) > M.THRESH).sum())))

print()
print('cfg  frames  inContact%  minGapPx  medianGapPx  medianMaskArea  comps')
for c in CFGS:
    n = 0
    contact = 0
    gaps = []
    areas = []
    comps = []
    for w in WARPS:
        f = sorted(glob.glob('/tmp/mask_%s/w%d/*.png' % (c, w)))
        r = sorted(glob.glob('/tmp/mask_ref/w%d/*.png' % w))
        if not f or not r:
            continue
        a = M.analyse(Image.open(f[-1]).convert('RGB'), Image.open(r[-1]).convert('RGB'))
        n += 1
        if a['contact']:
            contact += 1
        gaps.append(a['gap'])
        areas.append(a['area'])
        comps.append(a['comp'])
    gaps.sort()
    areas.sort()
    print('%-4s %6d  %9.0f  %8.1f  %11.1f  %14d  %s'
          % (c, n, 100.0 * contact / max(n, 1), gaps[0], gaps[len(gaps) // 2],
             areas[len(areas) // 2], sorted(set(comps))))
