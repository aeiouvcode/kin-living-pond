#!/usr/bin/env python3
"""THE STRUCTURAL FINGERPRINT, BESIDE THE HASH GUARD (Dec 13 15:3x).

The shipped-frame hash in tools/check.sh answers one question: did any change reach the build. It cannot answer the
question that matters after a change - was it the change I meant - and on Dec 13 that cost an hour of attribution.
This records three quantities that a viewer can name, each with a stated tolerance, so a change can be read rather
than only detected.

Definitions, fixed, and they must not be redefined to make a result pass:
  front   the rightmost column, in the head band y 300..380, holding a body-coloured pixel (R-B > 0.02 and L > 0.55).
          A silhouette measure: the scale texture cannot move it, a snout or a jaw can.
  bodyMed the median luminance of the box x 280..350, y 330..380 - the mid-flank, fan-free.
  bodyPx  the count of body-coloured pixels in the whole frame (same colour rule). This is the fish's share of the
          frame in pixels; it is not the fan's share, and it is NOT a fan measure.
Tolerances: front +-3 px, bodyMed +-0.020, bodyPx +-4 per cent. A change outside a tolerance is a change to that
property and has to be explained in LANE-RECORD, not absorbed.

Usage: python3 tools/fingerprint.py <frame dir>   (frames named f_<t>.png from FT_SHOTS=45,70,90,110,130,150)
"""
import glob
import os
import sys

import numpy as np
from PIL import Image

TOL = {'front': 3, 'bodyMed': 0.020, 'bodyPx': 0.04}


def measure(path):
    B = np.asarray(Image.open(path).convert('RGB'), dtype=np.float32) / 255.0
    L = 0.299 * B[:, :, 0] + 0.587 * B[:, :, 1] + 0.114 * B[:, :, 2]
    body = ((B[:, :, 0] - B[:, :, 2]) > 0.02) & (L > 0.55)
    cols = np.nonzero(body[300:380, :].any(0))[0]
    front = int(cols.max()) if len(cols) else -1
    return front, float(np.median(L[330:380, 280:350])), int(body.sum())


def main(d):
    print('%-10s %6s %9s %8s' % ('frame', 'front', 'bodyMed', 'bodyPx'))
    for f in sorted(glob.glob(os.path.join(d, '*.png'))):
        fr, bm, bp = measure(f)
        print('%-10s %6d %9.4f %8d' % (os.path.basename(f)[:-4], fr, bm, bp))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
