#!/usr/bin/env python3
"""THE STRUCTURAL FINGERPRINT, BESIDE THE HASH GUARD (Dec 13 15:3x).

The shipped-frame hash in tools/check.sh answers one question: did any change reach the build. It cannot answer the
question that matters after a change - was it the change I meant - and on Dec 13 that cost an hour of attribution.
This records quantities that a viewer can name, each with a stated tolerance, so a change can be read rather than only
detected.

Definitions, fixed, and they must not be redefined to make a result pass:
  front   the rightmost column, in the head band y 300..380, holding a body-coloured pixel (R-B > 0.02 and L > 0.55).
          A silhouette measure: the scale texture cannot move it, a snout or a jaw can.
  bodyMed the median luminance of the box x 280..350, y 330..380 - the mid-flank, fan-free.
  bodyPx  the count of body-coloured pixels in the whole frame (same colour rule). This is the fish's share of the
          frame in pixels; it is not the fan's share, and it is NOT a fan measure.
  eyeIris the mean colour of the amber iris blob's ring, sampled at 0.6..0.9 of the blob's own radius. The blob is the
          warm-saturated component (R > 0.45, R-B > 0.22, R-G > 0.12) of at least 20 px whose ring luminance is BELOW
          0.60 - without that brightness gate the detector locked onto a pale background object on one frame of six,
          reporting ring 0.98 against the iris's 0.42. A frame where no such blob exists reports NOT FOUND rather than
          a false one.
  eyePupil the 5th percentile luminance inside that blob.
The eye fields exist because front, bodyMed and bodyPx would all report a clean result while the eye changed hue.

Tolerances: front +-3 px, bodyMed +-0.020, bodyPx +-4 per cent, eyeIris +-0.05 per channel, eyePupil +-0.04.
A change outside a tolerance is a change to that property and has to be explained in LANE-RECORD, not absorbed.

Usage: python3 tools/fingerprint.py <frame dir>   (frames named f_<t>.png from FT_SHOTS=45,70,90,110,130,150)
"""
import glob
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

TOL = {'front': 3, 'bodyMed': 0.020, 'bodyPx': 0.04, 'eyeIris': 0.05, 'eyePupil': 0.04}


def measure(path):
    B = np.asarray(Image.open(path).convert('RGB'), dtype=np.float32) / 255.0
    L = 0.299 * B[:, :, 0] + 0.587 * B[:, :, 1] + 0.114 * B[:, :, 2]
    body = ((B[:, :, 0] - B[:, :, 2]) > 0.02) & (L > 0.55)
    cols = np.nonzero(body[300:380, :].any(0))[0]
    front = int(cols.max()) if len(cols) else -1
    body_med = float(np.median(L[330:380, 280:350]))
    body_px = int(body.sum())

    R, G, Bl = B[:, :, 0], B[:, :, 1], B[:, :, 2]
    amber = (R > 0.45) & ((R - Bl) > 0.22) & ((R - G) > 0.12)
    iris = None
    pupil = None
    lab, n = ndi.label(amber)
    if n:
        sizes = ndi.sum(amber, lab, range(1, n + 1))
        order = np.argsort(sizes)[::-1]
        yy, xx = np.mgrid[0:B.shape[0], 0:B.shape[1]]
        for idx in order:
            blob = lab == (idx + 1)
            area = int(sizes[idx])
            if area < 20:
                break
            cy, cx = ndi.center_of_mass(blob)
            rad = max(1.0, np.sqrt(area / np.pi))
            d = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
            ring = (d > 0.6 * rad) & (d < 0.9 * rad) & blob
            if not ring.any():
                continue
            col = [float(B[:, :, c][ring].mean()) for c in range(3)]
            if sum(col) / 3.0 > 0.60:
                continue
            iris = col
            pupil = float(np.percentile(L[blob], 5))
            break
    return front, body_med, body_px, iris, pupil


def main(d):
    print('%-10s %6s %9s %8s %-22s %8s' % ('frame', 'front', 'bodyMed', 'bodyPx', 'eyeIris', 'eyePupil'))
    for f in sorted(glob.glob(os.path.join(d, '*.png'))):
        fr, bm, bp, ir, pu = measure(f)
        irs = 'NOT FOUND' if ir is None else '%.3f %.3f %.3f' % tuple(ir)
        pus = 'NOT FOUND' if pu is None else '%.4f' % pu
        print('%-10s %6d %9.4f %8d %-22s %8s' % (os.path.basename(f)[:-4], fr, bm, bp, irs, pus))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
