import os, sys, glob, shutil, subprocess
sys.path.insert(0, os.path.expanduser('~/ryukin'))
import masklib as M
from PIL import Image

HOME = os.path.expanduser('~')
CFGS = [('S5', '0.18', '0.5'), ('S7', '0.18', '0.7'), ('S9', '0.18', '0.9'), ('C5', '0.15', '0.5')]

# 1. build dirs from the current work branch with the candidate parameters
for name, fs, sep in CFGS:
    d = HOME + '/godot/ft_' + name
    subprocess.run([sys.executable, HOME + '/ryukin/ftcand.py', d, fs, sep], check=True,
                   stdout=subprocess.DEVNULL)
    M.add_nofish(d)

# 2. reference frames: fish hidden, one per t, from S5 (background is identical across configs)
refdir = '/tmp/mask_ref'
shutil.rmtree(refdir, ignore_errors=True)
for w in M.WARPS:
    out = '%s/w%d' % (refdir, w)
    M.run(HOME + '/godot/ft_S5', w, out, {'FT_NOFISH': '1'})
print('refs', len(glob.glob(refdir + '/*/*.png')))

# 3. frames per config at the same t
for name, fs, sep in CFGS:
    for w in M.WARPS:
        M.run(HOME + '/godot/ft_' + name, w, '/tmp/mask_%s/w%d' % (name, w),
              {'FT_FS': fs, 'FT_SEP': sep})
    print('done', name, len(glob.glob('/tmp/mask_%s/*/*.png' % name)))
