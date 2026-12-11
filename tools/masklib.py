import os, sys, subprocess, shutil, glob
import numpy as np
from PIL import Image
from scipy import ndimage

HOME = os.path.expanduser('~')
GODOT = HOME + '/godot/Godot_v4.3-stable_linux.x86_64'
WARPS = [542, 572, 602, 632, 662, 692, 722, 752]
THRESH = 12  # stated once, before any measurement: a pixel counts as fish if any
             # channel differs from the same-t fish-hidden background by more than 12/255


def add_nofish(d):
    p = os.path.join(d, 'main.gd')
    s = open(p).read()
    if 'FT_NOFISH' in s:
        return
    anchor = '\tif ft_fs > 0.0:\n\t\tfor f: Fish in fishes: f.sc = ft_fs\n'
    add = anchor + '\tif OS.get_environment("FT_NOFISH") != "":\n\t\tfor f: Fish in fishes: f.node.visible = false\n'
    assert anchor in s
    s = s.replace(anchor, add, 1)
    open(p, 'w').write(s)


def run(d, warp, out, env_extra):
    os.makedirs(out, exist_ok=True)
    env = dict(os.environ)
    env.update({'FT_SEED': '7', 'FT_MODE': '0', 'FT_WARP': str(warp),
                'FT_SHOT': out, 'FT_SHOTS': '3'})
    env.update(env_extra)
    subprocess.run(['xvfb-run', '-a', '-s', '-screen 0 500x900x24', GODOT, '--path', d,
                    '--rendering-driver', 'opengl3', '--fixed-fps', '60',
                    '--resolution', '390x760'],
                   env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)


def one(path):
    fs = sorted(glob.glob(path + '/*.png'))
    return Image.open(fs[-1]).convert('RGB') if fs else None


def analyse(frame, ref):
    a = np.asarray(frame, dtype=np.int16)
    b = np.asarray(ref, dtype=np.int16)
    diff = np.abs(a - b).max(axis=2)
    mask = diff > THRESH
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    keep = [i + 1 for i, s in enumerate(sizes) if s > 300]
    if len(keep) < 2:
        return dict(comp=len(keep), contact=True if len(keep) == 1 else False, gap=0.0,
                    area=int(mask.sum()), sizes=[int(s) for s in sizes if s > 300])
    m = [lab == k for k in keep[:2]]
    # pixel gap between the two components
    d1 = ndimage.distance_transform_edt(~m[0])
    gap = float(d1[m[1]].min())
    return dict(comp=len(keep), contact=gap <= 0.0, gap=round(gap, 1),
                area=int(mask.sum()), sizes=[int(s) for s in sizes if s > 300])
