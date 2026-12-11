import os, sys, glob, subprocess, re
sys.path.insert(0, os.path.expanduser('~/ryukin'))
import masklib as M
import numpy as np
from PIL import Image
from scipy import ndimage

HOME = os.path.expanduser('~')
H, W = 760, 390
MIN_AREA = 300

SUBJ = '''func _ft_subj():
	# the moor is the subject: it carries the frame, so it is hard-clamped inside the
	# visible width minus its own measured half-extent. The pearl is context and may clip.
	for f: Fish in fishes:
		if not f.on: continue
		if f.kind != "moor": continue
		var bb: Vector3 = _bounds(f.pos.z)
		var lim: float = bb.x * 0.50
		f.pos.x = clampf(f.pos.x, -lim, lim)
'''

d = HOME + '/godot/ft_U2'
subprocess.run([sys.executable, HOME + '/ryukin/ftcand.py', d, '0.18', '0.7'], check=True,
               stdout=subprocess.DEVNULL)
p = os.path.join(d, 'main.gd')
s = open(p).read()
anchor = 'func _ft_row():'
assert anchor in s, 'row anchor missing'
s = s.replace(anchor, SUBJ + '\n' + anchor, 1)
s = s.replace('\t\t\tif ft_sep > 0.0: _ft_sep()',
              '\t\t\tif ft_sep > 0.0: _ft_sep()\n\t\t\t_ft_subj()', 1)
assert '_ft_subj()' in s.split('func _process')[1], 'call site missing'
open(p, 'w').write(s)
M.add_nofish(d)
for w in M.WARPS:
    M.run(d, w, '/tmp/mask_U2/w%d' % w, {'FT_FS': '0.18', 'FT_SEP': '0.7'})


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
    print('%s: frames %d, SUBJECT edge-clipped %d/%d, background edge-clipped %d/%d, contact %d/%d, min gap %.1f px'
          % (cfg, n, se, n, be, n, co, n, gaps[0] if gaps else -1))


report('U2')
report('M7')
