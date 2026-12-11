import os, sys, glob, subprocess
sys.path.insert(0, os.path.expanduser('~/ryukin'))
import masklib as M
import numpy as np
from PIL import Image
from scipy import ndimage

HOME = os.path.expanduser('~')
H, W = 760, 390
MIN_AREA = 300

SUBJ = '''func _ft_subj():
	# subject = the moor. Two things, in order: steer it away from the edge before its
	# tail arrives, then clamp DIRECTIONALLY - the limit on the side the tail points is
	# smaller than the limit on the side the head points, because the tail trails behind.
	for f: Fish in fishes:
		if not f.on: continue
		if f.kind != "moor": continue
		var bb: Vector3 = _bounds(f.pos.z)
		var vis: float = bb.x / 0.8
		var reach: float = 1.2 * f.sc
		var ts: float = -signf(f.dir.x)
		var lim_r: float = vis - (reach if ts > 0.0 else 0.15 * reach)
		var lim_l: float = vis - (reach if ts < 0.0 else 0.15 * reach)
		f.pos.x = clampf(f.pos.x, -lim_l, lim_r)
'''

d = HOME + '/godot/ft_V1'
subprocess.run([sys.executable, HOME + '/ryukin/ftcand.py', d, '0.18', '0.7'], check=True,
               stdout=subprocess.DEVNULL)
p = os.path.join(d, 'main.gd')
s = open(p).read()
assert 'func _ft_row():' in s
s = s.replace('func _ft_row():', SUBJ + '\nfunc _ft_row():', 1)
assert '\t\t\tif ft_sep > 0.0: _ft_sep()' in s
s = s.replace('\t\t\tif ft_sep > 0.0: _ft_sep()',
              '\t\t\tif ft_sep > 0.0: _ft_sep()\n\t\t\t_ft_subj()', 1)
# steer away earlier: bias the heading inward while there is still room to turn
old = '\t\tif f.pos.x > bb.x: desired.x -= 1.5\n\t\tif f.pos.x < -bb.x: desired.x += 1.5'
assert old in s
new = ('\t\tif f.pos.x > bb.x * 0.72: desired.x -= 1.9 * clampf((f.pos.x - bb.x * 0.72) / (bb.x * 0.28), 0.0, 1.0)\n'
       '\t\tif f.pos.x < -bb.x * 0.72: desired.x += 1.9 * clampf((-f.pos.x - bb.x * 0.72) / (bb.x * 0.28), 0.0, 1.0)')
s = s.replace(old, new, 1)
open(p, 'w').write(s)
M.add_nofish(d)
for w in M.WARPS:
    M.run(d, w, '/tmp/mask_V1/w%d' % w, {'FT_FS': '0.18', 'FT_SEP': '0.7'})


def report(cfg):
    rows = []
    for w in M.WARPS:
        f = sorted(glob.glob('/tmp/mask_%s/w%d/*.png' % (cfg, w)))
        r = sorted(glob.glob('/tmp/mask_ref/w%d/*.png' % w))
        if not f or not r:
            continue
        img = np.asarray(Image.open(f[-1]).convert('RGB'), np.int16)
        ref = np.asarray(Image.open(r[-1]).convert('RGB'), np.int16)
        mask = np.abs(img - ref).max(axis=2) > M.THRESH
        lab, n = ndimage.label(mask)
        sizes = ndimage.sum(mask, lab, range(1, n + 1))
        keep = [i + 1 for i, s2 in enumerate(sizes) if s2 > MIN_AREA]
        comps = []
        for k in keep:
            ys, xs = np.where(lab == k)
            comps.append(dict(k=k, lum=float(img[ys, xs].mean()),
                              edge=bool(xs.min() == 0 or xs.max() == W - 1 or ys.min() == 0 or ys.max() == H - 1)))
        comps.sort(key=lambda c: c['lum'])
        subj = comps[0] if comps else None
        back = comps[1:]
        gap = -1.0
        if subj and back:
            dd = ndimage.distance_transform_edt(~(lab == subj['k']))
            gap = min(float(dd[lab == b['k']].min()) for b in back)
        elif subj and len(keep) == 1:
            gap = 0.0
        rows.append((subj, back, gap))
    n = len(rows)
    se = sum(1 for s2, b, g in rows if s2 and s2['edge'])
    be = sum(1 for s2, b, g in rows if any(x['edge'] for x in b))
    co = sum(1 for s2, b, g in rows if 0 <= g <= 0)
    gaps = sorted(g for s2, b, g in rows if g >= 0)
    print('%s: frames %d, SUBJECT edge-clipped %d/%d, background %d/%d, contact %d/%d, min gap %.1f px'
          % (cfg, n, se, n, be, n, co, n, gaps[0] if gaps else -1))


report('V1')
report('M7')
