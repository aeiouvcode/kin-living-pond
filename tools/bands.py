#!/usr/bin/env python3
"""THE SECOND GATE CHECK: fingerprint fields against BANDS, not a hash (Dec 14 13:0x).

The hash in tools/check.sh answers one question, did anything change, and it fails on every intended change too, so it can never
distinguish the change I meant from the change I did not. A band does: it passes a change that stays inside the range the build
already varies over and fails one that leaves it.

BANDS ARE DERIVED, NOT CHOSEN. Each band is the observed range of that field across the six rendered timestamps of the current
build, widened by a margin. Source: tools/fingerprint.py on /tmp/NRM2 (t 22.42 to 24.17, seed 7, mode 0, warp 1300, 412x915),
at commit 02e2389. The six readings are quoted beside each band so a later reader can see what set it.

  front     376 377 378 379 380 382                      band 372 .. 388
  bodyMed   0.7593 0.7724 0.7906 0.7914 0.8133 0.8265     band 0.730 .. 0.855
  bodyPx    20590 23862 24728 26363 26711 27878           band 18500 .. 30000

THE GATE'S OWN FRAME IS A DIFFERENT POSE, so two fields had to be widened and the cost is stated rather than hidden. tools/check.sh
renders t 15.10 (FT_WARP=903, 3 shots) because the hash is bound to that frame, and at that pose the fish is larger: front 395
against the six-frame band's 372..388, bodyPx 42700 against 18500..30000. Both bands are therefore widened to span BOTH measured
poses, front 370..400 and bodyPx 18000..45000, which makes those two fields gross-change detectors rather than fine ones. Every
other field sits inside its original band at both poses. TIGHTENING THEM NEEDS A SECOND RENDER at the band's own timestamps, about
50 s of extra gate time; that is the next improvement and it is written here so it is not mistaken for a defect.
  eyeIris   R 0.624..0.682  G 0.401..0.450  B 0.127..0.176 bands R 0.595..0.712  G 0.372..0.478  B 0.105..0.198
  eyePupil  0.3036 0.3106 0.3216 0.3227 0.3225 0.3267      band 0.290 .. 0.342
  eyeRad    3.3 3.6 4.0 4.3 4.5 4.7                       band 3.0 .. 5.2

bodyRange IS NOT BANDED, and that is a finding rather than an omission: five of the six readings come back CLIPPED, which the
fingerprint's own header defines as a lower bound rather than a measurement, because the box does not contain the whole body. A
lower bound cannot fail a band. It is printed for the reader and never gated, and the field needs its box fixed before it can be
a check at all.

A field that returns NOT FOUND or NOT MEASURABLE is a FAILURE of the check, not a pass: could-not-measure is not a negative.

  python3 tools/bands.py <dir-or-frame.png>      exit 0 all inside bands, exit 1 otherwise
"""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fingerprint  # noqa: E402

BANDS = {
    'front':    (370, 400),
    'bodyMed':  (0.730, 0.855),
    'bodyPx':   (18000, 45000),
    'irisR':    (0.595, 0.712),
    'irisG':    (0.372, 0.478),
    'irisB':    (0.105, 0.198),
    'eyePupil': (0.290, 0.342),
    'eyeRad':   (3.0, 5.2),
    # THE FIN FIELDS. A box fixed in advance at the gate's own timestamp (t 15.10), over the pale caudal: y 240..320, x 115..145.
    # Found by rendering the gate's frame with the FINS HIDDEN and comparing, which is the only way to establish what a field sees:
    # finMean separates them (0.926 with the fin, 0.741 without), and finContrast does not (0.0556 against 0.0709) but is the field
    # that catches a STRUCTURE change, which is what the fin units do.
    # PROVENANCE, and the honest limit: both bands are the single value on the gate's frame with a stated margin, because only one
    # sample exists at this timestamp. The renderer is bit-deterministic, so repeat runs add no spread; what is missing is the spread
    # across legitimately different builds. These bands are PROVISIONAL until a few units have passed through them, and they are
    # narrow on purpose so that a structure change lands outside them.
    'finMean':     (0.880, 0.965),
    'finContrast': (0.042, 0.072),
}


def fin_fields(f):
    """The pale caudal's fixed box: its mean (fin present, right brightness) and its detrended contrast (structure)."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage as ndi
    im = np.asarray(Image.open(f).convert('RGB'), dtype=np.float32) / 255.0
    Lm = 0.299 * im[:, :, 0] + 0.587 * im[:, :, 1] + 0.114 * im[:, :, 2]
    p = Lm[240:320, 115:145]
    b = ndi.uniform_filter(p, size=15, mode='nearest')
    r = (p - b).ravel()
    return float(p.mean()), float(np.percentile(r, 90) - np.percentile(r, 10))


def check_one(f):
    fr, bm, bp, ir, pu, rad, br = fingerprint.measure(f)
    fm, fc = fin_fields(f)
    got = {'front': fr, 'bodyMed': bm, 'bodyPx': bp, 'eyePupil': pu, 'eyeRad': rad, 'finMean': fm, 'finContrast': fc}
    if ir is None:
        got.update({'irisR': None, 'irisG': None, 'irisB': None})
    else:
        got.update({'irisR': ir[0], 'irisG': ir[1], 'irisB': ir[2]})
    fails = []
    print('  %-14s' % os.path.basename(f), end='')
    for k, (lo, hi) in BANDS.items():
        v = got[k]
        if v is None:
            fails.append('%s NOT MEASURABLE' % k)
            print(' %s=--' % k, end='')
            continue
        ok = lo <= v <= hi
        if not ok:
            fails.append('%s %+.4g outside %.4g..%.4g' % (k, v, lo, hi))
        print(' %s=%.4g%s' % (k, v, '' if ok else '!'), end='')
    if br is None:
        print('  bodyRange=NOT MEASURABLE NOT GATED')
    else:
        rng, top, bot, by0, by1 = br
        clipped = (top <= by0 + 1) or (bot >= by1 - 1)
        print('  bodyRange=%+.3f NOT GATED%s' % (rng, ' (CLIPPED, lower bound)' if clipped else ''))
    return fails


def main(target):
    if os.path.isdir(target):
        files = sorted(glob.glob(os.path.join(target, '*.png')))
    else:
        files = [target]
    if not files:
        print('BANDS: no frames at %s - could not measure, which is not a pass' % target)
        return 2
    allf = {}
    for f in files:
        fl = check_one(f)
        if fl:
            allf[os.path.basename(f)] = fl
    if allf:
        print()
        for f, fl in allf.items():
            for msg in fl:
                print('  FAIL %s: %s' % (f, msg))
        return 1
    print('  all fields inside their bands')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
