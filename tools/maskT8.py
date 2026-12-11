import os, sys, glob, subprocess
sys.path.insert(0, os.path.expanduser('~/ryukin'))
import masklib as M
from maskan2 import measure

HOME = os.path.expanduser('~')

# S7 plus an inset horizontal swim bound: fish keep a margin from the frame edge
d = HOME + '/godot/ft_T8'
subprocess.run([sys.executable, HOME + '/ryukin/ftcand.py', d, '0.18', '0.7'], check=True,
               stdout=subprocess.DEVNULL)
p = os.path.join(d, 'main.gd')
s = open(p).read()
old = 'return Vector3(hw * 0.8 * pz, -hh * 0.78 * pz, yt * pz)'
new = 'return Vector3(hw * 0.60 * pz, -hh * 0.78 * pz, yt * pz)'
assert old in s
s = s.replace(old, new, 1)
s = s.replace('"blossoms": true', '"blossoms": false', 1)
open(p, 'w').write(s)
M.add_nofish(d)

for w in M.WARPS:
    M.run(d, w, '/tmp/mask_T8/w%d' % w, {'FT_FS': '0.18', 'FT_SEP': '0.7'})

n = con = edgef = 0
gaps = []
comps = []
areas = []
for w in M.WARPS:
    f = sorted(glob.glob('/tmp/mask_T8/w%d/*.png' % w))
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
print('T8 (0.18, sep 0.7, x bound 0.60, blossoms off): frames %d, inContact %d, edgeFrames %d, minGap %.1f, medGap %.1f, comps %s, medArea %d'
      % (n, con, edgef, gaps[0], gaps[len(gaps) // 2], sorted(set(comps)), areas[len(areas) // 2]))
