"""FIN VERSUS BODY BY A TRANSLUCENCY COORDINATE, NOT A THRESHOLD.

WHY. On f_021 to f_027 the pale fish is translucent against a plain blue field, which makes it the first setup where this is possible at all:
a fin's pixels are a BLEND of fish tissue and water, and the body's are not. So in colour space water and body are two points, the fin lies
on the segment between them, and position along that segment is a translucency coordinate - graded, physical, and monotone from the body
outward. The fin/body boundary is then where that coordinate saturates, not where a luma cut happens to fall, and the separation is a
projection instead of a threshold. Main's construction, built here.

THE COORDINATE. W is the water colour, taken as the median of the frame's blue-dominant pixels. B is the body colour, taken as the median of
the pixels in the fish region that lie furthest along the water-to-fish direction - the most opaque tissue present, which is the body. Every
pixel then gets t = <p - W, B - W> / |B - W|^2: 0 at pure water, 1 at body.

WHY IT CANNOT BE FOOLED BY THE CAPTION. The caption is white text, near-neutral, and would sit high on any brightness scale. The coordinate
is built from the median-filtered image (9 px), which removes text strokes and the fin's own ribs, so the text never enters the projection;
the unfiltered image is used for the final luma samples only.

WHAT IT REPORTS. The outer extent of any fish tissue (t above a small floor, connected to the root) is the FIN'S FREE EDGE; the region where
t saturates (t above the body floor) is the BODY CORE, and its outline is the seam that must NOT be counted as free edge. Both are drawn on
the overlay: cyan for the free edge, magenta for the body core. Nothing is measured here - the scallop comes after the overlay is checked.

USAGE
  python3 tools/translucency.py --image /tmp/ref/f_021.png --root 700 300 --dump /tmp/tl21.png
"""

import argparse

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

DENOISE_PX = 9
BLUE_CHROMA = 0.06
FIN_FLOOR = 0.10      # t above this is any fish tissue at all
BODY_FLOOR = 0.85     # t above this is opaque body
WATER_TOL = 0.10


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--root", type=float, nargs=2, default=None,
                    help="a point on the fish; default is the centroid of the tissue region")
    ap.add_argument("--dump", default=None)
    ap.add_argument("--label", default="image")
    a = ap.parse_args()

    im = Image.open(a.image).convert("RGB")
    rgb = np.asarray(im, dtype=np.float64) / 255.0
    L = 0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]
    Ls = ndi.median_filter(L, size=DENOISE_PX)
    rgbs = np.stack([ndi.median_filter(rgb[:, :, k], size=DENOISE_PX) for k in range(3)], axis=2)

    blue = (rgb[:, :, 2] - rgb[:, :, 0]) > BLUE_CHROMA
    if blue.sum() < 500:
        print("%-8s no blue-dominant pixels - no water colour" % a.label)
        return
    W = np.median(rgbs[blue], axis=0)

    # the body colour: the pixels furthest along the water-to-fish direction, taken in two passes so the first pass does not need a body
    d0 = np.linalg.norm(rgbs - W, axis=2)
    cand = (~blue) & (d0 > np.percentile(d0[~blue], 99.0))
    if cand.sum() < 50:
        print("%-8s not enough non-water colour to anchor the body" % a.label)
        return
    B = np.median(rgbs[cand], axis=0)
    v = B - W
    t = ((rgbs - W) @ v) / float(v @ v)

    fin = ndi.binary_opening(t > FIN_FLOOR, np.ones((3, 3)))
    lab, n = ndi.label(fin)
    if n == 0:
        print("%-8s no tissue region at all" % a.label)
        return
    if a.root is not None:
        rid = lab[int(a.root[1]), int(a.root[0])]
        if rid == 0:
            # snap to the nearest labelled pixel
            ys, xs = np.nonzero(fin)
            j = int(np.argmin((xs - a.root[0]) ** 2 + (ys - a.root[1]) ** 2))
            rid = lab[ys[j], xs[j]]
    else:
        sizes = ndi.sum(fin, lab, range(1, n + 1))
        rid = int(np.argmax(sizes)) + 1
    tissue = lab == rid
    body = tissue & (t > BODY_FLOOR)
    ys, xs = np.nonzero(tissue)
    root = np.array([xs.mean(), ys.mean()])
    R = float(np.hypot(xs - root[0], ys - root[1]).max())

    bg = float(np.median(L[blue]))
    bnd = tissue & ~ndi.binary_erosion(tissue, np.ones((3, 3)))
    bys, bxs = np.nonzero(bnd)
    ang = np.arctan2(bys - root[1], bxs - root[0])
    cls = np.zeros(len(bys), dtype=np.int8)
    for i in range(len(bys)):
        c, s_ = np.cos(ang[i]), np.sin(ang[i])
        run_ok, settled, rr = 0, False, 1.0
        while rr < 0.35 * R:
            xi, yi = int(round(bxs[i] + rr * c)), int(round(bys[i] + rr * s_))
            if not (0 <= yi < L.shape[0] and 0 <= xi < L.shape[1]):
                break
            if abs(float(L[yi, xi]) - bg) <= WATER_TOL:
                run_ok += 1
                if run_ok >= 4:
                    settled = True
                    break
            else:
                run_ok = 0
            rr += 1.0
        cls[i] = 1 if settled else 3

    print("%-8s W %s  B %s  |B-W| %.3f  tissue %d px  body %d px  R %.1f px"
          % (a.label, np.round(W, 3), np.round(B, 3), np.linalg.norm(v), int(tissue.sum()), int(body.sum()), R))
    print("  free edge: %d boundary points, %d water-facing (%.1f%%)"
          % (len(bys), int((cls == 1).sum()), 100.0 * (cls == 1).mean()))
    # the translucency profile: t binned by distance from the body core, which is what "graded" should look like
    if body.any():
        dist = ndi.distance_transform_edt(~body)[tissue]
        tb = t[tissue]
        edges = np.percentile(dist, [0, 20, 40, 60, 80, 100])
        print("  translucency against distance from the body core:")
        for k in range(5):
            m = (dist >= edges[k]) & (dist <= edges[k + 1])
            if m.sum() > 20:
                print("    %5.1f to %5.1f px   n %5d   t median %.3f" % (edges[k], edges[k + 1], int(m.sum()), float(np.median(tb[m]))))

    if a.dump:
        d = ImageDraw.Draw(im)
        for i in range(len(bys)):
            if cls[i] == 1:
                d.point((int(bxs[i]), int(bys[i])), fill=(0, 255, 255))
        if body.any():
            bb = body & ~ndi.binary_erosion(body, np.ones((3, 3)))
            yy, xx = np.nonzero(bb)
            for j in range(len(yy)):
                d.point((int(xx[j]), int(yy[j])), fill=(255, 0, 255))
        im.save(a.dump)
        print("  overlay -> %s   cyan = water-facing free edge, magenta = body core outline" % a.dump)


if __name__ == "__main__":
    main()
