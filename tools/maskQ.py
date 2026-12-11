import os, sys, glob, subprocess, re
sys.path.insert(0, os.path.expanduser('~/ryukin'))
import masklib as M
import numpy as np
from PIL import Image
from scipy import ndimage

HOME = os.path.expanduser('~')
MIN_AREA = 300
H, W = 760, 390

SYM = '''func _ft_sep():
	var a: Array = []
	for f: Fish in fishes:
		if f.on: a.append(f)
	if a.size() < 2: return
	# pair-centre restoring force: the midpoint is held near the middle of the tank,
	# so the pair cannot drift to one side and press a fish against a frame edge
	var mid: float = (a[0].pos.x + a[1].pos.x) * 0.5
	for f: Fish in a:
		f.pos.x -= mid * ft_cen * 0.02
	for i in a.size():
		for j in range(i + 1, a.size()):
			var p: Fish = a[i]
			var q: Fish = a[j]
			if absf(q.pos.z - p.pos.z) > 0.6: continue
			var dx: float = q.pos.x - p.pos.x
			var dy: float = q.pos.y - p.pos.y
			if absf(dy) > ft_sep * 0.9: continue
			var adx: float = absf(dx)
			if adx >= ft_sep: continue
			var sgn: float = 1.0 if dx >= 0.0 else -1.0
			var bb: Vector3 = _bounds(0.0)
			var room: float = minf(bb.x - absf(p.pos.x), bb.x - absf(q.pos.x)) * 0.9
			var allow: float = minf((ft_sep - adx) * 0.5, maxf(room, 0.0))
			p.pos.x -= sgn * allow
			q.pos.x += sgn * allow
'''


def build(name, fs, sep, xb):
    d = HOME + '/godot/ft_' + name
    subprocess.run([sys.executable, HOME + '/ryukin/ftcand.py', d, fs, sep], check=True,
                   stdout=subprocess.DEVNULL)
    p = os.path.join(d, 'main.gd')
    s = open(p).read()
    s = re.sub(r'func _ft_sep\(\):.*?\n\nfunc _ft_row', SYM + '\nfunc _ft_row', s, flags=re.S)
    old = 'return Vector3(hw * 0.8 * pz, -hh * 0.78 * pz, yt * pz)'
    assert old in s, 'bounds anchor missing'
    s = s.replace(old, 'return Vector3(hw * %s * pz, -hh * 0.78 * pz, yt * pz)' % xb, 1)
    s = s.replace('var ft_sep: float = 0.0', 'var ft_sep: float = 0.0\nvar ft_cen: float = 1.0', 1)
    open(p, 'w').write(s)
    M.add_nofish(d)
    for w in M.WARPS:
        M.run(d, w, '/tmp/mask_%s/w%d' % (name, w), {'FT_FS': fs, 'FT_SEP': sep})
    return d


def measure(fp, rp):
    a = np.asarray(Image.open(fp).convert('RGB'), np.int16)
    b = np.asarray(Image.open(rp).convert('RGB'), np.int16)
    mask = np.abs(a - b).max(axis=2) > M.THRESH
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    keep = [i + 1 for i, s in enumerate(sizes) if s > MIN_AREA]
    edge = False
    cent = []
    widest = 0
    for k in keep:
        ys, xs = np.where(lab == k)
        if xs.min() == 0 or xs.max() == W - 1 or ys.min() == 0 or ys.max() == H - 1:
            edge = True
        cent.append((xs.mean(), ys.mean()))
        widest = max(widest, xs.max() - xs.min())
    if len(keep) == 1:
        gap = 0.0
    elif len(keep) == 0:
        gap = -1.0
    else:
        masks = [lab == k for k in keep]
        gap = 1e9
        for i in range(len(masks)):
            dd = ndimage.distance_transform_edt(~masks[i])
            for j in range(len(masks)):
                if i != j:
                    gap = min(gap, float(dd[masks[j]].min()))
    cx = float(np.mean([c[0] for c in cent])) if cent else -1.0
    cy = float(np.mean([c[1] for c in cent])) if cent else -1.0
    return dict(comps=len(keep), contact=(len(keep) == 1 or gap <= 0), gap=round(gap, 1),
                edge=edge, cx=cx, cy=cy, widest=widest)


for name, fs, sep, xb in [('Q1', '0.18', '0.7', '0.47'), ('Q2', '0.18', '0.7', '0.40')]:
    build(name, fs, sep, xb)
    rows = []
    for w in M.WARPS:
        f = sorted(glob.glob('/tmp/mask_%s/w%d/*.png' % (name, w)))
        r = sorted(glob.glob('/tmp/mask_ref/w%d/*.png' % w))
        if f and r:
            rows.append(measure(f[-1], r[-1]))
    con = sum(1 for m in rows if m['contact'])
    edg = sum(1 for m in rows if m['edge'])
    gaps = sorted(m['gap'] for m in rows)
    drift = -1.0
    if rows:
        cx0, cy0 = rows[0]['cx'], rows[0]['cy']
        drift = max(((m['cx'] - cx0) ** 2 + (m['cy'] - cy0) ** 2) ** 0.5 for m in rows)
    print('%s xb=%s: frames %d, contact %d, edge %d, minGap %.1f, medGap %.1f, drift %.1f, widestMask %d px (%.2f of width), comps %s'
          % (name, xb, len(rows), con, edg, gaps[0], gaps[len(gaps) // 2], drift,
             max(m['widest'] for m in rows), max(m['widest'] for m in rows) / 390.0,
             sorted(set(m['comps'] for m in rows))))
