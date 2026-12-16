#!/usr/bin/env python3
"""BANDING PROCEDURE, NAMED AND VERSIONED (Dec 17 01:3x, Main's ruling).

A ROW WITHOUT ITS PROCEDURE IS NOT REPRODUCIBLE. "8 normalised-depth bands limb -> centre" does not determine an axis, an
origin or a direction, and two reasonable readings of it gave +0.136 and -0.395 on the same mask. So the procedure is a
named, versioned artefact in the repo: a row cites `proc-v1` and that is a complete description.

PROC-V1, DEFINED HERE AND NOWHERE ELSE:
  limb -> centre IS A DEPTH, NOT AN AXIS. The lane's own phrase means from the body's silhouette inward to its medial
  ridge, which is what a shading falloff is a function of. So the banding variable is the EUCLIDEAN DISTANCE FROM THE MASK
  BOUNDARY, not a projection along any axis - which is why splitting a bbox linearly gave a non-monotonic row: it was
  measuring position along the fish, not depth into it.
  mask      the largest connected component of the class mask, resampled to the frame with NEAREST
  depth     scipy.ndimage.distance_transform_edt on the mask; normalised by the 99th percentile of that distance inside
            the mask, so one stray thick region cannot compress every other band
  bands     8 equal intervals of normalised depth, 0.000-0.125 (limb) .. 0.875-1.000 (centre)
  value     the mean frame luminance over the band's pixels
  reported  the eight band means in limb -> centre order, the edge-minus-centre gap, the share of the mask at or above
            0.80, and the pixel count per band

Usage:
    python3 tools/bandproc.py FRAME MASK [--procedure proc-v1]
Exit status 1 if a band is empty, because an empty band is a procedure failure rather than a measurement.
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

PROCEDURES = {'proc-v1': 1}


def band_row(frame_path, mask_path, procedure='proc-v1', bands=8):
    if procedure not in PROCEDURES:
        raise SystemExit('unknown procedure %r' % procedure)
    a = np.asarray(Image.open(frame_path).convert('RGB')).astype(float) / 255.0
    L = 0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]
    m = np.asarray(Image.open(mask_path).convert('RGB')).astype(int)
    m = (m[:, :, 0] > 200) & (m[:, :, 1] > 200) & (m[:, :, 2] > 200)
    if m.shape != L.shape:
        m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((L.shape[1], L.shape[0]), Image.NEAREST)) > 127
    lab, n = ndi.label(m)
    if n == 0:
        raise SystemExit('empty mask')
    sizes = ndi.sum(m, lab, range(1, n + 1))
    m = (lab == (int(np.argmax(sizes)) + 1))

    d = ndi.distance_transform_edt(m)
    top = np.percentile(d[m], 99)
    if top <= 0:
        raise SystemExit('degenerate depth field')
    dn = d / top

    row, counts = [], []
    for i in range(bands):
        lo, hi = i / bands, (i + 1) / bands
        sel = m & (dn >= lo) & (dn < hi if i < bands - 1 else dn <= hi)
        counts.append(int(sel.sum()))
        row.append(L[sel].mean() if sel.sum() else float('nan'))
    row = np.array(row)
    return {
        'procedure': procedure,
        'bands': row,
        'counts': counts,
        'gap': row[0] - row[-1],
        'share80': 100.0 * (L[m] >= 0.80).mean(),
        'mask_px': int(m.sum()),
        'frame_px': int(L.size),
    }


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    r = band_row(argv[1], argv[2], argv[3] if len(argv) > 3 else 'proc-v1')
    print('procedure %s' % r['procedure'])
    print('  bands (limb -> centre): ' + ' '.join('%.3f' % v for v in r['bands']))
    print('  pixels per band:        ' + ' '.join(str(c) for c in r['counts']))
    print('  gap %+.3f   share >= 0.80 %.1f%%   mask %d px of %d' % (r['gap'], r['share80'], r['mask_px'], r['frame_px']))
    if any(c == 0 for c in r['counts']):
        print('  FAIL - an empty band means the procedure, not the build, is wrong')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
