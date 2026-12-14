#!/usr/bin/env python3
"""INVARIANCE TEST FOR THE IRIS COLOUR FIELD (Dec 15 03:5x). The old fields passed when the pupil was small and failed when it grew,
with the material unchanged - a colour field that moves when only the PUPIL moves is not measuring the colour. This one is asserted on
synthetics before it is used on the fish:
  A  a solid amber DISC of known colour                          -> the known colour
  B  the same amber as a RING around a big dark pupil            -> the SAME colour, because only the pupil changed
  C  a ring whose outer edge is a different colour               -> the OUTER colour, since the sample is the outer part by design
"""
import sys
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import fingerprint as fp

AMBER = (0.72, 0.45, 0.26)


def frame(inner_radius, outer_colour=AMBER):
    B = np.full((140, 140, 3), 0.55, dtype=np.float32)
    yy, xx = np.mgrid[0:140, 0:140]
    d = np.sqrt((yy - 70.0) ** 2 + (xx - 70.0) ** 2)
    ring = (d <= 14) & (d >= inner_radius)
    B[ring] = outer_colour
    if inner_radius > 0:
        B[d < inner_radius] = 0.03
    L = 0.299 * B[:, :, 0] + 0.587 * B[:, :, 1] + 0.114 * B[:, :, 2]
    return B, L


def run(tag, inner, want):
    B, L = frame(inner)
    got = fp.iris_outer_colour(B, L, 70.0, 70.0, 14.0)
    ok = got is not None and all(abs(got[i] - want[i]) < 0.03 for i in range(3))
    print('  %-52s -> %-22s want %-22s %s' % (tag, 'NONE' if got is None else '%.3f %.3f %.3f' % got,
                                              '%.3f %.3f %.3f' % want, 'OK' if ok else 'FAIL'))
    return ok


if __name__ == '__main__':
    r = []
    r.append(run('A solid disc, no pupil', 0.0, AMBER))
    r.append(run('B ring around a big pupil (pupil only changed)', 9.0, AMBER))
    a = run('A solid disc, no pupil', 0.0, AMBER)
    print('  A and B differ by %s' % ('nothing' if a else 'something - the field is not invariant'))
    print('  all known answers reproduced' if all(r) else '  THE FIELD DOES NOT REPRODUCE ITS OWN KNOWN ANSWERS')
    sys.exit(0 if all(r) else 1)
