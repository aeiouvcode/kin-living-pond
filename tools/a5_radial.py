"""WHERE THE FIVE-FOLD CONTENT LIVES, BY RADIUS.

For each annulus at r/R the luma is sampled around the circle and its 5th harmonic amplitude is divided by that
annulus's own mean. Brightness cancels, so a build twice as bright as the photograph is still comparable with it.

WHY THIS EXISTS. Ours reads a5 0.098 to 0.112 on the outline while the reference's two measurable blossoms read
0.058 and 0.051, yet the outline notch depth (scallop) matches at 0.41 against 0.40. A single a5 number cannot say
why, because it is one amplitude over the whole object. This says WHERE the five-fold energy sits, which decides
which lever is the right one: flattening the lobes would fix a5 and break scallop in the same motion.

WHAT COULD MAKE THE COMPARISON FAIL, stated because it partly does: the reference's petals are translucent and
fade into the water at the rim, so its outermost annulus is low-contrast by construction (mean luma 0.709 against
0.85 in the body). Some of the reference's low rim a5 is EDGE SOFTNESS rather than shape, and that biases this
comparison in the direction that flatters "move the energy inward". The interior annuli, 0.6 to 0.8, are the ones
the argument should rest on.
"""
import sys
import numpy as np
sys.path.insert(0, '/home/sandbox/godot/fishp/tools')
from petal_count import water_cut
from bake_lobes import place_centred
from petal_width import luma, measure


def profile(L, cx, cy, R, nang=720, lo=0.20, hi=1.00, step=0.10):
    out = []
    for f in np.arange(lo, hi + 1e-9, step):
        th = np.linspace(0, 2 * np.pi, nang, endpoint=False)
        rr = f * R
        xs = (cx + rr * np.cos(th)).astype(int); ys = (cy + rr * np.sin(th)).astype(int)
        ok = (xs >= 0) & (xs < L.shape[1]) & (ys >= 0) & (ys < L.shape[0])
        if ok.sum() < nang * 0.9:
            out.append((float(f), float('nan'), float('nan')))
            continue
        v = L[ys[ok], xs[ok]]; m = float(v.mean())
        c5 = float(np.abs(np.sum((v - m) * np.exp(-5j * th[ok]))) * 2.0 / len(v))
        out.append((float(f), c5 / m if m else float('nan'), m))
    return out


def show(rows, keys):
    print("  r/R  " + ''.join(f'{k:>11}' for k in keys))
    for i in range(len(rows[keys[0]])):
        print(f'  {rows[keys[0]][i][0]:.2f}  ' + ''.join(f'{rows[k][i][1]:11.3f}' for k in keys))
