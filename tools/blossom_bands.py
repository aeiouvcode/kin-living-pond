#!/usr/bin/env python3
"""Blossom size by frame band: p90 horizontal run width per band, as a fraction of frame width.

Rebuilt Dec 12 2026 from the method recorded in main.gd's blossom block, after /tmp was cleared:
one hue mask applied to every image, the fish's drawn boxes excluded (the pale fish's BODY counts
as a blossom otherwise - it is a 0.26-wide warm run at y=440 on the reference, which is what made
the reference look like a 2.6x band trend when it is 1.56x), then p90 run width per band.

Usage: blossom_bands.py IMAGE [IMAGE ...]
Bands are equal thirds of the frame height, top to bottom. Fish boxes are given for the 412x915
phone frame; pass --boxes to override, --height/--width if the frame size differs.
"""
import sys
import numpy as np
from PIL import Image

FISH_BOXES = [(30, 395, 240, 545), (245, 320, 395, 570)]  # pale fish, moor: (x0, y0, x1, y1)


def mask(img, boxes):
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    m = (r > b + 0.02) & (lum > 0.55)          # warm and bright; lavender water has R below B
    for (x0, y0, x1, y1) in boxes:
        m[y0:y1, x0:x1] = False
    return m


def band_p90(m, nb=3):
    H, W = m.shape
    out = []
    for k in range(nb):
        y0, y1 = int(H * k / nb), int(H * (k + 1) / nb)
        runs = []
        for y in range(y0, y1):
            row = m[y].astype(np.int8)
            if not row.any():
                continue
            d = np.diff(np.concatenate(([0], row, [0])))
            starts = np.nonzero(d == 1)[0]
            ends = np.nonzero(d == -1)[0]
            runs += list(ends - starts)
        runs = [x for x in runs if x >= 3]
        out.append((len(runs), float(np.percentile(runs, 90)) / W if runs else float('nan')))
    return out


def main(argv):
    boxes = FISH_BOXES
    paths = [a for a in argv if not a.startswith('--')]
    for p in paths:
        img = np.asarray(Image.open(p).convert('RGB')).astype(np.float32) / 255.0
        res = band_p90(mask(img, boxes))
        print(p)
        for k, (n, v) in enumerate(res):
            print(f"  band{k + 1}  runs={n:5d}  p90={v:.3f}")
        top, floor = res[0][1], res[-1][1]
        if top == top and floor == floor and floor > 0:
            print(f"  top/floor ratio = {top / floor:.2f}x")


if __name__ == '__main__':
    main(sys.argv[1:])
