#!/usr/bin/env python3
"""KNOWN-ANSWER TEST FOR THE CATCHLIGHT FIELD (Dec 15 03:4x). Main's condition before the field is trusted: build images where
everything is known, including the case the reference actually presents and the case that broke both earlier box rules.

  S1  a 4 x 2 highlight well inside a dark pupil of known radius      -> the field must report 4 x 2
  S2  a highlight CONTIGUOUS WITH THE IRIS, sitting on the pupil's rim -> the field reports NOTHING, and that is a DOCUMENTED
      LIMITATION rather than a pass: a patch brighter than the iris that touches it is one connected component, and no brightness rule
      can separate them. It is asserted so the limitation is a fact the test states rather than a surprise later.
  S3  NEGATIVE CONTROL: no highlight inside, a bright iris ring outside -> the field must report NOTHING
S3 is the one that matters. Both earlier versions failed exactly it, and a field that has only ever been run on unknown inputs has
unknown behaviour. Exit 0 only if all three are right.
"""
import sys
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import fingerprint as fp


def synth(highlight=None):
    """A 120 x 120 frame: mid-grey iris everywhere, a dark pupil of radius 8 at (60, 60), and optionally a bright 4 x 2 patch."""
    B = np.full((120, 120, 3), 0.55, dtype=np.float32)
    yy, xx = np.mgrid[0:120, 0:120]
    pupil = (yy - 60) ** 2 + (xx - 60) ** 2 <= 8 ** 2
    B[pupil] = 0.03
    if highlight is not None:
        y0, x0 = highlight
        B[y0:y0 + 2, x0:x0 + 4] = 0.75
    L = 0.299 * B[:, :, 0] + 0.587 * B[:, :, 1] + 0.114 * B[:, :, 2]
    return B, L


def run(tag, highlight, want):
    B, L = synth(highlight)
    got = fp.catchlight_box(B, L, 60.0, 60.0, 8.0, 16)
    ok = (got[0], got[1]) == want if want is not None else got[0] is None
    print('  %-46s -> %-12s want %-12s %s' % (
        tag, 'NONE' if got[0] is None else '%dx%d' % (got[0], got[1]),
        'NONE' if want is None else '%dx%d' % want, 'OK' if ok else 'FAIL'))
    return ok


if __name__ == '__main__':
    r = []
    r.append(run('S1 highlight inside the pupil', (56, 58), (4, 2)))
    r.append(run('S2 contiguous with the iris (documented limit)', (52, 58), None))
    r.append(run('S3 negative control, no highlight inside', None, None))
    print('  all three known answers reproduced' if all(r) else '  THE FIELD DOES NOT REPRODUCE ITS OWN KNOWN ANSWERS')
    sys.exit(0 if all(r) else 1)
